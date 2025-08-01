# Configuration Guide - ESP32 ATEM Tally System

**Version**: 3.0 MicroPython  
**Status**: Production Ready

## 🎯 Overview

This guide explains where and how to configure BLE service settings for the ESP32 ATEM Tally System.

## 📋 Configuration Priority

### **1. 🥇 main.py (PRIMARY - ACTUAL DEPLOYMENT)**
- **Location**: Root directory
- **Purpose**: Actual running code on ESP32 bridge
- **Action**: **Copy your settings here for deployment**

### **2. 🥈 ESP32_Tally_Light_BLE_v2.ino (MUST MATCH)**
- **Location**: Root directory  
- **Purpose**: C++ client code for tally lights
- **Action**: **Must match main.py BLE settings exactly**

### **3. 🥉 examples/ (REFERENCE ONLY)**
- **Location**: `examples/basic_setup.py` and `examples/advanced_config.py`
- **Purpose**: Configuration examples and templates
- **Action**: **Copy settings from here to main.py**

## 🔧 BLE Configuration Settings

### **Required BLE Settings**

```python
# In main.py - ACTUAL DEPLOYMENT
BLE_DEVICE_NAME = b"ATEM_Bridge"      # Bridge device name
BLE_SERVICE_UUID = b"12345678-1234-5678-9abc-123456789abc"
BLE_CHARACTERISTIC_UUID = b"87654321-4321-8765-cba9-987654321cba"
```

```cpp
// In ESP32_Tally_Light_BLE_v2.ino - MUST MATCH
#define BRIDGE_NAME "ATEM_Bridge"        // Must match BLE_DEVICE_NAME
#define BLE_SERVICE_UUID "12345678-1234-5678-9abc-123456789abc"
#define BLE_CHARACTERISTIC_UUID "87654321-4321-8765-cba9-987654321cba"
```

## 📝 Configuration Process

### **Step 1: Choose Your Configuration**

#### **Option A: Basic Setup (1 Camera)**
```bash
# Copy settings from basic example
cp examples/basic_setup.py main.py
```

#### **Option B: Advanced Setup (4 Cameras)**
```bash
# Copy settings from advanced example
cp examples/advanced_config.py main.py
```

### **Step 2: Update main.py**
Edit `main.py` and update these settings:

```python
# Network Configuration
ATEM_IP = "192.168.1.100"             # Your ATEM switcher IP
ATEM_PORT = 9910                      # ATEM port

# BLE Configuration (MUST MATCH C++ CLIENT)
BLE_DEVICE_NAME = b"ATEM_Bridge"      # Bridge device name
BLE_SERVICE_UUID = b"12345678-1234-5678-9abc-123456789abc"
BLE_CHARACTERISTIC_UUID = b"87654321-4321-8765-cba9-987654321cba"

# System Configuration
MAX_CAMERAS = 4                       # Number of cameras
MAX_TALLY_DEVICES = 4                 # Number of BLE clients
STANDBY_AS_PREVIEW = True             # Enable standby preview mode
```

### **Step 3: Update C++ Client**
Edit `ESP32_Tally_Light_BLE_v2.ino` and ensure these match:

```cpp
// BLE Configuration (MUST MATCH main.py)
#define BRIDGE_NAME "ATEM_Bridge"        // Must match BLE_DEVICE_NAME
#define BLE_SERVICE_UUID "12345678-1234-5678-9abc-123456789abc"
#define BLE_CHARACTERISTIC_UUID "87654321-4321-8765-cba9-987654321cba"

// Camera Configuration
#define CAMERA_ID 1                      // Unique camera ID (1-4)
#define DEVICE_NAME "Tally_CAM_1"        // Unique device name
```

## ⚠️ Important Configuration Rules

### **✅ DO:**
- **Copy settings from examples to main.py**
- **Keep BLE UUIDs identical** between server and client
- **Use unique camera IDs** (1, 2, 3, 4) for each tally light
- **Use unique device names** for each tally light
- **Test configuration** before deployment

