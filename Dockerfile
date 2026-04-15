FROM python:3.9-slim

WORKDIR /project

# Install Flask and dependencies
RUN pip install flask flask-cors mysql-connector-python requests

# Copy all project files
COPY . .

# Expose port
EXPOSE 5000

# Default command
CMD ["python3", "backend/app.py"]
