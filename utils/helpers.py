"""
Helper functions for YouTube Comment Scraper.
URL parsing, formatting, and common utilities.
"""

import re
from datetime import datetime


def extract_video_id(url: str) -> str | None:
    """
    Extract video ID from various YouTube URL formats.

    Supports:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID
    - https://www.youtube.com/v/VIDEO_ID
    - https://www.youtube.com/shorts/VIDEO_ID
    - https://m.youtube.com/watch?v=VIDEO_ID

    Returns:
        Video ID string or None if not found.
    """
    if not url or not isinstance(url, str):
        return None

    url = url.strip()

    patterns = [
        # Standard watch URL
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})',
        # Short URL
        r'(?:https?://)?youtu\.be/([a-zA-Z0-9_-]{11})',
        # Embed URL
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})',
        # V URL
        r'(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]{11})',
        # Shorts URL
        r'(?:https?://)?(?:www\.)?youtube\.com/shorts/([a-zA-Z0-9_-]{11})',
        # Mobile URL
        r'(?:https?://)?m\.youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})',
        # Live URL
        r'(?:https?://)?(?:www\.)?youtube\.com/live/([a-zA-Z0-9_-]{11})',
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    # If it looks like a plain video ID
    if re.match(r'^[a-zA-Z0-9_-]{11}$', url):
        return url

    return None


def format_number(n: int) -> str:
    """
    Format large numbers for display.

    Examples:
        1234 -> "1.2K"
        1234567 -> "1.2M"
        999 -> "999"
    """
    if n is None:
        return "0"
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.1f}B"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def format_date(date_str: str) -> str:
    """
    Format ISO 8601 date string to human-readable format.

    Args:
        date_str: Date string in ISO 8601 format (e.g., "2024-01-15T10:30:00Z")

    Returns:
        Formatted date string (e.g., "15 Jan 2024, 10:30")
    """
    if not date_str:
        return "Unknown"
    try:
        # Handle YouTube API date format
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        return dt.strftime("%d %b %Y, %H:%M")
    except (ValueError, AttributeError):
        return str(date_str)


def format_date_short(date_str: str) -> str:
    """Format date to short format (e.g., '15 Jan 2024')."""
    if not date_str:
        return "Unknown"
    try:
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        return dt.strftime("%d %b %Y")
    except (ValueError, AttributeError):
        return str(date_str)


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to max_length and add ellipsis if needed."""
    if not text:
        return ""
    text = text.replace("\n", " ").replace("\r", " ")
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def sanitize_filename(name: str) -> str:
    """
    Sanitize a string for use as a filename.
    Removes or replaces characters that are not allowed in filenames.
    """
    if not name:
        return "untitled"

    # Replace common problematic characters
    replacements = {
        '/': '-', '\\': '-', ':': '-', '*': '', '?': '',
        '"': "'", '<': '', '>': '', '|': '-',
    }
    for char, replacement in replacements.items():
        name = name.replace(char, replacement)

    # Remove any remaining non-printable characters
    name = re.sub(r'[^\w\s\-.]', '', name)

    # Collapse multiple spaces/dashes
    name = re.sub(r'[\s]+', ' ', name).strip()
    name = re.sub(r'[-]+', '-', name)

    # Limit length
    if len(name) > 100:
        name = name[:100]

    return name or "untitled"


def is_valid_youtube_url(url: str) -> bool:
    """Check if a string is a valid YouTube URL."""
    return extract_video_id(url) is not None


def get_video_thumbnail_url(video_id: str, quality: str = "default") -> str:
    """
    Get the thumbnail URL for a YouTube video.

    Args:
        video_id: YouTube video ID
        quality: One of 'default', 'medium', 'high', 'standard', 'maxres'
    """
    quality_map = {
        "default": "default",
        "medium": "mqdefault",
        "high": "hqdefault",
        "standard": "sddefault",
        "maxres": "maxresdefault",
    }
    q = quality_map.get(quality, "default")
    return f"https://img.youtube.com/vi/{video_id}/{q}.jpg"
