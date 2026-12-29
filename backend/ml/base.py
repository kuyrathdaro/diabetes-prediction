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
    algorithms: dict[str, Callable[[], Pipeline]]
    """Name -> function that returns an untrained pipeline. The first is the default.
    "logistic" must end in a logistic regression, because its weights explain the estimates."""
    encode: Callable[[dict[str, Any]], dict[str, float]]
    """Turns API values into one row of dataset columns."""
    choose_cutoff: Callable[[pd.Series], float]
    """Picks the probability from which risk counts as higher, given the training targets."""
    groups: dict[str, Callable[[pd.DataFrame], pd.Series]]
    """What the accuracy is split by -> function that names the group of each person in the dataset."""
    age_column: str | None = None
    """Dataset column with the age, to compare people with others of the same age."""
    age_factor: float | None = None
    """How many times the average for their age also counts as higher risk."""

    @property
    def default_algorithm(self) -> str:
        return next(iter(self.algorithms))
