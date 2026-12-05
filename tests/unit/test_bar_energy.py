"""Bar energy is per-bar RMS, normalized so the loudest bar is 1.0."""

import numpy as np
import pytest

from beat_detection.bar_energy import compute_bar_energies

SAMPLE_RATE = 1000


def test_loud_bar_gets_one() -> None:
    samples = np.full(4 * SAMPLE_RATE, 0.1, dtype=np.float32)
    samples[2 * SAMPLE_RATE : 3 * SAMPLE_RATE] = 0.8  # third bar is loud

    energies = compute_bar_energies(samples, SAMPLE_RATE, [0.0, 1.0, 2.0, 3.0])

    assert energies[2] == 1.0
    assert energies[0] == pytest.approx(0.125)
    assert max(energies) == 1.0


def test_last_bar_runs_to_end_of_file() -> None:
    samples = np.zeros(3 * SAMPLE_RATE, dtype=np.float32)
    samples[-10:] = 1.0  # only the very end is loud

    assert compute_bar_energies(samples, SAMPLE_RATE, [0.0, 1.0]) == [0.0, 1.0]


def test_silence_gives_zero_not_nan() -> None:
    samples = np.zeros(2 * SAMPLE_RATE, dtype=np.float32)

    assert compute_bar_energies(samples, SAMPLE_RATE, [0.0, 1.0]) == [0.0, 0.0]
