# Test Checklist
## Smart Agriculture Monitoring System

Use this checklist to verify your project is working correctly.

---

## Pre-Flight Checks

- [ ] All hardware components available
- [ ] Arduino IDE installed
- [ ] Python 3.8+ installed
- [ ] Project files extracted/downloaded

---

## Backend Tests

### Test 1: Python Environment
```bash
cd backend
python --version
```
- [ ] Python 3.8+ detected

### Test 2: Install Dependencies
```bash
pip install -r requirements.txt
```
- [ ] Flask installed
- [ ] Flask-CORS installed
- [ ] mysql-connector-python installed
- [ ] requests installed

### Test 3: Run Server
```bash
python app.py
```
- [ ] Server starts without errors
- [ ] Running on http://localhost:5000

---

## API Tests

### Test 4: Health Check
```bash
curl http://localhost:5000/api/health
```
- [ ] Returns JSON with status: "healthy"

### Test 5: POST Sensor Data
```bash
curl -X POST http://localhost:5000/api/sensor-data \
  -H "Content-Type: application/json" \
  -d '{"soil_moisture": 45.5, "temperature": 25.0, "humidity": 60.0}'
```
- [ ] Returns success: true
- [ ] Data stored

### Test 6: GET Latest
```bash
curl http://localhost:5000/api/latest
```
- [ ] Returns sensor data
- [ ] Shows correct values

### Test 7: GET History
```bash
curl http://localhost:5000/api/history?limit=10
```
- [ ] Returns array of readings

### Test 8: ML Prediction
```bash
curl http://localhost:5000/api/ml/predict/latest
```
- [ ] Returns prediction
- [ ] Returns confidence score

### Test 9: ML Recommendations
```bash
curl http://localhost:5000/api/ml/recommendations
```
- [ ] Returns recommendations array
- [ ] Shows current status

### Test 10: Notification Settings
```bash
curl http://localhost:5000/api/notifications/settings
```
- [ ] Returns settings object

---

## Frontend Tests

### Test 11: Dashboard Access
- [ ] Open http://localhost:5000
- [ ] Page loads without errors
- [ ] Header shows "Smart Agriculture"

### Test 12: Sensor Cards
- [ ] Three sensor cards visible
- [ ] Values display correctly
- [ ] Status badges work

### Test 13: Chart
- [ ] Chart.js loads
- [ ] Historical data displays

### Test 14: Auto-Refresh
- [ ] Data updates every 5 seconds

### Test 15: Notification Settings
- [ ] Settings section visible
- [ ] Toggle switches work
- [ ] Save button works

---

## Arduino Tests

### Test 16: Board Connection
- [ ] Arduino detected in IDE
- [ ] Correct port selected

### Test 17: Upload Sketch
- [ ] Code compiles
- [ ] Upload successful

### Test 18: Serial Monitor
- [ ] Sensors reading values
- [ ] WiFi connecting (if configured)

---

## Integration Tests

### Test 19: End-to-End Data Flow
1. Send sensor data from Arduino
2. Check dashboard updates
3. Check history shows new data

### Test 20: Alert System
1. Configure notification settings
2. Click "Send Test Alert"
3. Check Telegram/Email/SMS (if configured)

---

## Test Results Summary

| Test | Status | Notes |
|------|--------|-------|
| 1. Python | ⬜ | |
| 2. Dependencies | ⬜ | |
| 3. Run Server | ⬜ | |
| 4. Health | ⬜ | |
| 5. POST Data | ⬜ | |
| 6. GET Latest | ⬜ | |
| 7. GET History | ⬜ | |
| 8. ML Predict | ⬜ | |
| 9. ML Recommend | ⬜ | |
| 10. Notif Settings | ⬜ | |
| 11. Dashboard | ⬜ | |
| 12. Sensor Cards | ⬜ | |
| 13. Chart | ⬜ | |
| 14. Auto-Refresh | ⬜ | |
| 15. Notif UI | ⬜ | |
| 16. Board | ⬜ | |
| 17. Upload | ⬜ | |
| 18. Serial | ⬜ | |
| 19. E2E | ⬜ | |
| 20. Alerts | ⬜ | |

---

## Sign-Off

- [ ] All tests passed
- [ ] Project documented
- [ ] Ready for demo/viva

**Date:** _______________

**Student Name:** _______________

**Registration Number:** _______________

