"""
Tally Client Configuration Examples
MicroPython Tally Light Client Configuration

This file shows how to configure the tally_client.py for different cameras.
Copy the appropriate configuration to the top of tally_client.py
"""

# ============================================================================
# CAMERA 1 CONFIGURATION
# ============================================================================
CAMERA_1_CONFIG = {
    'CAMERA_ID': 1,
    'DEVICE_NAME': "Tally_CAM_1",
    'BRIDGE_NAME': "ATEM_Bridge",
    'RED_LED_PIN': 25,
    'GREEN_LED_PIN': 26,
    'BLUE_LED_PIN': 27
}

# ============================================================================
# CAMERA 2 CONFIGURATION
# ============================================================================
CAMERA_2_CONFIG = {
    'CAMERA_ID': 2,
    'DEVICE_NAME': "Tally_CAM_2",
    'BRIDGE_NAME': "ATEM_Bridge",
    'RED_LED_PIN': 25,
    'GREEN_LED_PIN': 26,
    'BLUE_LED_PIN': 27
}

# ============================================================================
# CAMERA 3 CONFIGURATION
# ============================================================================
CAMERA_3_CONFIG = {
    'CAMERA_ID': 3,
    'DEVICE_NAME': "Tally_CAM_3",
    'BRIDGE_NAME': "ATEM_Bridge",
    'RED_LED_PIN': 25,
    'GREEN_LED_PIN': 26,
    'BLUE_LED_PIN': 27
}

# ============================================================================
# CAMERA 4 CONFIGURATION
# ============================================================================
CAMERA_4_CONFIG = {
    'CAMERA_ID': 4,
    'DEVICE_NAME': "Tally_CAM_4",
    'BRIDGE_NAME': "ATEM_Bridge",
    'RED_LED_PIN': 25,
    'GREEN_LED_PIN': 26,
    'BLUE_LED_PIN': 27
}

# ============================================================================
# ALTERNATIVE LED PIN CONFIGURATIONS
# ============================================================================

# For ESP32 boards with different LED pin assignments
ALTERNATIVE_PINS = {
    'ESP32_DEVKIT': {
        'RED_LED_PIN': 2,      # Built-in LED
        'GREEN_LED_PIN': 4,    # GPIO4
        'BLUE_LED_PIN': 5      # GPIO5
    },
    'ESP32_WROOM': {
        'RED_LED_PIN': 25,     # GPIO25
        'GREEN_LED_PIN': 26,   # GPIO26
        'BLUE_LED_PIN': 27     # GPIO27
    },
    'ESP32_CUSTOM': {
        'RED_LED_PIN': 12,     # GPIO12
        'GREEN_LED_PIN': 13,   # GPIO13
        'BLUE_LED_PIN': 14     # GPIO14
    }
}

# ============================================================================
# SYSTEM CONFIGURATION OPTIONS
# ============================================================================

# Fast response (shorter timeouts)
FAST_CONFIG = {
    'HEARTBEAT_TIMEOUT': 5000,        # 5 seconds
    'RECONNECT_INTERVAL': 2000,       # 2 seconds
    'MAX_RECONNECT_INTERVAL': 15000   # 15 seconds
}

# Power saving (longer timeouts)
POWER_SAVE_CONFIG = {
    'HEARTBEAT_TIMEOUT': 15000,       # 15 seconds
    'RECONNECT_INTERVAL': 10000,      # 10 seconds
    'MAX_RECONNECT_INTERVAL': 60000   # 60 seconds
}

# Standard configuration (balanced)
STANDARD_CONFIG = {
    'HEARTBEAT_TIMEOUT': 10000,       # 10 seconds
    'RECONNECT_INTERVAL': 5000,       # 5 seconds
    'MAX_RECONNECT_INTERVAL': 30000   # 30 seconds
}

# ============================================================================
# USAGE INSTRUCTIONS
# ============================================================================

"""
To configure your tally client:

1. Choose the camera configuration you want to use
2. Copy the configuration values to the top of tally_client.py
3. Replace the existing configuration lines with your chosen values

Example for Camera 2:
Replace in tally_client.py:
    CAMERA_ID = 1
    DEVICE_NAME = "Tally_CAM_1"
    
With:
    CAMERA_ID = 2
    DEVICE_NAME = "Tally_CAM_2"

For different LED pins, replace:
    RED_LED_PIN = 25
    GREEN_LED_PIN = 26
    BLUE_LED_PIN = 27
    
With your chosen pin configuration.

For different system behavior, adjust:
    HEARTBEAT_TIMEOUT = 10000
    RECONNECT_INTERVAL = 5000
    MAX_RECONNECT_INTERVAL = 30000
"""

# ============================================================================
# DEPLOYMENT CHECKLIST
# ============================================================================

DEPLOYMENT_CHECKLIST = [
    "1. Set correct CAMERA_ID (1-4)",
    "2. Set unique DEVICE_NAME for each camera",
    "3. Verify BRIDGE_NAME matches your server",
    "4. Configure LED pins for your hardware",
    "5. Adjust timeouts if needed",
    "6. Test LED functionality",
    "7. Verify BLE connection",
    "8. Check tally state updates"
]

print("Tally Client Configuration Examples")
print("=" * 50)
print("Choose the configuration for your camera and copy to tally_client.py")
print("See usage instructions above for details.") 