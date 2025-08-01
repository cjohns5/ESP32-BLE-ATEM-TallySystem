# Deployment Guide - ESP32 ATEM Tally System

**Version**: 3.0 MicroPython  
**Status**: Production Ready

## 🎯 Overview

This guide covers deploying the ESP32 ATEM Tally System using MicroPython for the bridge and Arduino C++ for the tally lights.

## 📋 Prerequisites

### **Hardware Requirements**
- **ESP32-WROOM-32** development boards (1 for bridge + 1 per camera)
- **USB cables** for programming and power
- **RGB LEDs** (common cathode) or WS2812 NeoPixels
- **Resistors** (220Ω x 3 per RGB LED setup)
- **Battery packs** (18650 Li-ion recommended for tally lights)
- **Enclosures** for tally lights

### **Software Requirements**
- **Python 3.7+** for deployment tools
- **Arduino IDE** for C++ tally light deployment
- **MicroPython firmware** for ESP32
- **Network access** to ATEM switcher

## 🚀 Deployment Options

### **Option 1: Thonny IDE (Recommended for Beginners)**

#### **Step 1: Install Thonny IDE**
1. Download [Thonny IDE](https://thonny.org/) for your platform
2. Install and launch Thonny

#### **Step 2: Flash MicroPython Firmware**
1. Connect ESP32 bridge to PC via USB
2. In Thonny: **Tools → Options → Interpreter**
3. Select **MicroPython (ESP32)** from dropdown
4. Click **Install or update firmware**
5. Select **ESP32** and latest firmware version
6. Click **Install**

#### **Step 3: Upload Bridge Files**
1. In Thonny, open `main.py` from project directory
2. Click **Save as...** and save to **MicroPython device**
3. Repeat for `boot.py`
4. Files will be uploaded to ESP32

#### **Step 4: Configure Bridge**
1. Edit `main.py` on the device:
   ```python
   ATEM_IP = "192.168.1.100"  # Your ATEM IP
   ATEM_PORT = 9910           # ATEM port
   ```
2. Save changes

### **Option 2: Command Line (Advanced Users)**

#### **Step 1: Install Tools**
```bash
# Install required Python packages
pip install esptool adafruit-ampy

# Verify installation
esptool.py version
ampy --help
```

#### **Step 2: Download MicroPython Firmware**
```bash
# Download latest ESP32 MicroPython firmware
wget https://micropython.org/resources/firmware/esp32-20231220-v1.23.0.bin
```

#### **Step 3: Flash MicroPython**
```bash
# Find your ESP32 port (adjust for your system)
# Linux: /dev/ttyUSB0 or /dev/ttyACM0
# macOS: /dev/tty.usbserial-*
# Windows: COM3, COM4, etc.

# Erase flash
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash

# Flash MicroPython firmware
esptool.py --chip esp32 --port /dev/ttyUSB0 write_flash -z 0x1000 esp32-20231220-v1.23.0.bin
```

#### **Step 4: Upload Bridge Files**
```bash
# Upload main application
ampy --port /dev/ttyUSB0 put main.py

# Upload boot script
ampy --port /dev/ttyUSB0 put boot.py

# Verify files uploaded
ampy --port /dev/ttyUSB0 ls
```

#### **Step 5: Test Bridge**
```bash
# Connect to REPL
ampy --port /dev/ttyUSB0 run main.py

# Or connect interactively
ampy --port /dev/ttyUSB0
```

## 🔧 Tally Light Deployment (C++)

### **Step 1: Open in Arduino IDE**
1. Launch Arduino IDE
2. Open `ESP32_Tally_Light_BLE_v2.ino`
3. Install ESP32 board support if not already installed

### **Step 2: Configure Each Tally Light**
For each camera, update these settings:

```cpp
// Camera 1
#define CAMERA_ID 1
#define DEVICE_NAME "Tally_CAM_1"
#define BRIDGE_NAME "ATEM_Bridge"

// Camera 2
#define CAMERA_ID 2
#define DEVICE_NAME "Tally_CAM_2"
#define BRIDGE_NAME "ATEM_Bridge"

// Camera 3
#define CAMERA_ID 3
#define DEVICE_NAME "Tally_CAM_3"
#define BRIDGE_NAME "ATEM_Bridge"

// Camera 4
#define CAMERA_ID 4
#define DEVICE_NAME "Tally_CAM_4"
#define BRIDGE_NAME "ATEM_Bridge"
```

### **Step 3: Configure LED Pins**
```cpp
// Standard RGB LED pins
#define RED_LED_PIN 25
#define GREEN_LED_PIN 26
#define BLUE_LED_PIN 27

// For WS2812 NeoPixel
// #define LED_PIN 25
// #define LED_TYPE WS2812
```

### **Step 4: Upload to Each ESP32**
1. Connect ESP32 tally light to PC
2. Select correct board and port in Arduino IDE
3. Click **Upload**
4. Repeat for each tally light

## 🌐 Network Configuration

### **USB Tethering Setup**

#### **Windows**
1. Connect ESP32 bridge to PC via USB
2. Enable USB tethering on PC:
   - Settings → Network & Internet → Mobile hotspot
   - Turn on "Share my Internet connection with other devices"
3. ESP32 will receive IP via USB tethering

#### **macOS**
1. Connect ESP32 bridge to PC via USB
2. Enable Internet Sharing:
   - System Preferences → Sharing → Internet Sharing
   - Share connection from: Ethernet
   - To computers using: USB
3. ESP32 will receive IP via USB tethering

#### **Linux**
1. Connect ESP32 bridge to PC via USB
2. Enable USB tethering:
   ```bash
   # Check USB interface
   ip link show
   
   # Enable USB tethering (if needed)
   sudo ifconfig usb0 up
   ```

### **ATEM Network Configuration**
1. Ensure ATEM switcher is on same network as PC
2. Note ATEM IP address (usually 192.168.1.100)
3. Update `ATEM_IP` in `main.py` if needed
4. Test connectivity:
   ```bash
   ping 192.168.1.100
   ```

## 🔍 Verification and Testing

### **Bridge Verification**
1. **Power on bridge** and connect to PC
2. **Check Serial Monitor** for startup messages:
   ```
   BLE server started
   Network initialized
   ATEM connected
   ```

3. **Test BLE advertising**:
   - Use phone BLE scanner app
   - Look for "ATEM_Bridge" device

### **Tally Light Verification**
1. **Power on tally light**
2. **Check Serial Monitor** for:
   ```
   Tally Light Starting...
   Scanning for bridge...
   Connected to bridge
   Registered: Tally_CAM_X (CAMX)
   ```

3. **Test LED indicators**:
   - Send `TEST_LED` command via Serial
   - Verify all colors work

### **Integration Testing**
1. **Connect bridge to ATEM**
2. **Power on all tally lights**
3. **Test camera switching**:
   - Change camera in ATEM
   - Verify LED changes on tally lights
4. **Test standby mode**:
   - Put camera in program
   - Verify other cameras show standby

## 🛠️ Troubleshooting

### **Bridge Issues**

#### **MicroPython Won't Flash**
```bash
# Try different port
esptool.py --chip esp32 --port /dev/ttyACM0 erase_flash

# Check if device is in download mode
# Hold BOOT button while connecting USB
```

#### **Bridge Won't Connect to ATEM**
```python
# Check network in REPL
import network
wlan = network.WLAN(network.STA_IF)
print(wlan.isconnected())
print(wlan.ifconfig())
```

#### **BLE Not Advertising**
```python
# Check BLE status in REPL
import bluetooth
ble = bluetooth.BLE()
print(ble.active())
```

### **Tally Light Issues**

#### **Won't Connect to Bridge**
- Verify `BRIDGE_NAME` matches bridge device name
- Check BLE range (should be <10 meters)
- Ensure unique `CAMERA_ID` for each device

#### **LED Not Working**
- Check LED pin assignments
- Verify power supply (3.3V for ESP32)
- Test with `TEST_LED` command

#### **Serial Commands Not Working**
- Ensure baud rate is 115200
- Check Serial Monitor is open
- Try `HELP` command first

### **Network Issues**

#### **USB Tethering Not Working**
- Check USB cable (some cables are power-only)
- Verify USB tethering is enabled on PC
- Try different USB port

#### **ATEM Connection Issues**
- Verify ATEM IP address
- Check network connectivity
- Ensure ATEM is powered on

## 📊 Performance Monitoring

### **Memory Usage**
```python
# Check memory in REPL
import gc
print("Free memory:", gc.mem_free())
```

### **BLE Performance**
```python
# Check BLE status
import bluetooth
ble = bluetooth.BLE()
print("BLE active:", ble.active())
```

### **Network Performance**
```python
# Check network status
import network
wlan = network.WLAN(network.STA_IF)
print("Connected:", wlan.isconnected())
print("IP:", wlan.ifconfig())
```

## 🔄 Maintenance

### **Regular Checks**
- **Weekly**: Test all tally lights
- **Monthly**: Check for firmware updates
- **Quarterly**: Clean hardware connections

### **Firmware Updates**
1. **Backup configuration** before updating
2. **Flash new MicroPython firmware** if needed
3. **Re-upload application files**
4. **Test all functionality**

### **Battery Maintenance**
- **Check battery voltage** regularly
- **Replace batteries** when voltage drops below 3.0V
- **Use quality 18650 cells** for best performance

## 📞 Support

### **Getting Help**
- **Check troubleshooting section** above
- **Review API documentation** in `docs/api-reference.md`
- **Test with examples** in `examples/` directory

### **Common Solutions**
- **Reset device**: Use `RESET` command or power cycle
- **Reconnect**: Use `RECONNECT` command
- **Check connections**: Verify all hardware connections
- **Update firmware**: Flash latest MicroPython firmware

---

**Status**: ✅ **Production Ready**  
**Last Updated**: December 2024  
**Version**: 3.0 MicroPython 