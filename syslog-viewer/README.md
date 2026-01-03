# Syslog Viewer

Modern web interface for viewing and analyzing syslog messages in real-time.

## Features

- Real-time log updates (2-second refresh)
- Advanced filtering:
  - Full-text search
  - Filter by severity level
  - Filter by source IP
- Color-coded severity levels
- Sortable display (newest/oldest first)
- Auto-scroll toggle
- Statistics dashboard
- Responsive design

## Usage

### Docker (Recommended)

```bash
docker build -t syslog-viewer .
docker run -d -p 8080:8080 -v syslog-data:/app/logs:ro syslog-viewer
```

### Python

```bash
pip install -r requirements.txt
python syslog_viewer.py --port 8080 --host 0.0.0.0
```

## API Endpoints

### GET /api/logs

Retrieve logs with optional filtering.

**Query Parameters:**
- `limit`: Maximum number of logs to return (default: 1000)
- `severity`: Filter by severity level (EMERG, ALERT, CRIT, ERROR, WARNING, NOTICE, INFO, DEBUG)
- `source`: Filter by source IP address
- `search`: Search in message text

**Example:**
```bash
curl "http://localhost:8080/api/logs?severity=ERROR&limit=100"
```

### GET /api/stats

Get statistics about collected logs.

**Response:**
```json
{
  "total": 1234,
  "sources": ["192.168.1.1", "192.168.1.2"],
  "severities": {"INFO": 800, "ERROR": 234, "WARNING": 200},
  "facilities": {"local0": 500, "daemon": 734},
  "protocols": {"UDP": 1000, "TCP": 234}
}
```

## Requirements

- Python 3.11+
- Flask 3.0.0
