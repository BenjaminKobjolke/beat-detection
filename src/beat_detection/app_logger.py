"""AppLogger: the single place that writes log output (to stderr, so stdout stays pure JSON)."""

import logging
import sys

_LOGGER = logging.getLogger("beat_detection")


class AppLogger:
    @staticmethod
    def configure(level: str) -> None:
        if not _LOGGER.handlers:
            handler = logging.StreamHandler(sys.stderr)
            handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
            _LOGGER.addHandler(handler)
            _LOGGER.propagate = False
        _LOGGER.setLevel(level)

    @staticmethod
    def debug(message: str) -> None:
        _LOGGER.debug(message)

    @staticmethod
    def info(message: str) -> None:
        _LOGGER.info(message)

    @staticmethod
    def warning(message: str) -> None:
        _LOGGER.warning(message)

    @staticmethod
    def error(message: str) -> None:
        _LOGGER.error(message)
