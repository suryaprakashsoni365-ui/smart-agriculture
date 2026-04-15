# Flask Run Guide
## Smart Agriculture Monitoring System

### Prerequisites

1. **Python 3.8+** installed
2. **pip** package manager

---

### Step 1: Navigate to Backend

```bash
cd smart-agriculture/backend
```

---

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Linux/Mac
source venv/bin/activate
```

---

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

Expected output:
```
Installing collected packages: flask, flask-cors, mysql-connector-python, requests
Successfully installed ...
```

---

### Step 4: Configure Environment

```bash
# Copy example env file
copy .env.example .env

# Edit with your settings (optional)
notepad .env
```

For demo mode, no changes needed!

---

### Step 5: Run the Application

```bash
python app.py
```

Expected output:
```
==================================================
  Smart Agriculture API
  All Systems Ready
==================================================
  Server: http://localhost:5000
  Endpoints:
    GET  /                      - Dashboard
    GET  /api/health            - Health check
    ...
==================================================
 * Running on http://127.0.0.1:5000
```

---

### Step 6: Access the Dashboard

Open browser:
```
http://localhost:5000
```

---

## Running in Production

### Using Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Docker

```dockerfile
FROM python:3.9
WORKDIR /app
COPY . .
RUN pip install -r backend/requirements.txt
EXPOSE 5000
CMD ["python", "backend/app.py"]
```

```bash
docker build -t smart-agriculture .
docker run -p 5000:5000 smart-agriculture
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| PORT | 5000 | Server port |
| FLASK_DEBUG | true | Debug mode |
| DB_HOST | localhost | MySQL host |
| DB_PORT | 3306 | MySQL port |
| DB_USER | root | MySQL username |
| DB_PASSWORD | | MySQL password |
| DB_NAME | smart_agriculture | Database name |

---

## Common Issues

### Port Already in Use

```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill process
taskkill /PID <PID> /F
```

### Module Not Found

```bash
# Reinstall dependencies
pip install -r requirements.txt
```

