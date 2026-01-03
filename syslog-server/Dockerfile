FROM python:3.11-slim

# Environment variables
ENV PIP_BREAK_SYSTEM_PACKAGES=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy application files
COPY syslog_server.py .
COPY requirements.txt .

# Create logs directory
RUN mkdir -p /app/logs

# Run as non-root user for security
RUN useradd -m -u 1000 syslog && chown -R syslog:syslog /app
USER syslog

# Define volume for log storage
VOLUME ["/app/logs"]

# Expose syslog ports
EXPOSE 514/udp 514/tcp

# Health check - verify log file is being written
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD test -f /app/logs/syslog.jsonl || exit 1

# Start the syslog server
CMD ["python", "syslog_server.py"]
