import pandas as pd
import pytest
from fastapi.testclient import TestClient
from app.core.config import FEATURES
from app.core.model import load_model_and_scaler
from app.main import app

client = TestClient(app)

PATIENT = {
    "pregnancies": 6,
    "glucose": 148,
    "blood_pressure": 72,
    "skin_thickness": 35,
    "insulin": 90,
    "bmi": 33.6,
    "diabetes_pedigree": 0.627,
    "age": 50,
}


def predict(**changes):
    response = client.post("/predict-diabetes", json={**PATIENT, **changes})
    assert response.status_code == 200
    return response.json()["data"]


@pytest.mark.parametrize("glucose", [80, 148, 199])
def test_probability_agrees_with_prediction(glucose):
    data = predict(glucose=glucose)
    assert 0 <= data["probability"] <= 1
    assert data["prediction"] == int(data["probability"] > 0.5)


def test_factors_cover_every_value_strongest_first():
    factors = predict()["factors"]
    assert {factor["feature"] for factor in factors} == set(PATIENT)
    impacts = [abs(factor["impact"]) for factor in factors]
    assert impacts == sorted(impacts, reverse=True)


def test_unmeasured_values_are_scored_as_zero_and_not_explained():
    missing = predict(skin_thickness=None, insulin=None)
    model, scaler = load_model_and_scaler()
    values = {**PATIENT, "skin_thickness": 0, "insulin": 0}
    row = pd.DataFrame([list(values.values())], columns=FEATURES)
    expected = model.predict_proba(scaler.transform(row))[0][1]
    assert missing["probability"] == pytest.approx(expected, abs=1e-4)
    assert not {"skin_thickness", "insulin"} & {f["feature"] for f in missing["factors"]}
