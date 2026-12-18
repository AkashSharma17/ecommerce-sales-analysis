"""
Logger configuration module for the Ecommerce Sales Analysis Pipeline.
Sets up logging to both a file and the console.
"""

from __future__ import annotations

import logging
from pathlib import Path

DEFAULT_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DEFAULT_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def get_formatter(
    fmt: str = DEFAULT_LOG_FORMAT,
    datefmt: str = DEFAULT_DATE_FORMAT,
) -> logging.Formatter:
    """Return a configured logging formatter."""
    return logging.Formatter(fmt=fmt, datefmt=datefmt)


def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Return a module-level logger inheriting the configured root handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    return logger


class LoggerSetup:
    """Configures and initializes application-wide logging."""

    @staticmethod
    def setup_logger(level: int = logging.INFO) -> Path:
        """Initialize root logger with file and console handlers."""
        # File path: Ecommerce_project/src/logger.py -> project root is parents[1]
        root_path: Path = Path(__file__).resolve().parents[1]
        logs_dir: Path = root_path / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        log_file_path: Path = logs_dir / "Ecommerce.log"

        root_logger = logging.getLogger()
        root_logger.setLevel(level)

        # Prevent duplicate handlers on re-runs
        if root_logger.hasHandlers():
            root_logger.handlers.clear()

        formatter = get_formatter()

        # File handler
        file_handler = logging.FileHandler(
            log_file_path,
            mode="w",
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)

        root_logger.info("Logger initialized successfully at: %s", log_file_path)
        return root_path
