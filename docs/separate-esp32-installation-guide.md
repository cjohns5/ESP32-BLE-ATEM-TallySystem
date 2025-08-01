# Separate ESP32 Installation Guide - ESP32 ATEM Tally System

**Date**: December 2024  
**Version**: 3.0 MicroPython  
**Status**: ✅ **Production Ready**

## 🎯 Overview

This guide shows you how to install the **Bridge Server** and **Tally Client** on separate ESP32 devices. You'll need:
- **1 ESP32** for the Bridge Server (connects to ATEM)
- **Multiple ESP32s** for Tally Clients (one per camera)

## 📋 Hardware Requirements

### **Bridge Server ESP32**
- 1x ESP32-WROOM-32 development board
- USB cable for programming and power
- Network connection (USB tethering to PC)

### **Tally Client ESP32s**
- 1x ESP32-WROOM-32 per camera (up to 4 total)
- RGB LED per ESP32
- 3x 220Ω resistors per ESP32
- USB cable for programming
- Breadboard and jumper wires

## 🚀 Installation Process

### **Step 1: Prepare All ESP32s**

#### **1.1 Flash MicroPython Firmware**
For each ESP32 (both bridge and tally clients):

```bash
# Download MicroPython firmware for ESP32
# From: https://micropython.org/download/esp32/

# Flash firmware using esptool
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash
esptool.py --chip esp32 --port /dev/ttyUSB0 write_flash -z 0x1000 esp32-firmware.bin
```

**Alternative: Use Thonny IDE**
1. Open Thonny IDE
2. Go to **Tools → Options → Interpreter**
3. Select **MicroPython (ESP32)**
4. Click **Install or update firmware**
5. Select your ESP32 port and firmware file
6. Click **Install**

### **Step 2: Install Bridge Server (ESP32 #1)**

#### **2.1 Connect Bridge ESP32**
```bash
# Connect ESP32 to USB port
# Note the port (e.g., /dev/ttyUSB0, COM3, etc.)
```

#### **2.2 Upload Bridge Server Files**
```bash
# Using ampy (command line)
ampy --port /dev/ttyUSB0 put main.py
ampy --port /dev/ttyUSB0 put boot.py
ampy --port /dev/ttyUSB0 put requirements.txt

# Verify files uploaded
ampy --port /dev/ttyUSB0 ls
```

**Alternative: Using Thonny IDE**
1. Connect ESP32 to USB
2. Open Thonny IDE
3. Open `main.py` from repository
4. Click **Save as...** and save to **MicroPython device**
5. Repeat for `boot.py`

#### **2.3 Configure Bridge Server**
Edit `main.py` on the device:
```python
# Network Configuration
ATEM_IP = "192.168.1.100"        # Your ATEM switcher IP
ATEM_PORT = 9910                 # ATEM port (usually 9910)

# BLE Configuration
BLE_DEVICE_NAME = b"ATEM_Bridge" # Bridge device name
MAX_CAMERAS = 4                  # Number of cameras

# Features
STANDBY_AS_PREVIEW = True        # Enable standby preview mode
```

#### **2.4 Test Bridge Server**
```bash
# Reset the ESP32
ampy --port /dev/ttyUSB0 reset

# Monitor serial output
# Should see: "ESP32 ATEM Bridge v3.0 MicroPython"
# Should see: "BLE server started"
# Should see: "Waiting for tally devices to connect..."
```

### **Step 3: Install Tally Clients (ESP32s #2, #3, #4, #5)**

#### **3.1 Prepare Tally Client ESP32s**
For each tally client ESP32:

```bash
# Connect ESP32 to different USB port
# Note the port for each device
# ESP32 #2: /dev/ttyUSB1
# ESP32 #3: /dev/ttyUSB2
# ESP32 #4: /dev/ttyUSB3
# ESP32 #5: /dev/ttyUSB4
```

#### **3.2 Upload Tally Client Files**
```bash
# For each ESP32, upload tally_client.py as main.py
ampy --port /dev/ttyUSB1 put tally_client.py main.py
ampy --port /dev/ttyUSB2 put tally_client.py main.py
ampy --port /dev/ttyUSB3 put tally_client.py main.py
ampy --port /dev/ttyUSB4 put tally_client.py main.py
```

**Alternative: Using Thonny IDE**
1. Connect each ESP32 to different USB port
2. Open `tally_client.py` from repository
3. Click **Save as...** and save to **MicroPython device** as `main.py`
4. Repeat for each ESP32

#### **3.3 Configure Each Tally Client**

