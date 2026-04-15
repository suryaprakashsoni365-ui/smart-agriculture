"""
Smart Agriculture - Backend Flask API
Step 2: MySQL Database Integration

Endpoints:
- POST /api/sensor-data  : Receive sensor data from Arduino
- GET /api/latest        : Get latest sensor readings
- GET /api/history       : Get historical sensor data
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import os
import mysql.connector
from mysql.connector import Error

# =====================================================
# Flask App Configuration
# =====================================================

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Database configuration from environment variables
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'smart_agriculture')
}

# =====================================================
# Database Connection Functions
# =====================================================

def get_db_connection():
    """
    Create and return a MySQL database connection.
    Returns None if connection fails.
    """
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None


def init_database():
    """
    Initialize database tables if they don't exist.
    This creates the sensor_data table.
    """
    connection = get_db_connection()
    if not connection:
        print("Warning: Could not connect to database. Using in-memory fallback.")
        return False
    
    try:
        cursor = connection.cursor()
        
        # Create sensor_data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sensor_data (
                id INT AUTO_INCREMENT PRIMARY KEY,
                soil_moisture FLOAT NOT NULL,
                temperature FLOAT,
                humidity FLOAT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        
        connection.commit()
        print("Database initialized successfully!")
        return True
        
    except Error as e:
        print(f"Database initialization error: {e}")
        return False
        
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()


# =====================================================
# In-Memory Fallback (when MySQL unavailable)
# =====================================================

# Simple in-memory storage for testing when MySQL is not available
memory_storage = []


# =====================================================
# API Routes
# =====================================================

@app.route('/')
def index():
    """Serve the frontend HTML page"""
    try:
        return app.send_static_file('../frontend/index.html')
    except Exception as e:
        # If static file not found, return basic HTML
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Smart Agriculture</title>
            <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
            <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
            <style>
                body { font-family: Arial; background: #f0f4f8; padding: 20px; }
                .container { max-width: 800px; margin: 0 auto; text-align: center; }
                h1 { color: #2ecc71; }
                .status { padding: 20px; background: white; border-radius: 10px; margin: 20px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1><i class="fas fa-leaf"></i> Smart Agriculture</h1>
                <div class="status">
                    <p><strong>Backend is running!</strong></p>
                    <p>API Endpoints:</p>
                    <ul style="list-style: none; padding: 0;">
                        <li>POST /api/sensor-data - Send sensor data</li>
                        <li>GET /api/latest - Get latest reading</li>
                        <li>GET /api/history - Get history</li>
                        <li>GET /api/health - Health check</li>
                    </ul>
                </div>
            </div>
        </body>
        </html>
        '''


@app.route('/api/health')
def health_check():
    """Health check endpoint - returns API status"""
    # Check database connection
    db_status = 'connected'
    connection = get_db_connection()
    if not connection:
        db_status = 'disconnected (using memory storage)'
    else:
        connection.close()
    
    return jsonify({
        'status': 'healthy',
        'service': 'Smart Agriculture API',
        'database': db_status,
        'timestamp': datetime.utcnow().isoformat()
    })


# ----------------------------------------------------
# POST /api/sensor-data
# Receive sensor data from Arduino
# ----------------------------------------------------

@app.route('/api/sensor-data', methods=['POST'])
def receive_sensor_data():
    """
    Receive sensor data from Arduino.
    
    Expected JSON input:
    {
        "soil_moisture": 45.5,
        "temperature": 25.0,
        "humidity": 60.0
    }
    
    All fields are required. Returns success or error.
    """
    
    # Step 1: Validate request has JSON data
    if not request.is_json:
        return jsonify({
            'success': False,
            'error': 'Content-Type must be application/json'
        }), 400
    
    # Step 2: Get JSON data
    data = request.get_json()
    
    # Step 3: Validate required fields
    required_fields = ['soil_moisture', 'temperature', 'humidity']
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        return jsonify({
            'success': False,
            'error': f'Missing required fields: {", ".join(missing_fields)}'
        }), 400
    
    # Step 4: Validate data types and ranges
    try:
        soil_moisture = float(data['soil_moisture'])
        temperature = float(data['temperature'])
        humidity = float(data['humidity'])
        
        # Check reasonable ranges
        if not (0 <= soil_moisture <= 100):
            return jsonify({
                'success': False,
                'error': 'soil_moisture must be between 0 and 100'
            }), 400
        
        if not (-50 <= temperature <= 100):
            return jsonify({
                'success': False,
                'error': 'temperature must be between -50 and 100'
            }), 400
            
        if not (0 <= humidity <= 100):
            return jsonify({
                'success': False,
                'error': 'humidity must be between 0 and 100'
            }), 400
            
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Invalid data type. Values must be numbers.'
        }), 400
    
    # Step 5: Get timestamp (use current time if not provided)
    created_at = data.get('created_at')
    if created_at:
        try:
            created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        except:
            created_at = datetime.utcnow()
    else:
        created_at = datetime.utcnow()
    
    # Step 6: Store in database
    connection = get_db_connection()
    
    if connection:
        try:
            cursor = connection.cursor()
            
            # Insert sensor data
            cursor.execute("""
                INSERT INTO sensor_data (soil_moisture, temperature, humidity, created_at)
                VALUES (%s, %s, %s, %s)
            """, (soil_moisture, temperature, humidity, created_at))
            
            connection.commit()
            
            # Get the inserted ID
            sensor_id = cursor.lastrowid
            
            cursor.close()
            connection.close()
            
            # Success response
            return jsonify({
                'success': True,
                'message': 'Sensor data stored successfully',
                'data': {
                    'id': sensor_id,
                    'soil_moisture': soil_moisture,
                    'temperature': temperature,
                    'humidity': humidity,
                    'created_at': created_at.isoformat()
                }
            }), 201
            
        except Error as e:
            return jsonify({
                'success': False,
                'error': f'Database error: {str(e)}'
            }), 500
    else:
        # Fallback to memory storage
        sensor_id = len(memory_storage) + 1
        record = {
            'id': sensor_id,
            'soil_moisture': soil_moisture,
            'temperature': temperature,
            'humidity': humidity,
            'created_at': created_at.isoformat()
        }
        memory_storage.append(record)
        
        return jsonify({
            'success': True,
            'message': 'Sensor data stored (memory fallback)',
            'data': record
        }), 201


# ----------------------------------------------------
# GET /api/latest
# Get the latest sensor reading
# ----------------------------------------------------

@app.route('/api/latest', methods=['GET'])
def get_latest_reading():
    """
    Get the most recent sensor reading.
    
    Returns:
    {
        "soil_moisture": 45.5,
        "temperature": 25.0,
        "humidity": 60.0,
        "created_at": "2024-01-15T10:30:00"
    }
    """
    
    connection = get_db_connection()
    
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get latest reading
            cursor.execute("""
                SELECT soil_moisture, temperature, humidity, created_at
                FROM sensor_data
                ORDER BY created_at DESC
                LIMIT 1
            """)
            
            result = cursor.fetchone()
            cursor.close()
            connection.close()
            
            if result:
                return jsonify({
                    'success': True,
                    'data': {
                        'soil_moisture': result['soil_moisture'],
                        'temperature': result['temperature'],
                        'humidity': result['humidity'],
                        'created_at': result['created_at'].isoformat()
                    }
                })
            else:
                return jsonify({
                    'success': False,
                    'error': 'No sensor data found'
                }), 404
                
        except Error as e:
            return jsonify({
                'success': False,
                'error': f'Database error: {str(e)}'
            }), 500
    else:
        # Fallback to memory storage
        if memory_storage:
            latest = memory_storage[-1]
            return jsonify({
                'success': True,
                'data': latest
            })
        else:
            return jsonify({
                'success': False,
                'error': 'No sensor data found'
            }), 404


# ----------------------------------------------------
# GET /api/history
# Get historical sensor data
# ----------------------------------------------------

@app.route('/api/history', methods=['GET'])
def get_history():
    """
    Get historical sensor data.
    
    Query parameters:
    - limit: Number of records to return (default: 50, max: 1000)
    - hours: Get data from last N hours (optional)
    """
    
    # Get query parameters
    limit = request.args.get('limit', 50, type=int)
    hours = request.args.get('hours', type=int)
    
    # Validate limit
    limit = min(max(limit, 1), 1000)
    
    connection = get_db_connection()
    
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            
            if hours:
                cursor.execute("""
                    SELECT soil_moisture, temperature, humidity, created_at
                    FROM sensor_data
                    WHERE created_at >= DATE_SUB(NOW(), INTERVAL %s HOUR)
                    ORDER BY created_at DESC
                    LIMIT %s
                """, (hours, limit))
            else:
                cursor.execute("""
                    SELECT soil_moisture, temperature, humidity, created_at
                    FROM sensor_data
                    ORDER BY created_at DESC
                    LIMIT %s
                """, (limit,))
            
            results = cursor.fetchall()
            cursor.close()
            connection.close()
            
            data = []
            for row in results:
                data.append({
                    'soil_moisture': row['soil_moisture'],
                    'temperature': row['temperature'],
                    'humidity': row['humidity'],
                    'created_at': row['created_at'].isoformat()
                })
            
            return jsonify({
                'success': True,
                'count': len(data),
                'data': data
            })
            
        except Error as e:
            return jsonify({
                'success': False,
                'error': f'Database error: {str(e)}'
            }), 500
    else:
        if memory_storage:
            data = memory_storage[-limit:]
            return jsonify({
                'success': True,
                'count': len(data),
                'data': data
            })
        else:
            return jsonify({
                'success': True,
                'count': 0,
                'data': []
            })


# =====================================================
# ML/AI Endpoints (Step 5)
# =====================================================

@app.route('/api/ml/predict/latest', methods=['GET'])
def ml_predict_latest():
    """
    Get the latest irrigation prediction.
    Uses current sensor data to predict irrigation need.
    """
    # Get latest sensor data
    connection = get_db_connection()
    sensor_data = None
    
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT soil_moisture, temperature, humidity
                FROM sensor_data
                ORDER BY created_at DESC
                LIMIT 1
            """)
            sensor_data = cursor.fetchone()
            cursor.close()
            connection.close()
        except:
            pass
    
    # Use demo data if no sensor data
    if not sensor_data:
        sensor_data = {'soil_moisture': 45.5, 'temperature': 25.0, 'humidity': 60.0}
    
    # Make prediction
    from ml_module import predict_irrigation, save_prediction
    prediction = predict_irrigation(
        sensor_data['soil_moisture'],
        sensor_data['temperature'],
        sensor_data['humidity']
    )
    
    # Save prediction
    save_prediction('irrigation', prediction['prediction'], prediction['confidence'], sensor_data)
    
    return jsonify({
        'success': True,
        'prediction': prediction['prediction'],
        'confidence': prediction['confidence'],
        'soil_moisture': sensor_data['soil_moisture'],
        'temperature': sensor_data['temperature'],
        'humidity': sensor_data['humidity']
    })


