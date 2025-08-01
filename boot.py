# boot.py -- run on boot-up
# This file is executed on every boot (including wake-boot from deepsleep)

import esp
esp.osdebug(None)     # turn off vendor O/S debugging messages
import gc
gc.collect()          # run a garbage collection

# Network setup for USB tethering
import network
import time

def setup_network():
    """Setup network for USB tethering"""
    # Disable WiFi AP mode
    wlan = network.WLAN(network.AP_IF)
    wlan.active(False)
    
    # Enable WiFi station mode for USB tethering
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    # Wait for USB tethering to provide network
    print("Waiting for USB tethering network...")
    for i in range(60):
        if wlan.isconnected():
            print(f"Network connected: {wlan.ifconfig()}")
            return True
        time.sleep(0.5)
        print(".", end="")
    
    print("\nNetwork not available")
    return False

# Run network setup
setup_network() 