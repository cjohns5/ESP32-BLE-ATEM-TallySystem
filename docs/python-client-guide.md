# MicroPython Tally Client Guide - ESP32 ATEM Tally System

**Date**: December 2024  
**Version**: 3.0 MicroPython Client  
**Status**: ✅ **Production Ready**

## 🎯 Overview

The MicroPython Tally Client (`tally_client.py`) is a Python alternative to the C++ tally client. It provides the same functionality but runs on MicroPython, making it a perfect backup solution if the C++ version encounters memory issues.

### **Key Features**
- ✅ **Full BLE compatibility** with MicroPython server
- ✅ **Same LED behavior** as C++ version
- ✅ **Automatic reconnection** with exponential backoff
- ✅ **Heartbeat monitoring** for connection health
- ✅ **Serial debugging** commands
- ✅ **Configurable LED pins** for different hardware
- ✅ **Memory efficient** MicroPython implementation

## 📋 Comparison: C++ vs MicroPython Client

| Feature | C++ Client | MicroPython Client |
|---------|------------|-------------------|
| **Memory Usage** | ~16KB | ~8KB |
| **Performance** | Faster | Good |
| **Deployment** | Arduino IDE | Thonny/ampy |
| **Debugging** | Serial commands | Serial commands |
| **BLE Protocol** | Identical | Identical |
| **LED Behavior** | Identical | Identical |
| **Reconnection** | Automatic | Automatic |
| **Heartbeat** | Supported | Supported |

## 🚀 Quick Start

### **1. Prerequisites**
- ESP32-WROOM-32 with MicroPython firmware
- RGB LED connected to GPIO pins
- Thonny IDE or ampy for deployment

### **2. Deploy MicroPython Firmware**
```bash
# Using esptool
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash
esptool.py --chip esp32 --port /dev/ttyUSB0 write_flash -z 0x1000 esp32-firmware.bin
```

### **3. Upload Client**
```bash
# Using ampy
ampy --port /dev/ttyUSB0 put tally_client.py
ampy --port /dev/ttyUSB0 put main.py  # Rename to main.py for auto-start
```

### **4. Configure Camera ID**
Edit the top of `tally_client.py`:
```python
# Configuration
CAMERA_ID = 1                    # Change to 1, 2, 3, or 4
DEVICE_NAME = "Tally_CAM_1"      # Change to match camera ID
BRIDGE_NAME = "ATEM_Bridge"      # Must match server name
```

## ⚙️ Configuration

### **Camera Configuration**

#### **Camera 1 Setup**
```python
CAMERA_ID = 1
DEVICE_NAME = "Tally_CAM_1"
```

#### **Camera 2 Setup**
```python
CAMERA_ID = 2
DEVICE_NAME = "Tally_CAM_2"
```

#### **Camera 3 Setup**
```python
CAMERA_ID = 3
DEVICE_NAME = "Tally_CAM_3"
```

#### **Camera 4 Setup**
```python
CAMERA_ID = 4
DEVICE_NAME = "Tally_CAM_4"
```

### **LED Pin Configuration**

#### **Default Configuration (GPIO 25, 26, 27)**
```python
RED_LED_PIN = 25
GREEN_LED_PIN = 26
BLUE_LED_PIN = 27
```

#### **Alternative Configurations**

**ESP32 DevKit (Built-in LED)**
```python
RED_LED_PIN = 2      # Built-in LED
GREEN_LED_PIN = 4    # GPIO4
BLUE_LED_PIN = 5     # GPIO5
```

**Custom Pin Assignment**
```python
RED_LED_PIN = 12     # GPIO12
GREEN_LED_PIN = 13   # GPIO13
BLUE_LED_PIN = 14    # GPIO14
```

### **System Configuration**

#### **Standard Configuration (Recommended)**
```python
HEARTBEAT_TIMEOUT = 10000        # 10 seconds
RECONNECT_INTERVAL = 5000        # 5 seconds
MAX_RECONNECT_INTERVAL = 30000   # 30 seconds
```

#### **Fast Response Configuration**
```python
HEARTBEAT_TIMEOUT = 5000         # 5 seconds
RECONNECT_INTERVAL = 2000        # 2 seconds
MAX_RECONNECT_INTERVAL = 15000   # 15 seconds
```

#### **Power Saving Configuration**
```python
HEARTBEAT_TIMEOUT = 15000        # 15 seconds
RECONNECT_INTERVAL = 10000       # 10 seconds
MAX_RECONNECT_INTERVAL = 60000   # 60 seconds
```

