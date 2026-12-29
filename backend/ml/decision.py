"""Decides whether a risk counts as higher. Training measures with the same rule that predictions use.

A risk is higher from the model's cut-off. A model can also compare people with others of the same
age: when a disease is rare at an age, even a person at real risk seldom reaches the cut-off.
"""
import numpy as np
import pandas as pd

from ml.base import ModelSpec

# With fewer cases than this, an age's average is too uncertain to compare with.
MIN_CASES = 5


def averages_by_age(
    spec: ModelSpec, X: pd.DataFrame, y: pd.Series, weights: pd.Series | None,
) -> dict[float, float] | None:
    """The share of people with diabetes at each age in the dataset. None when the model doesn't compare ages."""
    if spec.age_column is None:
        return None
    return {
        float(age): float(np.average(cases, weights=None if weights is None else weights[cases.index]))
        for age, cases in y.groupby(X[spec.age_column])
        if cases.sum() >= MIN_CASES
    }


def average_for_age(spec: ModelSpec, X: pd.DataFrame, averages: dict[float, float] | None) -> np.ndarray:
    """The average for each person's age, or NaN when it isn't known."""
    if not averages:
        return np.full(len(X), np.nan)
    return X[spec.age_column].map(averages).to_numpy(dtype=float)


def counts_as_higher(
    probability: np.ndarray, cutoff: float, age_average: np.ndarray, age_factor: float | None,
) -> np.ndarray:
    higher = probability >= cutoff
    if age_factor is None:
        return higher
    # Comparing with NaN is always false.
    return higher | (probability >= age_factor * age_average)
