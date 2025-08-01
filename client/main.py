"""
ESP32 ATEM Tally Light Client - MicroPython Version
Hardware: ESP32-WROOM-32

MicroPython tally light client compatible with the MicroPython BLE server.
Provides the same functionality as the C++ version but in Python.

Author: ESP32 Tally System
Version: 3.0 MicroPython Client
"""

import bluetooth
from micropython import const
import struct
import time
import machine
from machine import Pin, PWM

# Configuration
CAMERA_ID = 1                    # Camera ID (1-4)
DEVICE_NAME = "Tally_CAM_1"      # Device name
BRIDGE_NAME = "ATEM_Bridge"      # Bridge device name

# LED pins (adjust for your hardware)
RED_LED_PIN = 25
GREEN_LED_PIN = 26
BLUE_LED_PIN = 27

# System configuration
HEARTBEAT_TIMEOUT = 10000        # 10 seconds
RECONNECT_INTERVAL = 5000        # 5 seconds
MAX_RECONNECT_INTERVAL = 30000   # 30 seconds
LED_BRIGHTNESS = 255             # Full brightness
LED_DIM_BRIGHTNESS = 128         # Dim brightness for status

# BLE UUIDs (same as server for compatibility)
BLE_SERVICE_UUID = b"12345678-1234-5678-9abc-123456789abc"
BLE_CHARACTERISTIC_UUID = b"87654321-4321-8765-cba9-987654321cba"

# BLE constants
_IRQ_SCAN_RESULT = const(5)
_IRQ_SCAN_DONE = const(6)
_IRQ_PERIPHERAL_CONNECT = const(7)
_IRQ_PERIPHERAL_DISCONNECT = const(8)
_IRQ_GATTC_SERVICE_RESULT = const(9)
_IRQ_GATTC_SERVICE_DONE = const(10)
_IRQ_GATTC_CHARACTERISTIC_RESULT = const(11)
_IRQ_GATTC_CHARACTERISTIC_DONE = const(12)
_IRQ_GATTC_DESCRIPTOR_RESULT = const(13)
_IRQ_GATTC_DESCRIPTOR_DONE = const(14)
_IRQ_GATTC_READ_RESULT = const(15)
_IRQ_GATTC_READ_DONE = const(16)
_IRQ_GATTC_READ_FAILED = const(17)
_IRQ_GATTC_WRITE_DONE = const(18)
_IRQ_GATTC_WRITE_FAILED = const(19)
_IRQ_GATTC_NOTIFY = const(20)
_IRQ_GATTC_NOTIFY_FAILED = const(21)
_IRQ_GATTC_INDICATE = const(22)
_IRQ_GATTC_INDICATE_FAILED = const(23)

# Connection states
DISCONNECTED = 0
SCANNING = 1
CONNECTING = 2
CONNECTED = 3
ERROR_STATE = 4

# TallyMessage structure (same as C++ version)
class TallyMessage:
    def __init__(self, data=None):
        if data:
            self.unpack(data)
        else:
            self.camera_id = 0
            self.state = b'OFF\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
            self.timestamp = 0
            self.bridge_id = 0
            self.bridge_status = 0
            self.checksum = 0
    
    def unpack(self, data):
        """Unpack data into TallyMessage structure"""
        if len(data) == 20:
            msg = struct.unpack('<B12sIBBB', data)
            self.camera_id = msg[0]
            self.state = msg[1]
            self.timestamp = msg[2]
            self.bridge_id = msg[3]
            self.bridge_status = msg[4]
            self.checksum = msg[5]
    
    def verify_checksum(self):
        """Verify message checksum"""
        calculated = sum(data[:-1]) & 0xFF
        return calculated == self.checksum

# Global variables
connection_state = DISCONNECTED
current_tally_state = "OFF"
bridge_has_atem = False
last_heartbeat = 0
last_reconnect_attempt = 0
reconnect_interval = RECONNECT_INTERVAL
do_scan = True
do_connect = False

# LED control
current_red = 0
current_green = 0
current_blue = 0
led_blinking = False
blink_state = False
last_blink_time = 0

# BLE client
_ble = bluetooth.BLE()
p_central = None
p_service = None
p_characteristic = None