## 🔧 Hardware Setup

### **Required Components**
- ESP32-WROOM-32 development board
- RGB LED (common anode or common cathode)
- 3x 220Ω resistors (for current limiting)
- Breadboard and jumper wires

### **Wiring Diagram**

#### **Common Cathode RGB LED**
```
ESP32 GPIO25 (Red)   → 220Ω Resistor → LED Red Pin
ESP32 GPIO26 (Green) → 220Ω Resistor → LED Green Pin
ESP32 GPIO27 (Blue)  → 220Ω Resistor → LED Blue Pin
ESP32 GND            → LED Common Cathode
```

#### **Common Anode RGB LED**
```
ESP32 GPIO25 (Red)   → 220Ω Resistor → LED Red Pin
ESP32 GPIO26 (Green) → 220Ω Resistor → LED Green Pin
ESP32 GPIO27 (Blue)  → 220Ω Resistor → LED Blue Pin
ESP32 3.3V           → LED Common Anode
```

## 🎨 LED Status Indicators

| State | LED Color | Description | Behavior |
|-------|-----------|-------------|----------|
| **PROGRAM** | 🔴 Red Solid | Camera is live/on air | Solid red |
| **PREVIEW** | 🟢 Green Solid | Camera in preview | Solid green |
| **STANDBY** | 🟢 Green Solid | Camera ready (standby) | Solid green |
| **OFF** | ⚫ None | Camera inactive | LED off |
| **DISCONNECTED** | 🟡 Yellow Slow Blink | Searching for bridge | 1Hz blink |
| **SCANNING** | 🔵 Blue Slow Blink | Scanning for bridge | 1.25Hz blink |
| **CONNECTING** | 🟠 Orange Fast Blink | Connecting to ATEM | 5Hz blink |
| **CONNECTED (with ATEM)** | 🟠 Orange Pulse | Connected with ATEM | 0.5Hz pulse |
| **CONNECTED (no ATEM)** | 🟡 Yellow Pulse | Connected, no ATEM | 0.67Hz pulse |
| **ERROR** | 🟣 Purple Blink | Connection error | 3.3Hz blink |

## 🔍 Debugging Commands

### **Serial Commands**
Connect to the ESP32 via serial and send these commands:

#### **STATUS** - Show device status
```
=== Tally Light Status ===
Camera ID: 1
Device Name: Tally_CAM_1
Connection State: 3
Tally State: PROGRAM
Bridge ATEM: Connected
Last Heartbeat: 2345ms ago
```

#### **RECONNECT** - Force reconnection
```
Forcing reconnection...
```

#### **TEST_LED** - Test RGB LED colors
```
Testing LED sequence...
```
(Shows red, green, blue sequence)

#### **RESET** - Restart ESP32
```
Restarting ESP32...
```

#### **HELP** - Show available commands
```
Available commands:
  STATUS - Show device status
  RECONNECT - Force reconnection
  TEST_LED - Test RGB LED colors
  RESET - Restart ESP32
  HELP - Show this help
```

## 🔄 Connection States

### **State Machine**
```
DISCONNECTED → SCANNING → CONNECTING → CONNECTED
     ↑                                           ↓
     ←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←
```

### **State Descriptions**

#### **DISCONNECTED (0)**
- **LED**: Yellow slow blink
- **Action**: Waiting to start scanning
- **Duration**: Until reconnect interval

#### **SCANNING (1)**
- **LED**: Blue slow blink
- **Action**: Actively scanning for bridge
- **Duration**: 20 seconds per scan

#### **CONNECTING (2)**
- **LED**: Orange fast blink
- **Action**: Connecting to bridge and discovering services
- **Duration**: Until connection established

#### **CONNECTED (3)**
- **LED**: Orange pulse (with ATEM) or Yellow pulse (no ATEM)
- **Action**: Normal operation, receiving tally updates
- **Duration**: Until disconnection or heartbeat timeout

#### **ERROR_STATE (4)**
- **LED**: Purple blink
- **Action**: Error occurred, waiting to retry
- **Duration**: Until reconnect interval

## 🛠️ Troubleshooting

### **Common Issues**

#### **1. LED Not Working**
**Symptoms**: No LED output
**Solutions**:
- Check wiring connections
- Verify LED pin configuration
- Test with `TEST_LED` command
- Check if PWM is available on your pins

#### **2. Cannot Connect to Bridge**
**Symptoms**: Stuck in SCANNING state
**Solutions**:
- Verify bridge is running and advertising
- Check `BRIDGE_NAME` matches server
- Ensure bridge is within BLE range
- Use `RECONNECT` command to force retry

