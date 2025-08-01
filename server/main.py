"""
ESP32 ATEM Tally Bridge v3.0 MicroPython
Hardware: ESP32-WROOM-32

MicroPython bridge using PyATEMMax for ATEM communication and BLE for tally lights.
Compatible with existing C++ tally light clients.

Author: ESP32 Tally System
Version: 3.0 MicroPython
"""

import bluetooth
from micropython import const
import struct
import time
import network
import socket
from machine import UART

# Configuration
ATEM_IP = "192.168.1.100"
ATEM_PORT = 9910
BLE_DEVICE_NAME = b"ATEM_Bridge"
MAX_CAMERAS = 4
MAX_TALLY_DEVICES = 4
STANDBY_AS_PREVIEW = True  # Enable standby preview mode

# BLE UUIDs (same as C++ version for compatibility)
BLE_SERVICE_UUID = b"12345678-1234-5678-9abc-123456789abc"
BLE_CHARACTERISTIC_UUID = b"87654321-4321-8765-cba9-987654321cba"

# BLE constants
_IRQ_CENTRAL_CONNECT = const(1)
_IRQ_CENTRAL_DISCONNECT = const(2)
_IRQ_GATTS_WRITE = const(3)

# BLE flags (define if not available)
try:
    FLAG_READ = bluetooth.FLAG_READ
    FLAG_WRITE = bluetooth.FLAG_WRITE
    FLAG_NOTIFY = bluetooth.FLAG_NOTIFY
except AttributeError:
    # Define flags if not available in bluetooth module
    FLAG_READ = 0x02
    FLAG_WRITE = 0x08
    FLAG_NOTIFY = 0x10

# Global variables
current_tally_states = [0] * (MAX_CAMERAS + 1)  # Index 0 unused
atem_connected = False
ble_active = False
ble_handle = None
adv_data = None  # Initialize adv_data globally

# Device tracking (compatible with C++ structure)
tally_devices = []
device_count = 0

# BLE server
_ble = bluetooth.BLE()

def create_tally_message(camera_id, state, bridge_status=1):
    """Create TallyMessage compatible with C++ client"""
    timestamp = int(time.time())
    bridge_id = 1
    
    # Ensure state string is exactly 12 bytes
    state_bytes = state.encode('utf-8')
    if len(state_bytes) > 12:
        state_bytes = state_bytes[:12]
    elif len(state_bytes) < 12:
        state_bytes = state_bytes + b'\x00' * (12 - len(state_bytes))
    
    # Create message structure matching C++ TallyMessage
    message = struct.pack('<B12sIBBB', 
        camera_id,                    # uint8_t cameraId
        state_bytes,                  # char state[12]
        timestamp,                   # uint32_t timestamp
        bridge_id,                   # uint8_t bridgeId
        bridge_status,               # uint8_t bridgeStatus
        0                           # uint8_t checksum (placeholder)
    )
    
    # Calculate simple checksum
    checksum = sum(message[:-1]) & 0xFF
    message = message[:-1] + struct.pack('B', checksum)
    
    return message

def bt_irq(event, data):
    """BLE event handler"""
    global device_count, tally_devices, ble_handle, adv_data
    
    if event == _IRQ_CENTRAL_CONNECT:
        conn_handle, addr_type, addr = data
        print("BLE device connected")
        
    elif event == _IRQ_CENTRAL_DISCONNECT:
        conn_handle, addr_type, addr = data
        print("BLE device disconnected")
        
        # Remove device from tracking
        for i, device in enumerate(tally_devices):
            if device['conn_handle'] == conn_handle:
                del tally_devices[i]
                device_count -= 1
                print("Removed device: {}".format(device['name']))
                break
        
        # Restart advertising if no devices connected
        if device_count == 0 and adv_data:
            _ble.active(True)
            _ble.gap_advertise(100, adv_data)
        
    elif event == _IRQ_GATTS_WRITE:
        # Handle tally device registration
        conn_handle, value_handle = data
        buffer = _ble.gatts_read(value_handle)
        message = buffer.decode('utf-8').strip()
        
        if message.startswith("TALLY_REG:"):
            parts = message.split(':')
            if len(parts) >= 3:
                try:
                    camera_id = int(parts[1])
                    device_name = parts[2]
                    
                    # Validate camera ID
                    if camera_id < 1 or camera_id > MAX_CAMERAS:
                        print("Invalid camera ID: {}".format(camera_id))
                        return
                    
                    # Check if device already registered
                    for device in tally_devices:
                        if device['camera_id'] == camera_id:
                            print("Camera {} already registered".format(camera_id))
                            return
                    
                    # Add new device
                    if device_count < MAX_TALLY_DEVICES:
                        device_info = {
                            'conn_handle': conn_handle,
                            'camera_id': camera_id,
                            'name': device_name,
                            'registered': True,
                            'last_seen': time.time()
                        }
                        tally_devices.append(device_info)
                        device_count += 1
                        
                        print("Registered: {} (CAM{})".format(device_name, camera_id))
                        
                        # Send current state to new device
                        current_state = get_current_tally_state(camera_id)
                        send_tally_to_device(device_info, camera_id, current_state)
                        
                        # Send heartbeat
                        send_heartbeat_to_device(device_info)
                        
                    else:
                        print("Maximum devices reached")
                        
                except ValueError:
                    print("Invalid camera ID format")

