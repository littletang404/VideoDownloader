"""Shared utility helpers."""
from __future__ import annotations

import os
import re
import sys
import unicodedata

from .paths import (
    PROJECT_ROOT,
    app_root,
    clear_tool_cache,
    data_path,
    find_tool,
)


def get_resource_path(relative_path: str) -> str:
    """Return a read-only resource path, including PyInstaller bundles."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = str(PROJECT_ROOT)
    return os.path.join(base_path, relative_path)


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def format_size(size: int) -> str:
    if not size:
        return "未知"
    units = ("B", "KB", "MB", "GB", "TB")
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return "未知"


def format_duration(seconds: float) -> str:
    if not seconds:
        return "未知"
    seconds = int(seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}小时{minutes}分"
    if minutes:
        return f"{minutes}分{secs}秒"
    return f"{secs}秒"


def _truncate_utf16(value: str, max_units: int) -> str:
    result: list[str] = []
    units = 0
    for char in value:
        char_units = len(char.encode("utf-16-le", errors="ignore")) // 2
        if not char_units or units + char_units > max_units:
            break
        result.append(char)
        units += char_units
    return "".join(result)


def clean_filename(filename: str) -> str:
    """Return a Windows-safe filename component without changing its meaning."""
    normalized = unicodedata.normalize("NFC", str(filename or ""))
    invalid = set('/\\:*?"<>|')
    cleaned: list[str] = []
    for char in normalized:
        codepoint = ord(char)
        if char.isspace():
            cleaned.append(" ")
        elif char in invalid or codepoint < 32 or codepoint == 127:
            cleaned.append("_")
        elif unicodedata.category(char) == "Cs":
            cleaned.append("_")
        else:
            cleaned.append(char)

    value = re.sub(r" +", " ", "".join(cleaned)).strip().rstrip(". ")
    value = _truncate_utf16(value, 180).rstrip(". ") or "video"

    stem = value.split(".", 1)[0].upper()
    if re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", stem):
        value = f"_{value}"
    return _truncate_utf16(value, 180).rstrip(". ") or "video"


__all__ = [
    "PROJECT_ROOT",
    "app_root",
    "clean_filename",
    "clear_tool_cache",
    "data_path",
    "ensure_dir",
    "find_tool",
    "format_duration",
    "format_size",
    "get_resource_path",
]
