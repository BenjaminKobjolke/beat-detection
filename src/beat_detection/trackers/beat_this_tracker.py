"""beat_this engine (ISMIR 2024): beat and downbeat times, numbered into bar positions."""

from collections.abc import Sequence
from pathlib import Path

from beat_this.inference import File2Beats

from beat_detection.app_logger import AppLogger
from beat_detection.constants import Engine
from beat_detection.result import Beat
from beat_detection.trackers.base import number_beats


class BeatThisTracker:
    engine = Engine.BEAT_THIS

    def track(self, wav_path: Path, meters: Sequence[int]) -> list[Beat]:
        AppLogger.info(f"beat_this ignores --meter ({','.join(map(str, meters))})")
        beats, downbeats = File2Beats(device="cpu", dbn=False)(str(wav_path))
        return number_beats(beats, downbeats)
