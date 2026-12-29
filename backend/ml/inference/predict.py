import pandas as pd
from threadpoolctl import ThreadpoolController

from ml import artifacts
from ml.base import ModelSpec
from ml.inference.explain import column_impacts
from ml.inference.loader import live_model

# One core per prediction. With more, gradient boosting waits seconds for its turn
# whenever a training keeps the cores busy.
_threads = ThreadpoolController()


@_threads.wrap(limits=1, user_api="openmp")
def predict(spec: ModelSpec, values: dict) -> dict:
    """Estimates the risk for one person and explains what moved it.

    `values` uses the API's field names. Unmeasured values are None.
    """
    version, trained = live_model(spec.name)
    row = pd.DataFrame([spec.encode(values)], columns=list(spec.columns))
    probability = float(trained.pipeline.predict_proba(row)[0][1])
    return {
        "prediction": int(probability >= trained.cutoff),
        "probability": round(probability, 4),
        "cutoff": round(trained.cutoff, 4),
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
