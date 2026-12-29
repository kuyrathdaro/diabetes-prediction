"""Runs one training at a time in the background."""
import logging
from threading import Lock, Thread

from db.records import record_activity
from ml.base import ModelSpec
from ml.training.train import train

logger = logging.getLogger(__name__)

_lock = Lock()
_job: dict | None = None


class AlreadyTraining(Exception):
    pass


def current_job() -> dict | None:
    """The running or last training: model, status (running, done or failed) and version."""
    return dict(_job) if _job else None


def start_training(spec: ModelSpec, algorithm: str):
    global _job
    with _lock:
        if _job and _job["status"] == "running":
            raise AlreadyTraining
        _job = {"model": spec.name, "status": "running", "version": None}
    Thread(target=_run, args=(spec, algorithm), name=f"train-{spec.name}", daemon=True).start()


def _run(spec: ModelSpec, algorithm: str):
    global _job
    try:
        version = train(spec, algorithm, make_live=False)
        record_activity("trained", "admin", spec.name, version)
        _job = {"model": spec.name, "status": "done", "version": version}
    except Exception:
        logger.exception("Training the %s model failed", spec.name)
        _job = {"model": spec.name, "status": "failed", "version": None}
        record_activity("training_failed", "admin", spec.name)
