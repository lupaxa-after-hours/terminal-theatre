"""ANSI colours for a performance. Plain text when colour is off."""

from __future__ import annotations

_CODES = {"warn": "33", "error": "31", "ok": "32", "note": "36"}


def paint(text: str, *, enabled: bool) -> str:
    """Return ``text`` with a tone colour when colour is enabled."""
    if not enabled:
        return text
    tone = _tone(text)
    code = _CODES.get(tone)
    if code is None:
        return text
    return f"\033[{code}m{text}\033[0m"


def _tone(text: str) -> str:
    lowered = text.lower()
    if lowered.startswith("warning:") or text.startswith("***"):
        return "warn"
    if lowered.startswith(("error:", "failed", "✗")):
        return "error"
    if lowered.startswith(("✓", "success", "ok", "finished")) or "successfully" in lowered or "recovery completed" in lowered:
        return "ok"
    if lowered.startswith(("note:", "meeting:", "change ", "gate:")):
        return "note"
    return "plain"
