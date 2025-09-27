"""Logging utilities for the AI CV Screener."""

import logging
import sys


def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    """Get a logger instance with the specified level.
    
    Args:
        name: Logger name
        level: Logging level as string (e.g., "INFO", "DEBUG", "WARNING")
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    
    # Avoid adding multiple handlers if logger already exists
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger