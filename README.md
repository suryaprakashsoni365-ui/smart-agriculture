# Smart Agriculture Monitoring System
## Arduino + Sensors + Flask + AI/ML

A complete IoT-based smart agriculture system that monitors soil moisture, temperature, and humidity using Arduino sensors, stores data in MySQL, and provides AI-powered recommendations.

---

## 📁 Project Structure

```
smart-agriculture/
├── .env.example              # Environment variables template
├── README.md                 # This file
├── docs/
│   ├── hardware-setup.md    # Arduino wiring guide
│   ├── mysql-setup.md        # MySQL installation
│   ├── flask-run.md          # Running Flask app
│   ├── arduino-upload.md     # Uploading Arduino code
│   ├── test-checklist.md     # Testing procedures
│   ├── troubleshooting.md    # Common errors & fixes
│   └── viva-explanation.md  # Viva-ready Q&A
├── arduino/
│   └── smart_agri.ino        # Arduino sketch
├── backend/
│   ├── app.py                # Flask application
│   ├── ml_module.py          # AI/ML predictions
│   ├── notification.py       # Alert system
│   └── requirements.txt     # Python dependencies
├── database/
│   └── schema.sql            # MySQL schema
└── frontend/
    ├── index.html            # Dashboard
    ├── style.css            # Styles
    └── app.js               # Frontend JavaScript
```

---

## 🚀 Quick Start (5 Minutes)

```bash
# 1. Install dependencies
cd smart-agriculture/backend
pip install -r requirements.txt

# 2. Run backend
python app.py

# 3. Open dashboard
# Visit http://localhost:5000
```

---

## 📖 Documentation Guides

| Guide | Description |
|-------|-------------|
| [Hardware Setup](docs/hardware-setup.md) | Arduino wiring and components |
| [MySQL Setup](docs/mysql-setup.md) | Database installation |
| [Flask Run](docs/flask-run.md) | Running the Flask app |
| [Arduino Upload](docs/arduino-upload.md) | Uploading code to Arduino |
| [Test Checklist](docs/test-checklist.md) | Complete testing procedure |
| [Troubleshooting](docs/troubleshooting.md) | Common errors and fixes |
| [Viva Q&A](docs/viva-explanation.md) | Project explanation for viva |

---

## 🔌 Hardware Components

| Component | Purpose | Pin |
|-----------|---------|-----|
| Arduino Uno | Main microcontroller | - |
| Soil Moisture Sensor | Measure soil moisture | A0 |
| DHT11 Sensor | Temperature & humidity | D2 |
| ESP8266 WiFi Module | Internet connectivity | D0, D1 |

---

## 📡 API Endpoints

### Sensor Data
- `POST /api/sensor-data` - Receive sensor data
- `GET /api/latest` - Get latest reading
- `GET /api/history?limit=50&hours=24` - Historical data

### AI/ML
- `GET /api/ml/predict/latest` - Irrigation prediction
- `GET /api/ml/anomalies` - Anomaly detection
- `GET /api/ml/recommendations` - AI recommendations

### Notifications
- `POST /api/notifications/test` - Send test alert
- `GET /api/notifications/settings` - Get settings
- `PUT /api/notifications/settings` - Update settings

---

## 🎯 Features

- ✅ Real-time sensor monitoring
- ✅ Historical Chart.js visualization  
- ✅ AI irrigation prediction (rule-based)
- ✅ Anomaly detection
- ✅ Smart farming recommendations
- ✅ Telegram/Email/SMS alerts
- ✅ Auto-refresh every 5 seconds
- ✅ MySQL + in-memory fallback

---

## 🛠️ Tech Stack

- **Hardware**: Arduino Uno, Soil Moisture Sensor, DHT11, ESP8266
- **Backend**: Python, Flask, MySQL
- **Frontend**: HTML, CSS, JavaScript, Chart.js
- **AI/ML**: Rule-based predictions, anomaly detection
- **Alerts**: Telegram Bot, Resend Email, Twilio SMS

---

## 📝 License

Educational project.

---

## 👤 Smart Agriculture Monitoring System