# BIG-IP Bulk Configuration Generator & Provisioner

A lightweight command-line Python toolset for generating, provisioning, and deleting bulk Virtual Servers, Pools, and Nodes on F5 BIG-IP via iControl REST API. Designed for stress-testing and load-testing monitoring and logging integrations connected to BIG-IP.

---

## Toolset Overview

The toolset consists of two standalone scripts:

1. **`generate_config.py`**: Takes a name prefix and count to generate a structured configuration artifact (`JSON` file) containing incremented Virtual Servers, Pools, and Nodes with mandatory fields.
2. **`configure_bigip.py`**: Ingests the generated artifact `JSON` file and applies the configuration to a target BIG-IP via iControl REST API. Supports both **provisioning** (`--action create`) and **teardown** (`--action delete`).

---

## Installation & Requirements

Run directly on any Linux server with Python 3.8+ and access to the BIG-IP management interface.

```bash
# 1. Clone or navigate to the project directory
cd bigip-config-gen

# 2. Create and activate a Python 3 virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install required dependencies inside the virtual environment
pip install -r requirements.txt
```

---

## Quick Start Guide

### Step 1: Generate Configuration Artifact (`generate_config.py`)

Generate a configuration artifact for 1000 Virtual Servers named `vs_test01_0001` to `vs_test01_1000`:

```bash
./generate_config.py -n test01 -c 1000
```

#### Command Options (`generate_config.py`):
| Option | Short | Description | Default |
|---|---|---|---|
| `--name` | `-n` | **(Required)** Base prefix name (e.g. `test01`) | — |
| `--num` | `-c` | Number of Virtual Servers to generate | `10` |
| `--vs-base-ip` | | Starting Virtual Server IP address | `10.1.10.50` |
| `--node-base-ip` | | Starting Node IP address | `10.1.20.50` |
| `--nodes-per-pool` | | Number of node members per pool | `2` |
| `--vs-port` | | Virtual Server destination port | `80` |
| `--node-port` | | Pool member destination port | `80` |
| `--partition` | | BIG-IP partition | `Common` |
| `--output` | `-o` | Output file path | `bigip_config_<name>.json` |

#### Output Example:
- **VS Names**: `vs_test01_0001` ... `vs_test01_1000` (VIPs: `10.1.10.50` $\rightarrow$ `10.1.14.25`)
- **Pool Names**: `pool_test01_0001` ... `pool_test01_1000`
- **Node Names**: `node_test01_0001` ... `node_test01_2000` (Node IPs: `10.1.20.50` $\rightarrow$ `10.1.28.1`)
- **Profiles**: Built-in HTTP profile (`http` & `tcp`)
- **SNAT**: `automap`
- **Health Check**: None

---

## Setting Credentials Once Per Session (Non-Persistent)

To avoid typing the BIG-IP target IP, username, and password every time, you can set them in your active terminal session memory using `set_env.sh`.

```bash
source set_env.sh
```

This will interactively prompt you for:
- **BIG-IP Host / IP address** (`BIGIP_HOST`)
- **Username** (`BIGIP_USER`)
- **Password** (`BIGIP_PASS`)

> [!NOTE]
> **Security & Memory Isolation**: These variables live strictly in your active terminal session's memory (RAM). As soon as you close the terminal window or restart the OS, the variables disappear completely.

Alternatively, you can manually export them in your active terminal:
```bash
export BIGIP_HOST="192.168.1.245"
export BIGIP_USER="admin"
export BIGIP_PASS="mysecretpassword"
```

---

### Step 2: Provision Configuration on BIG-IP (`configure_bigip.py`)

If environment variables are set, simply run:
```bash
./configure_bigip.py -f bigip_config_test01.json -k
```

Or pass them explicitly as CLI flags:
```bash
./configure_bigip.py -f bigip_config_test01.json -b 192.168.1.245 -u admin -k
```

#### Command Options (`configure_bigip.py`):
| Option | Short | Description | Default |
|---|---|---|---|
| `--config-file` | `-f` | **(Required)** Path to configuration JSON artifact | — |
| `--host` | `-b` | **(Required)** BIG-IP management IP or hostname | — |
| `--username` | `-u` | BIG-IP management admin username | `admin` |
| `--password` | `-p` | BIG-IP admin password (prompts if omitted) | — |
| `--insecure` | `-k` | Disable SSL certificate verification | `False` |
| `--action` | `-a` | Action to perform: `create` or `delete` | `create` |
| `--workers` | `-w` | Number of parallel worker threads | `10` |
| `--delay` | | Delay in seconds between API requests | `0.0` |

---

### Step 3: Tear Down / Delete Configuration (`configure_bigip.py`)

To remove all generated test objects from the BIG-IP, pass the exact same artifact file with `--action delete`:

```bash
./configure_bigip.py -f bigip_config_test01.json -b 192.168.1.245 -u admin -k -a delete
```

#### Deletion Execution Order:
1. Deletes Virtual Servers (`vs_test01_*`)
2. Deletes Pools (`pool_test01_*`)
3. Deletes Nodes (`node_test01_*`)

This reverse dependency order guarantees zero orphaned objects left on your BIG-IP system.
