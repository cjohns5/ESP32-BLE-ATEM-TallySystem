# ESP32 ATEM Tally Client

**Purpose**: Tally light client that connects to bridge server and controls RGB LED indicators.

## 📋 Files

- **`main.py`** - Tally client code (connects to bridge, controls LED)

## 🚀 Installation

### **Step 1: Flash MicroPython Firmware**
```bash
esptool.py --chip esp32 --port /dev/ttyUSB1 erase_flash
esptool.py --chip esp32 --port /dev/ttyUSB1 write_flash -z 0x1000 esp32-firmware.bin
```

### **Step 2: Upload Client File**
```bash
# Upload client file (already named main.py for auto-start)
ampy --port /dev/ttyUSB1 put main.py
```

### **Step 3: Configure Client**
Edit `main.py` on the device:
```python
# Camera Configuration
CAMERA_ID = 1                    # Change to 1, 2, 3, or 4
DEVICE_NAME = "Tally_CAM_1"      # Change to match camera ID
BRIDGE_NAME = "ATEM_Bridge"      # Must match server name

# LED pins (adjust for your hardware)
RED_LED_PIN = 25
GREEN_LED_PIN = 26
BLUE_LED_PIN = 27
```

### **Step 4: Wire LED Hardware**
**Common Cathode RGB LED:**
```
ESP32 GPIO25 (Red)   → 220Ω Resistor → LED Red Pin
ESP32 GPIO26 (Green) → 220Ω Resistor → LED Green Pin
ESP32 GPIO27 (Blue)  → 220Ω Resistor → LED Blue Pin
ESP32 GND            → LED Common Cathode
```

### **Step 5: Test Client**
```bash
# Reset the ESP32
ampy --port /dev/ttyUSB1 reset

# Monitor serial output
# Should see: "ESP32 Tally Light Client v3.0 MicroPython"
# Should see: "Testing LEDs..." (red → green → blue sequence)
# Should see: "Scanning for bridge..."
```

## 🔧 Configuration

### **Camera Configuration**
| Camera | CAMERA_ID | DEVICE_NAME | USB Port |
|--------|-----------|-------------|----------|
| Camera 1 | `1` | `"Tally_CAM_1"` | `/dev/ttyUSB1` |
| Camera 2 | `2` | `"Tally_CAM_2"` | `/dev/ttyUSB2` |
| Camera 3 | `3` | `"Tally_CAM_3"` | `/dev/ttyUSB3` |
| Camera 4 | `4` | `"Tally_CAM_4"` | `/dev/ttyUSB4` |

### **LED Pin Configuration**
| Setting | Default | Description |
|---------|---------|-------------|
| `RED_LED_PIN` | `25` | GPIO pin for red LED |
| `GREEN_LED_PIN` | `26` | GPIO pin for green LED |
| `BLUE_LED_PIN` | `27` | GPIO pin for blue LED |

### **System Configuration**
| Setting | Default | Description |
|---------|---------|-------------|
| `HEARTBEAT_TIMEOUT` | `10000` | Heartbeat timeout (ms) |
| `RECONNECT_INTERVAL` | `5000` | Reconnection interval (ms) |
| `MAX_RECONNECT_INTERVAL` | `30000` | Maximum reconnect interval (ms) |

## 🧪 Testing

### **Expected Serial Output:**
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

### **LED Status Indicators**
| State | LED Color | Description |
|-------|-----------|-------------|
| **PROGRAM** | 🔴 Red Solid | Camera is live/on air |
| **PREVIEW/STANDBY** | 🟢 Green Solid | Camera ready/in preview |
| **OFF** | ⚫ None | Camera inactive |
| **DISCONNECTED** | 🟡 Yellow Slow Blink | Searching for bridge |
| **SCANNING** | 🔵 Blue Slow Blink | Scanning for bridge |
| **CONNECTING** | 🟠 Orange Fast Blink | Connecting to ATEM |
| **CONNECTED (with ATEM)** | 🟠 Orange Pulse | Connected with ATEM |
| **CONNECTED (no ATEM)** | 🟡 Yellow Pulse | Connected, no ATEM |
| **ERROR** | 🟣 Purple Blink | Connection error |

## 🔍 Troubleshooting

### **Common Issues:**
1. **LED not working**: Check wiring connections and pin configuration
2. **Cannot connect to bridge**: Verify bridge is running and BLE range
3. **No tally updates**: Check camera ID and bridge connection

### **Debug Commands (via serial):**
```bash
STATUS      # Show device status
RECONNECT   # Force reconnection
TEST_LED    # Test RGB LED colors
RESET       # Restart ESP32
HELP        # Show available commands
```

## 🚀 Multi-Camera Deployment

### **Deploy Multiple Clients:**
```bash
# Camera 1
ampy --port /dev/ttyUSB1 put main.py

# Camera 2
ampy --port /dev/ttyUSB2 put main.py

# Camera 3
ampy --port /dev/ttyUSB3 put main.py

# Camera 4
ampy --port /dev/ttyUSB4 put main.py
```

### **Configure Each Client:**
Remember to set unique `CAMERA_ID` and `DEVICE_NAME` for each ESP32.

---

**Client Package**  
**Version**: 3.0 MicroPython  
**Status**: ✅ **Production Ready** 