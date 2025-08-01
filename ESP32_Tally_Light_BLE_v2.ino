/*
 * ESP32 ATEM Tally Light v2.0
 * BLE Client for MicroPython Bridge
 * 
 * Hardware: ESP32-WROOM-32
 * Compatible with MicroPython ATEM Bridge
 * 
 * Author: ESP32 Tally System
 * Version: 2.0
 */

#include <BLEDevice.h>
#include <BLEClient.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>

// Configuration
#define CAMERA_ID 1                      // Camera number (1-20, unique per device)
#define DEVICE_NAME "Tally_CAM_1"        // Unique device name
#define BRIDGE_NAME "ATEM_Bridge"        // Bridge device name to connect to

// LED Configuration
#define RED_LED_PIN 25                   // GPIO pin for RED LED
#define GREEN_LED_PIN 26                 // GPIO pin for GREEN LED
#define BLUE_LED_PIN 27                  // GPIO pin for BLUE LED
#define LED_BRIGHTNESS 255               // Maximum LED brightness (0-255)
#define LED_DIM_BRIGHTNESS 64            // Dimmed brightness for status

// System Configuration
#define HEARTBEAT_TIMEOUT 15000          // Heartbeat timeout (ms)
#define RECONNECT_INTERVAL 5000          // Base reconnection interval (ms)
#define MAX_RECONNECT_INTERVAL 30000     // Maximum reconnection interval (ms)
#define SCAN_DURATION 5                  // BLE scan duration (seconds)

// BLE UUIDs (must match MicroPython bridge)
#define BLE_SERVICE_UUID "12345678-1234-5678-9abc-123456789abc"
#define BLE_CHARACTERISTIC_UUID "87654321-4321-8765-cba9-987654321cba"

// Message structure (must match MicroPython bridge)
typedef struct {
    uint8_t cameraId;        // Camera number (1-20, 0=heartbeat)
    char state[12];          // "PREVIEW", "PROGRAM", "OFF", "STANDBY", "HEARTBEAT"
    uint32_t timestamp;      // Message timestamp
    uint8_t bridgeId;        // Bridge identifier
    uint8_t bridgeStatus;    // Bridge status: 0=No ATEM, 1=ATEM Connected
    uint8_t checksum;        // Message integrity checksum
} __attribute__((packed)) TallyMessage;

// Connection states
enum ConnectionState {
    DISCONNECTED,     // Not connected to bridge
    SCANNING,         // Scanning for bridge
    CONNECTING,       // Attempting to connect
    CONNECTED,        // Connected and registered
    ERROR_STATE       // Error condition
};

// Global variables
ConnectionState connectionState = DISCONNECTED;
String currentTallyState = "OFF";
bool bridgeHasATEM = false;
unsigned long lastHeartbeat = 0;
unsigned long lastReconnectAttempt = 0;
unsigned long reconnectInterval = RECONNECT_INTERVAL;

// BLE objects
BLEClient* pClient = nullptr;
BLERemoteCharacteristic* pRemoteCharacteristic = nullptr;
bool doConnect = false;
bool doScan = false;
String bridgeAddress = "";

// LED state
uint8_t currentRed = 0;
uint8_t currentGreen = 0;
uint8_t currentBlue = 0;
bool ledBlinking = false;
unsigned long lastBlinkTime = 0;
bool blinkState = false;

// Bridge discovery callback
class AdvertisedDeviceCallbacks: public BLEAdvertisedDeviceCallbacks {
    void onResult(BLEAdvertisedDevice advertisedDevice) {
        if (advertisedDevice.getName() == BRIDGE_NAME) {
            bridgeAddress = advertisedDevice.getAddress().toString();
            doConnect = true;
            doScan = false;
            connectionState = CONNECTING;
            Serial.println("Bridge found: " + bridgeAddress);
        }
    }
};

// BLE client callbacks
class ClientCallbacks: public BLEClientCallbacks {
    void onConnect(BLEClient* pclient) {
        Serial.println("Connected to bridge");
        connectionState = CONNECTED;
    }