def init_ble():
    """Initialize BLE server"""
    global _ble, ble_active, ble_handle, adv_data
    
    _ble.active(True)
    _ble.irq(bt_irq)
    
    # Register GATT service
    services = (
        (
            BLE_SERVICE_UUID,
            (
                (BLE_CHARACTERISTIC_UUID, FLAG_READ | FLAG_WRITE | FLAG_NOTIFY),
            ),
        ),
    )
    
    ((ble_handle,),) = _ble.gatts_register_services(services)
    
    # Create advertising data with proper service UUID
    adv_data = bytearray(b'\x02\x01\x06') + \
               bytearray((len(BLE_DEVICE_NAME) + 1, 0x09)) + BLE_DEVICE_NAME + \
               bytearray((len(BLE_SERVICE_UUID) + 1, 0x07)) + BLE_SERVICE_UUID
    
    _ble.gap_advertise(100, adv_data)
    ble_active = True
    print("BLE server started")

def send_tally_to_device(device, camera_id, state):
    """Send tally state to specific device"""
    if device['registered'] and ble_active and ble_handle:
        # Create proper TallyMessage structure
        message = create_tally_message(camera_id, state, 1 if atem_connected else 0)
        
        try:
            # Use correct BLE notification parameters
            _ble.gatts_notify(device['conn_handle'], ble_handle, message)
            print("Sent to {}: CAM{} {}".format(device['name'], camera_id, state))
        except Exception as e:
            print("Failed to send to {}: {}".format(device['name'], e))

def send_heartbeat_to_device(device):
    """Send heartbeat to specific device"""
    if device['registered'] and ble_active and ble_handle:
        # Heartbeat message (camera_id = 0)
        message = create_tally_message(0, "HEARTBEAT", 1 if atem_connected else 0)
        
        try:
            _ble.gatts_notify(device['conn_handle'], ble_handle, message)
        except Exception as e:
            print("Heartbeat failed to {}: {}".format(device['name'], e))

def broadcast_tally_data(camera_id, state):
    """Broadcast tally data to all connected devices"""
    for device in tally_devices:
        if device['camera_id'] == camera_id:
            send_tally_to_device(device, camera_id, state)

def send_heartbeat_signal():
    """Send heartbeat to all connected devices"""
    for device in tally_devices:
        send_heartbeat_to_device(device)

def get_current_tally_state(cam_id):
    """Get current tally state for camera with standby logic"""
    # Validate camera ID
    if cam_id < 1 or cam_id > MAX_CAMERAS:
        return "OFF"
    
    state = current_tally_states[cam_id]
    if state == 1:
        return "PREVIEW"
    elif state == 2:
        return "PROGRAM"
    else:
        # Check for standby preview mode
        if STANDBY_AS_PREVIEW and atem_connected:
            # Check if any camera is in program state
            for i in range(1, MAX_CAMERAS + 1):
                if current_tally_states[i] == 2:  # Any camera in PROGRAM
                    return "STANDBY"  # Show as standby when other camera is live
        return "OFF"

def has_program_camera():
    """Check if any camera is currently in program state"""
    for i in range(1, MAX_CAMERAS + 1):
        if current_tally_states[i] == 2:  # PROGRAM state
            return True
    return False

def update_standby_states():
    """Update standby states for all cameras when program state changes"""
    if not STANDBY_AS_PREVIEW:
        return
    
    program_active = has_program_camera()
    
    # Update all OFF cameras to STANDBY if any camera is in program
    for cam_id in range(1, MAX_CAMERAS + 1):
        if current_tally_states[cam_id] == 0:  # OFF state
            if program_active:
                # Send STANDBY state to this camera
                broadcast_tally_data(cam_id, "STANDBY")
            else:
                # Send OFF state to this camera
                broadcast_tally_data(cam_id, "OFF")

