#!/bin/bash
# Health check for Meowcoin node

# Try to get blockchain info
meowcoin-cli -datadir=/home/meowcoin/.meowcoin getblockchaininfo > /dev/null 2>&1

if [ $? -eq 0 ]; then
    exit 0
else
    exit 1
fi
