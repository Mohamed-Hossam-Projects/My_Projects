# utils/logger.py
"""
Logging configuration for JARVIS.
Single Responsibility: Handle all logging setup and management.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from logging.handlers import RotatingFileHandler

from config.settings import get_settings


_loggers: dict = {}


def setup_logging(
    level: int = logging.INFO,
    log_file: Optional[Path] = None
) -> None:
    """Setup root logging configuration."""
    settings = get_settings()
    log_file = log_file or settings.logs_dir / "jarvis.log"
    
    # Create formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)
    
    # Configure root logger (idempotent)
    root_logger = logging.getLogger("jarvis")
    root_logger.setLevel(logging.DEBUG)
    # Avoid adding duplicate handlers if already configured
    if not root_logger.handlers:
        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """Get or create a logger instance."""
    if name not in _loggers:
        _loggers[name] = logging.getLogger(name)
    return _loggers[name]