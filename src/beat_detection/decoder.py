"""Decode any audio file with ffmpeg to a temporary 44.1 kHz mono wav and load its samples."""

import subprocess
import tempfile
import wave
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from beat_detection.constants import SAMPLE_RATE
from beat_detection.errors import DecodeError

_INT16_SCALE = 32768.0


@dataclass(frozen=True)
class DecodedAudio:
    samples: np.ndarray  # float32 mono, -1..1
    sample_rate: int
    wav_path: Path

    @property
    def duration(self) -> float:
        return self.samples.size / self.sample_rate


@contextmanager
def decode(path: Path, ffmpeg_path: str) -> Iterator[DecodedAudio]:
    """Yield the decoded audio; the temporary wav is deleted on exit."""
    with tempfile.TemporaryDirectory(prefix="beat-detect-") as tmp:
        wav_path = Path(tmp) / "decoded.wav"
        command = [
            ffmpeg_path, "-v", "error", "-nostdin", "-y", "-i", str(path),
            "-ac", "1", "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le", str(wav_path),
        ]  # fmt: skip
        try:
            run = subprocess.run(command, capture_output=True, text=True, check=False)
        except OSError as error:
            raise DecodeError(f"Cannot run ffmpeg ({ffmpeg_path}): {error}") from error
        if run.returncode != 0:
            raise DecodeError(f"ffmpeg could not decode {path}: {run.stderr.strip()}")
        with wave.open(str(wav_path), "rb") as wav:
            frames = wav.readframes(wav.getnframes())
        samples = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / _INT16_SCALE
        if samples.size == 0:
            raise DecodeError(f"{path} decoded to no audio")
        yield DecodedAudio(samples=samples, sample_rate=SAMPLE_RATE, wav_path=wav_path)
