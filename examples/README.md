# ESP32 ATEM Tally System Examples

This directory contains example configurations and use cases for the ESP32 ATEM Tally System.

## Examples Included

### Server Configuration Files
- **[basic_setup.py](basic_setup.py)**: Basic single camera setup with minimal configuration
- **[advanced_config.py](advanced_config.py)**: Multi-camera production setup with standby preview

### Client Configuration Files
- **[tally_client_config.py](tally_client_config.py)**: Tally client configuration examples for different cameras

### Configuration Types

#### Basic Setup (Single Camera)
- **Use Case**: Simple 1-camera setup for content creators
- **Features**: Minimal configuration, easy deployment
- **Hardware**: 1 ESP32 bridge + 1 ESP32 tally light
- **Network**: USB tethering to PC

#### Advanced Setup (Multi-Camera)
- **Use Case**: Professional 4-camera production setup
- **Features**: Standby preview mode, multi-device support
- **Hardware**: 1 ESP32 bridge + 4 ESP32 tally lights
- **Network**: USB tethering to PC

## Using Examples

### Step 1: Choose Your Configuration
```bash
# For single camera setup
cp examples/basic_setup.py main.py

# For multi-camera setup  
cp examples/advanced_config.py main.py
```

### Step 2: Customize Settings
Edit `main.py` and update:
```python
# Network Configuration
ATEM_IP = "192.168.1.100"             # Your ATEM switcher IP
ATEM_PORT = 9910                      # ATEM port

# BLE Configuration
BLE_DEVICE_NAME = b"ATEM_Bridge"      # Bridge device name
MAX_CAMERAS = 4                       # Number of cameras

# Features
STANDBY_AS_PREVIEW = True             # Enable standby preview mode
DEBUG_MODE = True                     # Enable debug output
```

### Step 3: Deploy Server
1. **Upload main.py** to ESP32 bridge
2. **Test bridge connectivity** and ATEM connection

### Step 4: Deploy Tally Clients
1. **Upload tally_client.py** to each ESP32 tally light
2. **Configure camera ID** for each tally light
3. **Rename to main.py** for auto-start
4. **Test BLE connectivity** and LED functionality

## Configuration Quick Reference

### Common Settings
```python
# Network Configuration
ATEM_IP = "192.168.1.100"
ATEM_PORT = 9910

# BLE Configuration (MUST MATCH C++ CLIENT)
BLE_DEVICE_NAME = b"ATEM_Bridge"
BLE_SERVICE_UUID = b"12345678-1234-5678-9abc-123456789abc"
BLE_CHARACTERISTIC_UUID = b"87654321-4321-8765-cba9-987654321cba"

# System Configuration
MAX_CAMERAS = 4                       # Maximum cameras supported
MAX_TALLY_DEVICES = 4                 # Maximum BLE clients
STANDBY_AS_PREVIEW = True             # Enable standby preview mode
```

### MicroPython Client Settings (Must Match)
```python
# BLE Configuration
BRIDGE_NAME = "ATEM_Bridge"              # Must match BLE_DEVICE_NAME
BLE_SERVICE_UUID = b"12345678-1234-5678-9abc-123456789abc"
BLE_CHARACTERISTIC_UUID = b"87654321-4321-8765-cba9-987654321cba"

# Camera Configuration
CAMERA_ID = 1                            # Unique camera ID (1-4)
DEVICE_NAME = "Tally_CAM_1"              # Unique device name
```

### Camera Assignment Matrix
| Camera | Use Case | Typical Assignment |
|--------|----------|-------------------|
| CAM1 | Wide Shot | Main/Master shot |
| CAM2 | Close-up | Presenter/Talent |
| CAM3 | Side Angle | Audience/Secondary |
| CAM4 | Detail/Insert | Graphics/Products |

### Network Planning
| Setup Size | Bridge Count | Network Topology |
|------------|-------------|------------------|
| 1-4 Cameras | 1 Bridge | Single USB tether |
| 5-8 Cameras | 2 Bridges | Dual USB/Ethernet |
| 9+ Cameras | 3+ Bridges | Managed switch recommended |

## Configuration Best Practices

### ✅ DO:
- **Copy settings from examples** to main.py for deployment
- **Keep BLE UUIDs identical** between server and client
- **Use unique camera IDs** (1, 2, 3, 4) for each tally light
- **Test configuration** before production deployment
- **Backup working configurations**

### ❌ DON'T:
- **Don't change BLE UUIDs** unless updating both server and client
- **Don't use duplicate camera IDs** across multiple tally lights
- **Don't deploy examples directly** (they're reference only)
- **Don't skip testing** before production use

## Troubleshooting

### Common Issues
1. **BLE Connection Problems**
   - Verify device names match
   - Check BLE UUIDs are identical
   - Ensure unique camera IDs

2. **Network Issues**
   - Verify ATEM IP address
   - Check USB tethering is enabled
   - Test network connectivity

3. **Configuration Issues**
   - Use examples as templates
   - Copy settings to main.py
   - Test with basic setup first

### Performance Optimization
- **Latency**: <100ms typical end-to-end
- **Battery Life**: 8-12 hours (depending on usage)
- **Range**: Up to 10 meters (BLE)
- **Capacity**: 4 simultaneous tally lights per bridge

## Documentation

For detailed information, see:
- **[Configuration Guide](../docs/configuration-guide.md)**: Detailed configuration instructions
- **[Deployment Guide](../docs/deployment-guide.md)**: Step-by-step deployment
- **[API Reference](../docs/api-reference.md)**: Complete API documentation
- **[Production Certification](../docs/production-readiness-certification.md)**: Validation results

## Support

- **Check examples** for your use case
- **Review documentation** for detailed instructions
- **Test thoroughly** before production deployment
- **Backup configurations** for easy recovery

---

**Status**: ✅ **Production Ready**  
**Version**: 3.0 MicroPython  
**Last Updated**: December 2024
