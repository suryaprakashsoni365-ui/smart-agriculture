# Backend/ML module - AI/ML for Smart Agriculture
# Step 5: Irrigation prediction, anomaly detection, recommendations

import os
from datetime import datetime, timedelta
from mysql.connector import Error

# =====================================================
# Database Configuration
# =====================================================

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'smart_agriculture')
}

# In-memory fallback
memory_predictions = []


# =====================================================
# Database Helpers
# =====================================================

def get_db_connection():
    """Create and return a MySQL database connection."""
    try:
        import mysql.connector
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None


def init_ml_table():
    """Initialize the ml_predictions table."""
    connection = get_db_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ml_predictions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                prediction_type VARCHAR(50) NOT NULL,
                prediction_value VARCHAR(50) NOT NULL,
                confidence_score FLOAT,
                soil_moisture FLOAT,
                temperature FLOAT,
                humidity FLOAT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_created_at (created_at),
                INDEX idx_type (prediction_type)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        cursor.close()
        connection.close()
        return True
    except Error as e:
        print(f"ML table initialization error: {e}")
        return False


# =====================================================
# Irrigation Prediction (Rule-Based)
# =====================================================

def predict_irrigation(soil_moisture, temperature, humidity):
    """
    Predict irrigation status based on sensor values.
    
    Returns:
        - water_now: Immediate watering needed
        - water_soon: Watering recommended soon
        - optimal: Soil moisture is optimal
        - excess_water: Too much water (overwatering risk)
    
    Logic:
        - If soil_moisture < 20% -> water_now
        - If soil_moisture < 30% -> water_soon
        - If soil_moisture > 80% -> excess_water
        - If temperature > 35°C -> increase urgency by one level
        - If humidity < 30% -> increase urgency by one level
    """
    
    # Base prediction from soil moisture
    if soil_moisture < 20:
        prediction = 'water_now'
        confidence = 0.95
    elif soil_moisture < 30:
        prediction = 'water_soon'
        confidence = 0.85
    elif soil_moisture > 80:
        prediction = 'excess_water'
        confidence = 0.90
    else:
        prediction = 'optimal'
        confidence = 0.80
    
    # Adjust based on temperature (hot = more water needed)
    if temperature > 35 and prediction not in ['water_now', 'excess_water']:
        if prediction == 'optimal':
            prediction = 'water_soon'
            confidence = 0.75
        elif prediction == 'water_soon':
            prediction = 'water_now'
            confidence = 0.80
    
    # Adjust based on humidity (low humidity = more water needed)
    if humidity < 30 and prediction not in ['water_now', 'excess_water']:
        if prediction == 'optimal':
            prediction = 'water_soon'
            confidence = 0.70
        elif prediction == 'water_soon':
            prediction = 'water_now'
            confidence = 0.75
    
    return {
        'prediction': prediction,
        'confidence': confidence,
        'soil_moisture': soil_moisture,
        'temperature': temperature,
        'humidity': humidity
    }


# =====================================================
# Anomaly Detection
# =====================================================

