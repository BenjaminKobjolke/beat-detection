"""Command line: beat-detect <audio> [--out FILE] [--engine ...] [--meter 3,4]."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from beat_detection.analyzer import analyze
from beat_detection.app_logger import AppLogger
from beat_detection.config import load_settings
from beat_detection.constants import DEFAULT_LOG_LEVEL, DEFAULT_METERS, Engine
from beat_detection.errors import BeatDetectionError, InputFileError


def _meters(text: str) -> list[int]:
    try:
        meters = [int(part) for part in text.split(",")]
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"not a comma list of integers: {text}") from error
    if any(m < 2 for m in meters):
        raise argparse.ArgumentTypeError("each bar length must be at least 2")
    return meters


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="beat-detect", description=__doc__)
    parser.add_argument("audio", type=Path, help="music file (any format ffmpeg reads)")
    parser.add_argument("--out", type=Path, help="write JSON here instead of stdout")
    parser.add_argument("--engine", type=Engine, choices=list(Engine), default=Engine.AUTO)
    parser.add_argument(
        "--meter", type=_meters, default=list(DEFAULT_METERS),
        help="bar lengths the madmom DBN may choose from, e.g. 3,4",
    )  # fmt: skip
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    AppLogger.configure(DEFAULT_LOG_LEVEL)
    try:
        settings = load_settings()
        AppLogger.configure(settings.log_level)
        result = analyze(args.audio, args.engine, args.meter, settings)
        json_text = result.to_json() + "\n"
        if args.out is None:
            sys.stdout.write(json_text)
        else:
            try:
                args.out.write_text(json_text, encoding="utf-8")
            except OSError as error:
                raise InputFileError(f"Cannot write {args.out}: {error}") from error
            AppLogger.info(f"Wrote {args.out}")
    except BeatDetectionError as error:
        AppLogger.error(str(error))
        return error.exit_code
    return 0
