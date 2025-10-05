# Cryptocurrency Binaries Directory

This directory contains the local binaries for Litecoin, Dogecoin, and Meowcoin that will be used in the Docker containers.

⚠️ **CRITICAL**: Only **Linux x86_64 ELF binaries** work with Docker containers! Do NOT use Windows .exe or macOS binaries.

## Directory Structure:

```
binaries/
├── litecoin/
│   ├── litecoind      # Litecoin daemon
│   ├── litecoin-cli   # Litecoin CLI
│   └── README.md
├── dogecoin/
│   ├── dogecoind      # Dogecoin daemon
│   ├── dogecoin-cli   # Dogecoin CLI
│   └── README.md
├── meowcoin/
│   ├── meowcoind      # Meowcoin daemon
│   ├── meowcoin-cli   # Meowcoin CLI
│   └── README.md
└── README.md          # This file
```

## Setup Instructions:

1. **Copy Litecoin binaries** (Linux x86_64 ELF format) into `litecoin/` directory:

   - `litecoind`
   - `litecoin-cli`

2. **Copy Dogecoin binaries** (Linux x86_64 ELF format) into `dogecoin/` directory:

   - `dogecoind`
   - `dogecoin-cli`

3. **Copy Meowcoin binaries** (Linux x86_64 ELF format) into `meowcoin/` directory:

   - `meowcoind`
   - `meowcoin-cli`

4. **Build the Docker images**:

   ```bash
   docker compose build litecoin dogecoin meowcoin
   ```

5. **Start the services**:
   ```bash
   docker compose up -d
   ```

## Binary Requirements:

**Platform**: Linux x86_64 ELF executables ONLY

### Litecoin:

- **Format**: Linux x86_64 ELF executable
- **Compatibility**: Ubuntu 24.04 Linux (glibc 2.39+)
- **Dependencies**: Statically linked or with required dependencies included
- **Permissions**: Executable permissions (set automatically by Docker)

### Dogecoin:

- **Format**: Linux x86_64 ELF executable
- **Compatibility**: Ubuntu 24.04 Linux (glibc 2.39+)
- **Features**: AuxPoW support enabled (merged mining with Litecoin)
- **Permissions**: Executable permissions (set automatically by Docker)

### Meowcoin:

- **Format**: Linux x86_64 ELF executable
- **Compatibility**: Ubuntu 24.04 Linux (glibc 2.39+)
- **Features**: AuxPoW support enabled (merged mining with Litecoin)
- **Permissions**: Executable permissions (set automatically by Docker)

## Troubleshooting:

### Missing binaries:

```bash
# Check if files exist
ls -la binaries/litecoin/
ls -la binaries/dogecoin/
ls -la binaries/meowcoin/

# Build specific service
docker compose build litecoin
docker compose build dogecoin
docker compose build meowcoin
```

### Permission issues:

The Dockerfile automatically sets execute permissions, but if you're having issues:

```bash
chmod +x binaries/litecoin/*
chmod +x binaries/dogecoin/*
chmod +x binaries/meowcoin/*
```

### Architecture mismatch:

Ensure your binaries are compiled for Linux x86_64:

```bash
file binaries/litecoin/litecoind
file binaries/dogecoin/dogecoind
file binaries/meowcoin/meowcoind
```

**Expected output:**

```
binaries/litecoin/litecoind: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0
binaries/dogecoin/dogecoind: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0
binaries/meowcoin/meowcoind: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0
```

❌ **Wrong formats (will cause container failures):**

- Windows: `PE32+ executable (console) x86-64, for MS Windows`
- macOS: `Mach-O 64-bit executable x86_64`