@app.route('/api/ml/history', methods=['GET'])
def ml_history():
    """Get ML prediction history."""
    from ml_module import get_prediction_history
    result, status = get_prediction_history(limit=50)
    return jsonify(result), status


@app.route('/api/ml/anomalies', methods=['GET'])
def ml_anomalies():
    """Detect anomalies in recent sensor data."""
    from ml_module import get_anomalies
    hours = request.args.get('hours', 24, type=int)
    result, status = get_anomalies(hours=hours)
    return jsonify(result), status


@app.route('/api/ml/recommendations', methods=['GET'])
def ml_recommendations():
    """Get AI-generated recommendations."""
    # Get latest sensor data
    connection = get_db_connection()
    sensor_data = []
    
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT soil_moisture, temperature, humidity, created_at
                FROM sensor_data
                ORDER BY created_at DESC
                LIMIT 20
            """)
            sensor_data = cursor.fetchall()
            cursor.close()
            connection.close()
        except:
            pass
    
    # Use demo data if no sensor data
    if not sensor_data:
        import random
        sensor_data = [
            {'soil_moisture': 40 + random.random() * 20,
             'temperature': 20 + random.random() * 15,
             'humidity': 50 + random.random() * 30}
            for _ in range(20)
        ]
    
    # Get latest values
    latest = sensor_data[0] if sensor_data else {'soil_moisture': 45, 'temperature': 25, 'humidity': 60}
    
    # Get prediction
    from ml_module import predict_irrigation, detect_anomalies, generate_recommendations
    prediction = predict_irrigation(latest.get('soil_moisture', 50), latest.get('temperature', 25), latest.get('humidity', 60))
    anomalies = detect_anomalies(sensor_data)
    recommendations = generate_recommendations(sensor_data, prediction['prediction'], anomalies)
    
    return jsonify({
        'success': True,
        'current_status': prediction['prediction'],
        'confidence': prediction['confidence'],
        'anomalies_detected': len(anomalies),
        'anomalies': anomalies,
        'recommendations': recommendations
    })


# =====================================================
# Notification Endpoints (Step 6)
# =====================================================

@app.route('/api/notifications/test', methods=['POST'])
def notification_test():
    """Send a test alert to verify notification settings."""
    from notification import send_test_alert, get_notification_settings
    
    settings = get_notification_settings()
    if not settings.get('telegram_enabled') and not settings.get('email_enabled') and not settings.get('sms_enabled'):
        return jsonify({'success': False, 'error': 'All notifications disabled'}), 400
    
    result = send_test_alert()
    return jsonify({
        'success': True,
        'message': 'Test alert sent',
        'channels': result
    })


@app.route('/api/notifications/settings', methods=['GET'])
def notification_settings_get():
    """Get notification settings."""
    from notification import get_notification_settings
    return jsonify({'success': True, 'settings': get_notification_settings()})


@app.route('/api/notifications/settings', methods=['PUT'])
def notification_settings_update():
    """Update notification settings."""
    from notification import update_notification_settings
    
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    result = update_notification_settings(data)
    return jsonify(result)


@app.route('/api/notifications/logs', methods=['GET'])
def notification_logs():
    """Get notification logs."""
    from notification import get_notification_logs
    
    limit = request.args.get('limit', 50, type=int)
    result = get_notification_logs(limit)
    return jsonify(result)


# =====================================================
# Run the Application
# =====================================================

if __name__ == '__main__':
    print("Initializing database...")
    init_database()
    
    # Import ML and notification modules
    import ml_module
    ml_module.init_ml_table()
    
    import notification
    notification.init_notification_tables()
    
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'
    
    print("=" * 50)
    print("  Smart Agriculture API")
    print("  All Systems Ready")
    print("=" * 50)
    print(f"  Server: http://localhost:{port}")
    print("  Endpoints:")
    print("    GET  /                      - Dashboard")
    print("    GET  /api/health            - Health check")
    print("    POST /api/sensor-data      - Receive sensor data")
    print("    GET  /api/latest           - Latest reading")
    print("    GET  /api/history          - Sensor history")
    print("    GET  /api/ml/predict       - ML prediction")
    print("    GET  /api/ml/anomalies     - Anomaly detection")
    print("    GET  /api/ml/recommendations - AI recommendations")
    print("    POST /api/notifications/test - Send test alert")
    print("    GET  /api/notifications/settings - Get settings")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=port, debug=debug)