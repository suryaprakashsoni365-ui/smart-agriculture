# Backend/Notification Module - Alert System
# Step 6: Farmer Alert System (Telegram, Email, SMS)

import os
import requests
from datetime import datetime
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

# Notification settings from environment
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')
RESEND_API_KEY = os.getenv('RESEND_API_KEY', '')
EMAIL_FROM = os.getenv('EMAIL_FROM', 'noreply@yourdomain.com')
EMAIL_TO = os.getenv('EMAIL_TO', 'admin@yourdomain.com')
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
TWILIO_PHONE = os.getenv('TWILIO_PHONE', '')


# =====================================================
# Database Helpers
# =====================================================

def get_db_connection():
    try:
        import mysql.connector
        return mysql.connector.connect(**DB_CONFIG)
    except:
        return None


def init_notification_tables():
    """Initialize notification tables."""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cur = conn.cursor()
        
        # Notification logs
        cur.execute("""
            CREATE TABLE IF NOT EXISTS notification_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                notification_type VARCHAR(20) NOT NULL,
                recipient VARCHAR(100) NOT NULL,
                message TEXT NOT NULL,
                severity VARCHAR(20) NOT NULL,
                status VARCHAR(20) DEFAULT 'pending',
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_status (status)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        
        # Settings
        cur.execute("""
            CREATE TABLE IF NOT EXISTS notification_settings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                setting_key VARCHAR(50) UNIQUE NOT NULL,
                setting_value TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        
        # Default settings
        cur.execute("INSERT IGNORE INTO notification_settings (setting_key, setting_value) VALUES ('telegram_enabled', 'true'), ('email_enabled', 'true'), ('sms_enabled', 'false'), ('alert_threshold', 'warning')")
        
        conn.commit()
        cur.close()
        conn.close()
        return True
    except:
        return False


# =====================================================
# Telegram
# =====================================================

def send_telegram(chat_id, message):
    if not TELEGRAM_BOT_TOKEN or not chat_id:
        return {'success': False, 'error': 'Not configured'}
    
    try:
        r = requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                         json={'chat_id': chat_id, 'text': message, 'parse_mode': 'HTML'}, timeout=10)
        return {'success': r.status_code == 200}
    except Exception as e:
        return {'success': False, 'error': str(e)}


# =====================================================
# Email (Resend)
# =====================================================

def send_email(to_email, subject, message):
    if not RESEND_API_KEY:
        return {'success': False, 'error': 'Not configured'}
    
    try:
        r = requests.post("https://api.resend.com/emails",
                         json={'from': EMAIL_FROM, 'to': to_email, 'subject': subject, 'html': f'<p>{message}</p>'},
                         headers={'Authorization': f'Bearer {RESEND_API_KEY}'}, timeout=10)
        return {'success': r.status_code in [200, 201]}
    except Exception as e:
        return {'success': False, 'error': str(e)}


# =====================================================
# SMS (Twilio)
# =====================================================

def send_sms(phone, message):
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        return {'success': False, 'error': 'Not configured'}
    
    try:
        from twilio.rest import Client
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        m = client.messages.create(body=message, from_=TWILIO_PHONE, to=phone)
        return {'success': True, 'sid': m.sid}
    except Exception as e:
        return {'success': False, 'error': str(e)}


# =====================================================
# Main Notification
# =====================================================

def send_notification(message, severity, notification_type='alert'):
    results = {'telegram': {'success': False}, 'email': {'success': False}, 'sms': {'success': False}}
    settings = get_notification_settings()
    
    # Telegram (warning + critical)
    if settings.get('telegram_enabled') and severity in ['warning', 'critical']:
        chat_id = settings.get('telegram_chat_id', TELEGRAM_CHAT_ID)
        results['telegram'] = send_telegram(chat_id, message)
        _log_notification('telegram', chat_id, message, severity, results['telegram'])
    
    # Email (warning + critical)
    if settings.get('email_enabled') and severity in ['warning', 'critical']:
        email = settings.get('email_to', EMAIL_TO)
        results['email'] = send_email(email, f'SmartAgri {severity.upper()} Alert', message)
        _log_notification('email', email, message, severity, results['email'])
    
    # SMS (critical only)
    if settings.get('sms_enabled') and severity == 'critical':
        phone = settings.get('sms_phone', TWILIO_PHONE)
        if phone:
            results['sms'] = send_sms(phone, message)
            _log_notification('sms', phone, message, severity, results['sms'])
    
    return results


def _log_notification(ntype, recipient, message, severity, result):
    conn = get_db_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        status = 'sent' if result.get('success') else 'failed'
        cur.execute("INSERT INTO notification_logs (notification_type, recipient, message, severity, status, error_message) VALUES (%s, %s, %s, %s, %s, %s)",
                   (ntype, recipient, message, severity, status, result.get('error', '')))
        conn.commit()
        cur.close()
        conn.close()
    except:
        pass


def get_notification_settings():
    settings = {'telegram_enabled': True, 'email_enabled': True, 'sms_enabled': False, 'telegram_chat_id': TELEGRAM_CHAT_ID, 'email_to': EMAIL_TO, 'sms_phone': TWILIO_PHONE, 'alert_threshold': 'warning'}
    conn = get_db_connection()
    if not conn:
        return settings
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT setting_key, setting_value FROM notification_settings")
        for row in cur.fetchall():
            key = row['setting_key']
            value = row['setting_value']
            if key in ['telegram_enabled', 'email_enabled', 'sms_enabled']:
                settings[key] = value.lower() == 'true'
            else:
                settings[key] = value
        cur.close()
        conn.close()
    except:
        pass
    return settings


def update_notification_settings(new_settings):
    conn = get_db_connection()
    if not conn:
        return {'success': False}
    try:
        cur = conn.cursor()
        for k, v in new_settings.items():
            cur.execute("INSERT INTO notification_settings (setting_key, setting_value) VALUES (%s, %s) ON DUPLICATE KEY UPDATE setting_value = %s", (k, str(v), str(v)))
        conn.commit()
        cur.close()
        conn.close()
        return {'success': True}
    except:
        return {'success': False}


def get_notification_logs(limit=50):
    conn = get_db_connection()
    if not conn:
        return {'success': False, 'data': []}
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT notification_type, recipient, message, severity, status, created_at FROM notification_logs ORDER BY created_at DESC LIMIT %s", (limit,))
        data = cur.fetchall()
        cur.close()
        conn.close()
        return {'success': True, 'data': data}
    except:
        return {'success': False, 'data': []}


def send_test_alert():
    """Send a test alert."""
    message = "🔔 Test Alert from Smart Agriculture System!\n\nThis is a test notification to verify your alert settings are working correctly."
    return send_notification(message, 'warning')
