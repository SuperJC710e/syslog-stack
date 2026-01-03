# Syslog Stack (Python)

A modern, containerized syslog server with a beautiful web interface for viewing and analyzing syslog messages.

> **Note**: This is the **Python-based** syslog stack. For an enterprise-grade alternative using syslog-ng, see the sibling project [syslog-ng-stack](../syslog-ng-stack/)

## Architecture

This project consists of two microservices that work together:

- **syslog-server**: Python-based RFC 3164/5424 compliant syslog receiver with automatic log rotation
- **syslog-viewer**: Web-based viewer with filtering, search, and real-time updates

The services communicate via a shared Docker volume where the server writes logs and the viewer reads them.

## Features

### Syslog Server
- RFC 3164/5424 syslog format support
- UDP and TCP syslog reception
- Automatic priority, facility, and severity parsing
- **Automatic log rotation** (size-based with compression)
- JSON Lines log storage format
- Non-root container execution
- Thread-safe file writing
- Health checks
- Configurable rotation settings (default: 100MB per file, keep 10 files)

### Syslog Viewer
- Modern, dark-themed web interface
- Real-time log updates (2-second refresh)
- Search and filtering by:
  - Text search across all fields
  - Severity level
  - Source IP address
- Color-coded severity levels
- Sortable logs (newest/oldest first)
- Auto-scroll toggle
- Statistics dashboard
- Clear display without losing logs

## Choosing Between Python and syslog-ng

| Feature | Python Stack (this) | [syslog-ng Stack](../syslog-ng-stack/) |
|---------|---------------------|-------------------------------------|
| **Best For** | Small to medium deployments | Enterprise production |
| **Performance** | ~1,000 msg/s | >10,000 msg/s |
| **Setup** | Simple, minimal dependencies | Moderate complexity |
| **Log Rotation** | Built-in Python code | Native logrotate integration |
| **Advanced Features** | Basic filtering | Complex filtering, TLS, databases |
| **Memory Usage** | Low | Very low |
| **Configuration** | Command-line args | Config files |
| **Dependencies** | Python stdlib only | syslog-ng, logrotate, supervisor |

## Quick Start

### Using Docker Compose (Recommended)

1. Clone or download this repository

2. Start the stack:
   ```bash
   docker-compose up -d
   ```

3. Access the web interface:
   ```
   http://localhost:8080
   ```

4. Send test syslog messages:
   ```bash
   # Using logger (Linux/Mac)
   logger -n localhost -P 514 "Test syslog message"

   # Using PowerShell (Windows)
   $udpClient = New-Object System.Net.Sockets.UdpClient
   $msg = [System.Text.Encoding]::ASCII.GetBytes("<13>Test from PowerShell")
   $udpClient.Send($msg, $msg.Length, "localhost", 514)
   $udpClient.Close()
   ```

### View Logs

```bash
# View all logs
docker-compose logs

# Follow syslog-server logs
docker-compose logs -f syslog-server

# Follow syslog-viewer logs
docker-compose logs -f syslog-viewer
```

### Stop the Stack

```bash
docker-compose down
```

To also remove the log volume:
```bash
docker-compose down -v
```

## Configuration

### Log Rotation Settings

The Python syslog server includes automatic log rotation. Configure via environment variables in `docker-compose.yml`:

```yaml
services:
  syslog-server:
    command: ["python", "syslog_server.py", "--max-size", "100", "--max-files", "10"]
```

**Parameters:**
- `--max-size`: Maximum log file size in MB before rotation (default: 100)
- `--max-files`: Number of rotated files to keep (default: 10)

Rotated files are automatically compressed using gzip:
- `syslog.jsonl` - Current log file
- `syslog.jsonl.1.gz` - Most recent rotation
- `syslog.jsonl.2.gz` - Second most recent
- ... up to `syslog.jsonl.10.gz`

### Environment Variables

Create a `.env` file from the example:
```bash
cp .env.example .env
```

Available variables:
- `TZ`: Timezone (default: UTC)
- `SYSLOG_UDP_PORT`: UDP syslog port (default: 514)
- `SYSLOG_TCP_PORT`: TCP syslog port (default: 514)
- `WEB_PORT`: Web interface port (default: 8080)

