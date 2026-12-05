"""Settings, read from an optional config.json (path overridable by BEAT_DETECT_CONFIG)."""

import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path

from beat_detection.constants import (
    CONFIG_ENV_VAR,
    CONFIG_FILE_NAME,
    DEFAULT_FFMPEG_PATH,
    DEFAULT_LOG_LEVEL,
)
from beat_detection.errors import InputFileError

# Project root in an editable install (src/beat_detection/config.py -> repo root).
_DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[2] / CONFIG_FILE_NAME
_LOG_LEVELS = set(logging.getLevelNamesMapping())


@dataclass(frozen=True)
class Settings:
    ffmpeg_path: str = DEFAULT_FFMPEG_PATH
    log_level: str = DEFAULT_LOG_LEVEL


def load_settings() -> Settings:
    path = Path(os.environ.get(CONFIG_ENV_VAR, _DEFAULT_CONFIG_PATH))
    if not path.is_file():
        return Settings()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise InputFileError(f"Cannot read config {path}: {error}") from error
    if not isinstance(data, dict):
        raise InputFileError(f"Config {path} must hold a JSON object")
    settings = Settings(
        ffmpeg_path=str(data.get("ffmpeg_path", DEFAULT_FFMPEG_PATH)),
        log_level=str(data.get("log_level", DEFAULT_LOG_LEVEL)).upper(),
    )
    if settings.log_level not in _LOG_LEVELS:
        raise InputFileError(f"Config {path}: unknown log_level {settings.log_level!r}")
    return settings
