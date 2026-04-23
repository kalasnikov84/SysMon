# SysMon - Server Monitoring System

Real-time server monitoring with CPU, RAM, and disk metrics collection, alerting via Telegram, and a modern web interface.

## Features

- **Metrics Collection**: CPU, RAM, Disk usage via psutil
- **SQLite Storage**: Historical data persistence
- **FastAPI Web Interface**: Modern UI with htmx for live updates
- **Telegram Alerts**: Configurable threshold alerts
- **en/ru Localization**: English and Russian support
- **Flexible Deployment**: Docker or systemd services

## Quick Start

### Option 1: Docker

```bash
# Build and run
docker-compose up -d

# With Telegram notifications
TELEGRAM_BOT_TOKEN=your_token TELEGRAM_CHAT_ID=your_chat docker-compose up -d
```

### Option 2: Native Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Run collector (background)
python -m src.collector &

# Run web server
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### Option 3: Systemd (Linux)

```bash
# Create user and directories
sudo useradd -r sysmon
sudo mkdir -p /opt/sysmon
sudo chown sysmon:sysmon /opt/sysmon

# Copy files
sudo cp -r . /opt/sysmon/
sudo pip install -r /opt/sysmon/requirements.txt -t /opt/sysmon/lib

# Install services
sudo cp sysmon-api.service /etc/systemd/system/
sudo cp sysmon-collector.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable sysmon-api sysmon-collector
sudo systemctl start sysmon-api sysmon-collector
```

## Configuration

Environment variables (prefix `SYSMON_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_PATH` | `sysmon.db` | SQLite database path |
| `COLLECTION_INTERVAL` | `10` | Collection interval (seconds) |
| `CPU_THRESHOLD` | `80` | CPU alert threshold (%) |
| `RAM_THRESHOLD` | `85` | RAM alert threshold (%) |
| `DISK_THRESHOLD` | `90` | Disk alert threshold (%) |
| `LANGUAGE` | `en` | Language (en/ru) |
| `TELEGRAM_BOT_TOKEN` | - | Telegram bot token |
| `TELEGRAM_CHAT_ID` | - | Telegram chat ID |
| `HOST` | `0.0.0.0` | API host |
| `PORT` | `8000` | API port |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web interface |
| `/api/metrics/latest` | GET | Current metrics |
| `/api/metrics/history` | GET | Metrics history |
| `/api/alerts` | GET | Alert history |
| `/api/settings` | GET/POST | Configuration |
| `/api/status` | GET | System status |
| `/api/lang/{lang}` | POST | Switch language |

## Screenshots

The web interface displays:
- Real-time CPU, RAM, Disk metrics with progress bars
- Alert history with timestamps
- Metrics history table
- Settings modal for configuration

## Tech Stack

- **FastAPI** - Web framework
- **psutil** - System metrics
- **aiosqlite** - Async SQLite
- **htmx** - Dynamic HTML updates
- **Jinja2** - Templating

## License

MIT