    void onDisconnect(BLEClient* pclient) {
        Serial.println("Disconnected from bridge");
        connectionState = DISCONNECTED;
        pRemoteCharacteristic = nullptr;
        doConnect = false;
        doScan = true;
    }
};

// Notification callback for tally messages
static void notifyCallback(
    BLERemoteCharacteristic* pBLERemoteCharacteristic,
    uint8_t* pData,
    size_t length,
    bool isNotify) {
    
    if (length == sizeof(TallyMessage)) {
        TallyMessage* msg = (TallyMessage*)pData;
        
        // Verify message integrity
        if (verifyMessage(msg)) {
            // Update state based on message
            if (msg->cameraId == 0) {
                // Heartbeat message
                lastHeartbeat = millis();
                bridgeHasATEM = (msg->bridgeStatus == 1);
                Serial.println("Heartbeat received, ATEM: " + String(bridgeHasATEM ? "Connected" : "Disconnected"));
            } else if (msg->cameraId == CAMERA_ID) {
                // Tally message for this camera
                String newState = String(msg->state);
                if (newState != currentTallyState) {
                    currentTallyState = newState;
                    Serial.println("Tally state: " + currentTallyState);
                    updateLEDStatus();
                }
            }
        } else {
            Serial.println("Invalid message checksum");
        }
    } else {
        Serial.println("Invalid message length: " + String(length));
    }
}

// Calculate message checksum
uint8_t calculateChecksum(TallyMessage* msg) {
    uint8_t sum = 0;
    uint8_t* data = (uint8_t*)msg;
    
    for (size_t i = 0; i < sizeof(TallyMessage) - 1; i++) {
        sum += data[i];
    }
    
    return sum;
}

// Verify message integrity
bool verifyMessage(TallyMessage* msg) {
    uint8_t calculatedChecksum = calculateChecksum(msg);
    return calculatedChecksum == msg->checksum;
}

// LED functions
void setLED(uint8_t red, uint8_t green, uint8_t blue, uint8_t brightness = LED_BRIGHTNESS) {
    currentRed = (red * brightness) / 255;
    currentGreen = (green * brightness) / 255;
    currentBlue = (blue * brightness) / 255;
    
    analogWrite(RED_LED_PIN, currentRed);
    analogWrite(GREEN_LED_PIN, currentGreen);
    analogWrite(BLUE_LED_PIN, currentBlue);
}

void clearLED() {
    setLED(0, 0, 0);
}

void flashLED(uint8_t red, uint8_t green, uint8_t blue, int duration = 100) {
    setLED(red, green, blue);
    delay(duration);
    clearLED();
}

void updateLEDStatus() {
    ledBlinking = false;
    
    if (currentTallyState == "PROGRAM") {
        // Red solid - Camera is live/on air
        setLED(255, 0, 0);
    } else if (currentTallyState == "PREVIEW" || currentTallyState == "STANDBY") {
        // Green solid - Camera ready/in preview
        setLED(0, 255, 0);
    } else if (currentTallyState == "OFF") {
        // Off - Camera not active
        clearLED();
    } else {
        // Unknown state - Purple blink
        ledBlinking = true;
        lastBlinkTime = millis();
    }
}

