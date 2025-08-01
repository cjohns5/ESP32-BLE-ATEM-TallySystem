# Tally Client Deployment Guide - ESP32 ATEM Tally System

**Date**: December 2024  
**Version**: 3.0 MicroPython Client  
**Status**: ✅ **Production Ready**

## 🎯 Overview

This guide provides step-by-step instructions for deploying the MicroPython tally client (`tally_client.py`) to ESP32 tally light boards. The tally client is separate from the bridge server and needs to be deployed to each individual tally light.

## 📋 Prerequisites

### **Hardware Requirements**
- ESP32-WROOM-32 development board (for each tally light)
- RGB LED (common anode or common cathode)
- 3x 220Ω resistors (for current limiting)
- Breadboard and jumper wires
- USB cable for programming

### **Software Requirements**
- MicroPython firmware for ESP32
- Thonny IDE (recommended) or ampy command-line tool
- Python 3.7+ (for deployment tools)

## 🚀 Deployment Methods

### **Method 1: Thonny IDE (Recommended)**

#### **Step 1: Install Thonny IDE**
```bash
# Download from https://thonny.org/
# Or install via pip
pip install thonny
```

#### **Step 2: Flash MicroPython Firmware**
1. Download MicroPython firmware for ESP32
2. Open Thonny IDE
3. Go to **Tools → Options → Interpreter**
4. Select **MicroPython (ESP32)**
5. Click **Install or update firmware**
6. Select your ESP32 port and firmware file
7. Click **Install**

#### **Step 3: Upload Tally Client**
1. Connect ESP32 via USB
2. Open Thonny IDE
3. Open `tally_client.py` from the repository
4. Click **Save as...** and save to **MicroPython device**
5. Rename the file to `main.py` for auto-start

#### **Step 4: Configure Camera ID**
1. Open `main.py` on the device
2. Edit the configuration at the top:
```python
# Configuration
CAMERA_ID = 1                    # Change to 1, 2, 3, or 4
DEVICE_NAME = "Tally_CAM_1"      # Change to match camera ID
BRIDGE_NAME = "ATEM_Bridge"      # Must match server name
```

#### **Step 5: Test and Deploy**
1. Click **Run** to test the client
2. Verify LED functionality
3. Check serial output for connection status
4. Reset the device to start automatically

### **Method 2: Command Line (ampy)**

#### **Step 1: Install ampy**
```bash
pip install adafruit-ampy
```

#### **Step 2: Flash MicroPython Firmware**
```bash
# Using esptool
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash
esptool.py --chip esp32 --port /dev/ttyUSB0 write_flash -z 0x1000 esp32-firmware.bin
```

#### **Step 3: Upload Tally Client**
```bash
# Upload tally_client.py as main.py
ampy --port /dev/ttyUSB0 put tally_client.py main.py

# List files to verify
ampy --port /dev/ttyUSB0 ls
```

#### **Step 4: Configure Camera ID**
```bash
# Edit the file on the device
ampy --port /dev/ttyUSB0 run -e "import main; print('Current CAMERA_ID:', main.CAMERA_ID)"
```

#### **Step 5: Test and Deploy**
```bash
# Run the client
ampy --port /dev/ttyUSB0 run main.py

# Reset the device
ampy --port /dev/ttyUSB0 reset
```

## ⚙️ Configuration

### **Camera ID Configuration**

#### **For Camera 1**
```python
CAMERA_ID = 1
DEVICE_NAME = "Tally_CAM_1"
```

#### **For Camera 2**
```python
CAMERA_ID = 2
DEVICE_NAME = "Tally_CAM_2"
```

#### **For Camera 3**
```python
CAMERA_ID = 3
DEVICE_NAME = "Tally_CAM_3"
```

#### **For Camera 4**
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

## 🔧 Hardware Setup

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

## 🧪 Testing and Verification

### **Step 1: LED Test**
1. Power on the ESP32
2. Watch for LED test sequence (red → green → blue)
3. Verify all colors are visible
4. Check brightness levels

### **Step 2: BLE Connection Test**
1. Ensure bridge server is running
2. Watch for connection LED patterns:
   - **Yellow slow blink**: Searching for bridge
   - **Blue slow blink**: Scanning for bridge
   - **Orange pulse**: Connected with ATEM
   - **Yellow pulse**: Connected, no ATEM

### **Step 3: Serial Debug Test**
1. Connect to ESP32 via serial
2. Send `STATUS` command
3. Verify camera ID and device name
4. Check connection state and tally state

### **Step 4: Tally State Test**
1. Change ATEM camera states
2. Verify LED color changes:
   - **Red**: PROGRAM (live)
   - **Green**: PREVIEW/STANDBY (ready)
   - **Off**: OFF (inactive)

## 🔍 Troubleshooting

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

### **Debug Commands**
```bash
# Available serial commands
STATUS      # Show device status
RECONNECT   # Force reconnection
TEST_LED    # Test RGB LED colors
RESET       # Restart ESP32
HELP        # Show available commands
```

## 📊 Deployment Checklist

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

### **Production Verification**
- [ ] Serial output clean
- [ ] No frequent disconnections
- [ ] Response times acceptable
- [ ] Memory usage stable
- [ ] Power consumption normal

## 🚀 Production Deployment

### **Multi-Camera Setup**
1. **Deploy bridge server** to one ESP32
2. **Deploy tally clients** to multiple ESP32s
3. **Configure unique camera IDs** (1, 2, 3, 4)
4. **Test all connections** simultaneously
5. **Verify standby preview mode** working

### **Deployment Automation**
```bash
# Script for deploying multiple clients
#!/bin/bash
for i in {1..4}; do
    echo "Deploying Camera $i..."
    # Configure camera ID
    sed "s/CAMERA_ID = 1/CAMERA_ID = $i/" tally_client.py > temp_client.py
    sed "s/Tally_CAM_1/Tally_CAM_$i/" temp_client.py > camera_$i.py
    
    # Upload to device (adjust port as needed)
    ampy --port /dev/ttyUSB$i put camera_$i.py main.py
    
    # Clean up
    rm temp_client.py camera_$i.py
done
```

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

**Tally Client Deployment Guide**  
**Version**: 3.0 MicroPython  
**Status**: ✅ **Production Ready**  
**Compatibility**: Full BLE protocol compatibility with MicroPython server 