# LED setup
try:
    red_led = PWM(Pin(RED_LED_PIN), freq=1000)
    green_led = PWM(Pin(GREEN_LED_PIN), freq=1000)
    blue_led = PWM(Pin(BLUE_LED_PIN), freq=1000)
except:
    # Fallback to digital pins if PWM not available
    red_led = Pin(RED_LED_PIN, Pin.OUT)
    green_led = Pin(GREEN_LED_PIN, Pin.OUT)
    blue_led = Pin(BLUE_LED_PIN, Pin.OUT)

def set_led(red, green, blue, brightness=LED_BRIGHTNESS):
    """Set LED color and brightness"""
    global current_red, current_green, current_blue
    
    current_red = (red * brightness) // 255
    current_green = (green * brightness) // 255
    current_blue = (blue * brightness) // 255
    
    try:
        # PWM mode
        red_led.duty_u16(current_red * 256)
        green_led.duty_u16(current_green * 256)
        blue_led.duty_u16(current_blue * 256)
    except:
        # Digital mode
        red_led.value(current_red > 0)
        green_led.value(current_green > 0)
        blue_led.value(current_blue > 0)

def clear_led():
    """Turn off all LEDs"""
    set_led(0, 0, 0)

def flash_led(red, green, blue, duration=100):
    """Flash LED with specified color"""
    set_led(red, green, blue)
    time.sleep_ms(duration)
    clear_led()

def update_led_status():
    """Update LED based on current tally state"""
    global led_blinking
    
    led_blinking = False
    
    if current_tally_state == "PROGRAM":
        # Red solid - Camera is live/on air
        set_led(255, 0, 0)
    elif current_tally_state == "PREVIEW" or current_tally_state == "STANDBY":
        # Green solid - Camera ready/in preview
        set_led(0, 255, 0)
    elif current_tally_state == "OFF":
        # Off - Camera not active
        clear_led()
    else:
        # Unknown state - Purple blink
        led_blinking = True

def update_connection_led():
    """Update LED based on connection state"""
    global blink_state, last_blink_time
    
    if led_blinking:
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, last_blink_time) > 500:
            blink_state = not blink_state
            last_blink_time = current_time
            
            if blink_state:
                set_led(255, 0, 255)  # Purple
            else:
                clear_led()
        return
    
    current_time = time.ticks_ms()
    
    if connection_state == DISCONNECTED:
        # Yellow slow blink - Searching for bridge
        if time.ticks_diff(current_time, last_blink_time) > 1000:
            blink_state = not blink_state
            last_blink_time = current_time
            if blink_state:
                set_led(255, 255, 0, LED_DIM_BRIGHTNESS)  # Yellow
            else:
                clear_led()
    
    elif connection_state == SCANNING:
        # Blue slow blink - Searching/Connecting to Bridge
        if time.ticks_diff(current_time, last_blink_time) > 800:
            blink_state = not blink_state
            last_blink_time = current_time
            if blink_state:
                set_led(0, 0, 255, LED_DIM_BRIGHTNESS)  # Blue
            else:
                clear_led()
    
    elif connection_state == CONNECTING:
        # Orange fast blink - Connecting to ATEM
        if time.ticks_diff(current_time, last_blink_time) > 200:
            blink_state = not blink_state
            last_blink_time = current_time
            if blink_state:
                set_led(255, 128, 0)  # Orange
            else:
                clear_led()
    
    elif connection_state == CONNECTED:
        if bridge_has_atem:
            # Orange pulse - Connected with ATEM
            if time.ticks_diff(current_time, last_blink_time) > 2000:
                blink_state = not blink_state
                last_blink_time = current_time
                if blink_state:
                    set_led(255, 128, 0, LED_DIM_BRIGHTNESS)  # Orange
                else:
                    clear_led()
        else:
            # Yellow pulse - Connected but no ATEM
            if time.ticks_diff(current_time, last_blink_time) > 1500:
                blink_state = not blink_state
                last_blink_time = current_time
                if blink_state:
                    set_led(255, 255, 0, LED_DIM_BRIGHTNESS)  # Yellow
                else:
                    clear_led()
    
    elif connection_state == ERROR_STATE:
        # Purple blink - Error
        if time.ticks_diff(current_time, last_blink_time) > 300:
            blink_state = not blink_state
            last_blink_time = current_time
            if blink_state:
                set_led(255, 0, 255)  # Purple
            else:
                clear_led()

