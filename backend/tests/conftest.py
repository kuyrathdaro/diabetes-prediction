"""Trains both models on small made-up datasets, so the tests need no downloads.

The data follows known rules (for example, higher glucose means more diabetes),
which the tests rely on. It says nothing about how good the real models are:
use `python -m ml.evaluate` for that.
"""
import numpy as np
import pandas as pd
import pytest

from ml import config
from ml.lab import LAB
from ml.survey import SURVEY
from ml.training.train import train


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
        **{column: rng.integers(0, 2, n) for column in ("Sex", "HighBP", "HighChol", "HeartDiseaseorAttack", "DiffWalk", "PhysActivity")},
    })
    df["Diabetes_binary"] = draw_outcomes(
        rng,
        -7.5 + 0.25 * df.Age + 0.05 * (df.BMI - 25) + 0.6 * df.GenHlth + 0.8 * df.HighBP + 0.7 * df.HighChol + 0.7 * df.HeartDiseaseorAttack,
    )
    return df


@pytest.fixture(scope="session", autouse=True)
def trained_models(tmp_path_factory):
    folder = tmp_path_factory.mktemp("backend")
    patch = pytest.MonkeyPatch()
    patch.setattr(config, "DATA_DIR", folder)
    patch.setattr(config, "MODELS_DIR", folder / "models")

    rng = np.random.default_rng(0)
    make_lab_data(rng).to_csv(folder / LAB.dataset, index=False)
    make_survey_data(rng).to_csv(folder / SURVEY.dataset, index=False)
    for spec in (LAB, SURVEY):
        train(spec, spec.default_algorithm)
    yield
    patch.undo()