def detect_anomalies(sensor_data_list):
    """
    Detect anomalies in sensor data.
    
    Detects:
    1. Impossible values (out of physical range)
    2. Repeated fixed values (sensor stuck)
    3. Sudden jumps (spikes/glitches)
    
    Returns list of detected anomalies.
    """
    anomalies = []
    
    if not sensor_data_list or len(sensor_data_list) < 3:
        return anomalies
    
    # Check each sensor type for anomalies
    for sensor_type in ['soil_moisture', 'temperature', 'humidity']:
        values = [d.get(sensor_type) for d in sensor_data_list if d.get(sensor_type) is not None]
        
        if len(values) < 3:
            continue
        
        # 1. Check for impossible values
        for i, val in enumerate(values):
            if sensor_type == 'soil_moisture':
                if val < 0 or val > 100:
                    anomalies.append({
                        'type': 'impossible_value',
                        'sensor': sensor_type,
                        'value': val,
                        'message': f'Impossible {sensor_type}: {val}% (must be 0-100)'
                    })
            elif sensor_type == 'temperature':
                if val < -50 or val > 100:
                    anomalies.append({
                        'type': 'impossible_value',
                        'sensor': sensor_type,
                        'value': val,
                        'message': f'Impossible {sensor_type}: {val}°C (must be -50 to 100)'
                    })
            elif sensor_type == 'humidity':
                if val < 0 or val > 100:
                    anomalies.append({
                        'type': 'impossible_value',
                        'sensor': sensor_type,
                        'value': val,
                        'message': f'Impossible {sensor_type}: {val}% (must be 0-100)'
                    })
        
        # 2. Check for repeated fixed values (sensor stuck)
        if len(values) >= 10:
            unique_values = set(values)
            if len(unique_values) == 1:
                anomalies.append({
                    'type': 'stuck_sensor',
                    'sensor': sensor_type,
                    'value': values[0],
                    'message': f'Sensor stuck: {sensor_type} stuck at {values[0]} for {len(values)} readings'
                })
        
        # 3. Check for sudden jumps (statistical anomaly)
        if len(values) >= 5:
            recent = values[-5:]
            avg = sum(recent) / len(recent)
            
            for i, val in enumerate(recent[-3:], start=len(recent)-3):
                if avg > 0:
                    change_pct = abs(val - avg) / avg
                    if change_pct > 0.5:  # More than 50% change
                        anomalies.append({
                            'type': 'sudden_jump',
                            'sensor': sensor_type,
                            'value': val,
                            'expected': avg,
                            'message': f'Sudden jump in {sensor_type}: {val} vs average {avg:.1f}'
                        })
    
    return anomalies


# =====================================================
# Recommendation Generator
# =====================================================

def generate_recommendations(sensor_data, prediction, anomalies):
    """
    Generate farmer recommendations based on current state.
    """
    recommendations = []
    
    # Get latest values
    if isinstance(sensor_data, list) and len(sensor_data) > 0:
        latest = sensor_data[0]
    else:
        latest = sensor_data
    
    soil = latest.get('soil_moisture', 50)
    temp = latest.get('temperature', 25)
    humidity = latest.get('humidity', 60)
    
    # Irrigation recommendations
    if prediction == 'water_now':
        recommendations.append({
            'type': 'irrigation',
            'priority': 'high',
            'title': 'Immediate Irrigation Required',
            'description': f'Soil moisture is critically low at {soil:.1f}%. Water your crops immediately to prevent plant stress.'
        })
    elif prediction == 'water_soon':
        recommendations.append({
            'type': 'irrigation',
            'priority': 'medium',
            'title': 'Plan Irrigation Soon',
            'description': f'Soil moisture is {soil:.1f}%. Consider watering within the next few hours.'
        })
    elif prediction == 'excess_water':
        recommendations.append({
            'type': 'irrigation',
            'priority': 'medium',
            'title': 'Check Drainage',
            'description': f'Soil moisture is high at {soil:.1f}%. Check that drainage systems are working properly.'
        })
    
    # Temperature recommendations
    if temp > 35:
        recommendations.append({
            'type': 'protection',
            'priority': 'high',
            'title': 'High Temperature Alert',
            'description': f'Temperature is {temp:.1f}°C. Consider providing shade or misting to protect plants.'
        })
    elif temp > 30:
        recommendations.append({
            'type': 'protection',
            'priority': 'medium',
            'title': 'Warm Weather',
            'description': f'Temperature is {temp:.1f}°C. Ensure adequate water supply for plants.'
        })
    elif temp < 5:
        recommendations.append({
            'type': 'protection',
            'priority': 'high',
            'title': 'Cold Weather Alert',
            'description': f'Temperature is {temp:.1f}°C. Protect sensitive crops from frost.'
        })
    
    # Humidity recommendations
    if humidity < 30:
        recommendations.append({
            'type': 'environment',
            'priority': 'medium',
            'title': 'Low Humidity',
            'description': f'Humidity is low at {humidity}%. Consider misting or using humidifiers.'
        })
    elif humidity > 85:
        recommendations.append({
            'type': 'disease',
            'priority': 'high',
            'title': 'High Humidity Warning',
            'description': f'Humidity is high at {humidity}%. Monitor for fungal diseases.'
        })
    
    # Anomaly-based recommendations
    for anomaly in anomalies:
        if anomaly['type'] == 'stuck_sensor':
            recommendations.append({
                'type': 'maintenance',
                'priority': 'high',
                'title': f'Check {anomaly["sensor"]} Sensor',
                'description': f'{anomaly["message"]}. The sensor may need replacement or calibration.'
            })
        elif anomaly['type'] == 'impossible_value':
            recommendations.append({
                'type': 'maintenance',
                'priority': 'high',
                'title': 'Sensor Error Detected',
                'description': f'{anomaly["message"]}. Verify sensor is functioning correctly.'
            })
    
    return recommendations


