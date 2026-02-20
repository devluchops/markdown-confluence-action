"""Logging configuration for GitHub Actions environment."""

import logging
import sys
from typing import NoReturn


def setup_logger() -> logging.Logger:
    """
    Configure and return a logger optimized for GitHub Actions output.

    Returns:
        Configured logger instance with INFO level and clean formatting.
    """
    logger = logging.getLogger('confluence-sync')
    logger.setLevel(logging.INFO)

    # Clear any existing handlers to avoid duplicates
    logger.handlers.clear()

    # Create console handler with clean format for GitHub Actions
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)

    # Simple format: [LEVEL] message
    formatter = logging.Formatter('[%(levelname)s] %(message)s')
    handler.setFormatter(formatter)

    logger.addHandler(handler)

    return logger


def error_exit(logger: logging.Logger, message: str) -> NoReturn:
    """
    Log an error message and exit with code 1.

    Args:
        logger: Logger instance to use
        message: Error message to log
    """
    logger.error(message)
    sys.exit(1)