**Camera 1 ESP32:**
```python
# Configuration
CAMERA_ID = 1
DEVICE_NAME = "Tally_CAM_1"
BRIDGE_NAME = "ATEM_Bridge"

# LED pins (adjust for your hardware)
RED_LED_PIN = 25
GREEN_LED_PIN = 26
BLUE_LED_PIN = 27
```

**Camera 2 ESP32:**
```python
# Configuration
CAMERA_ID = 2
DEVICE_NAME = "Tally_CAM_2"
BRIDGE_NAME = "ATEM_Bridge"

# LED pins (adjust for your hardware)
RED_LED_PIN = 25
GREEN_LED_PIN = 26
BLUE_LED_PIN = 27
```

**Camera 3 ESP32:**
```python
# Configuration
CAMERA_ID = 3
DEVICE_NAME = "Tally_CAM_3"
BRIDGE_NAME = "ATEM_Bridge"

# LED pins (adjust for your hardware)
RED_LED_PIN = 25
GREEN_LED_PIN = 26
BLUE_LED_PIN = 27
```

**Camera 4 ESP32:**
```python
# Configuration
CAMERA_ID = 4
DEVICE_NAME = "Tally_CAM_4"
BRIDGE_NAME = "ATEM_Bridge"

# LED pins (adjust for your hardware)
RED_LED_PIN = 25
GREEN_LED_PIN = 26
BLUE_LED_PIN = 27
```

#### **3.4 Wire LED Hardware**
For each tally client ESP32:

**Common Cathode RGB LED:**
```
ESP32 GPIO25 (Red)   → 220Ω Resistor → LED Red Pin
ESP32 GPIO26 (Green) → 220Ω Resistor → LED Green Pin
ESP32 GPIO27 (Blue)  → 220Ω Resistor → LED Blue Pin
ESP32 GND            → LED Common Cathode
```

**Common Anode RGB LED:**
```
ESP32 GPIO25 (Red)   → 220Ω Resistor → LED Red Pin
ESP32 GPIO26 (Green) → 220Ω Resistor → LED Green Pin
ESP32 GPIO27 (Blue)  → 220Ω Resistor → LED Blue Pin
ESP32 3.3V           → LED Common Anode
```

#### **3.5 Test Each Tally Client**
```bash
# Reset each ESP32
ampy --port /dev/ttyUSB1 reset
ampy --port /dev/ttyUSB2 reset
ampy --port /dev/ttyUSB3 reset
ampy --port /dev/ttyUSB4 reset

# Monitor serial output for each
# Should see: "ESP32 Tally Light Client v3.0 MicroPython"
# Should see: "Testing LEDs..." (red → green → blue sequence)
# Should see: "Scanning for bridge..."
```

## 🔧 Configuration Summary

### **Bridge Server Configuration**
| Setting | Value | Description |
|---------|-------|-------------|
| `ATEM_IP` | `"192.168.1.100"` | Your ATEM switcher IP address |
| `ATEM_PORT` | `9910` | ATEM port (usually 9910) |
| `BLE_DEVICE_NAME` | `b"ATEM_Bridge"` | Bridge device name |
| `MAX_CAMERAS` | `4` | Maximum number of cameras |
| `STANDBY_AS_PREVIEW` | `True` | Enable standby preview mode |

### **Tally Client Configuration**
| Camera | CAMERA_ID | DEVICE_NAME | USB Port |
|--------|-----------|-------------|----------|
| Camera 1 | `1` | `"Tally_CAM_1"` | `/dev/ttyUSB1` |
| Camera 2 | `2` | `"Tally_CAM_2"` | `/dev/ttyUSB2` |
| Camera 3 | `3` | `"Tally_CAM_3"` | `/dev/ttyUSB3` |
| Camera 4 | `4` | `"Tally_CAM_4"` | `/dev/ttyUSB4` |

## 🧪 Testing and Verification

### **Step 1: Test Bridge Server**
1. **Power on Bridge ESP32**
2. **Check serial output:**
   ```
   ESP32 ATEM Bridge v3.0 MicroPython
   BLE server started
   Waiting for USB tethering network...
   Network ready: 192.168.1.100
   Connected to ATEM at 192.168.1.100:9910
   Bridge ready
   Waiting for tally devices to connect...
   ```

