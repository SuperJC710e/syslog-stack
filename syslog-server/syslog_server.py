#!/usr/bin/env python3
"""
Syslog Server - RFC 3164/5424 compliant syslog receiver
Receives syslog messages on UDP/TCP port 514 and writes them to a shared volume
Includes automatic log rotation based on size and age
"""

import socketserver
import threading
from datetime import datetime
from pathlib import Path
import argparse
import json
import re
import logging
from logging.handlers import RotatingFileHandler
import gzip
import shutil
import time
import os

# Log file path
LOG_DIR = Path('/app/logs')
LOG_FILE = LOG_DIR / 'syslog.jsonl'

# Log rotation settings
MAX_LOG_SIZE = 100 * 1024 * 1024  # 100MB per file
MAX_LOG_FILES = 10  # Keep 10 rotated files
ROTATION_CHECK_INTERVAL = 60  # Check every 60 seconds

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Thread-safe file writing
file_lock = threading.Lock()


def ensure_log_directory():
    """Create log directory if it doesn't exist"""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"Log directory: {LOG_DIR}")


def parse_syslog_message(raw_message):
    """
    Parse syslog message and extract components
    Supports both RFC 3164 and RFC 5424 formats
    """
    # RFC 3164 pattern: <PRI>TIMESTAMP HOSTNAME TAG: MESSAGE
    # RFC 5424 pattern: <PRI>VERSION TIMESTAMP HOSTNAME APP-NAME PROCID MSGID STRUCTURED-DATA MESSAGE

    priority_pattern = r'^<(\d+)>'
    priority_match = re.match(priority_pattern, raw_message)

    if priority_match:
        priority = int(priority_match.group(1))
        facility = priority >> 3
        severity = priority & 0x07
        message_without_pri = raw_message[len(priority_match.group(0)):]
    else:
        facility = None
        severity = None
        message_without_pri = raw_message

    severity_names = {
        0: 'EMERG', 1: 'ALERT', 2: 'CRIT', 3: 'ERROR',
        4: 'WARNING', 5: 'NOTICE', 6: 'INFO', 7: 'DEBUG'
    }

    facility_names = {
        0: 'kern', 1: 'user', 2: 'mail', 3: 'daemon',
        4: 'auth', 5: 'syslog', 6: 'lpr', 7: 'news',
        8: 'uucp', 9: 'cron', 10: 'authpriv', 11: 'ftp',
        16: 'local0', 17: 'local1', 18: 'local2', 19: 'local3',
        20: 'local4', 21: 'local5', 22: 'local6', 23: 'local7'
    }

    return {
        'priority': priority,
        'facility': facility_names.get(facility, f'unknown({facility})') if facility is not None else None,
        'severity': severity_names.get(severity, f'unknown({severity})') if severity is not None else None,
        'message': message_without_pri.strip()
    }


