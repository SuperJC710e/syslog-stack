FROM python:3.11-slim

# Environment variables
ENV PIP_BREAK_SYSTEM_PACKAGES=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application files
COPY syslog_viewer.py .
COPY templates/ templates/

# Create logs directory
RUN mkdir -p /app/logs

# Run as non-root user for security
RUN useradd -m -u 1000 syslog && chown -R syslog:syslog /app
USER syslog

# Define volume for log storage
VOLUME ["/app/logs"]

# Expose web interface port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/api/logs')" || exit 1

# Start the web interface
CMD ["python", "syslog_viewer.py"]
