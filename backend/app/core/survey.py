"""The survey model: estimates risk from answers that need no blood test."""
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder, SplineTransformer

from app.core.config import SURVEY_DATA_PATH, SURVEY_MODEL_PATH
from app.schemas.survey import SurveyInput

# Column in the CDC dataset -> field in SurveyInput
COLUMNS = {
    "Age": "age",
    "Sex": "sex",
    "BMI": "bmi",
    "GenHlth": "general_health",
    "HighBP": "high_blood_pressure",
    "HighChol": "high_cholesterol",
    "HeartDiseaseorAttack": "heart_disease",
    "DiffWalk": "difficulty_walking",
    "PhysActivity": "physical_activity",
}
TARGET = "Diabetes_binary"
# Risk rises unevenly with BMI, and levels off above the last value.
BMI_KNOTS = np.array([[18], [22], [25], [30], [35], [40], [50]])


def train_survey_model():
    df = pd.read_csv(SURVEY_DATA_PATH)
    encoder = ColumnTransformer(
        [
            ("bmi", SplineTransformer(degree=1, knots=BMI_KNOTS, extrapolation="constant", include_bias=False), ["BMI"]),
            ("groups", OneHotEncoder(drop="first", sparse_output=False), ["GenHlth", "Age"]),
        ],
        remainder="passthrough",
    )
    encoded = encoder.fit_transform(df[list(COLUMNS)].astype(float))
    model = LogisticRegression(max_iter=2000).fit(encoded, df[TARGET])

    os.makedirs(os.path.dirname(SURVEY_MODEL_PATH), exist_ok=True)
    joblib.dump(
        {
            "encoder": encoder,
            "model": model,
            "average": encoded.mean(axis=0),
            # Only 14% of the survey has diabetes, so a 50% cut-off would miss most cases.
            # Estimates above the survey average count as higher risk.
            "cutoff": float(df[TARGET].mean()),
        },
        SURVEY_MODEL_PATH,
    )


def load_survey_model():
    return joblib.load(SURVEY_MODEL_PATH)


def age_group(age: int) -> int:
    """The survey's groups: 1 = 18-24, 2 = 25-29, then 5-year steps up to 13 = 80 or older."""
    return 1 if age < 25 else min((age - 25) // 5 + 2, 13)


def predict_survey(bundle, answers: SurveyInput):
    values = answers.model_dump()
    coded = {**values, "age": age_group(answers.age), "sex": int(answers.sex == "male")}
    row = pd.DataFrame([{column: float(coded[field]) for column, field in COLUMNS.items()}])

    encoder, model = bundle["encoder"], bundle["model"]
    encoded = encoder.transform(row)
    probability = float(model.predict_proba(encoded)[0][1])

    # One question can span several encoded columns, so add their effects together.
    effects = model.coef_[0] * (encoded[0] - bundle["average"])
    impacts = dict.fromkeys(COLUMNS, 0.0)
    for name, effect in zip(encoder.get_feature_names_out(), effects):
        # Names look like "remainder__HighBP", "groups__Age_7.0" or "bmi__BMI_sp_2".
        impacts[name.split("__")[1].split("_")[0]] += effect

    return {
        "input": values,
        "prediction": int(probability >= bundle["cutoff"]),
        "probability": round(probability, 4),
        "cutoff": round(bundle["cutoff"], 4),
        "factors": sorted(
            ({"feature": COLUMNS[column], "impact": round(float(impact), 4)} for column, impact in impacts.items()),
            key=lambda factor: abs(factor["impact"]),
            reverse=True,
        ),
    }
