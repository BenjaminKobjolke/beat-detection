"""Analysis pipeline: check the input, pick an engine, decode, track, add bar energy."""

import sys
from collections.abc import Sequence
from contextlib import redirect_stdout
from dataclasses import replace
from pathlib import Path

from beat_detection.app_logger import AppLogger
from beat_detection.bar_energy import compute_bar_energies
from beat_detection.config import Settings
from beat_detection.constants import Engine
from beat_detection.decoder import decode
from beat_detection.engine_selection import select_tracker
from beat_detection.errors import InputFileError, NoBeatsError
from beat_detection.result import Bar, BeatResult


def analyze(path: Path, engine: Engine, meters: Sequence[int], settings: Settings) -> BeatResult:
    if not path.is_file():
        raise InputFileError(f"Audio file not found: {path}")
    tracker = select_tracker(engine)
    with decode(path, settings.ffmpeg_path) as audio:
        AppLogger.info(f"Decoded {path.name}: {audio.duration:.2f} s")
        # Engines print progress (e.g. torch's model download) to stdout; keep stdout pure JSON.
        with redirect_stdout(sys.stderr):
            beats = tracker.track(audio.wav_path, meters)
        partial = BeatResult(
            file=str(path.resolve()), engine=tracker.engine, duration=audio.duration,
            beats=beats, bars=[],
        )  # fmt: skip
        downbeats = partial.downbeats
        if not downbeats:
            raise NoBeatsError(f"No beats or downbeats found in {path}")
        energies = compute_bar_energies(audio.samples, audio.sample_rate, downbeats)
    ends = downbeats[1:] + [partial.duration]
    bars = [Bar(s, e, en) for s, e, en in zip(downbeats, ends, energies, strict=True)]
    AppLogger.info(f"{len(beats)} beats, {len(bars)} bars, {partial.bpm:.2f} BPM")
    return replace(partial, bars=bars)