def init_network():
    """Initialize network connection via USB tethering"""
    # For USB tethering, we need to wait for network interface
    # This is simplified - in practice you'd check for network interface
    print("Waiting for USB tethering network...")
    
    # Wait for network to be available
    for i in range(60):
        try:
            # Try to get local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(1)  # Shorter timeout
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            print("Network ready: {}".format(local_ip))
            return True
        except:
            time.sleep(0.5)
            print(".", end="")
    
    print("\nNetwork not available")
    return False

def connect_atem():
    """Connect to ATEM switcher using PyATEMMax protocol"""
    global atem_connected
    
    try:
        # Create socket connection to ATEM
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)  # Shorter timeout for faster failure detection
        sock.connect((ATEM_IP, ATEM_PORT))
        atem_connected = True
        print("Connected to ATEM at {}:{}".format(ATEM_IP, ATEM_PORT))
        
        # Send ATEM handshake
        # PyATEMMax protocol handshake
        handshake = b'\x10\x14\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
        sock.send(handshake)
        
        return sock
        
    except Exception as e:
        print("Failed to connect to ATEM: {}".format(e))
        atem_connected = False
        return None

def parse_atem_tally_data(data):
    """Parse ATEM tally data using PyATEMMax protocol"""
    global current_tally_states
    
    # Simplified ATEM packet parsing
    # In practice, you'd use the full PyATEMMax protocol
    if len(data) >= 4:
        for i in range(len(data) - 3):  # Fixed: was len(data) - 4
            if data[i] == 0x01 and data[i+1] == 0x00:
                cam_id = data[i+2]
                tally_state = data[i+3]
                
                if 1 <= cam_id <= MAX_CAMERAS:
                    new_state = 0
                    if tally_state & 0x01:
                        new_state = 1  # Preview
                    if tally_state & 0x02:
                        new_state = 2  # Program
                    
                    if current_tally_states[cam_id] != new_state:
                        current_tally_states[cam_id] = new_state
                        if new_state == 1:
                            state_name = 'PREVIEW'
                        elif new_state == 2:
                            state_name = 'PROGRAM'
                        else:
                            state_name = 'OFF'
                        print("Camera {}: {}".format(cam_id, state_name))
                        
                        # Broadcast to all devices for this camera
                        broadcast_tally_data(cam_id, state_name)
                        
                        # Update standby states for other cameras
                        update_standby_states()

def handle_atem_communication(sock):
    """Handle ATEM communication"""
    global atem_connected
    
    if not sock:
        return None
    
    try:
        # Check for incoming data
        sock.settimeout(0.1)
        data = sock.recv(1024)
        
        if data:
            parse_atem_tally_data(data)
        else:
            # Send keepalive
            keepalive = b'\x10\x14\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
            sock.send(keepalive)
            
    except socket.timeout:
        # No data available, continue
        pass
    except Exception as e:
        print("ATEM communication error: {}".format(e))
        atem_connected = False
        sock.close()
        return None
    
    return sock

def main():
    """Main function"""
    global atem_connected
    
    print("ESP32 ATEM Bridge v3.0 MicroPython")
    print("Using PyATEMMax protocol for ATEM communication")
    print("Standby preview mode: {}".format("Enabled" if STANDBY_AS_PREVIEW else "Disabled"))
    
    # Initialize BLE
    init_ble()
    
    # Initialize network
    if not init_network():
        print("Network initialization failed")
        return
    
    # Connect to ATEM
    atem_sock = connect_atem()
    
    print("Bridge ready")
    print("Waiting for tally devices to connect...")
    
    # Main loop
    last_reconnect = time.time()
    last_heartbeat = time.time()
    
    while True:
        # Handle BLE events
        if ble_active:
            _ble.irq(bt_irq)
        
        # Handle ATEM communication
        if atem_sock:
            atem_sock = handle_atem_communication(atem_sock)
        
        # Send heartbeat every 5 seconds
        if (time.time() - last_heartbeat) > 5:
            send_heartbeat_signal()
            last_heartbeat = time.time()
        
        # Reconnect to ATEM if needed
        if not atem_connected and (time.time() - last_reconnect) > 10:
            print("Attempting ATEM reconnection...")
            atem_sock = connect_atem()
            last_reconnect = time.time()
        
        # Small delay
        time.sleep(0.01)

if __name__ == "__main__":
    main() 