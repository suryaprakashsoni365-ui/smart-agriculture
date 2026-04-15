# Hardware Setup Guide
## Smart Agriculture Monitoring System

### Components Required

| Component | Quantity | Notes |
|-----------|----------|-------|
| Arduino Uno | 1 | Main microcontroller |
| Soil Moisture Sensor | 1 | Analog output |
| DHT11 Sensor | 1 | Temperature & humidity |
| ESP8266 WiFi Module | 1 | For internet connectivity |
| LED (optional) | 1 | Status indicator |
| Jumper Wires | 20+ | For connections |
| Breadboard | 1 | For prototyping |
| USB Cable | 1 | For Arduino power & programming |

---

### Wiring Diagram

```
Arduino Pin Connections:
========================

Soil Moisture Sensor:
  - VCC     → 5V
  - GND     → GND
  - AOUT    → A0 (Analog Pin 0)

DHT11 Sensor:
  - VCC     → 5V
  - GND     → GND
  - DATA    → D2 (Digital Pin 2)

ESP8266 WiFi Module:
  - VCC     → 3.3V (NOT 5V!)
  - GND     → GND
  - TX      → D0 (Digital Pin 0) - RX of Arduino
  - RX      → D1 (Digital Pin 1) - TX of Arduino
  - CH_PD   → 3.3V (Chip Enable)

LED (optional):
  - Positive → D13 (Digital Pin 13)
  - Negative → GND (with 220Ω resistor)
```

---

### Step-by-Step Instructions

#### Step 1: Prepare Arduino
1. Connect Arduino to computer via USB
2. Open Arduino IDE
3. Select correct board: Tools → Board → Arduino Uno
4. Select correct port: Tools → Port → COMX (or /dev/ttyUSB0)

#### Step 2: Connect Soil Moisture Sensor
1. Connect VCC to Arduino 5V
2. Connect GND to Arduino GND
3. Connect AOUT to Arduino A0

#### Step 3: Connect DHT11 Sensor
1. Connect VCC to Arduino 5V
2. Connect GND to Arduino GND
3. Connect DATA pin to Arduino D2
4. (Optional) Connect 10K resistor between DATA and VCC

#### Step 4: Connect ESP8266 (Optional)
1. Connect VCC to Arduino 3.3V (NOT 5V!)
2. Connect GND to Arduino GND
3. Connect TX to Arduino D0
4. Connect RX to Arduino D1
5. Connect CH_PD to 3.3V

⚠️ **IMPORTANT**: ESP8266 uses 3.3V logic. Never connect to 5V!

#### Step 5: Connect LED (Optional)
1. Connect resistor (220Ω) to LED positive
2. Connect resistor to Arduino D13
3. Connect LED negative to GND

---

### Testing the Connections

1. Open Arduino IDE
2. Upload a simple LED blink test:
   ```cpp
   void setup() {
     pinMode(13, OUTPUT);
   }
   void loop() {
     digitalWrite(13, HIGH);
     delay(1000);
     digitalWrite(13, LOW);
     delay(1000);
   }
   ```
3. If LED blinks, basic wiring is correct

---

### Safety Notes

1. ⚡ Always disconnect power before wiring
2. ⚠️ ESP8266 MUST use 3.3V, not 5V
3. 🔌 Double-check all connections before power on
4. 📊 Use breadboard for easy modifications

---

### Troubleshooting

| Problem | Solution |
|---------|----------|
| LED not blinking | Check LED polarity |
| DHT11 no reading | Check DATA pin connection |
| ESP8266 not responding | Check voltage is 3.3V |
| Sensors erratic | Check all GND connections |

