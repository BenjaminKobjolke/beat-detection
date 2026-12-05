"""The BeatTracker protocol and beat numbering for engines that report downbeats separately."""

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

import numpy as np

from beat_detection.constants import DOWNBEAT_MATCH_TOLERANCE, Engine
from beat_detection.errors import NoBeatsError
from beat_detection.result import Beat, most_common_bar_length


class BeatTracker(Protocol):
    engine: Engine

    def track(self, wav_path: Path, meters: Sequence[int]) -> list[Beat]: ...


def number_beats(beats: Sequence[float], downbeats: Sequence[float]) -> list[Beat]:
    """Number each beat by its place after the latest downbeat (1 = downbeat).

    Pickup beats before the first downbeat end the bar before it, sized by the most common
    bar length.
    """
    beat_times = np.asarray(beats, dtype=float)
    down_times = np.asarray(downbeats, dtype=float)
    is_down = [
        bool(down_times.size and np.min(np.abs(down_times - t)) <= DOWNBEAT_MATCH_TOLERANCE)
        for t in beat_times
    ]
    if True not in is_down:
        raise NoBeatsError("The engine found beats but no downbeat on any of them")
    first_down = is_down.index(True)
    bar_length = most_common_bar_length(is_down) or first_down
    positions = [(i - first_down) % bar_length + 1 for i in range(first_down)]
    for down in is_down[first_down:]:
        positions.append(1 if down else positions[-1] + 1)
    return [Beat(time=float(t), position=p) for t, p in zip(beat_times, positions, strict=True)]
