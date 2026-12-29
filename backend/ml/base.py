from dataclasses import dataclass
from typing import Any, Callable

import pandas as pd
from sklearn.pipeline import Pipeline


@dataclass(frozen=True)
class ModelSpec:
    """Everything that differs between models. Training, evaluation and prediction are shared."""

    name: str
    dataset: str
    """File name in data/."""
    target: str
    columns: dict[str, str]
    """Dataset column -> field name in the API."""
    build: Callable[[], Pipeline]
    """Returns an untrained pipeline that ends in a logistic regression."""
    encode: Callable[[dict[str, Any]], dict[str, float]]
    """Turns API values into one row of dataset columns."""
    choose_cutoff: Callable[[pd.Series], float]
    """Picks the probability from which risk counts as higher, given the training targets."""
