"""
Database Configuration

This file sets up the SQLAlchemy database instance.
All models are defined here for easy import.

Models:
- Sensor: Physical sensors (soil moisture, DHT11, etc.)
- SensorReading: Historical sensor data
- Alert: System alerts and notifications
- IrrigationLog: Irrigation events
- Recommendation: AI-generated recommendations
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Create database instance
db = SQLAlchemy()


# =====================================================
# Sensor Model - Represents physical sensors
# =====================================================
class Sensor(db.Model):
    __tablename__ = 'sensors'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    sensor_type = db.Column(db.String(50), nullable=False)  # soil_moisture, temperature_humidity, etc.
    location = db.Column(db.String(100))
    pin_number = db.Column(db.String(20))
    status = db.Column(db.String(20), default='active')  # active, inactive, error
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to readings
    readings = db.relationship('SensorReading', backref='sensor', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'type': self.sensor_type,
            'location': self.location,
            'status': self.status
        }


# =====================================================
# SensorReading Model - Stores sensor measurements
# =====================================================
class SensorReading(db.Model):
    __tablename__ = 'sensor_readings'
    
    id = db.Column(db.Integer, primary_key=True)
    sensor_id = db.Column(db.Integer, db.ForeignKey('sensors.id', ondelete='CASCADE'), nullable=False)
    value = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)  # %, °C, %
    reading_timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'sensor_id': self.sensor_id,
            'value': self.value,
            'unit': self.unit,
            'timestamp': self.reading_timestamp.isoformat()
        }


# =====================================================
# Alert Model - System notifications
# =====================================================
class Alert(db.Model):
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    sensor_id = db.Column(db.Integer, db.ForeignKey('sensors.id', ondelete='CASCADE'))
    alert_type = db.Column(db.String(50), nullable=False)  # threshold_exceeded, sensor_error, etc.
    message = db.Column(db.Text, nullable=False)
    severity = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    is_resolved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'sensor_id': self.sensor_id,
            'alert_type': self.alert_type,
            'message': self.message,
            'severity': self.severity,
            'is_resolved': self.is_resolved,
            'created_at': self.created_at.isoformat()
        }


# =====================================================
# IrrigationLog Model - Irrigation events
# =====================================================
class IrrigationLog(db.Model):
    __tablename__ = 'irrigation_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    duration_minutes = db.Column(db.Integer, nullable=False)
    trigger_reason = db.Column(db.String(20))  # manual, scheduled, auto, prediction
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'duration_minutes': self.duration_minutes,
            'trigger_reason': self.trigger_reason,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }


# =====================================================
# Recommendation Model - AI recommendations
# =====================================================
class Recommendation(db.Model):
    __tablename__ = 'recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    recommendation_type = db.Column(db.String(50))  # irrigation, fertilizer, pest_control, general
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), default='medium')  # low, medium, high
    is_implemented = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.recommendation_type,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'is_implemented': self.is_implemented
        }