### **Step 2: Test Tally Clients**
1. **Power on each Tally ESP32**
2. **Check LED test sequence** (red → green → blue)
3. **Check serial output:**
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
   ```

### **Step 3: Test Integration**
1. **Verify all tally lights connect to bridge**
2. **Check LED status indicators:**
   - **Yellow slow blink**: Searching for bridge
   - **Blue slow blink**: Scanning for bridge
   - **Orange pulse**: Connected with ATEM
   - **Yellow pulse**: Connected, no ATEM

### **Step 4: Test ATEM Integration**
1. **Change ATEM camera states**
2. **Verify LED color changes:**
   - **Red**: PROGRAM (live)
   - **Green**: PREVIEW/STANDBY (ready)
   - **Off**: OFF (inactive)

## 🔍 Troubleshooting

### **Common Issues**

#### **1. Bridge Server Issues**
**Problem**: Bridge not connecting to ATEM
**Solution**:
- Verify ATEM IP address and port
- Check USB tethering is enabled
- Ensure ATEM is powered on and accessible

**Problem**: BLE server not starting
**Solution**:
- Check MicroPython firmware is installed
- Verify `main.py` and `boot.py` are uploaded
- Check serial output for errors

#### **2. Tally Client Issues**
**Problem**: Tally not connecting to bridge
**Solution**:
- Verify `BRIDGE_NAME` matches bridge server
- Check BLE range (should be within 10 meters)
- Ensure bridge server is running

**Problem**: LED not working
**Solution**:
- Check wiring connections
- Verify LED pin configuration
- Test with `TEST_LED` command

#### **3. Network Issues**
**Problem**: USB tethering not working
**Solution**:
- Enable USB tethering on PC
- Check network interface is active
- Verify IP address assignment

### **Debug Commands**
```bash
# Bridge Server Commands (via serial)
# No specific commands - monitor serial output

# Tally Client Commands (via serial)
STATUS      # Show device status
RECONNECT   # Force reconnection
TEST_LED    # Test RGB LED colors
RESET       # Restart ESP32
HELP        # Show available commands
```

## 📊 Deployment Checklist

### **Pre-Deployment**
- [ ] MicroPython firmware installed on all ESP32s
- [ ] Bridge server files uploaded (`main.py`, `boot.py`)
- [ ] Tally client files uploaded (`tally_client.py` → `main.py`)
- [ ] Bridge server configured (ATEM IP, port)
- [ ] Tally clients configured (camera IDs, device names)
- [ ] LED hardware wired correctly
- [ ] USB tethering enabled on PC

### **Post-Deployment**
- [ ] Bridge server connects to ATEM
- [ ] BLE server advertising
- [ ] All tally clients connect to bridge
- [ ] LED test sequences working
- [ ] Tally states updating with ATEM
- [ ] Standby preview mode working

### **Production Verification**
- [ ] All devices stable for 24+ hours
- [ ] No frequent disconnections
- [ ] Response times acceptable
- [ ] LED colors correct
- [ ] Serial output clean

## 🚀 Production Deployment

### **Multi-Camera Setup**
1. **Deploy bridge server** to one ESP32
2. **Deploy tally clients** to multiple ESP32s
3. **Configure unique camera IDs** (1, 2, 3, 4)
4. **Test all connections** simultaneously
5. **Verify standby preview mode** working

### **Deployment Automation**
```bash
#!/bin/bash
# Script for deploying multiple clients

echo "Deploying Bridge Server..."
ampy --port /dev/ttyUSB0 put main.py
ampy --port /dev/ttyUSB0 put boot.py

for i in {1..4}; do
    echo "Deploying Camera $i..."
    # Configure camera ID
    sed "s/CAMERA_ID = 1/CAMERA_ID = $i/" tally_client.py > temp_client.py
    sed "s/Tally_CAM_1/Tally_CAM_$i/" temp_client.py > camera_$i.py
    
    # Upload to device
    ampy --port /dev/ttyUSB$i put camera_$i.py main.py
    
    # Clean up
    rm temp_client.py camera_$i.py
done

echo "Deployment complete!"
```

## 📞 Support

### **Getting Help**
1. Check this guide for troubleshooting
2. Review serial output for error messages
3. Test with debug commands
4. Verify hardware connections
5. Check network configuration

### **Common Solutions**
- **Reset ESP32**: Use `RESET` command or power cycle
- **Force Reconnect**: Use `RECONNECT` command
- **Test Hardware**: Use `TEST_LED` command
- **Check Configuration**: Use `STATUS` command

---

**Separate ESP32 Installation Guide**  
**Version**: 3.0 MicroPython  
**Status**: ✅ **Production Ready**  
**Compatibility**: Full BLE protocol compatibility between bridge and tally clients 