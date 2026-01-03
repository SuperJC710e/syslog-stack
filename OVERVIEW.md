# Syslog Stack - Complete Overview

This directory contains **two complete syslog stack implementations** as sibling projects that you can choose from based on your needs.

## 📁 Project Structure

```
projects/local/
│
├── syslog-stack/            # Python-based stack
│   ├── COMPARISON.md        # Detailed comparison of both stacks
│   ├── OVERVIEW.md          # This file
│   ├── README.md            # Python stack documentation
│   ├── docker-compose.yml   # Python stack compose file
│   ├── .env.example         # Environment configuration template
│   ├── .gitignore           # Git ignore rules
│   │
│   ├── syslog-server/       # Python syslog server
│   │   ├── Dockerfile
│   │   ├── syslog_server.py # Python server with log rotation
│   │   ├── requirements.txt # No dependencies!
│   │   └── README.md
│   │
│   └── syslog-viewer/       # Web viewer (shared concept)
│       ├── Dockerfile
│       ├── syslog_viewer.py # Flask web application
│       ├── requirements.txt # Flask 3.0.0
│       ├── templates/
│       │   └── index.html   # Modern web interface
│       └── README.md
│
└── syslog-ng-stack/         # syslog-ng based stack
    ├── README.md            # syslog-ng stack documentation
    ├── docker-compose.yml   # syslog-ng stack compose file
    ├── .gitignore
    │
    ├── syslog-ng-server/    # Enterprise syslog-ng server
    │   ├── Dockerfile
    │   ├── syslog-ng.conf   # syslog-ng configuration
    │   ├── logrotate.conf   # Log rotation config
    │   ├── supervisord.conf # Process management
    │   ├── rotate-logs.sh   # Rotation script
    │   └── README.md
    │
    └── syslog-viewer/       # Copy of viewer from Python stack
        └── (same as above)
```

## 🚀 Quick Start Guide

### Option 1: Python Stack (Simple, Perfect for Learning)

```bash
cd syslog-stack
docker-compose up -d
```

**Access:** http://localhost:8080

### Option 2: syslog-ng Stack (Enterprise-Grade)

```bash
cd ../syslog-ng-stack
docker-compose up -d
```

**Access:** http://localhost:8080

## 🎯 Which Stack Should I Use?

### Choose **Python Stack** if you:
- ✅ Want simple setup with minimal dependencies
- ✅ Are learning syslog protocols
- ✅ Have small to medium deployments (<1000 devices)
- ✅ Prefer Python code you can easily modify
- ✅ Need <1000 messages/second
- ✅ Want zero external dependencies (Python stdlib only)

### Choose **syslog-ng Stack** if you:
- ✅ Need production-grade performance (>10,000 msg/s)
- ✅ Require enterprise features (TLS, complex filtering)
- ✅ Want battle-tested reliability
- ✅ Need multiple output destinations (databases, remote servers)
- ✅ Prefer industry-standard tools (syslog-ng, logrotate)
- ✅ Have high-volume logging requirements

## 📊 Feature Comparison

| Feature | Python | syslog-ng |
|---------|--------|-----------|
| **Performance** | ~1,000 msg/s | >10,000 msg/s |
| **Setup Complexity** | Simple | Moderate |
| **Dependencies** | None (stdlib) | Several (syslog-ng, logrotate) |
| **Log Rotation** | ✅ Built-in | ✅ Native logrotate |
| **TLS Support** | ❌ | ✅ |
| **Database Output** | ❌ | ✅ |
| **Advanced Filtering** | ❌ | ✅ |
| **Remote Forwarding** | ❌ | ✅ |
| **Customization** | Easy (Python) | Config files |
| **Memory Usage** | ~50MB | ~20MB |

See [COMPARISON.md](COMPARISON.md) for detailed comparison.

## 🔄 Log Rotation

### Python Stack
- **Method**: Custom Python implementation
- **Trigger**: File size (default 100MB)
- **Retention**: Number of files (default 10)
- **Compression**: gzip automatic
- **Configuration**: Command-line arguments
- **Monitoring**: Background thread (60s interval)

### syslog-ng Stack
- **Method**: Industry-standard logrotate
- **Trigger**: Size (100MB) or time (daily)
- **Retention**: Configurable in logrotate.conf
- **Compression**: Multiple options (gzip, bzip2, xz)
- **Configuration**: logrotate.conf file
- **Monitoring**: Separate supervised process

## 📝 Log Format

Both stacks use identical JSON Lines format for compatibility:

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

## 🌐 Web Viewer Features

Both stacks share the same modern web interface:

- 📊 **Real-time updates** every 2 seconds
- 🔍 **Advanced filtering**:
  - Full-text search
  - Filter by severity (EMERG, ALERT, CRIT, ERROR, WARNING, NOTICE, INFO, DEBUG)
  - Filter by source IP
- 🎨 **Color-coded** severity levels
- 📈 **Statistics dashboard** (total logs, sources, severities)
- ⬆️⬇️ **Sortable** (newest/oldest first)
- 🔄 **Auto-scroll** toggle
- 🧹 **Clear display** without losing backend logs
- 📱 **Responsive** dark theme design

## 🧪 Testing Your Setup