def bt_irq(event, data):
    """BLE event handler"""
    global p_central, p_service, p_characteristic, connection_state, do_connect, do_scan
    
    if event == _IRQ_SCAN_RESULT:
        # Found a device
        addr_type, addr, adv_type, rssi, adv_data = data
        addr_str = ':'.join(['%02X' % i for i in addr])
        
        # Check if this is our bridge
        if BRIDGE_NAME.encode() in adv_data:
            print("Found bridge: {}".format(addr_str))
            _ble.gap_scan(None)  # Stop scanning
            do_connect = True
            p_central = addr
    
    elif event == _IRQ_SCAN_DONE:
        # Scan finished
        if not do_connect:
            do_scan = True
    
    elif event == _IRQ_PERIPHERAL_CONNECT:
        # Connected to bridge
        conn_handle, addr_type, addr = data
        print("Connected to bridge")
        connection_state = CONNECTING
        do_connect = False
    
    elif event == _IRQ_PERIPHERAL_DISCONNECT:
        # Disconnected from bridge
        conn_handle, addr_type, addr = data
        print("Disconnected from bridge")
        connection_state = DISCONNECTED
        p_central = None
        p_service = None
        p_characteristic = None
        do_scan = True
    
    elif event == _IRQ_GATTC_SERVICE_RESULT:
        # Found service
        conn_handle, start_handle, end_handle, uuid = data
        if uuid == BLE_SERVICE_UUID:
            p_service = (start_handle, end_handle)
    
    elif event == _IRQ_GATTC_SERVICE_DONE:
        # Service discovery complete
        if p_service:
            # Discover characteristics
            _ble.gattc_discover_characteristics(p_central, p_service[0], p_service[1])
    
    elif event == _IRQ_GATTC_CHARACTERISTIC_RESULT:
        # Found characteristic
        conn_handle, def_handle, value_handle, properties, uuid = data
        if uuid == BLE_CHARACTERISTIC_UUID:
            p_characteristic = value_handle
            # Enable notifications
            _ble.gattc_write(p_central, value_handle + 1, b'\x01\x00', 1)
    
    elif event == _IRQ_GATTC_CHARACTERISTIC_DONE:
        # Characteristic discovery complete
        if p_characteristic:
            connection_state = CONNECTED
            register_with_bridge()
    
    elif event == _IRQ_GATTC_NOTIFY:
        # Received notification
        conn_handle, value_handle, notify_data = data
        if value_handle == p_characteristic:
            process_tally_message(notify_data)

def initialize_ble():
    """Initialize BLE client"""
    global _ble
    
    _ble.active(True)
    _ble.irq(bt_irq)
    print("BLE client initialized")

def scan_for_bridge():
    """Scan for bridge device"""
    global do_scan
    
    if do_scan:
        print("Scanning for bridge...")
        connection_state = SCANNING
        _ble.gap_scan(20000, 30000, 30000, False)  # 20 second scan
        do_scan = False
        return True
    return False

def connect_to_bridge():
    """Connect to bridge device"""
    global do_connect, p_central
    
    if do_connect and p_central:
        print("Connecting to bridge...")
        _ble.gap_connect(p_central)
        return True
    return False

def register_with_bridge():
    """Register with bridge"""
    global p_characteristic
    
    if p_characteristic:
        # Send registration message
        reg_message = "TALLY_REG:{}:{}".format(CAMERA_ID, DEVICE_NAME)
        _ble.gattc_write(p_central, p_characteristic, reg_message.encode(), 1)
        print("Registered with bridge: CAM{}".format(CAMERA_ID))

def process_tally_message(data):
    """Process incoming tally message"""
    global current_tally_state, bridge_has_atem, last_heartbeat
    
    if len(data) == 20:  # TallyMessage size
        try:
            msg = TallyMessage(data)
            
            if msg.verify_checksum():
                if msg.camera_id == 0:
                    # Heartbeat message
                    last_heartbeat = time.ticks_ms()
                    bridge_has_atem = (msg.bridge_status == 1)
                    print("Heartbeat received, ATEM: {}".format("Connected" if bridge_has_atem else "Disconnected"))
                
                elif msg.camera_id == CAMERA_ID:
                    # Tally message for this camera
                    state_str = msg.state.decode('utf-8').rstrip('\x00')
                    if state_str != current_tally_state:
                        current_tally_state = state_str
                        print("Tally state: {}".format(current_tally_state))
                        update_led_status()
            else:
                print("Invalid message checksum")
        
        except Exception as e:
            print("Error processing message: {}".format(e))

