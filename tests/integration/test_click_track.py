"""Run each installed engine through the CLI on a generated 120 BPM click track."""

import importlib.util
import json
import wave
from pathlib import Path

import numpy as np
import pytest

from beat_detection.cli import main
from beat_detection.constants import Engine

SAMPLE_RATE = 44100
BPM = 120
DURATION = 30.0
FIRST_BEAT = 0.5
TOLERANCE = 0.02
ENGINE_PACKAGES = {Engine.MADMOM: "madmom", Engine.BEAT_THIS: "beat_this"}


def _truth_beats() -> np.ndarray:
    return np.arange(FIRST_BEAT, DURATION - 0.5, 60.0 / BPM)


def _write_click_track(path: Path) -> None:
    signal = np.zeros(int(DURATION * SAMPLE_RATE), dtype=np.float32)
    burst_t = np.arange(int(0.03 * SAMPLE_RATE)) / SAMPLE_RATE
    burst = np.sin(2 * np.pi * 1000 * burst_t) * np.exp(-burst_t * 100)
    for i, time in enumerate(_truth_beats()):
        start = int(time * SAMPLE_RATE)
        signal[start : start + burst.size] += burst * (1.0 if i % 4 == 0 else 0.3)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes((signal * 32767).astype(np.int16).tobytes())


def _nearest_distance(times: list[float], truth: np.ndarray) -> np.ndarray:
    return np.array([np.min(np.abs(truth - t)) for t in times])


@pytest.fixture(scope="module", params=list(ENGINE_PACKAGES))
def analysis(request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory) -> dict:
    engine: Engine = request.param
    if importlib.util.find_spec(ENGINE_PACKAGES[engine]) is None:
        pytest.skip(f"{engine} is not installed")
    folder = tmp_path_factory.mktemp(engine.value)
    audio, out = folder / "click.wav", folder / "result.json"
    _write_click_track(audio)
    assert main([str(audio), "--engine", engine.value, "--out", str(out)]) == 0
    data: dict = json.loads(out.read_text(encoding="utf-8"))
    assert data["engine"] == engine.value
    return data


def test_tempo_and_beats(analysis: dict) -> None:
    truth = _truth_beats()
    beat_times = [b["time"] for b in analysis["beats"]]
    # A tracker may carry the pulse one beat into the silence at either end;
    # there is no truth there.
    inside = [t for t in beat_times if truth[0] - TOLERANCE <= t <= truth[-1] + TOLERANCE]
    assert abs(analysis["bpm"] - BPM) <= 1
    assert np.all(_nearest_distance(inside, truth) <= TOLERANCE)
    assert len(beat_times) - len(inside) <= 2
    assert len(inside) >= 0.9 * truth.size
    assert len(analysis["bars"]) == len(analysis["downbeats"])


def test_downbeats_and_meter(analysis: dict) -> None:
    if analysis["engine"] == Engine.BEAT_THIS.value:
        # beat_this marks most bare clicks as downbeats (it finds them fine on real music).
        pytest.xfail("beat_this finds no bar structure in a bare click track")
    assert analysis["meter"] == 4
    assert np.all(_nearest_distance(analysis["downbeats"], _truth_beats()[::4]) <= TOLERANCE)
