# ESP32 ATEM Bridge Server

**Purpose**: Bridge server that connects to ATEM switcher and provides BLE server for tally lights.

## 📋 Files

- **`main.py`** - Bridge server code (connects to ATEM, provides BLE server)
- **`boot.py`** - Boot script (network setup)
- **`requirements.txt`** - MicroPython dependencies

## 🚀 Installation

### **Step 1: Flash MicroPython Firmware**
```bash
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash
esptool.py --chip esp32 --port /dev/ttyUSB0 write_flash -z 0x1000 esp32-firmware.bin
```

### **Step 2: Upload Server Files**
```bash
# Upload all server files
ampy --port /dev/ttyUSB0 put main.py
ampy --port /dev/ttyUSB0 put boot.py
ampy --port /dev/ttyUSB0 put requirements.txt
```

### **Step 3: Configure Server**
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

### **Step 4: Test Server**
```bash
# Reset the ESP32
ampy --port /dev/ttyUSB0 reset

# Monitor serial output
# Should see: "ESP32 ATEM Bridge v3.0 MicroPython"
# Should see: "BLE server started"
# Should see: "Waiting for tally devices to connect..."
```

## 🔧 Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `ATEM_IP` | `"192.168.1.100"` | Your ATEM switcher IP address |
| `ATEM_PORT` | `9910` | ATEM port (usually 9910) |
| `BLE_DEVICE_NAME` | `b"ATEM_Bridge"` | Bridge device name |
| `MAX_CAMERAS` | `4` | Maximum number of cameras |
| `STANDBY_AS_PREVIEW` | `True` | Enable standby preview mode |

## 🧪 Testing

### **Expected Serial Output:**
```
ESP32 ATEM Bridge v3.0 MicroPython
Using PyATEMMax protocol for ATEM communication
Standby preview mode: Enabled
BLE server started
Waiting for USB tethering network...
Network ready: 192.168.1.100
Connected to ATEM at 192.168.1.100:9910
Bridge ready
Waiting for tally devices to connect...
```

## 🔍 Troubleshooting

### **Common Issues:**
1. **Network not available**: Check USB tethering is enabled
2. **ATEM connection failed**: Verify ATEM IP and port
3. **BLE server not starting**: Check MicroPython firmware

### **Debug Commands:**
- Monitor serial output for connection status
- Check network interface is active
- Verify ATEM is powered on and accessible

---

**Server Package**  
**Version**: 3.0 MicroPython  
**Status**: ✅ **Production Ready** 