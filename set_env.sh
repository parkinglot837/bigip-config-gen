#!/bin/bash
# Interactive environment variable setup for BIG-IP configuration session
# MUST BE SOURCED into the current shell session:
#   source set_env.sh

if [ "${BASH_SOURCE[0]}" -eq "${0}" ] 2>/dev/null; then
    echo "Error: This script must be sourced into your current shell session."
    echo "Run: source set_env.sh"
    exit 1
fi

echo "=== Set Temporary BIG-IP Credentials (Session RAM Only) ==="
read -p "BIG-IP Host / IP address: " _host
read -p "BIG-IP Username [admin]: " _user
_user=${_user:-admin}
read -s -p "BIG-IP Password: " _pass
echo ""

if [ -z "$_host" ]; then
    echo "Error: Host address cannot be empty."
else
    export BIGIP_HOST="$_host"
    export BIGIP_USER="$_user"
    export BIGIP_PASS="$_pass"

    echo "✓ Success! Environment variables set for active terminal session:"
    echo "  - BIGIP_HOST = $BIGIP_HOST"
    echo "  - BIGIP_USER = $BIGIP_USER"
    echo "  - BIGIP_PASS = ********"
    echo "These variables exist only in memory and will NOT persist after terminal restart."
fi

# Clean up local prompt variables
unset _host _user _pass
