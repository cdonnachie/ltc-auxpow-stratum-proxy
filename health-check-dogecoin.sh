#!/bin/bash
# Health check for Dogecoin node

# Try to get blockchain info
dogecoin-cli -datadir=/home/dogecoin/.dogecoin getblockchaininfo > /dev/null 2>&1

if [ $? -eq 0 ]; then
    exit 0
else
    exit 1
fi
