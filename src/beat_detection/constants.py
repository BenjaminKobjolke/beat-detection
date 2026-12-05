"""Shared constants: engine names, the JSON contract version and install hints."""

from enum import StrEnum


class Engine(StrEnum):
    AUTO = "auto"
    MADMOM = "madmom"
    BEAT_THIS = "beat_this"


CONTRACT_VERSION = 1
SAMPLE_RATE = 44100
DEFAULT_METERS = (3, 4)
MADMOM_FPS = 100
# beat_this places downbeats on its own beat grid; this only absorbs rounding.
DOWNBEAT_MATCH_TOLERANCE = 0.035

DEFAULT_FFMPEG_PATH = "ffmpeg"
DEFAULT_LOG_LEVEL = "INFO"
CONFIG_FILE_NAME = "config.json"
CONFIG_ENV_VAR = "BEAT_DETECT_CONFIG"

INSTALL_HINT = (
    "No beat tracking engine is installed. Install one of:\n"
    "  uv sync --extra madmom      (needs Visual Studio Build Tools, C++ workload)\n"
    "  uv sync --extra beat-this   (PyTorch, CPU is fine)"
)
