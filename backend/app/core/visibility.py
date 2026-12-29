"""Which models visitors can use. Every model is on until the admin turns it off."""
import json
import os
from pathlib import Path
from threading import Lock

from ml import config
from ml.registry import MODELS

_lock = Lock()


class LastVisibleModel(Exception):
    pass


def _file() -> Path:
    return config.MODELS_DIR / "settings.json"


def visible_models() -> list[str]:
    try:
        hidden = json.loads(_file().read_text())["hidden"]
    except FileNotFoundError:
        hidden = []
    return [name for name in MODELS if name not in hidden]


def set_visible(name: str, visible: bool):
    """Raises LastVisibleModel instead of leaving visitors with nothing."""
    with _lock:
        shown = set(visible_models()) - {name} | ({name} if visible else set())
        if not shown:
            raise LastVisibleModel
        _file().parent.mkdir(parents=True, exist_ok=True)
        # Replaced in one step, so a reader never sees a half-written file.
        temporary = _file().with_suffix(".tmp")
        temporary.write_text(json.dumps({"hidden": [model for model in MODELS if model not in shown]}) + "\n")
        os.replace(temporary, _file())
