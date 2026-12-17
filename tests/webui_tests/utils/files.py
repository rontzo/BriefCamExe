"""File naming helpers for the web UI tests."""
import re
from datetime import datetime

__all__ = ["screenshot_file_name"]


def screenshot_file_name(character_name: str, character_id: int, now: datetime = None) -> str:
    """CHARACTER_NAME-ID-TIMESTAMP.png, for example Rick_Sanchez-1-20261215_174530.png

    Characters in the name that are not safe in a file name are replaced by '_'.
    """
    safe_name = re.sub(r"[^\w]+", "_", character_name.strip()).strip("_")
    timestamp = (now or datetime.now()).strftime("%Y%m%d_%H%M%S")
    return f"{safe_name}-{character_id}-{timestamp}.png"