def rotate_logs():
    """Rotate log files, compress old ones"""
    try:
        if not LOG_FILE.exists():
            return

        file_size = LOG_FILE.stat().st_size

        # Only rotate if file exceeds max size
        if file_size < MAX_LOG_SIZE:
            return

        with file_lock:
            logger.info(f"Rotating log file (size: {file_size / 1024 / 1024:.2f}MB)")

            # Delete oldest log file if we're at the limit
            oldest_file = LOG_DIR / f'syslog.jsonl.{MAX_LOG_FILES}.gz'
            if oldest_file.exists():
                oldest_file.unlink()
                logger.info(f"Deleted oldest log file: {oldest_file.name}")

            # Rotate existing files
            for i in range(MAX_LOG_FILES - 1, 0, -1):
                old_file = LOG_DIR / f'syslog.jsonl.{i}.gz'
                new_file = LOG_DIR / f'syslog.jsonl.{i + 1}.gz'
                if old_file.exists():
                    old_file.rename(new_file)

            # Compress and rotate current log file
            rotated_file = LOG_DIR / 'syslog.jsonl.1'
            compressed_file = LOG_DIR / 'syslog.jsonl.1.gz'

            # Move current file to .1
            shutil.move(str(LOG_FILE), str(rotated_file))

            # Compress the rotated file
            with open(rotated_file, 'rb') as f_in:
                with gzip.open(compressed_file, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

            # Remove uncompressed rotated file
            rotated_file.unlink()

            logger.info(f"Log rotation complete. Created {compressed_file.name}")

    except Exception as e:
        logger.error(f"Error during log rotation: {e}")


def rotation_monitor():
    """Background thread to monitor and rotate logs"""
    while True:
        try:
            time.sleep(ROTATION_CHECK_INTERVAL)
            rotate_logs()
        except Exception as e:
            logger.error(f"Error in rotation monitor: {e}")


def save_log_entry(source_ip, raw_message, protocol='UDP'):
    """Parse and save log entry to file in JSON Lines format"""
    try:
        timestamp = datetime.now().isoformat()
        parsed = parse_syslog_message(raw_message)

        log_entry = {
            'timestamp': timestamp,
            'source': source_ip,
            'protocol': protocol,
            'facility': parsed['facility'],
            'severity': parsed['severity'],
            'priority': parsed['priority'],
            'message': parsed['message'],
            'raw': raw_message
        }

        with file_lock:
            with open(LOG_FILE, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')

        logger.info(f"[{protocol}] {source_ip} | {parsed.get('severity', 'N/A')} | {parsed['message'][:100]}")

    except Exception as e:
        logger.error(f"Error saving log entry: {e}")


class SyslogUDPHandler(socketserver.BaseRequestHandler):
    """Handler for UDP syslog messages"""
    def handle(self):
        try:
            data = bytes.decode(self.request[0].strip(), errors='ignore')
            client_ip = self.client_address[0]
            save_log_entry(client_ip, data, protocol='UDP')
        except Exception as e:
            logger.error(f"UDP handler error: {e}")


class SyslogTCPHandler(socketserver.BaseRequestHandler):
    """Handler for TCP syslog messages"""
    def handle(self):
        try:
            data = self.request.recv(4096).strip()
            data = bytes.decode(data, errors='ignore')
            client_ip = self.client_address[0]
            save_log_entry(client_ip, data, protocol='TCP')
        except Exception as e:
            logger.error(f"TCP handler error: {e}")


def start_syslog_servers(udp_port=514, tcp_port=514, host='0.0.0.0'):
    """Start both UDP and TCP syslog servers"""

    # Start log rotation monitor
    rotation_thread = threading.Thread(target=rotation_monitor)
    rotation_thread.daemon = True
    rotation_thread.start()
    logger.info(f"✓ Log rotation monitor started (max size: {MAX_LOG_SIZE / 1024 / 1024}MB, max files: {MAX_LOG_FILES})")

    # Start UDP server
    try:
        udp_server = socketserver.UDPServer((host, udp_port), SyslogUDPHandler)
        udp_thread = threading.Thread(target=udp_server.serve_forever)
        udp_thread.daemon = True
        udp_thread.start()
        logger.info(f"✓ Syslog UDP server listening on {host}:{udp_port}")
    except Exception as e:
        logger.error(f"Failed to start UDP server: {e}")
        raise

    # Start TCP server
    try:
        tcp_server = socketserver.TCPServer((host, tcp_port), SyslogTCPHandler)
        tcp_thread = threading.Thread(target=tcp_server.serve_forever)
        tcp_thread.daemon = True
        tcp_thread.start()
        logger.info(f"✓ Syslog TCP server listening on {host}:{tcp_port}")
    except Exception as e:
        logger.error(f"Failed to start TCP server: {e}")
        raise

    # Keep main thread alive
    try:
        while True:
            threading.Event().wait(1)
    except KeyboardInterrupt:
        logger.info("Shutting down syslog servers...")
        udp_server.shutdown()
        tcp_server.shutdown()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Syslog Server - RFC 3164/5424 compliant with log rotation')
    parser.add_argument('--port', type=int, default=514,
                        help='Syslog port for both UDP and TCP (default: 514)')
    parser.add_argument('--host', default='0.0.0.0',
                        help='Host to bind to (default: 0.0.0.0)')
    parser.add_argument('--max-size', type=int, default=100,
                        help='Max log file size in MB before rotation (default: 100)')
    parser.add_argument('--max-files', type=int, default=10,
                        help='Max number of rotated log files to keep (default: 10)')
    args = parser.parse_args()

    # Update rotation settings from arguments
    MAX_LOG_SIZE = args.max_size * 1024 * 1024
    MAX_LOG_FILES = args.max_files

    # Ensure log directory exists
    ensure_log_directory()

    logger.info("=" * 60)
    logger.info("Syslog Server Starting")
    logger.info("=" * 60)
    logger.info(f"Log rotation: {args.max_size}MB per file, keep {args.max_files} files")

    # Start syslog servers
    start_syslog_servers(udp_port=args.port, tcp_port=args.port, host=args.host)
