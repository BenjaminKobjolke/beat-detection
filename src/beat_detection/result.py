"""BeatResult and its serialization to JSON contract v1 (see README)."""

import itertools
import json
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from beat_detection.constants import CONTRACT_VERSION, Engine


@dataclass(frozen=True)
class Beat:
    time: float
    position: int  # place in its bar, 1 = downbeat


@dataclass(frozen=True)
class Bar:
    start: float
    end: float
    energy: float


def most_common_bar_length(is_downbeat: Sequence[bool]) -> int | None:
    """Most common count of beats from one downbeat to the next; None without a full bar."""
    starts = [i for i, down in enumerate(is_downbeat) if down]
    lengths = [b - a for a, b in itertools.pairwise(starts)]
    return Counter(lengths).most_common(1)[0][0] if lengths else None


@dataclass(frozen=True)
class BeatResult:
    file: str
    engine: Engine
    duration: float
    beats: list[Beat]
    bars: list[Bar]

    @property
    def sorted_beats(self) -> list[Beat]:
        return sorted(self.beats, key=lambda beat: beat.time)

    @property
    def downbeats(self) -> list[float]:
        return [beat.time for beat in self.sorted_beats if beat.position == 1]

    @property
    def bpm(self) -> float:
        gaps = np.diff([beat.time for beat in self.sorted_beats])
        return float(60.0 / np.median(gaps)) if gaps.size else 0.0

    @property
    def meter(self) -> int:
        beats = self.sorted_beats
        length = most_common_bar_length([beat.position == 1 for beat in beats])
        return length if length is not None else max((b.position for b in beats), default=0)

    def to_json(self) -> str:
        data = {
            "version": CONTRACT_VERSION,
            "file": self.file,
            "engine": self.engine.value,
            "duration": round(self.duration, 3),
            "bpm": round(self.bpm, 2),
            "meter": self.meter,
            "beats": [
                {"time": round(b.time, 3), "position": b.position} for b in self.sorted_beats
            ],
            "downbeats": [round(t, 3) for t in self.downbeats],
            "bars": [
                {"start": round(b.start, 3), "end": round(b.end, 3), "energy": round(b.energy, 3)}
                for b in self.bars
            ],
        }
        return json.dumps(data, indent=2)
