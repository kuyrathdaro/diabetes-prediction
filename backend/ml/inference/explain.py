"""Explains one estimate: how far each value moves the score from the dataset average."""
from math import factorial
from typing import Callable

import numpy as np
import pandas as pd

from ml.artifacts import TrainedModel


def column_impacts(trained: TrainedModel, row: pd.DataFrame) -> dict[str, float]:
    """Dataset column -> impact. Positive impacts raise the estimated risk."""
    if trained.background is not None:
        score = trained.pipeline.decision_function
        impacts = shapley(lambda rows: score(pd.DataFrame(rows, columns=row.columns)), row.to_numpy()[0], trained.background)
        return dict(zip(row.columns, impacts.tolist()))
    return _weights_impacts(trained, row)


def _weights_impacts(trained: TrainedModel, row: pd.DataFrame) -> dict[str, float]:
    """For logistic regression, whose weights give the answer directly."""
    encoder, model = trained.pipeline[:-1], trained.pipeline[-1]
    effects = model.coef_[0] * (encoder.transform(row)[0] - trained.average)

    # One value can span several encoded columns, so add their effects together.
    # Names look like "Glucose", "remainder__HighBP", "groups__Age_7.0" or "bmi__BMI_sp_2".
    impacts = dict.fromkeys(row.columns, 0.0)
    for name, effect in zip(encoder.get_feature_names_out(), effects):
        impacts[name.split("__")[-1].split("_")[0]] += float(effect)
    return impacts


def shapley(score: Callable[[np.ndarray], np.ndarray], person: np.ndarray, background: np.ndarray) -> np.ndarray:
    """Exact Shapley values, for any model.

    Swaps the person's values into the background people in every possible combination,
    and shares out the change in score fairly. The impacts add up to the person's score
    minus the background average. Every extra column doubles the work: fine up to about 12.
    """
    count = len(person)
    subsets = np.arange(2 ** count)
    used = (subsets[:, None] >> np.arange(count)) & 1 == 1
    rows = np.where(used[:, None, :], person, background[None, :, :])
    scores = score(rows.reshape(-1, count)).reshape(len(subsets), -1).mean(axis=1)

    sizes = used.sum(axis=1)
    weights = np.array([factorial(size) * factorial(count - size - 1) / factorial(count) for size in range(count)])
    impacts = np.empty(count)
    for column in range(count):
        without = subsets[~used[:, column]]
        gains = scores[without | (1 << column)] - scores[without]
        impacts[column] = weights[sizes[without]] @ gains
    return impacts
