"""Beat numbering from separate beat and downbeat lists (beat_this output)."""

from beat_detection.trackers.base import number_beats


def test_positions_count_from_latest_downbeat() -> None:
    beats = [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
    downbeats = [1.0, 3.0, 5.0]

    positions = [b.position for b in number_beats(beats, downbeats)]

    assert positions == [1, 2, 3, 4, 1, 2, 3, 4, 1]


def test_pickup_beats_end_the_bar_before_the_first_downbeat() -> None:
    beats = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
    downbeats = [1.0, 3.0]

    positions = [b.position for b in number_beats(beats, downbeats)]

    assert positions == [3, 4, 1, 2, 3, 4, 1, 2, 3]


def test_downbeat_slightly_off_the_beat_still_counts() -> None:
    positions = [b.position for b in number_beats([1.0, 1.5, 2.0], [1.004, 2.01])]

    assert positions == [1, 2, 1]
