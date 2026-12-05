"""BeatResult must serialize to JSON contract v1."""

import json

from beat_detection.constants import CONTRACT_VERSION, Engine
from beat_detection.result import Bar, Beat, BeatResult


def _result() -> BeatResult:
    # Deliberately unsorted input: to_json must sort by time.
    beats = [Beat(time=0.5 * i + 0.07, position=i % 4 + 1) for i in range(12)]
    beats.reverse()
    bars = [Bar(start=0.07, end=2.07, energy=0.5), Bar(start=2.07, end=4.07, energy=1.0)]
    return BeatResult(file="track.mp3", engine=Engine.MADMOM, duration=6.0, beats=beats, bars=bars)


def test_to_json_matches_contract_v1() -> None:
    data = json.loads(_result().to_json())

    assert set(data) == {
        "version",
        "file",
        "engine",
        "duration",
        "bpm",
        "meter",
        "beats",
        "downbeats",
        "bars",
    }
    assert data["version"] == CONTRACT_VERSION
    assert data["engine"] == "madmom"
    assert isinstance(data["duration"], float)
    assert data["bpm"] == 120.0
    assert data["meter"] == 4
    times = [b["time"] for b in data["beats"]]
    assert times == sorted(times)
    assert all(set(b) == {"time", "position"} for b in data["beats"])
    assert data["downbeats"] == [b["time"] for b in data["beats"] if b["position"] == 1]
    assert data["bars"][1] == {"start": 2.07, "end": 4.07, "energy": 1.0}


def test_meter_is_most_common_bar_length() -> None:
    positions = [1, 2, 3, 1, 2, 3, 4, 1, 2, 3, 4, 1, 2, 3, 4, 1]
    beats = [Beat(time=float(i), position=p) for i, p in enumerate(positions)]
    result = BeatResult(file="x", engine=Engine.BEAT_THIS, duration=20.0, beats=beats, bars=[])

    assert result.meter == 4
