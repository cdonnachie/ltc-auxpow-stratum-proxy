#!/bin/bash
set -e

CONFIG_FILE="/home/meowcoin/.meowcoin/meowcoin.conf"

# Generate meowcoin.conf from environment variables
echo "Generating meowcoin.conf..."
cat > "$CONFIG_FILE" << EOF
# Network
server=1
daemon=0
listen=1
port=${MEWC_P2P_PORT:-8767}

# RPC
rpcuser=${MEWC_RPC_USER}
rpcpassword=${MEWC_RPC_PASS}
rpcport=${MEWC_RPC_PORT:-8766}
rpcallowip=0.0.0.0/0
rpcbind=0.0.0.0

# AuxPoW support (Meowcoin supports merged mining)
auxpow=1

# ZMQ
zmqpubhashblock=tcp://0.0.0.0:${MEWC_ZMQ_PORT:-28332}
zmqpubrawblock=tcp://0.0.0.0:${MEWC_ZMQ_RAW_PORT:-28333}

# Logging
debug=0
printtoconsole=1

# Performance
maxconnections=125
EOF

# Ensure proper ownership
chown -R meowcoin:meowcoin /home/meowcoin/.meowcoin

echo "Starting Meowcoin daemon..."
exec su meowcoin -c "meowcoind $*"