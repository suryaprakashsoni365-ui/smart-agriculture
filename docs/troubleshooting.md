# Troubleshooting Guide
## Smart Agriculture Monitoring System

---

## Common Errors and Fixes

### Backend Errors

#### 1. ModuleNotFoundError: No module named 'flask'
**Cause:** Flask not installed
**Fix:**
```bash
pip install flask flask-cors mysql-connector-python requests
```

#### 2. Can't connect to MySQL server (Error 2003)
**Cause:** MySQL not running or wrong host
**Fix:**
- Check MySQL is running
- Use memory fallback (no fix needed for demo)
- Or configure correct DB_HOST in .env

#### 3. Port already in use (Error 5000)
**Cause:** Another process using port 5000
**Fix:**
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux
lsof -i :5000
kill <PID>
```

#### 4. Import Errors in app.py
**Cause:** Wrong import paths
**Fix:** All imports fixed to use local modules (ml_module, notification)

---

### Frontend Errors

#### 5. Dashboard not loading
**Cause:** Server not running
**Fix:** Start Flask server first

#### 6. Chart not displaying
**Cause:** No historical data
**Fix:** Send some sensor data first using "Send Test Data" button

#### 7. API calls failing (CORS error)
**Cause:** Flask-CORS not configured
**Fix:** Already fixed in app.py

---

### Arduino Errors

#### 8. avrdude: ser_open(): can't open device
**Cause:** Wrong port or Arduino not connected
**Fix:**
- Check USB connection
- Select correct port in Tools → Port

#### 9. 'DHT' was not declared
**Cause:** DHT library not installed
**Fix:**
- Sketch → Include Library → Manage Libraries
- Search "DHT sensor library" by Adafruit
- Install it

#### 10. ESP8266 not connecting to WiFi
**Cause:** Wrong SSID/password or signal
**Fix:**
- Double-check WIFI_SSID and WIFI_PASSWORD
- Make sure Arduino is close to router
- Check Serial Monitor for error messages

---

### Database Errors

#### 11. Access denied for user 'root'@'localhost'
**Cause:** Wrong password
**Fix:** Update DB_PASSWORD in .env file

#### 12. Unknown database 'smart_agriculture'
**Cause:** Database not created
**Fix:**
```sql
CREATE DATABASE smart_agriculture;
```

---

### API Response Errors

#### 13. {"error": "No sensor data found"}
**Cause:** No data in database
**Fix:** Use "Send Test Data" button on dashboard

#### 14. {"success": false, "error": "Database not available"}
**Cause:** MySQL not connected
**Fix:** Use memory fallback (demo mode works)

---

## Error Messages Reference

| Error Code | Meaning |
|------------|---------|
| 200 | Success |
| 400 | Bad Request - Check JSON format |
| 404 | Not Found - Check endpoint URL |
| 405 | Method Not Allowed - Use correct HTTP method |
| 500 | Server Error - Check server logs |

---

## Debug Mode

Enable debug mode for more error details:

```python
# In app.py, change:
debug = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'
```

Set `FLASK_DEBUG=true` in .env

---

## Getting Help

1. Check server console output
2. Check browser developer tools (F12)
3. Test APIs with curl
4. Check database connection

---

## Quick Fix All

If everything is broken:

```bash
# 1. Stop server
pkill -f python

# 2. Reinstall dependencies
cd backend
pip uninstall -y flask flask-cors mysql-connector-python requests
pip install flask flask-cors mysql-connector-python requests

# 3. Clear cache
rm -rf __pycache__ backend/__pycache__

# 4. Restart
python app.py
```

