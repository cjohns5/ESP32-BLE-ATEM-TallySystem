"""
Basic Setup Example for ESP32 ATEM Tally System - MicroPython Edition

This example shows the basic configuration for a single camera setup.
IMPORTANT: Copy these settings to main.py for actual deployment.

Configuration Priority:
1. main.py - ACTUAL DEPLOYMENT (copy settings here)
2. ESP32_Tally_Light_BLE_v2.ino - Must match main.py BLE settings
3. This file - REFERENCE ONLY (for examples)
"""

# ============================================================================
# NETWORK CONFIGURATION (Copy to main.py)
# ============================================================================

# ATEM Configuration
ATEM_IP = "192.168.1.100"             # Your ATEM switcher IP
ATEM_PORT = 9910                      # ATEM port (usually 9910)

# ============================================================================
# BLE CONFIGURATION (Copy to main.py - MUST MATCH C++ CLIENT)
# ============================================================================

# BLE Device Names
BLE_DEVICE_NAME = b"ATEM_Bridge"      # Bridge device name (C++ clients look for this)

# BLE UUIDs (MUST MATCH C++ CLIENT - Don't change unless updating both)
BLE_SERVICE_UUID = b"12345678-1234-5678-9abc-123456789abc"
BLE_CHARACTERISTIC_UUID = b"87654321-4321-8765-cba9-987654321cba"

# ============================================================================
# SYSTEM CONFIGURATION (Copy to main.py)
# ============================================================================

# Camera Limits
MAX_CAMERAS = 1                       # Single camera setup
MAX_TALLY_DEVICES = 1                 # Single BLE client

# Features
STANDBY_AS_PREVIEW = True             # Enable standby preview mode
DEBUG_MODE = True                     # Enable debug output

# ============================================================================
# DEPLOYMENT INSTRUCTIONS
# ============================================================================

print("=== ESP32 ATEM Tally System - Basic Setup ===")
print("")
print("📋 DEPLOYMENT STEPS:")
print("1. Copy the above settings to main.py")
print("2. Update ESP32_Tally_Light_BLE_v2.ino to match BLE settings")
print("3. Upload main.py to ESP32 bridge")
print("4. Upload ESP32_Tally_Light_BLE_v2.ino to tally light")
print("")
print("🔧 CONFIGURATION SUMMARY:")
print(f"ATEM IP: {ATEM_IP}")
print(f"ATEM Port: {ATEM_PORT}")
print(f"BLE Device: {BLE_DEVICE_NAME}")
print(f"Max Cameras: {MAX_CAMERAS}")
print(f"Standby Preview: {STANDBY_AS_PREVIEW}")
print(f"Debug Mode: {DEBUG_MODE}")
print("")
print("📡 BLE SETTINGS (MUST MATCH C++ CLIENT):")
print(f"Service UUID: {BLE_SERVICE_UUID}")
print(f"Characteristic UUID: {BLE_CHARACTERISTIC_UUID}")
print("")
print("💡 C++ TALLY LIGHT CONFIGURATION:")
print("#define CAMERA_ID 1")
print('#define DEVICE_NAME "Tally_CAM_1"')
print(f'#define BRIDGE_NAME "{BLE_DEVICE_NAME.decode()}"')
print("#define RED_LED_PIN 25")
print("#define GREEN_LED_PIN 26")
print("#define BLUE_LED_PIN 27")
print("")
print("✅ Basic configuration ready for deployment!") 