"""CLI exit codes for bad input."""

from pathlib import Path

import pytest

from beat_detection.cli import main
from beat_detection.errors import InputFileError


def test_missing_file_returns_error_code(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main([str(tmp_path / "missing.mp3")])

    assert code == InputFileError.exit_code
    assert code != 0
    assert capsys.readouterr().out == ""


def test_bad_meter_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as caught:
        main([str(tmp_path / "x.wav"), "--meter", "4,abc"])

    assert caught.value.code == 2
