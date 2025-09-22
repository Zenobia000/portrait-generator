"""
Logging configuration
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
import json
from pythonjsonlogger import jsonlogger

def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """Setup application logging"""

    # Create logs directory
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # Create logger
    logger = logging.getLogger("portrait_generator")
    logger.setLevel(getattr(logging, log_level.upper()))

    # Remove existing handlers
    logger.handlers = []

    # Console handler with colored output
    console_handler = logging.StreamHandler(sys.stdout)
    console_format = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)

    # File handler with JSON format
    log_file = log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.json"
    file_handler = logging.FileHandler(log_file)

    # JSON formatter for structured logging
    json_format = jsonlogger.JsonFormatter(
        "%(timestamp)s %(level)s %(name)s %(message)s",
        rename_fields={"timestamp": "time", "level": "severity"}
    )
    file_handler.setFormatter(json_format)
    logger.addHandler(file_handler)

    # Add custom log levels for specific events
    logging.addLevelName(25, "SUCCESS")

    def success(self, message, *args, **kwargs):
        if self.isEnabledFor(25):
            self._log(25, message, args, **kwargs)

    logging.Logger.success = success

    return logger

# Create default logger
logger = setup_logging()