"""Pick a tracker; `auto` tries madmom first and falls back to beat_this."""

import importlib

from beat_detection.app_logger import AppLogger
from beat_detection.constants import INSTALL_HINT, Engine
from beat_detection.errors import NoEngineError
from beat_detection.trackers.base import BeatTracker

_TRACKERS: dict[Engine, tuple[str, str]] = {
    Engine.MADMOM: ("beat_detection.trackers.madmom_tracker", "MadmomTracker"),
    Engine.BEAT_THIS: ("beat_detection.trackers.beat_this_tracker", "BeatThisTracker"),
}


def select_tracker(engine: Engine) -> BeatTracker:
    candidates = list(_TRACKERS) if engine is Engine.AUTO else [engine]
    for candidate in candidates:
        module_name, class_name = _TRACKERS[candidate]
        try:
            module = importlib.import_module(module_name)
        except ImportError as error:
            AppLogger.warning(f"Engine {candidate} is not available: {error}")
            continue
        AppLogger.info(f"Using engine {candidate}")
        tracker: BeatTracker = getattr(module, class_name)()
        return tracker
    raise NoEngineError(INSTALL_HINT)
