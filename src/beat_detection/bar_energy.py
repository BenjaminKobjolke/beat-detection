"""Bar energy: RMS of the signal per bar, normalized so the loudest bar is 1.0."""

import itertools
from collections.abc import Sequence

import numpy as np


def compute_bar_energies(
    samples: np.ndarray, sample_rate: int, downbeats: Sequence[float]
) -> list[float]:
    """One value per downbeat; the last bar runs to the end of the samples."""
    bounds = [round(t * sample_rate) for t in downbeats] + [samples.size]
    rms = np.array(
        [
            float(np.sqrt(np.mean(np.square(samples[start:end], dtype=np.float64))))
            if end > start
            else 0.0
            for start, end in itertools.pairwise(bounds)
        ]
    )
    peak = rms.max(initial=0.0)
    return [float(v) for v in (rms / peak if peak > 0 else rms)]
