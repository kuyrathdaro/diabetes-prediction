import numpy as np
import pandas as pd
from threadpoolctl import ThreadpoolController

from ml import artifacts
from ml.base import ModelSpec
from ml.decision import average_for_age, counts_as_higher
from ml.inference.explain import column_impacts
from ml.inference.loader import live_model

# One core per prediction. With more, gradient boosting waits seconds for its turn
# whenever a training keeps the cores busy.
_threads = ThreadpoolController()


class MissingAnswer(ValueError):
    """The live version needs a value that wasn't given. The message is the API's name for it."""


@_threads.wrap(limits=1, user_api="openmp")
def predict(spec: ModelSpec, values: dict) -> dict:
    """Estimates the risk for one person and explains what moved it.

    `values` uses the API's field names. Unmeasured values are None.
    """
    version, trained = live_model(spec.name)
    # Older versions can have fewer columns than new ones.
    row = pd.DataFrame([spec.encode(values)])[list(trained.pipeline.feature_names_in_)]
    missing = row.columns[row.isna().any()]
    if len(missing):
        raise MissingAnswer(spec.columns[missing[0]])
    probabilities = trained.pipeline.predict_proba(row)[:, 1]
    probability = float(probabilities[0])
    age_average = average_for_age(spec, row, trained.age_averages)
    higher = bool(counts_as_higher(probabilities, trained.cutoff, age_average, trained.age_factor)[0])
    return {
        "prediction": int(higher),
        "probability": round(probability, 4),
        "cutoff": round(trained.cutoff, 4),
        "age_average": None if np.isnan(age_average[0]) else round(float(age_average[0]), 4),
        # Below the cut-off, and only higher than usual for this age.
        "high_for_age": higher and probability < trained.cutoff,
        "factors": explain(spec, trained, row, values),
        "model_version": version,
    }


def explain(spec: ModelSpec, trained: artifacts.TrainedModel, row: pd.DataFrame, values: dict) -> list[dict]:
    """The impact of each given value, strongest first."""
    factors = [
        {"feature": spec.columns[column], "impact": round(impact, 4)}
        for column, impact in column_impacts(trained, row).items()
        if values[spec.columns[column]] is not None
    ]
    return sorted(factors, key=lambda factor: abs(factor["impact"]), reverse=True)