void updateConnectionLED() {
    if (ledBlinking) {
        unsigned long currentTime = millis();
        if (currentTime - lastBlinkTime > 500) {
            blinkState = !blinkState;
            lastBlinkTime = currentTime;
            
            if (blinkState) {
                setLED(255, 0, 255); // Purple
            } else {
                clearLED();
            }
        }
        return;
    }
    
    switch (connectionState) {
        case DISCONNECTED:
            // Yellow slow blink - Searching for bridge
            if (millis() - lastBlinkTime > 1000) {
                blinkState = !blinkState;
                lastBlinkTime = millis();
                if (blinkState) {
                    setLED(255, 255, 0, LED_DIM_BRIGHTNESS);
                } else {
                    clearLED();
                }
            }
            break;
            
        case SCANNING:
            // Blue slow blink - Searching/Connecting to Bridge
            if (millis() - lastBlinkTime > 800) {
                blinkState = !blinkState;
                lastBlinkTime = millis();
                if (blinkState) {
                    setLED(0, 0, 255, LED_DIM_BRIGHTNESS);
                } else {
                    clearLED();
                }
            }
            break;
            
        case CONNECTING:
            // Orange fast blink - Connecting to ATEM
            if (millis() - lastBlinkTime > 200) {
                blinkState = !blinkState;
                lastBlinkTime = millis();
                if (blinkState) {
                    setLED(255, 128, 0);
                } else {
                    clearLED();
                }
            }
            break;
            
        case CONNECTED:
            if (bridgeHasATEM) {
                // Orange pulse - Connected with ATEM
                if (millis() - lastBlinkTime > 2000) {
                    blinkState = !blinkState;
                    lastBlinkTime = millis();
                    if (blinkState) {
                        setLED(255, 128, 0, LED_DIM_BRIGHTNESS);
                    } else {
                        clearLED();
                    }
                }
            } else {
                // Yellow pulse - Connected but no ATEM
                if (millis() - lastBlinkTime > 1500) {
                    blinkState = !blinkState;
                    lastBlinkTime = millis();
                    if (blinkState) {
                        setLED(255, 255, 0, LED_DIM_BRIGHTNESS);
                    } else {
                        clearLED();
                    }
                }
            }
            break;
            
        case ERROR_STATE:
            // Purple blink - Error
            if (millis() - lastBlinkTime > 300) {
                blinkState = !blinkState;
                lastBlinkTime = millis();
                if (blinkState) {
                    setLED(255, 0, 255);
                } else {
                    clearLED();
                }
            }
            break;
    }
}

// BLE functions
bool initializeBLE() {
    BLEDevice::init(DEVICE_NAME);
    pClient = BLEDevice::createClient();
    pClient->setClientCallbacks(new ClientCallbacks());
    
    Serial.println("BLE initialized");
    return true;
}

bool scanForBridge() {
    BLEScan* pBLEScan = BLEDevice::getScan();
    pBLEScan->setAdvertisedDeviceCallbacks(new AdvertisedDeviceCallbacks());
    pBLEScan->setActiveScan(true);
    pBLEScan->setInterval(100);
    pBLEScan->setWindow(99);
    
    Serial.println("Scanning for bridge...");
    BLEScanResults foundDevices = pBLEScan->start(SCAN_DURATION, false);
    
    if (doConnect) {
        return true;
    }
    
    Serial.println("Bridge not found");
    return false;
}

bool connectToBridge() {
    if (bridgeAddress.length() == 0) {
        Serial.println("No bridge address available");
        return false;
    }
    
    Serial.println("Connecting to bridge: " + bridgeAddress);
    pClient->connect(BLEAddress(bridgeAddress));
    
    return true;
}

void registerWithBridge() {
    if (pRemoteCharacteristic != nullptr) {
        String registrationMessage = "TALLY_REG:" + String(CAMERA_ID) + ":" + DEVICE_NAME;
        pRemoteCharacteristic->writeValue(registrationMessage.c_str(), registrationMessage.length());
        Serial.println("Registered with bridge: " + registrationMessage);
    }
}

bool connectToService() {
    if (pClient->isConnected()) {
        BLERemoteService* pRemoteService = pClient->getService(BLEUUID(BLE_SERVICE_UUID));
        if (pRemoteService != nullptr) {
            pRemoteCharacteristic = pRemoteService->getCharacteristic(BLEUUID(BLE_CHARACTERISTIC_UUID));
            if (pRemoteCharacteristic != nullptr) {
                if (pRemoteCharacteristic->canNotify()) {
                    pRemoteCharacteristic->registerForNotify(notifyCallback);
                }
                return true;
            }
        }
    }
    return false;
}

