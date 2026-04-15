-- =====================================================
-- Smart Agriculture Database Schema
-- =====================================================
-- This file contains the database structure for the project.
-- Run this in MySQL to create the database.

-- Create database
CREATE DATABASE IF NOT EXISTS smart_agriculture;
USE smart_agriculture;


-- =====================================================
-- Users Table
-- =====================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    telegram_chat_id VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- Sensors Table
-- =====================================================
CREATE TABLE IF NOT EXISTS sensors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    sensor_type ENUM('soil_moisture', 'temperature_humidity', 'light', 'rain', 'ph') NOT NULL,
    location VARCHAR(100),
    pin_number VARCHAR(20),
    status ENUM('active', 'inactive', 'error') DEFAULT 'active',
    last_reading TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- Sensor Readings Table
-- =====================================================
CREATE TABLE IF NOT EXISTS sensor_readings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    value FLOAT NOT NULL,
    unit VARCHAR(20) NOT NULL,
    reading_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- Thresholds Table
-- =====================================================
CREATE TABLE IF NOT EXISTS thresholds (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT NOT NULL,
    min_value FLOAT,
    max_value FLOAT,
    alert_enabled BOOLEAN DEFAULT TRUE,
    notification_type ENUM('sms', 'email', 'telegram', 'all') DEFAULT 'all',
    FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- Alerts Table
-- =====================================================
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT,
    alert_type ENUM('threshold_exceeded', 'sensor_error', 'prediction_warning', 'anomaly') NOT NULL,
    message TEXT NOT NULL,
    severity ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    is_resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- Irrigation Schedules Table
-- =====================================================
CREATE TABLE IF NOT EXISTS irrigation_schedules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    start_time TIME NOT NULL,
    duration_minutes INT NOT NULL,
    days_of_week VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    last_triggered TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- Irrigation Logs Table
-- =====================================================
CREATE TABLE IF NOT EXISTS irrigation_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    schedule_id INT,
    duration_minutes INT NOT NULL,
    trigger_reason ENUM('manual', 'scheduled', 'auto', 'prediction') NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (schedule_id) REFERENCES irrigation_schedules(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- ML Predictions Table
-- =====================================================
CREATE TABLE IF NOT EXISTS ml_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    prediction_type ENUM('irrigation_need', 'anomaly_detection', 'yield_prediction', 'disease_risk') NOT NULL,
    prediction_value FLOAT NOT NULL,
    confidence_score FLOAT,
    input_features JSON,
    model_version VARCHAR(20),
    prediction_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- Recommendations Table
-- =====================================================
CREATE TABLE IF NOT EXISTS recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    recommendation_type ENUM('irrigation', 'fertilizer', 'pest_control', 'general') NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    priority ENUM('low', 'medium', 'high') DEFAULT 'medium',
    is_implemented BOOLEAN DEFAULT FALSE,
    implemented_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- System Settings Table
-- =====================================================
CREATE TABLE IF NOT EXISTS system_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(50) UNIQUE NOT NULL,
    setting_value TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================================
-- Insert Sample Data
-- =====================================================

-- Insert sample sensors
INSERT INTO sensors (name, sensor_type, location, pin_number, status) VALUES
    ('Soil Moisture Sensor 1', 'soil_moisture', 'Greenhouse A', 'A0', 'active'),
    ('Temperature/Humidity Sensor 1', 'temperature_humidity', 'Greenhouse A', 'D2', 'active');

-- Insert sample irrigation schedules
INSERT INTO irrigation_schedules (name, start_time, duration_minutes, days_of_week, is_active) VALUES
    ('Morning Irrigation', '06:00:00', 15, '1,2,3,4,5,6,0', TRUE),
    ('Evening Irrigation', '18:00:00', 10, '1,2,3,4,5,6,0', TRUE);

-- Insert sample system settings
INSERT INTO system_settings (setting_key, setting_value) VALUES
    ('irrigation_auto_mode', 'false'),
    ('alert_telegram_enabled', 'true'),
    ('alert_email_enabled', 'true'),
    ('data_retention_days', '90');