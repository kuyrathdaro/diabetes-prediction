import hashlib

import pandas as pd

from ml import config
from ml.base import ModelSpec


def dataset_path(spec: ModelSpec):
    return config.DATA_DIR / spec.dataset


def load_dataset(spec: ModelSpec) -> tuple[pd.DataFrame, pd.Series]:
    """Returns the model's columns and its target."""
    df = pd.read_csv(dataset_path(spec))
    return df[list(spec.columns)].astype(float), df[spec.target]


def dataset_fingerprint(spec: ModelSpec) -> str:
    """Identifies the exact file a model was trained on."""
    with open(dataset_path(spec), "rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()