### **❌ DON'T:**
- **Don't change BLE UUIDs** unless updating both server and client
- **Don't use duplicate camera IDs** across multiple tally lights
- **Don't use duplicate device names** across multiple tally lights
- **Don't deploy examples directly** (they're reference only)

## 🔍 Configuration Verification

### **Check BLE Settings Match**

#### **Server (main.py)**
```python
print(f"BLE Device: {BLE_DEVICE_NAME}")
print(f"Service UUID: {BLE_SERVICE_UUID}")
print(f"Characteristic UUID: {BLE_CHARACTERISTIC_UUID}")
```

#### **Client (ESP32_Tally_Light_BLE_v2.ino)**
```cpp
Serial.print("Bridge Name: ");
Serial.println(BRIDGE_NAME);
Serial.print("Service UUID: ");
Serial.println(BLE_SERVICE_UUID);
Serial.print("Characteristic UUID: ");
Serial.println(BLE_CHARACTERISTIC_UUID);
```

### **Test Configuration**
1. **Upload main.py** to ESP32 bridge
2. **Upload ESP32_Tally_Light_BLE_v2.ino** to tally light
3. **Power on both devices**
4. **Check Serial Monitor** for connection messages
5. **Verify LED indicators** work correctly

## 🛠️ Common Configuration Issues

### **Issue 1: BLE UUIDs Don't Match**
**Symptoms**: Tally lights won't connect to bridge
**Solution**: Ensure UUIDs are identical in both files

### **Issue 2: Bridge Name Doesn't Match**
**Symptoms**: Tally lights can't find bridge
**Solution**: Check `BLE_DEVICE_NAME` vs `BRIDGE_NAME`

### **Issue 3: Duplicate Camera IDs**
**Symptoms**: Only one tally light works
**Solution**: Use unique `CAMERA_ID` for each tally light

### **Issue 4: Wrong ATEM IP**
**Symptoms**: Bridge won't connect to ATEM
**Solution**: Verify ATEM IP address and network connectivity

## 📊 Configuration Examples

### **Single Camera Setup**
```python
# main.py
ATEM_IP = "192.168.1.100"
BLE_DEVICE_NAME = b"ATEM_Bridge"
MAX_CAMERAS = 1
```

```cpp
// ESP32_Tally_Light_BLE_v2.ino
#define CAMERA_ID 1
#define BRIDGE_NAME "ATEM_Bridge"
```

### **Multi-Camera Setup**
```python
# main.py
ATEM_IP = "192.168.1.100"
BLE_DEVICE_NAME = b"ATEM_Bridge"
MAX_CAMERAS = 4
```

```cpp
// Camera 1
#define CAMERA_ID 1
#define DEVICE_NAME "Tally_CAM_1"

// Camera 2  
#define CAMERA_ID 2
#define DEVICE_NAME "Tally_CAM_2"

// Camera 3
#define CAMERA_ID 3
#define DEVICE_NAME "Tally_CAM_3"

// Camera 4
#define CAMERA_ID 4
#define DEVICE_NAME "Tally_CAM_4"
```

## 🔄 Configuration Management

### **Backup Configuration**
```bash
# Backup current configuration
cp main.py main.py.backup
cp ESP32_Tally_Light_BLE_v2.ino ESP32_Tally_Light_BLE_v2.ino.backup
```

### **Restore Configuration**
```bash
# Restore from backup
cp main.py.backup main.py
cp ESP32_Tally_Light_BLE_v2.ino.backup ESP32_Tally_Light_BLE_v2.ino
```

### **Version Control**
```bash
# Track configuration changes
git add main.py ESP32_Tally_Light_BLE_v2.ino
git commit -m "Update BLE configuration for production"
```

## 📞 Support

### **Configuration Help**
- **Check examples** in `examples/` directory
- **Verify settings** match between server and client
- **Test configuration** before deployment
- **Review troubleshooting** in deployment guide

### **Common Solutions**
- **Reset to defaults**: Use example configurations
- **Check connectivity**: Verify network and BLE settings
- **Update firmware**: Ensure latest MicroPython firmware
- **Test individually**: Test each component separately

---

**Status**: ✅ **Production Ready**  
**Last Updated**: December 2024  
**Version**: 3.0 MicroPython 