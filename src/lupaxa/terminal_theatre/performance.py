"""Play a prepared script. The only side effect is writing to a stream."""

from __future__ import annotations

import time
from typing import TextIO

from .colour import paint
from .repertoire import Beat

DELAYS = {"slow": 0.45, "normal": 0.12, "fast": 0.03}


def perform(beats: list[Beat], *, speed: str, duration: float | None, forever: bool, colour: bool, stream: TextIO) -> None:
    """Print ``beats`` with theatrical pauses. Honour duration and forever."""
    delay = DELAYS[speed]
    started = time.monotonic()
    ending = beats[-1]
    body = beats[:-1]
    index = 0
    while True:
        elapsed = time.monotonic() - started
        if duration is not None and elapsed >= duration:
            break
        if index >= len(body):
            if forever or (duration is not None and time.monotonic() - started < duration):
                index = 0
                continue
            break
        _emit(body[index], colour=colour, stream=stream)
        time.sleep(delay * body[index].weight)
        index += 1
    _emit(ending, colour=colour, stream=stream)


def _emit(beat: Beat, *, colour: bool, stream: TextIO) -> None:
    print(paint(beat.text, enabled=colour), file=stream)