void handleConnection() {
    unsigned long currentTime = millis();
    
    // Check for heartbeat timeout
    if (connectionState == CONNECTED && (currentTime - lastHeartbeat > HEARTBEAT_TIMEOUT)) {
        Serial.println("Heartbeat timeout - disconnecting");
        pClient->disconnect();
        connectionState = ERROR_STATE;
        return;
    }
    
    // Handle reconnection
    if (connectionState == DISCONNECTED || connectionState == ERROR_STATE) {
        if (currentTime - lastReconnectAttempt > reconnectInterval) {
            lastReconnectAttempt = currentTime;
            
            if (doScan) {
                connectionState = SCANNING;
                if (scanForBridge()) {
                    if (connectToBridge()) {
                        // Connection attempt started
                    }
                } else {
                    // Increase reconnect interval with exponential backoff
                    reconnectInterval = min(reconnectInterval * 2, MAX_RECONNECT_INTERVAL);
                }
            }
        }
    }
    
    // Handle successful connection
    if (pClient->isConnected() && connectionState == CONNECTING) {
        if (connectToService()) {
            registerWithBridge();
            lastHeartbeat = currentTime;
            reconnectInterval = RECONNECT_INTERVAL; // Reset reconnect interval
        } else {
            Serial.println("Failed to connect to service");
            pClient->disconnect();
        }
    }
}

// Serial command handling
void handleSerialCommands() {
    if (Serial.available()) {
        String command = Serial.readStringUntil('\n');
        command.trim();
        command.toUpperCase();
        
        if (command == "STATUS") {
            Serial.println("=== Tally Light Status ===");
            Serial.println("Camera ID: " + String(CAMERA_ID));
            Serial.println("Device Name: " + String(DEVICE_NAME));
            Serial.println("Connection State: " + String(connectionState));
            Serial.println("Tally State: " + currentTallyState);
            Serial.println("Bridge ATEM: " + String(bridgeHasATEM ? "Connected" : "Disconnected"));
            Serial.println("Last Heartbeat: " + String(millis() - lastHeartbeat) + "ms ago");
        } else if (command == "RECONNECT") {
            Serial.println("Forcing reconnection...");
            if (pClient->isConnected()) {
                pClient->disconnect();
            }
            connectionState = DISCONNECTED;
            doScan = true;
            lastReconnectAttempt = 0;
        } else if (command == "TEST_LED") {
            Serial.println("Testing LED sequence...");
            flashLED(255, 0, 0, 500);    // Red
            flashLED(0, 255, 0, 500);    // Green
            flashLED(0, 0, 255, 500);    // Blue
            updateLEDStatus();            // Restore current state
        } else if (command == "RESET") {
            Serial.println("Restarting ESP32...");
            ESP.restart();
        } else if (command == "HELP") {
            Serial.println("Available commands:");
            Serial.println("  STATUS - Show device status");
            Serial.println("  RECONNECT - Force reconnection");
            Serial.println("  TEST_LED - Test RGB LED colors");
            Serial.println("  RESET - Restart ESP32");
            Serial.println("  HELP - Show this help");
        }
    }
}

void setup() {
    // Initialize serial
    Serial.begin(115200);
    Serial.println("ESP32 ATEM Tally Light v2.0");
    Serial.println("Camera ID: " + String(CAMERA_ID));
    Serial.println("Device Name: " + String(DEVICE_NAME));
    
    // Initialize LED pins
    pinMode(RED_LED_PIN, OUTPUT);
    pinMode(GREEN_LED_PIN, OUTPUT);
    pinMode(BLUE_LED_PIN, OUTPUT);
    clearLED();
    
    // Test LED
    Serial.println("Testing LED...");
    flashLED(255, 255, 255, 1000);
    
    // Initialize BLE
    if (initializeBLE()) {
        doScan = true;
        lastReconnectAttempt = 0;
    } else {
        Serial.println("BLE initialization failed");
        connectionState = ERROR_STATE;
    }
    
    Serial.println("Setup complete");
}

void loop() {
    // Handle BLE connection
    handleConnection();
    
    // Update LED status
    updateConnectionLED();
    
    // Handle serial commands
    handleSerialCommands();
    
    // Small delay
    delay(10);
} 