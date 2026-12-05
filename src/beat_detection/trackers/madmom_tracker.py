"""madmom engine: RNN downbeat activations decoded by a DBN over the allowed bar lengths."""

from collections.abc import Sequence
from pathlib import Path

from madmom.features.downbeats import DBNDownBeatTrackingProcessor, RNNDownBeatProcessor

from beat_detection.constants import MADMOM_FPS, Engine
from beat_detection.result import Beat


class MadmomTracker:
    engine = Engine.MADMOM

    def track(self, wav_path: Path, meters: Sequence[int]) -> list[Beat]:
        activations = RNNDownBeatProcessor()(str(wav_path))
        decoder = DBNDownBeatTrackingProcessor(beats_per_bar=list(meters), fps=MADMOM_FPS)
        return [Beat(time=float(t), position=int(p)) for t, p in decoder(activations)]
