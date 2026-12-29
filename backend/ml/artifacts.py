"""Saves and loads trained models: models/<name>/model.joblib and metadata.json."""
import json
from dataclasses import dataclass

import joblib
import numpy as np
from sklearn.pipeline import Pipeline

from ml import config


@dataclass
class TrainedModel:
    pipeline: Pipeline
    cutoff: float
    average: np.ndarray
    """Mean of the encoded training data, the reference point for explanations."""


def model_dir(name: str):
    return config.MODELS_DIR / name


def save(name: str, trained: TrainedModel, metadata: dict):
    folder = model_dir(name)
    folder.mkdir(parents=True, exist_ok=True)
    joblib.dump(vars(trained), folder / "model.joblib")
    (folder / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")


def load(name: str) -> TrainedModel:
    """Raises FileNotFoundError when the model has not been trained."""
    return TrainedModel(**joblib.load(model_dir(name) / "model.joblib"))