#### **3. No Tally Updates**
**Symptoms**: Connected but no state changes
**Solutions**:
- Check `CAMERA_ID` is correct
- Verify bridge has ATEM connection
- Check serial output for errors
- Use `STATUS` command to verify connection

#### **4. Frequent Disconnections**
**Symptoms**: Constant reconnection attempts
**Solutions**:
- Check BLE signal strength
- Increase `HEARTBEAT_TIMEOUT`
- Reduce `RECONNECT_INTERVAL`
- Check for BLE interference

### **Debug Output**

#### **Normal Startup**
```
ESP32 Tally Light Client v3.0 MicroPython
Camera ID: 1
Device Name: Tally_CAM_1
BLE client initialized
Testing LEDs...
Starting tally light client...
Scanning for bridge...
Found bridge: AA:BB:CC:DD:EE:FF
Connected to bridge
Registered with bridge: CAM1
Heartbeat received, ATEM: Connected
Tally state: OFF
```

#### **Connection Issues**
```
Scanning for bridge...
Scan finished
Scanning for bridge...
Found bridge: AA:BB:CC:DD:EE:FF
Connected to bridge
Failed to discover services
Disconnected from bridge
```

## 📊 Performance Characteristics

### **Memory Usage**
- **Code Size**: ~8KB
- **Runtime Memory**: ~4KB
- **Total Usage**: ~12KB

### **Response Times**
- **LED Update**: <10ms
- **BLE Connection**: 2-5 seconds
- **State Change**: <100ms
- **Reconnection**: 5-30 seconds

### **Power Consumption**
- **Connected**: ~50mA
- **Scanning**: ~80mA
- **Sleep**: ~10mA

## 🔄 Integration with Server

### **Protocol Compatibility**
The MicroPython client uses the exact same BLE protocol as the C++ client:

- **Service UUID**: `12345678-1234-5678-9abc-123456789abc`
- **Characteristic UUID**: `87654321-4321-8765-cba9-987654321cba`
- **Message Format**: 20-byte `TallyMessage` struct
- **Registration**: `TALLY_REG:<camera_id>:<device_name>`

### **Server Recognition**
The MicroPython server will treat MicroPython clients exactly the same as C++ clients:

- **Registration**: Same format and validation
- **Message Broadcasting**: Same logic
- **Heartbeat**: Same mechanism
- **Multi-device Support**: Same handling

## 🚀 Deployment Options

### **Option 1: Thonny IDE (Recommended)**
1. Install Thonny IDE
2. Connect ESP32 via USB
3. Upload `tally_client.py`
4. Rename to `main.py` for auto-start
5. Configure camera ID
6. Reset ESP32

### **Option 2: Command Line (ampy)**
```bash
# Install ampy
pip install adafruit-ampy

# Upload files
ampy --port /dev/ttyUSB0 put tally_client.py main.py

# Configure and reset
ampy --port /dev/ttyUSB0 run -n
```

### **Option 3: WebREPL**
1. Enable WebREPL on ESP32
2. Connect via web interface
3. Upload files
4. Configure and restart

## ✅ Production Checklist

### **Pre-Deployment**
- [ ] MicroPython firmware installed
- [ ] Hardware wiring verified
- [ ] LED functionality tested
- [ ] Camera ID configured
- [ ] Device name set
- [ ] Bridge name verified

### **Post-Deployment**
- [ ] BLE connection established
- [ ] Registration successful
- [ ] Heartbeat received
- [ ] Tally states updating
- [ ] LED colors correct
- [ ] Reconnection working

### **Monitoring**
- [ ] Serial output clean
- [ ] No frequent disconnections
- [ ] Response times acceptable
- [ ] Memory usage stable
- [ ] Power consumption normal

## 📞 Support

### **Getting Help**
1. Check this guide for troubleshooting
2. Review serial output for error messages
3. Test with `STATUS` and `TEST_LED` commands
4. Verify hardware connections
5. Check bridge server status

### **Common Solutions**
- **Reset ESP32**: Use `RESET` command or power cycle
- **Force Reconnect**: Use `RECONNECT` command
- **Test Hardware**: Use `TEST_LED` command
- **Check Configuration**: Use `STATUS` command

---

**MicroPython Client Guide**  
**Version**: 3.0  
**Status**: ✅ **Production Ready**  
**Compatibility**: Full BLE protocol compatibility with MicroPython server 