### Custom Ports

To run on non-standard ports, edit the `docker-compose.yml` file or use environment variables:

```yaml
services:
  syslog-server:
    ports:
      - "5140:514/udp"
      - "5140:514/tcp"
  syslog-viewer:
    ports:
      - "8888:8080"
```

## Log Storage

Logs are stored in a Docker volume named `syslog-data`. The log file format is JSON Lines (one JSON object per line):

```json
{
  "timestamp": "2026-01-02T12:34:56.789012",
  "source": "192.168.1.100",
  "protocol": "UDP",
  "facility": "local0",
  "severity": "INFO",
  "priority": 134,
  "message": "Application started successfully",
  "raw": "<134>Application started successfully"
}
```

### Accessing Log Files

```bash
# View current log file
docker exec syslog-server cat /app/logs/syslog.jsonl

# Tail the log file
docker exec syslog-server tail -f /app/logs/syslog.jsonl

# List all log files (including rotated)
docker exec syslog-server ls -lh /app/logs/

# View rotated log files
docker exec syslog-server zcat /app/logs/syslog.jsonl.1.gz
```

### Backup Logs

```bash
# Copy logs from container
docker cp syslog-server:/app/logs/syslog.jsonl ./backup-syslog.jsonl

# Or use volume backup
docker run --rm -v syslog-stack_syslog-data:/data -v $(pwd):/backup alpine tar czf /backup/syslog-backup.tar.gz -C /data .
```

## Development

### Build Individual Services

```bash
# Build syslog-server
cd syslog-server
docker build -t syslog-server:latest .

# Build syslog-viewer
cd syslog-viewer
docker build -t syslog-viewer:latest .
```

### Run Services Locally (without Docker)

**Syslog Server:**
```bash
cd syslog-server
python syslog_server.py --port 5140
```

**Syslog Viewer:**
```bash
cd syslog-viewer
python syslog_viewer.py --port 8080
```

Note: Running locally requires the log directory to exist at `/app/logs` or you'll need to modify the code.

## Syslog Severity Levels

| Level | Name    | Description                    |
|-------|---------|--------------------------------|
| 0     | EMERG   | Emergency: system is unusable  |
| 1     | ALERT   | Alert: action must be taken    |
| 2     | CRIT    | Critical: critical conditions  |
| 3     | ERROR   | Error: error conditions        |
| 4     | WARNING | Warning: warning conditions    |
| 5     | NOTICE  | Notice: normal but significant |
| 6     | INFO    | Informational: messages        |
| 7     | DEBUG   | Debug: debug-level messages    |

## Syslog Facilities

Common facilities include:
- `kern`, `user`, `mail`, `daemon`, `auth`, `syslog`, `lpr`
- `local0` through `local7` (custom applications)

## Troubleshooting

### No logs appearing

1. Check if syslog-server is running:
   ```bash
   docker-compose ps
   ```

2. Check server logs:
   ```bash
   docker-compose logs syslog-server
   ```

3. Verify the port is accessible:
   ```bash
   # Linux/Mac
   netstat -an | grep 514

   # Windows
   netstat -an | findstr 514
   ```

### Permission denied on port 514

Ports below 1024 require root privileges. Either:
- Run Docker with appropriate permissions
- Use non-standard ports (5140, etc.)
- Use port forwarding on your host

### Web interface not loading

1. Check if syslog-viewer is running:
   ```bash
   docker-compose ps syslog-viewer
   ```

2. Check viewer logs:
   ```bash
   docker-compose logs syslog-viewer
   ```

3. Verify port 8080 is not in use:
   ```bash
   # Linux/Mac
   lsof -i :8080

   # Windows
   netstat -ano | findstr :8080
   ```

## Security Considerations

- Both containers run as non-root users (UID 1000)
- Viewer has read-only access to the log volume
- No external dependencies in syslog-server (stdlib only)
- Health checks ensure services are operating correctly
- Logs are stored locally and not transmitted externally

## License

This project is provided as-is for educational and production use.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.
