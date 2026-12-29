"""Made-up datasets, for demo mode and the tests.

The data follows known rules (for example, higher glucose means more diabetes).
It says nothing about real people, or about how good the real models are.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from ml.lab import LAB
from ml.survey import SURVEY


def write_datasets(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    make_lab_data(rng).to_csv(folder / LAB.dataset, index=False)
    make_survey_data(rng).to_csv(folder / SURVEY.dataset, index=False)


def draw_outcomes(rng, score):
    return (rng.random(len(score)) < 1 / (1 + np.exp(-score))).astype(int)


def make_lab_data(rng, n=800):
    df = pd.DataFrame({
        "Pregnancies": rng.integers(0, 12, n),
        "Glucose": rng.integers(70, 200, n),
        "BloodPressure": rng.integers(50, 110, n),
        "SkinThickness": rng.integers(10, 50, n) * (rng.random(n) > 0.3),
        "Insulin": rng.integers(20, 300, n) * (rng.random(n) > 0.5),
        "BMI": rng.uniform(18, 50, n).round(1),
        "DiabetesPedigreeFunction": rng.uniform(0.1, 1.5, n).round(3),
        "Age": rng.integers(21, 80, n),
    })
    df["Outcome"] = draw_outcomes(rng, 0.04 * (df.Glucose - 145) + 0.08 * (df.BMI - 32) + 0.02 * (df.Age - 45))
    return df


def make_survey_data(rng, n=6000):
    df = pd.DataFrame({
        "Age": rng.integers(1, 14, n),
        "BMI": rng.integers(16, 55, n),
        "GenHlth": rng.integers(1, 6, n),
        **{column: rng.integers(0, 2, n) for column in ("Sex", "HighBP", "HighChol", "HeartDiseaseorAttack", "DiffWalk", "PhysActivity", "FamilyHistory")},
    })
    df["Weight"] = rng.integers(5000, 50000, n)
    df["Diabetes"] = draw_outcomes(
        rng,
        -8.5 + 0.3 * df.Age + 0.05 * (df.BMI - 25) + 0.6 * df.GenHlth + 0.8 * df.HighBP + 0.7 * df.HighChol + 0.7 * df.HeartDiseaseorAttack + df.FamilyHistory,
    )
    return df
