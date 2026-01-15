"""Time utilities for date and time operations"""
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def get_current_time_str(format="%Y-%m-%d %H:%M:%S"):
    """Get current time as formatted string
    
    Args:
        format: datetime format string
    
    Returns:
        Formatted time string
    """
    return datetime.now().strftime(format)


def get_timestamp():
    """Get current Unix timestamp
    
    Returns:
        Current timestamp in seconds
    """
    import time
    return time.time()


def format_duration(seconds):
    """Format duration in seconds to human-readable string
    
    Args:
        seconds: Duration in seconds
    
    Returns:
        Formatted string like "1h 23m 45s"
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    parts = []
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    if secs or not parts:
        parts.append(f"{secs}s")
    
    return " ".join(parts)
