/*
 * Smart Agriculture - Arduino Code
 * 
 * Hardware:
 * - Arduino Uno
 * - Soil Moisture Sensor (analog pin A0)
 * - DHT11 Temperature/Humidity Sensor (digital pin D2)
 * - ESP8266 WiFi Module (pins D0=RX, D1=TX)
 * - LED indicator (pin 13)
 * 
 * Features:
 * - Reads soil moisture, temperature, and humidity
 * - Sends data to backend via WiFi
 * - LED status indicator
 */

#include <SoftwareSerial.h>
#include <DHT.h>

// =====================================================
// Pin Definitions
// =====================================================
#define SOIL_MOISTURE_PIN A0      // Analog pin for soil moisture
#define DHT_PIN 2                 // Digital pin for DHT11
#define ESP_RX_PIN 0              // RX pin for ESP8266
#define ESP_TX_PIN 1              // TX pin for ESP8266
#define LED_PIN 13                // LED indicator pin


// =====================================================
// WiFi Configuration
// =====================================================
// Replace with your WiFi credentials
#define WIFI_SSID "Your_WiFi_SSID"
#define WIFI_PASSWORD "Your_WiFi_Password"

// Replace with your server address
#define SERVER_URL "192.168.1.100"  // Your computer's IP address
#define SERVER_PORT 5000


// =====================================================
// Sensor Configuration
// =====================================================
#define DHT_TYPE DHT11


// =====================================================
// Initialize Components
// =====================================================
SoftwareSerial espSerial(ESP_RX_PIN, ESP_TX_PIN);  // ESP8266 communication
DHT dht(DHT_PIN, DHT_TYPE);                        // DHT11 sensor


// =====================================================
// Variables
// =====================================================
float soilMoisture = 0;      // Soil moisture percentage (0-100%)
float temperature = 0;        // Temperature in Celsius
float humidity = 0;          // Humidity percentage (0-100%)

unsigned long lastSensorRead = 0;    // Last sensor reading time
unsigned long lastWifiSend = 0;      // Last data send time


// =====================================================
// Timing Intervals
// =====================================================
#define SENSOR_READ_INTERVAL 5000    // Read sensors every 5 seconds
#define WIFI_SEND_INTERVAL 30000     // Send data every 30 seconds


// =====================================================
// Setup - Runs once on startup
// =====================================================
void setup() {
    // Start serial communication
    Serial.begin(115200);           // Debug serial
    espSerial.begin(115200);        // ESP8266 serial
    
    // Initialize DHT sensor
    dht.begin();
    
    // Configure pin modes
    pinMode(SOIL_MOISTURE_PIN, INPUT);
    pinMode(LED_PIN, OUTPUT);
    
    // Turn off LED initially
    digitalWrite(LED_PIN, LOW);
    
    // Wait for ESP8266 to start
    delay(2000);
    
    // Connect to WiFi
    connectToWiFi();
    
    Serial.println("System ready!");
    blinkLED(3);  // Blink LED 3 times to indicate ready
}


// =====================================================
// Main Loop - Runs continuously
// =====================================================
void loop() {
    unsigned long currentTime = millis();
    
    // Read sensors at regular interval
    if (currentTime - lastSensorRead >= SENSOR_READ_INTERVAL) {
        readSensors();
        lastSensorRead = currentTime;
    }
    
    // Send data to server at regular interval
    if (currentTime - lastWifiSend >= WIFI_SEND_INTERVAL) {
        sendDataToServer();
        lastWifiSend = currentTime;
    }
    
    // Small delay to prevent overwhelming the processor
    delay(100);
}


// =====================================================
// Sensor Reading Functions
// =====================================================

/**
 * Read all sensor data
 */
void readSensors() {
    Serial.println("Reading sensors...");
    
    // Read soil moisture
    int rawValue = analogRead(SOIL_MOISTURE_PIN);
    // Convert to percentage (inverted because dry soil = high reading)
    soilMoisture = map(rawValue, 1023, 0, 0, 100);
    soilMoisture = constrain(soilMoisture, 0, 100);
    
    Serial.print("Soil Moisture: ");
    Serial.print(soilMoisture);
    Serial.println("%");
    
    // Read DHT11 sensor
    humidity = dht.readHumidity();
    temperature = dht.readTemperature();
    
    // Check if reading is valid
    if (!isnan(temperature)) {
        Serial.print("Temperature: ");
        Serial.print(temperature);
        Serial.println("°C");
    } else {
        Serial.println("Temperature: Error");
    }
    
    if (!isnan(humidity)) {
        Serial.print("Humidity: ");
        Serial.print(humidity);
        Serial.println("%");
    } else {
        Serial.println("Humidity: Error");
    }
    
    // Blink LED to indicate reading
    digitalWrite(LED_PIN, HIGH);
    delay(100);
    digitalWrite(LED_PIN, LOW);
}


// =====================================================
// WiFi Functions
// =====================================================

/**
 * Connect to WiFi network
 */
void connectToWiFi() {
    Serial.println("Connecting to WiFi...");
    
    // Set ESP8266 to station mode
    sendATCommand("AT+CWMODE=1", 1000);
    
    // Connect to WiFi
    String cmd = "AT+CWJAP=\"" + String(WIFI_SSID) + "\",\"" + String(WIFI_PASSWORD) + "\"";
    
    if (sendATCommand(cmd, 5000)) {
        Serial.println("WiFi connected!");
        blinkLED(2);  // Blink 2 times for success
    } else {
        Serial.println("WiFi connection failed!");
    }
}

/**
 * Send AT command to ESP8266
 */
boolean sendATCommand(String command, int waitTime) {
    String response = "";
    
    // Send command
    espSerial.println(command);
    
    // Wait for response
    unsigned long startTime = millis();
    while (millis() - startTime < waitTime) {
        while (espSerial.available()) {
            char c = espSerial.read();
            response += c;
        }
    }
    
    // Check if response contains "OK"
    return response.indexOf("OK") != -1;
}

/**
 * Send sensor data to server
 */
void sendDataToServer() {
    Serial.println("Sending data to server...");
    
    // Establish TCP connection
    String cmd = "AT+CIPSTART=\"TCP\",\"" + String(SERVER_URL) + "\"," + String(SERVER_PORT);
    
    if (!sendATCommand(cmd, 3000)) {
        Serial.println("Connection failed!");
        return;
    }
    
    Serial.println("Connected to server!");
    
    // Prepare JSON data
    String jsonData = "{\"soil_moisture\":" + String(soilMoisture) + 
                      ",\"temperature\":" + String(temperature) + 
                      ",\"humidity\":" + String(humidity) + "}";
    
    // Send data length
    cmd = "AT+CIPSEND=" + String(jsonData.length() + 50);  // Extra for HTTP headers
    
    if (!sendATCommand(cmd, 1000)) {
        Serial.println("Failed to send data length!");
        return;
    }
    
    // Build HTTP POST request
    String httpRequest = "POST /api/sensors/data HTTP/1.1\r\n";
    httpRequest += "Host: " + String(SERVER_URL) + "\r\n";
    httpRequest += "Content-Type: application/json\r\n";
    httpRequest += "Content-Length: " + String(jsonData.length()) + "\r\n";
    httpRequest += "Connection: close\r\n\r\n";
    httpRequest += jsonData;
    
    // Send HTTP request
    espSerial.print(httpRequest);
    
    Serial.println("Data sent!");
    
    // Close connection
    sendATCommand("AT+CIPCLOSE", 1000);
    
    blinkLED(1);  // Blink once to indicate send success
}


// =====================================================
// Helper Functions
// =====================================================

/**
 * Blink LED multiple times
 */
void blinkLED(int times) {
    for (int i = 0; i < times; i++) {
        digitalWrite(LED_PIN, HIGH);
        delay(200);
        digitalWrite(LED_PIN, LOW);
        delay(200);
    }
}