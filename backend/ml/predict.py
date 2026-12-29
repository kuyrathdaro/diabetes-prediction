import pandas as pd

from ml import artifacts
from ml.base import ModelSpec


def predict(spec: ModelSpec, values: dict) -> dict:
    """Estimates the risk for one person and explains what moved it.

    `values` uses the API's field names. Unmeasured values are None.
    """
    trained = artifacts.load(spec.name)
    row = pd.DataFrame([spec.encode(values)], columns=list(spec.columns))
    probability = float(trained.pipeline.predict_proba(row)[0][1])
    return {
        "prediction": int(probability >= trained.cutoff),
        "probability": round(probability, 4),
        "cutoff": round(trained.cutoff, 4),
        "factors": explain(spec, trained, row, values),
    }


def explain(spec: ModelSpec, trained: artifacts.TrainedModel, row: pd.DataFrame, values: dict) -> list[dict]:
    """How far each given value moves the score from the dataset average.

    Positive impacts raise the estimated risk. Strongest first.
    """
    encoder, model = trained.pipeline[:-1], trained.pipeline[-1]
    effects = model.coef_[0] * (encoder.transform(row)[0] - trained.average)

    # One value can span several encoded columns, so add their effects together.
    # Names look like "Glucose", "remainder__HighBP", "groups__Age_7.0" or "bmi__BMI_sp_2".
    impacts = dict.fromkeys(spec.columns, 0.0)
    for name, effect in zip(encoder.get_feature_names_out(), effects):
        impacts[name.split("__")[-1].split("_")[0]] += float(effect)

    factors = [
        {"feature": spec.columns[column], "impact": round(impact, 4)}
        for column, impact in impacts.items()
        if values[spec.columns[column]] is not None
    ]
    return sorted(factors, key=lambda factor: abs(factor["impact"]), reverse=True)
