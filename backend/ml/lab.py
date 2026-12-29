"""Lab model: Pima Indians Diabetes Database, 768 women, eight health values."""
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ml.base import ModelSpec
from ml.boosting import build_boosting

COLUMNS = {
    "Pregnancies": "pregnancies",
    "Glucose": "glucose",
    "BloodPressure": "blood_pressure",
    "SkinThickness": "skin_thickness",
    "Insulin": "insulin",
    "BMI": "bmi",
    "DiabetesPedigreeFunction": "diabetes_pedigree",
    "Age": "age",
}


def build_logistic():
    return make_pipeline(StandardScaler(), LogisticRegression())


def encode(values):
    # The dataset records unmeasured values as 0, so the model expects the same.
    return {column: float(values[field] or 0) for column, field in COLUMNS.items()}


LAB = ModelSpec(
    name="lab",
    dataset="diabetes.csv",
    target="Outcome",
    columns=COLUMNS,
    algorithms={"logistic": build_logistic, "boosting": build_boosting},
    encode=encode,
    # Lower than 50%, to miss fewer people with diabetes. It finds 73% of them instead of 57%,
    # and 63% instead of 73% of the flagged people have it.
    choose_cutoff=lambda targets: 0.35,
)
