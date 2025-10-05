#!/bin/bash
# Health check for Litecoin node

# Try to get blockchain info
litecoin-cli -datadir=/home/litecoin/.litecoin getblockchaininfo > /dev/null 2>&1

if [ $? -eq 0 ]; then
    exit 0
else
    exit 1
fi
