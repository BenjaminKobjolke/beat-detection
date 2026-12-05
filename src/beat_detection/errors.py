"""Error types; each carries the process exit code the CLI returns for it."""


class BeatDetectionError(Exception):
    exit_code = 1


class InputFileError(BeatDetectionError):
    """Missing or unreadable input file, or invalid configuration."""

    exit_code = 2


class DecodeError(BeatDetectionError):
    exit_code = 3


class NoBeatsError(BeatDetectionError):
    exit_code = 4


class NoEngineError(BeatDetectionError):
    exit_code = 5