Send test messages to either stack:

### Linux/Mac
```bash
logger -n localhost -P 514 "Test message"
```

### Windows PowerShell
```powershell
$udpClient = New-Object System.Net.Sockets.UdpClient
$msg = [System.Text.Encoding]::ASCII.GetBytes("<134>Test from PowerShell")
$udpClient.Send($msg, $msg.Length, "localhost", 514)
$udpClient.Close()
```

### Python Script
```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
message = b"<134>Test from Python"
sock.sendto(message, ("localhost", 514))
sock.close()
```

## 🔧 Common Operations

### View Logs
```bash
# Python stack
docker-compose logs -f syslog-server

# syslog-ng stack
cd syslog-ng-stack
docker-compose logs -f syslog-ng-server
```

### Access Log Files
```bash
# Current log
docker exec syslog-server cat /app/logs/syslog.jsonl

# Rotated logs (compressed)
docker exec syslog-server zcat /app/logs/syslog.jsonl.1.gz

# List all log files
docker exec syslog-server ls -lh /app/logs/
```

### Backup Logs
```bash
# Backup log volume
docker run --rm \
  -v syslog-stack_syslog-data:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/syslog-backup.tar.gz -C /data .
```

### Force Log Rotation

**Python Stack:**
Rotation happens automatically based on file size (checked every 60s).

**syslog-ng Stack:**
```bash
docker exec syslog-ng-server logrotate -f /etc/logrotate.conf
```

## 🔐 Security Features

Both stacks include:
- ✅ Non-root container execution
- ✅ Read-only volume access for viewer
- ✅ Health checks for monitoring
- ✅ Minimal attack surface
- ✅ No exposed credentials

syslog-ng additionally supports:
- ✅ TLS/SSL encryption
- ✅ Client authentication
- ✅ Secure remote forwarding

## 🔄 Migration Between Stacks

You can switch between Python and syslog-ng at any time:

1. **Stop current stack:**
   ```bash
   docker-compose down
   ```

2. **Navigate to other stack:**
   ```bash
   cd ../syslog-ng-stack  # or ../syslog-stack for Python
   ```

3. **Start new stack:**
   ```bash
   docker-compose up -d
   ```

4. **Existing logs remain accessible** - same volume, same format!

## 📚 Documentation

- **Python Stack**: [README.md](README.md)
- **syslog-ng Stack**: [../syslog-ng-stack/README.md](../syslog-ng-stack/README.md)
- **Comparison**: [COMPARISON.md](COMPARISON.md)
- **Python Server**: [syslog-server/README.md](syslog-server/README.md)
- **syslog-ng Server**: [../syslog-ng-stack/syslog-ng-server/README.md](../syslog-ng-stack/syslog-ng-server/README.md)
- **Viewer**: [syslog-viewer/README.md](syslog-viewer/README.md)

## 🛠️ Customization

### Python Stack
Modify [syslog_server.py](syslog-server/syslog_server.py):
- Add custom parsing logic
- Integrate Python libraries
- Change log format
- Add custom filters

### syslog-ng Stack
Edit [syslog-ng.conf](syslog-ng-stack/syslog-ng-server/syslog-ng.conf):
- Add TLS sources
- Configure filters
- Add destinations (databases, remote servers)
- Set up message rewriting

### Viewer
Edit [syslog_viewer.py](syslog-viewer/syslog_viewer.py) or [index.html](syslog-viewer/templates/index.html):
- Customize UI appearance
- Add new API endpoints
- Change refresh interval
- Add custom statistics

## 💡 Tips

1. **Development**: Use Python stack for quick iteration
2. **Production**: Use syslog-ng stack for reliability
3. **Learning**: Start with Python to understand syslog
4. **Scale**: Migrate to syslog-ng as you grow
5. **Both**: Run both for comparison and testing

## 🐛 Troubleshooting

### Port 514 in use
```bash
# Check what's using port 514
sudo netstat -tulpn | grep 514

# Use alternative ports in docker-compose.yml
ports:
  - "5140:514/udp"
  - "5140:514/tcp"
```

### No logs appearing
1. Check if container is running: `docker-compose ps`
2. Check container logs: `docker-compose logs`
3. Verify port is accessible: `netstat -an | grep 514`
4. Test with logger command (see Testing section)

### Viewer not loading
1. Check viewer container: `docker-compose ps syslog-viewer`
2. Check viewer logs: `docker-compose logs syslog-viewer`
3. Verify port 8080 is not in use: `netstat -an | grep 8080`

## 📄 License

Both stacks are provided as-is for educational and production use.

## 🤝 Contributing

Feel free to:
- Submit issues
- Fork the repository
- Create pull requests
- Suggest improvements

## 🎓 Learning Resources

- [RFC 3164 - BSD syslog Protocol](https://tools.ietf.org/html/rfc3164)
- [RFC 5424 - The Syslog Protocol](https://tools.ietf.org/html/rfc5424)
- [syslog-ng Documentation](https://www.syslog-ng.com/technical-documents/)
- [Python socketserver](https://docs.python.org/3/library/socketserver.html)

---

**Created**: 2026-01-02
**Last Updated**: 2026-01-02
**Version**: 1.0
