"""Saves and loads trained models.

The model files are on disk, in models/<name>/versions/<version>/, and never change once saved.
The database lists the versions and says which one is live. Each folder also has a metadata.json
with the same details, so the list can be rebuilt from the files.
"""
import json
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.pipeline import Pipeline
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from db.engine import engine
from db.settings import add_settings, read_settings, set_live_version
from db.tables import model_versions
from ml import config


@dataclass
class TrainedModel:
    pipeline: Pipeline
    cutoff: float
    average: np.ndarray | None = None
    """Logistic regression only: mean of the encoded training data, the reference for explanations."""
    background: np.ndarray | None = None
    """Other algorithms: a sample of the training data, the reference for explanations."""
    age_averages: dict[float, float] | None = None
    """Share of people with diabetes at each age. Missing when the version doesn't compare ages."""
    age_factor: float | None = None
    """How many times the average for their age also counts as higher risk."""
    dataset: str | None = None
    """File name of the training data. Missing on versions from before the survey model used NHANES."""


DETAILS = ("algorithm", "dataset", "dataset_sha256", "rows", "cutoff", "age_factor", "metrics", "groups", "scikit_learn")


def _versions_dir(name: str) -> Path:
    return config.MODELS_DIR / name / "versions"


def _model_file(name: str, version: str) -> Path:
    return _versions_dir(name) / version / "model.joblib"


def _add_row(name: str, metadata: dict):
    # Versions trained before these were added have none.
    metadata = {"groups": None, "age_factor": None, **metadata}
    with engine().begin() as connection:
        connection.execute(insert(model_versions).values(
            model=name,
            version=metadata["version"],
            trained_at=datetime.fromisoformat(metadata["trained_at"]),
            **{key: metadata[key] for key in DETAILS},
        ).on_conflict_do_nothing())


def save(name: str, trained: TrainedModel, metadata: dict) -> str:
    """Saves a new version and returns its id. Does not make it live."""
    now = datetime.now(timezone.utc)
    version = now.strftime("%Y%m%d-%H%M%S-%f")
    details = {"version": version, "trained_at": now.isoformat(timespec="seconds"), **metadata}
    # Written under a hidden name first, so a half-saved version is never found.
    unfinished, folder = _versions_dir(name) / f".{version}", _versions_dir(name) / version
    unfinished.mkdir(parents=True)
    try:
        joblib.dump(vars(trained), unfinished / "model.joblib")
        (unfinished / "metadata.json").write_text(json.dumps(details, indent=2) + "\n")
        unfinished.rename(folder)
        _add_row(name, details)
    except BaseException:
        shutil.rmtree(unfinished, ignore_errors=True)
        shutil.rmtree(folder, ignore_errors=True)
        raise
    return version


def list_versions(name: str) -> list[dict]:
    """The details of every saved version, newest first. Leaves out versions whose files were deleted."""
    query = select(model_versions).where(model_versions.c.model == name).order_by(model_versions.c.version.desc())
    with engine().connect() as connection:
        rows = connection.execute(query).mappings().all()
    return [
        {**row, "trained_at": row["trained_at"].isoformat(timespec="seconds")}
        for row in rows if _model_file(name, row["version"]).exists()
    ]


def live_version(name: str) -> str | None:
    settings = read_settings().get(name)
    return settings.live_version if settings else None


def set_live(name: str, version: str):
    """Makes a saved version answer predictions. Raises KeyError when it does not exist."""
    if version not in {saved["version"] for saved in list_versions(name)}:
        raise KeyError(version)
    set_live_version(name, version)


def load(name: str, version: str) -> TrainedModel:
    """Reads a saved version from disk. Predictions use ml.inference.loader, which keeps it in memory."""
    return TrainedModel(**joblib.load(_model_file(name, version)))


def import_files(names: list[str]):
    """Adds versions that are on disk but not in the database.

    They come from before the app used a database, or the database is new.
    """
    for name in names:
        found = []
        for file in sorted(_versions_dir(name).glob("[!.]*/metadata.json")):
            # Versions saved before there was a choice have no algorithm recorded.
            details = {"algorithm": "logistic", **json.loads(file.read_text())}
            _add_row(name, details)
            found.append(details["version"])
        # Earlier releases kept these two settings in files. Only used once, for a new database.
        live = _read_json(config.MODELS_DIR / name / "live.json").get("version")
        hidden = _read_json(config.MODELS_DIR / "settings.json").get("hidden", [])
        if live not in found:
            live = found[-1] if found else None
        add_settings(name, live, visible=name not in hidden)


def _read_json(file: Path) -> dict:
    return json.loads(file.read_text()) if file.exists() else {}
