# Quick Start Guide - Litecoin/Dogecoin/Meowcoin Mining

This guide will get you mining LTC + DOGE + MEWC in under 10 minutes.

## Prerequisites

- Docker and Docker Compose installed
- At least 100GB free disk space (for blockchain data)
- Litecoin, Dogecoin, and Meowcoin wallet addresses

## Step 1: Get Blockchain Binaries

Download the latest Linux x86_64 binaries:

### Litecoin

```bash
cd binaries/litecoin/
# Download from https://download.litecoin.org/litecoin-core/
# Extract litecoind and litecoin-cli
chmod +x litecoind litecoin-cli
```

### Dogecoin

```bash
cd binaries/dogecoin/
# Download from https://github.com/dogecoin/dogecoin/releases
# Extract dogecoind and dogecoin-cli
chmod +x dogecoind dogecoin-cli
```

### Meowcoin

```bash
cd binaries/meowcoin/
# Download Meowcoin binaries
# Extract meowcoind and meowcoin-cli
chmod +x meowcoind meowcoin-cli
```

## Step 2: Create Environment File

```bash
# Copy the example
cp .env.example .env

# Edit the file
nano .env  # or use your favorite editor
```

**Minimum required settings:**

```ini
# Litecoin RPC
LTC_RPC_USER=ltcuser
LTC_RPC_PASS=your_secure_password_here

# Dogecoin RPC
DOGE_RPC_USER=dogeuser
DOGE_RPC_PASS=your_secure_password_here
DOGE_WALLET_ADDRESS=your_dogecoin_address_here

# Meowcoin RPC
MEWC_RPC_USER=mewcuser
MEWC_RPC_PASS=your_secure_password_here
MEWC_WALLET_ADDRESS=your_meowcoin_address_here

# Stratum Port
STRATUM_PORT=54321

# Enable ZMQ for instant block updates
ENABLE_ZMQ=true
```

**Important:** Replace the passwords and wallet addresses!

## Step 3: Start the Services

```bash
# Start all services
docker-compose up -d

# Watch the logs
docker-compose logs -f stratum-proxy
```

## Step 4: Wait for Blockchain Sync

This is the longest part. Check sync status:

```bash
# Check Litecoin
docker exec litecoin-node litecoin-cli getblockchaininfo | grep blocks

# Check Dogecoin
docker exec dogecoin-node dogecoin-cli getblockchaininfo | grep blocks

# Check Meowcoin
docker exec meowcoin-node meowcoin-cli getblockchaininfo | grep blocks
```

**Tip:** You can start mining before full sync, but rewards won't be received until sync completes.

## Step 5: Connect Your Miner

Configure your scrypt miner (e.g., cpuminer, cgminer, BFGMiner):

```bash
# Example with cpuminer
cpuminer -a scrypt \
  -o stratum+tcp://localhost:54321 \
  -u YOUR_LITECOIN_ADDRESS \
  -p x
```

**Parameters:**

- `-a scrypt` - Use scrypt algorithm
- `-o` - Stratum server URL
- `-u` - Your Litecoin wallet address (username)
- `-p` - Password (can be anything, typically "x")

### Popular Scrypt Miners

**CPU Mining:**

- cpuminer-multi: https://github.com/tpruvot/cpuminer-multi

**GPU Mining:**

- cgminer: https://github.com/ckolivas/cgminer
- BFGMiner: http://bfgminer.org/

**ASIC Mining:**

- Most Litecoin ASICs work with standard stratum

## Step 6: Monitor Your Mining

### Check Proxy Logs

```bash
docker-compose logs -f stratum-proxy
```

Look for:

- `New LTC block` - Litecoin updates
- `New DOGE block` - Dogecoin updates
- `New MEWC block` - Meowcoin updates
- Share submissions
- Block finds

### Check Node Status

```bash
# Litecoin blocks
docker exec litecoin-node litecoin-cli getblockcount

# Dogecoin blocks
docker exec dogecoin-node dogecoin-cli getblockcount

# Meowcoin blocks
docker exec meowcoin-node meowcoin-cli getblockcount
```

### Check Balances

```bash
# Litecoin balance (if mining to LTC node)
docker exec litecoin-node litecoin-cli getbalance

# Note: DOGE and MEWC balances go to your specified wallet addresses
```

## Optional: Enable Web Dashboard

Edit `.env`:

```ini
ENABLE_DASHBOARD=true
DASHBOARD_PORT=8080
ENABLE_DATABASE=true
```

Restart services:

```bash
docker-compose restart stratum-proxy
```

Access dashboard at: `http://localhost:8080`

## Optional: Enable Notifications

### Discord

1. Create a Discord webhook
2. Add to `.env`:

```ini
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
```

### Telegram

1. Create a Telegram bot with @BotFather
2. Get your chat ID
3. Add to `.env`:

```ini
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

Restart proxy:

```bash
docker-compose restart stratum-proxy
```

## Troubleshooting

### Nodes Won't Start

```bash
# Check logs
docker-compose logs litecoin
docker-compose logs dogecoin
docker-compose logs meowcoin

# Check if ports are in use
netstat -tulpn | grep -E '9332|22555|8766'
```

### Miner Can't Connect

```bash
# Check proxy is running
docker ps | grep proxy

# Check port is accessible
telnet localhost 54321

# Check firewall
sudo ufw status
```

### No Shares Submitting

```bash
# Check miner is using scrypt algorithm
# Check wallet address is valid Litecoin address
# Check proxy logs for errors
docker-compose logs stratum-proxy
```

### Out of Disk Space

```bash
# Check blockchain data sizes
du -sh /var/lib/docker/volumes/ltc-auxpow-stratum-proxy_*

# Consider pruning (in node .conf files):
# prune=550  # Keep only last 550MB of blocks
```

## Mining Only LTC (Without Merged Mining)

If you only want to mine Litecoin:

1. Leave `DOGE_WALLET_ADDRESS` and `MEWC_WALLET_ADDRESS` blank in `.env`
2. Comment out or remove dogecoin and meowcoin services from `docker-compose.yml`
3. Start only litecoin and proxy:

```bash
docker-compose up -d litecoin stratum-proxy
```

## Stopping the Services

```bash
# Stop all services
docker-compose down

# Stop and remove all data (WARNING: deletes blockchain data!)
docker-compose down -v
```

## Updating

```bash
# Pull latest changes
git pull

# Rebuild containers
docker-compose build --no-cache

# Restart services
docker-compose up -d
```

## Performance Tips

1. **Use SSD** for blockchain data
2. **Enable ZMQ** for instant block notifications
3. **Adjust share difficulty** via `SHARE_DIFFICULTY_DIVISOR`
4. **Monitor CPU/memory** usage with `docker stats`
5. **Use dedicated hardware** for nodes if possible

## Security Tips

1. **Use strong RPC passwords** (20+ characters)
2. **Firewall rules** - only expose stratum port (54321)
3. **Regular backups** of wallet.dat files
4. **Keep binaries updated** to latest versions
5. **Monitor logs** for suspicious activity

## Getting Help

1. **Check logs:** `docker-compose logs`
2. **Read CONVERSION.md** for detailed changes
3. **Check official coin documentation**
4. **Open GitHub issue** for proxy-specific problems

## Mining Profitability

- Use mining calculators for LTC, DOGE, MEWC
- Consider electricity costs
- Monitor network difficulty
- Merged mining provides multiple revenue streams

Happy Mining! 🚀
