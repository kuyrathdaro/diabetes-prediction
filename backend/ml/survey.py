"""Survey model: NHANES 2007-2018, ten questions without a blood test. See nhanes.py for the data.

The target is diabetes, also when only the blood test of the survey shows it.
Versions trained before NHANES learned from a CDC phone survey (BRFSS 2015), without FamilyHistory.
They keep working: predictions only use the columns that a version was trained with.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, SplineTransformer

from ml.base import ModelSpec
from ml.boosting import build_boosting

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
    "FamilyHistory": "family_history",
}
# Risk rises unevenly with BMI, and levels off above the last value.
BMI_KNOTS = np.array([[18], [22], [25], [30], [35], [40], [50]])


def build_logistic():
    encoder = ColumnTransformer(
        [
            ("bmi", SplineTransformer(degree=1, knots=BMI_KNOTS, extrapolation="constant", include_bias=False), ["BMI"]),
            ("groups", OneHotEncoder(drop="first", sparse_output=False), ["GenHlth", "Age"]),
        ],
        remainder="passthrough",
    )
    return make_pipeline(encoder, LogisticRegression(max_iter=2000))


def age_group(age: int) -> int:
    """The survey's groups: 1 = 18-24, 2 = 25-29, then 5-year steps up to 13 = 80 or older."""
    return 1 if age < 25 else min((age - 25) // 5 + 2, 13)


def encode(values):
    coded = {**values, "age": age_group(values["age"]), "sex": values["sex"] == "male"}
    return {column: np.nan if coded[field] is None else float(coded[field]) for column, field in COLUMNS.items()}


SURVEY = ModelSpec(
    name="survey",
    dataset="nhanes.csv",
    target="Diabetes",
    columns=COLUMNS,
    algorithms={"logistic": build_logistic, "boosting": build_boosting},
    encode=encode,
    # Only 12% of adults have diabetes, so a 50% cut-off would miss most cases.
    # Estimates above the survey average count as higher risk. Young people seldom get there, so twice
    # the average for their own age counts too.
    choose_cutoff=lambda targets, weights: float(np.average(targets, weights=weights)),
    groups={
        # The limits are the survey's age groups, see age_group().
        "Age": lambda X: pd.cut(
            X["Age"], [0, 3, 6, 9, 12, 13], labels=["20 to 34", "35 to 49", "50 to 64", "65 to 79", "80 and over"],
        ),
        "Sex": lambda X: X["Sex"].map({0: "Women", 1: "Men"}),
    },
    age_column="Age",
    age_factor=2,
    # NHANES asks some groups more often, such as older people. Without weights, the estimates are too high.
    weight_column="Weight",
)