def handle_connection():
    """Handle connection state machine"""
    global connection_state, last_heartbeat, last_reconnect_attempt, reconnect_interval, do_scan
    
    current_time = time.ticks_ms()
    
    # Check for heartbeat timeout
    if connection_state == CONNECTED and time.ticks_diff(current_time, last_heartbeat) > HEARTBEAT_TIMEOUT:
        print("Heartbeat timeout - disconnecting")
        _ble.gap_disconnect(p_central)
        connection_state = ERROR_STATE
        return
    
    # Handle reconnection
    if connection_state == DISCONNECTED or connection_state == ERROR_STATE:
        if time.ticks_diff(current_time, last_reconnect_attempt) > reconnect_interval:
            last_reconnect_attempt = current_time
            
            if do_scan:
                connection_state = SCANNING
                if scan_for_bridge():
                    if connect_to_bridge():
                        # Connection attempt started
                        pass
                else:
                    # Increase reconnect interval with exponential backoff
                    reconnect_interval = min(reconnect_interval * 2, MAX_RECONNECT_INTERVAL)

def handle_serial_commands():
    """Handle serial commands for debugging"""
    if machine.UART(0).any():
        command = machine.UART(0).read().decode('utf-8').strip().upper()
        
        if command == "STATUS":
            print("=== Tally Light Status ===")
            print("Camera ID: {}".format(CAMERA_ID))
            print("Device Name: {}".format(DEVICE_NAME))
            print("Connection State: {}".format(connection_state))
            print("Tally State: {}".format(current_tally_state))
            print("Bridge ATEM: {}".format("Connected" if bridge_has_atem else "Disconnected"))
            print("Last Heartbeat: {}ms ago".format(time.ticks_diff(time.ticks_ms(), last_heartbeat)))
        
        elif command == "RECONNECT":
            print("Forcing reconnection...")
            if p_central:
                _ble.gap_disconnect(p_central)
            connection_state = DISCONNECTED
            do_scan = True
            last_reconnect_attempt = 0
        
        elif command == "TEST_LED":
            print("Testing LED sequence...")
            flash_led(255, 0, 0, 500)    # Red
            flash_led(0, 255, 0, 500)    # Green
            flash_led(0, 0, 255, 500)    # Blue
            update_led_status()           # Restore current state
        
        elif command == "RESET":
            print("Restarting ESP32...")
            machine.reset()
        
        elif command == "HELP":
            print("Available commands:")
            print("  STATUS - Show device status")
            print("  RECONNECT - Force reconnection")
            print("  TEST_LED - Test RGB LED colors")
            print("  RESET - Restart ESP32")
            print("  HELP - Show this help")

def main():
    """Main function"""
    global last_heartbeat, last_reconnect_attempt
    
    print("ESP32 Tally Light Client v3.0 MicroPython")
    print("Camera ID: {}".format(CAMERA_ID))
    print("Device Name: {}".format(DEVICE_NAME))
    
    # Initialize BLE
    initialize_ble()
    
    # Initialize timers
    last_heartbeat = time.ticks_ms()
    last_reconnect_attempt = time.ticks_ms()
    last_blink_time = time.ticks_ms()
    
    # Start with LED test
    print("Testing LEDs...")
    flash_led(255, 0, 0, 200)    # Red
    flash_led(0, 255, 0, 200)    # Green
    flash_led(0, 0, 255, 200)    # Blue
    clear_led()
    
    print("Starting tally light client...")
    
    # Main loop
    while True:
        # Handle BLE events
        _ble.irq(bt_irq)
        
        # Handle connection state machine
        handle_connection()
        
        # Update LED status
        if connection_state == CONNECTED:
            update_led_status()
        else:
            update_connection_led()
        
        # Handle serial commands
        handle_serial_commands()
        
        # Small delay
        time.sleep_ms(10)

if __name__ == "__main__":
    main() 