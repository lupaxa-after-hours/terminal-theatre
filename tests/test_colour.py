"""Colour choices stay plain unless colour is requested."""

from __future__ import annotations

from lupaxa.terminal_theatre.colour import paint


def test_paint_is_plain_when_disabled() -> None:
    """Disabled colour returns the original line."""
    text = "warning: deprecated compatibility layer enabled"
    assert paint(text, enabled=False) == text


def test_paint_colours_a_warning() -> None:
    """Enabled colour wraps a warning in an ANSI code."""
    painted = paint("warning: deprecated compatibility layer enabled", enabled=True)
    assert painted.startswith("\033[33m")
    assert painted.endswith("\033[0m")
