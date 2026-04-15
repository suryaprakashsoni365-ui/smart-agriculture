"""
API Routes

This file contains all the API endpoints for the application.
Each blueprint handles a specific domain:
- sensors: Sensor CRUD and readings
- alerts: Alert management
- irrigation: Irrigation control
- ml: AI/ML predictions and recommendations
"""

from flask import Blueprint

# Create blueprints for each API section
sensors_bp = Blueprint('sensors', __name__)
alerts_bp = Blueprint('alerts', __name__)
irrigation_bp = Blueprint('irrigation', __name__)
ml_bp = Blueprint('ml', __name__)


# =====================================================
# Sensors Routes
# =====================================================

@sensors_bp.route('/sensors', methods=['GET'])
def get_sensors():
    """Get all sensors"""
    from backend.db import db, Sensor
    sensors = Sensor.query.all()
    return jsonify([s.to_dict() for s in sensors])


@sensors_bp.route('/sensors', methods=['POST'])
def create_sensor():
    """Create a new sensor"""
    from flask import request
    from backend.db import db, Sensor
    
    data = request.get_json()
    sensor = Sensor(
        name=data.get('name'),
        sensor_type=data.get('type'),
        location=data.get('location'),
        pin_number=data.get('pin_number')
    )
    db.session.add(sensor)
    db.session.commit()
    return jsonify(sensor.to_dict()), 201


@sensors_bp.route('/sensors/<int:sensor_id>/readings', methods=['GET'])
def get_sensor_readings(sensor_id):
    """Get readings for a specific sensor"""
    from flask import request
    from backend.db import db, SensorReading
    
    limit = request.args.get('limit', 100, type=int)
    readings = SensorReading.query.filter_by(sensor_id=sensor_id)\
        .order_by(SensorReading.reading_timestamp.desc())\
        .limit(limit).all()
    return jsonify([r.to_dict() for r in readings])


@sensors_bp.route('/readings/latest', methods=['GET'])
def get_all_latest_readings():
    """Get latest reading for all active sensors"""
    from backend.db import db, Sensor, SensorReading
    
    sensors = Sensor.query.filter_by(status='active').all()
    result = []
    for sensor in sensors:
        latest = SensorReading.query.filter_by(sensor_id=sensor.id)\
            .order_by(SensorReading.reading_timestamp.desc()).first()
        if latest:
            result.append({
                'sensor': sensor.to_dict(),
                'reading': latest.to_dict()
            })
    return jsonify(result)


# Helper to import jsonify
from flask import jsonify