#!/bin/bash
set -e

# Initialize cache if it doesn't exist
if [ ! -d "/var/cache/squid/00" ]; then
    echo "Initializing Squid cache..."
    squid -zN
fi

# Start Squid
echo "Starting Squid..."
exec squid -N
