"""Keeps the live models in memory, so predictions don't read them from disk every time."""
import logging
from threading import Lock

from ml import artifacts

logger = logging.getLogger(__name__)

_lock = Lock()
_loaded: dict[str, tuple[str, artifacts.TrainedModel]] = {}
"""Model name -> the version in memory, and the model."""


def live_model(name: str) -> tuple[str, artifacts.TrainedModel]:
    """The live version and its model. Raises FileNotFoundError when there is none.

    Only the version is looked up in the database each time. That way a switch is noticed at once,
    also when it was made outside the API with `python -m ml.train`.
    """
    version = artifacts.live_version(name)
    if version is None:
        raise FileNotFoundError(f"The {name} model has no live version")
    loaded = _loaded.get(name)
    if loaded is None or loaded[0] != version:
        with _lock:
            # Another request may have loaded it while this one waited.
            loaded = _loaded.get(name)
            if loaded is None or loaded[0] != version:
                loaded = _loaded[name] = (version, artifacts.load(name, version))
                logger.info("Loaded the %s model, version %s", name, version)
    return loaded


def live_dataset(name: str) -> str | None:
    """File name of the data behind the live version. None when it is unknown or there is no version."""
    return live_model(name)[1].dataset if ready_version(name) else None


def ready_version(name: str) -> str | None:
    """Loads the model if needed. Returns its version, or None when it can't be used."""
    try:
        return live_model(name)[0]
    except FileNotFoundError:
        return None
    except Exception:
        logger.exception("The %s model can't be loaded", name)
        return None