# =====================================================
# Save Prediction to Database
# =====================================================

def save_prediction(prediction_type, prediction_value, confidence, sensor_data):
    """Save prediction to database."""
    connection = get_db_connection()
    
    if not connection:
        # Fallback to memory
        import mysql.connector
        pred_id = len(memory_predictions) + 1
        memory_predictions.append({
            'id': pred_id,
            'prediction_type': prediction_type,
            'prediction_value': prediction_value,
            'confidence_score': confidence,
            'soil_moisture': sensor_data.get('soil_moisture'),
            'temperature': sensor_data.get('temperature'),
            'humidity': sensor_data.get('humidity'),
            'created_at': datetime.utcnow().isoformat()
        })
        return pred_id
    
    try:
        cursor = connection.cursor()
        
        cursor.execute("""
            INSERT INTO ml_predictions 
            (prediction_type, prediction_value, confidence_score, soil_moisture, temperature, humidity)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            prediction_type,
            prediction_value,
            confidence,
            sensor_data.get('soil_moisture'),
            sensor_data.get('temperature'),
            sensor_data.get('humidity')
        ))
        
        connection.commit()
        prediction_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return prediction_id
        
    except Error as e:
        print(f"Error saving prediction: {e}")
        return None


# =====================================================
# API Endpoint Functions
# =====================================================

def get_latest_prediction():
    """Get the most recent irrigation prediction."""
    connection = get_db_connection()
    
    if not connection:
        # Return from memory
        if memory_predictions:
            return {'success': True, 'data': memory_predictions[-1]}
        return {'success': False, 'error': 'No predictions yet'}, 404
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT prediction_type, prediction_value, confidence_score, 
                   soil_moisture, temperature, humidity, created_at
            FROM ml_predictions
            WHERE prediction_type = 'irrigation'
            ORDER BY created_at DESC
            LIMIT 1
        """)
        
        result = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if result:
            return {'success': True, 'data': result}
        else:
            return {'success': False, 'error': 'No predictions yet'}, 404
            
    except Error as e:
        return {'success': False, 'error': str(e)}, 500


def get_prediction_history(limit=50):
    """Get prediction history."""
    connection = get_db_connection()
    
    if not connection:
        # Return from memory
        data = memory_predictions[-limit:] if len(memory_predictions) > limit else memory_predictions
        return {'success': True, 'count': len(data), 'data': data}
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT prediction_type, prediction_value, confidence_score, 
                   soil_moisture, temperature, humidity, created_at
            FROM ml_predictions
            ORDER BY created_at DESC
            LIMIT %s
        """, (limit,))
        
        results = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return {'success': True, 'count': len(results), 'data': results}
        
    except Error as e:
        return {'success': False, 'error': str(e)}, 500


def get_anomalies(hours=24):
    """Get anomalies from recent sensor data."""
    connection = get_db_connection()
    
    if not connection:
        return {'success': False, 'error': 'Database not available'}, 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get last N hours of data
        cursor.execute("""
            SELECT soil_moisture, temperature, humidity, created_at
            FROM sensor_data
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL %s HOUR)
            ORDER BY created_at DESC
        """, (hours,))
        
        sensor_data = cursor.fetchall()
        cursor.close()
        connection.close()
        
        # Detect anomalies
        anomalies = detect_anomalies(sensor_data)
        
        return {'success': True, 'count': len(anomalies), 'anomalies': anomalies}
        
    except Error as e:
        return {'success': False, 'error': str(e)}, 500