"""
Logging Configuration
======================
Structured logging using structlog + rich for terminal output.
All log entries include timestamp, module, and structured fields.
"""

import logging
import sys
from pathlib import Path

import structlog
from rich.logging import RichHandler

from src.config import get_settings


def setup_logging():
    """Configure structured logging for the entire application."""
    settings = get_settings()
    log_level = getattr(logging, settings.bot.log_level.upper(), logging.INFO)

    # Ensure logs directory exists
    Path("logs").mkdir(exist_ok=True)

    # Rich handler for terminal output
    rich_handler = RichHandler(
        level=log_level,
        show_time=True,
        show_path=False,
        markup=True,
        rich_tracebacks=True,
    )

    # File handler for persistent logs
    file_handler = logging.FileHandler("logs/bot.log")
    file_handler.setLevel(log_level)
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    )

    # Configure root logger
    logging.basicConfig(
        level=log_level,
        handlers=[rich_handler, file_handler],
    )

    # Configure structlog
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.dev.set_exc_info,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str):
    """Get a structured logger for a module."""
    return structlog.get_logger(name)
