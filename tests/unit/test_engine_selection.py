"""Engine selection: auto falls back to beat_this when madmom cannot be imported."""

import sys
import types
from collections.abc import Sequence
from pathlib import Path

import pytest

from beat_detection.constants import Engine
from beat_detection.engine_selection import select_tracker
from beat_detection.errors import NoEngineError
from beat_detection.result import Beat

MADMOM_MODULE = "beat_detection.trackers.madmom_tracker"
BEAT_THIS_MODULE = "beat_detection.trackers.beat_this_tracker"


class FakeBeatThisTracker:
    engine = Engine.BEAT_THIS

    def track(self, wav_path: Path, meters: Sequence[int]) -> list[Beat]:
        return []


def _block_import(monkeypatch: pytest.MonkeyPatch, module: str) -> None:
    # A None entry in sys.modules makes `import module` raise ImportError.
    monkeypatch.setitem(sys.modules, module, None)


def _fake_beat_this(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = types.ModuleType(BEAT_THIS_MODULE)
    fake.BeatThisTracker = FakeBeatThisTracker  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, BEAT_THIS_MODULE, fake)


def test_auto_falls_back_to_beat_this(monkeypatch: pytest.MonkeyPatch) -> None:
    _block_import(monkeypatch, "madmom")
    _block_import(monkeypatch, MADMOM_MODULE)
    _fake_beat_this(monkeypatch)

    assert select_tracker(Engine.AUTO).engine is Engine.BEAT_THIS


def test_no_engine_raises_with_both_install_routes(monkeypatch: pytest.MonkeyPatch) -> None:
    _block_import(monkeypatch, MADMOM_MODULE)
    _block_import(monkeypatch, BEAT_THIS_MODULE)

    with pytest.raises(NoEngineError) as caught:
        select_tracker(Engine.AUTO)

    assert "--extra madmom" in str(caught.value)
    assert "--extra beat-this" in str(caught.value)


def test_explicit_engine_does_not_fall_back(monkeypatch: pytest.MonkeyPatch) -> None:
    _block_import(monkeypatch, MADMOM_MODULE)
    _fake_beat_this(monkeypatch)

    with pytest.raises(NoEngineError):
        select_tracker(Engine.MADMOM)
