#!/bin/bash
set -e

CONFIG_FILE="/home/dogecoin/.dogecoin/dogecoin.conf"

# Generate dogecoin.conf from environment variables
echo "Generating dogecoin.conf..."
cat > "$CONFIG_FILE" << EOF
# Network
server=1
daemon=0
listen=1
port=${DOGE_P2P_PORT:-22556}

# RPC
rpcuser=${DOGE_RPC_USER}
rpcpassword=${DOGE_RPC_PASS}
rpcport=${DOGE_RPC_PORT:-22555}
rpcallowip=0.0.0.0/0
rpcbind=0.0.0.0

# AuxPoW support (Dogecoin supports merged mining)
auxpow=1

# ZMQ
zmqpubhashblock=tcp://0.0.0.0:${DOGE_ZMQ_PORT:-28332}
zmqpubrawblock=tcp://0.0.0.0:${DOGE_ZMQ_RAW_PORT:-28333}

# Logging
debug=0
printtoconsole=1

# Performance
maxconnections=125

# Pruning configuration (0 = disabled/full node, >550 = prune to specified MB)
prune=${DOGE_PRUNE:-0}
EOF

# Ensure proper ownership
chown -R dogecoin:dogecoin /home/dogecoin/.dogecoin

echo "Starting Dogecoin daemon..."
exec su dogecoin -c "dogecoind $*"