# Arduino Upload Guide
## Smart Agriculture Monitoring System

### Prerequisites

1. **Arduino IDE** installed
   - Download: https://www.arduino.cc/en/software
2. **Arduino board** connected to computer

---

### Step 1: Open Arduino IDE

1. Launch Arduino IDE
2. Go to File → Open
3. Navigate to `smart-agriculture/arduino/smart_agri.ino`
4. Click Open

---

### Step 2: Select Board

1. Go to **Tools** menu
2. Select **Board** → **Arduino AVR Boards** → **Arduino Uno**

---

### Step 3: Select Port

**Windows:**
1. Go to **Tools** → **Port**
2. Select COM port (e.g., COM3)

**Linux/Mac:**
1. Go to **Tools** → **Port**
2. Select /dev/ttyUSB0 or /dev/cu.usbserial

---

### Step 4: Configure WiFi (Required)

Open the sketch and edit these lines:

```cpp
// Replace with your WiFi credentials
#define WIFI_SSID "Your_WiFi_Network_Name"
#define WIFI_PASSWORD "Your_WiFi_Password"

// Replace with your server address
#define SERVER_URL "192.168.1.100"  // Your computer's IP
#define SERVER_PORT 5000
```

**Finding your IP:**
- Windows: `ipconfig` in cmd
- Linux/Mac: `ifconfig` in terminal

---

### Step 5: Install Required Libraries

1. Go to **Sketch** → **Include Library** → **Manage Libraries**
2. Search and install:
   - **DHT sensor library** (by Adafruit)
   - **SoftwareSerial** (built-in, no install needed)

---

### Step 6: Upload Sketch

1. Click **Upload** button (→)
2. Wait for compilation
3. Status shows "Uploading..."
4. Done shows "Done uploading"

---

### Step 7: Monitor Output

1. Go to **Tools** → **Serial Monitor**
2. Set baud rate to **115200**
3. You should see:
   ```
   Initializing sensors...
   Connecting to WiFi...
   WiFi connected!
   System ready!
   ```

---

## Troubleshooting Upload

| Error | Solution |
|-------|----------|
| "avrdude: ser_open()" | Check USB connection, select correct port |
| "Compilation error" | Install DHT library |
| "Board not selected" | Select Arduino Uno from Tools menu |
| "Sketch too big" | This shouldn't happen for this code |

---

## Modifying Code

### Change Sensor Pins

```cpp
#define SOIL_MOISTURE_PIN A0   // Change A0 to another analog pin
#define DHT_PIN 2              // Change 2 to another digital pin
```

### Change Update Interval

```cpp
#define SENSOR_READ_INTERVAL 5000    // 5 seconds
#define WIFI_SEND_INTERVAL 30000   // 30 seconds
```

---

## Testing Without WiFi

You can test sensors locally by adding serial output:

```cpp
void loop() {
    readSensors();
    // Add this to see values in Serial Monitor
    Serial.print("Moisture: ");
    Serial.println(soilMoisture);
    delay(1000);
}
```

