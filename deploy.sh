#!/bin/bash

# ESP32 ATEM Tally System - Deployment Script
# This script automates the deployment of server and client to ESP32 devices

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if port is available
check_port() {
    local port=$1
    if [ -e "$port" ]; then
        return 0
    else
        return 1
    fi
}

# Function to deploy server
deploy_server() {
    local port=$1
    print_status "Deploying server to $port..."
    
    if ! check_port "$port"; then
        print_error "Port $port not found. Please check your connection."
        return 1
    fi
    
    # Upload server files
    print_status "Uploading server files..."
    ampy --port "$port" put server/main.py
    ampy --port "$port" put server/boot.py
    ampy --port "$port" put server/requirements.txt
    
    print_success "Server files uploaded successfully!"
    
    # List files to verify
    print_status "Verifying files on server..."
    ampy --port "$port" ls
    
    print_success "Server deployment completed!"
    print_warning "Remember to configure ATEM_IP and ATEM_PORT in main.py"
}

# Function to deploy client
deploy_client() {
    local port=$1
    local camera_id=$2
    print_status "Deploying client (Camera $camera_id) to $port..."
    
    if ! check_port "$port"; then
        print_error "Port $port not found. Please check your connection."
        return 1
    fi
    
    # Upload client file
    print_status "Uploading client file..."
    ampy --port "$port" put client/main.py
    
    print_success "Client files uploaded successfully!"
    
    # List files to verify
    print_status "Verifying files on client..."
    ampy --port "$port" ls
    
    print_success "Client deployment completed!"
    print_warning "Remember to configure CAMERA_ID = $camera_id in main.py"
}

# Function to reset ESP32
reset_esp32() {
    local port=$1
    print_status "Resetting ESP32 on $port..."
    ampy --port "$port" reset
    print_success "ESP32 reset completed!"
}

# Function to show usage
show_usage() {
    echo "ESP32 ATEM Tally System - Deployment Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  server <port>                    Deploy server to specified port"
    echo "  client <port> <camera_id>        Deploy client to specified port with camera ID"
    echo "  all <server_port> <client_ports> Deploy server and all clients"
    echo "  reset <port>                     Reset ESP32 on specified port"
    echo "  check <port>                     Check files on ESP32"
    echo "  help                             Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 server /dev/ttyUSB0"
    echo "  $0 client /dev/ttyUSB1 1"
    echo "  $0 all /dev/ttyUSB0 /dev/ttyUSB1,/dev/ttyUSB2,/dev/ttyUSB3,/dev/ttyUSB4"
    echo "  $0 reset /dev/ttyUSB0"
    echo "  $0 check /dev/ttyUSB1"
    echo ""
    echo "Port examples:"
    echo "  Linux: /dev/ttyUSB0, /dev/ttyUSB1"
    echo "  macOS: /dev/tty.usbserial-*, /dev/tty.usbmodem*"
    echo "  Windows: COM3, COM4"
}

# Function to check dependencies
check_dependencies() {
    print_status "Checking dependencies..."
    
    if ! command_exists ampy; then
        print_error "ampy not found. Please install it with: pip install adafruit-ampy"
        exit 1
    fi
    
    if ! command_exists esptool.py; then
        print_error "esptool.py not found. Please install it with: pip install esptool"
        exit 1
    fi
    
    print_success "All dependencies found!"
}

# Function to deploy all (server + clients)
deploy_all() {
    local server_port=$1
    local client_ports=$2
    
    print_status "Deploying complete system..."
    
    # Deploy server
    deploy_server "$server_port"
    
    # Parse client ports
    IFS=',' read -ra PORTS <<< "$client_ports"
    local camera_id=1
    
    # Deploy each client
    for port in "${PORTS[@]}"; do
        port=$(echo "$port" | xargs)  # Remove whitespace
        if [ -n "$port" ]; then
            deploy_client "$port" "$camera_id"
            ((camera_id++))
        fi
    done
    
    print_success "Complete system deployment finished!"
    print_warning "Remember to configure each device with appropriate settings"
}

# Function to check files on ESP32
check_files() {
    local port=$1
    print_status "Checking files on $port..."
    
    if ! check_port "$port"; then
        print_error "Port $port not found. Please check your connection."
        return 1
    fi
    
    ampy --port "$port" ls
}

# Main script logic
main() {
    # Check dependencies
    check_dependencies
    
    # Parse command line arguments
    case "$1" in
        "server")
            if [ -z "$2" ]; then
                print_error "Please specify a port for server deployment"
                show_usage
                exit 1
            fi
            deploy_server "$2"
            ;;
        "client")
            if [ -z "$2" ] || [ -z "$3" ]; then
                print_error "Please specify port and camera ID for client deployment"
                show_usage
                exit 1
            fi
            deploy_client "$2" "$3"
            ;;
        "all")
            if [ -z "$2" ] || [ -z "$3" ]; then
                print_error "Please specify server port and client ports for complete deployment"
                show_usage
                exit 1
            fi
            deploy_all "$2" "$3"
            ;;
        "reset")
            if [ -z "$2" ]; then
                print_error "Please specify a port for reset"
                show_usage
                exit 1
            fi
            reset_esp32 "$2"
            ;;
        "check")
            if [ -z "$2" ]; then
                print_error "Please specify a port to check"
                show_usage
                exit 1
            fi
            check_files "$2"
            ;;
        "help"|"-h"|"--help")
            show_usage
            ;;
        *)
            print_error "Unknown command: $1"
            show_usage
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@" 