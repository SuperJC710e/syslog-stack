# Syslog Server

RFC 3164/5424 compliant syslog receiver that accepts messages over UDP and TCP.

## Features

- Dual protocol support (UDP & TCP on port 514)
- Automatic parsing of syslog priority, facility, and severity
- JSON Lines output format
- Structured logging
- Non-root execution
- Health check support

## Usage

### Docker (Recommended)

```bash
docker build -t syslog-server .
docker run -d -p 514:514/udp -p 514:514/tcp -v syslog-data:/app/logs syslog-server
```

### Python

```bash
python syslog_server.py --port 514 --host 0.0.0.0
```

## Output Format

Logs are written to `/app/logs/syslog.jsonl` in JSON Lines format:

```json
{
  "timestamp": "2026-01-02T12:34:56.789012",
  "source": "192.168.1.100",
  "protocol": "UDP",
  "facility": "local0",
  "severity": "INFO",
  "priority": 134,
  "message": "Application started",
  "raw": "<134>Application started"
}
```

## Requirements

- Python 3.11+
- No external dependencies (stdlib only)
