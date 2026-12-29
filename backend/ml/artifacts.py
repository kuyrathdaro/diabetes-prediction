"""Saves and loads trained models.

models/<name>/versions/<version>/   model.joblib and metadata.json, never changed once saved
models/<name>/live.json             which version makes the predictions
"""
import json
import os
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.pipeline import Pipeline

from ml import config


@dataclass
class TrainedModel:
    pipeline: Pipeline
    cutoff: float
    average: np.ndarray | None = None
    """Logistic regression only: mean of the encoded training data, the reference for explanations."""
    background: np.ndarray | None = None
    """Other algorithms: a sample of the training data, the reference for explanations."""


def _versions_dir(name: str) -> Path:
    return config.MODELS_DIR / name / "versions"


def _live_file(name: str) -> Path:
    return config.MODELS_DIR / name / "live.json"


def save(name: str, trained: TrainedModel, metadata: dict) -> str:
    """Saves a new version and returns its id. Does not make it live."""
    now = datetime.now(timezone.utc)
    version = now.strftime("%Y%m%d-%H%M%S-%f")
    # Written under a hidden name first, so a half-saved version is never listed.
    unfinished = _versions_dir(name) / f".{version}"
    unfinished.mkdir(parents=True)
    try:
        joblib.dump(vars(trained), unfinished / "model.joblib")
        details = {"version": version, "trained_at": now.isoformat(timespec="seconds"), **metadata}
        (unfinished / "metadata.json").write_text(json.dumps(details, indent=2) + "\n")
        unfinished.rename(_versions_dir(name) / version)
    except BaseException:
        shutil.rmtree(unfinished, ignore_errors=True)
        raise
    return version


def list_versions(name: str) -> list[dict]:
    """The metadata of every saved version, newest first."""
    files = _versions_dir(name).glob("[!.]*/metadata.json")
    # Versions saved before there was a choice have no algorithm recorded.
    return [{"algorithm": "logistic", **json.loads(file.read_text())} for file in sorted(files, reverse=True)]


def live_version(name: str) -> str | None:
    try:
        return json.loads(_live_file(name).read_text())["version"]
    except FileNotFoundError:
        return None


def set_live(name: str, version: str):
    """Makes a saved version answer predictions. Raises KeyError when it does not exist."""
    if version not in {saved["version"] for saved in list_versions(name)}:
        raise KeyError(version)
    # Replaced in one step, so predictions never see a half-written file.
    temporary = _live_file(name).with_suffix(".tmp")
    temporary.write_text(json.dumps({"version": version}) + "\n")
    os.replace(temporary, _live_file(name))


def load(name: str) -> TrainedModel:
    """Loads the live version. Raises FileNotFoundError when there is none."""
    version = live_version(name)
    if version is None:
        raise FileNotFoundError(f"The {name} model has no live version")
    return TrainedModel(**joblib.load(_versions_dir(name) / version / "model.joblib"))
