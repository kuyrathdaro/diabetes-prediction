import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.people import LAB_PATIENT

client = TestClient(app)


def predict(**changes):
    response = client.post("/predict-diabetes", json={**LAB_PATIENT, **changes})
    assert response.status_code == 200
    return response.json()["data"]


@pytest.mark.parametrize("glucose, prediction", [(80, 0), (199, 1)])
def test_prediction_follows_the_cutoff(glucose, prediction):
    data = predict(glucose=glucose)
    assert data["cutoff"] == 0.35
    assert data["prediction"] == prediction == int(data["probability"] >= 0.35)


def test_factors_cover_every_value_strongest_first():
    factors = predict()["factors"]
    assert {factor["feature"] for factor in factors} == set(LAB_PATIENT)
    impacts = [abs(factor["impact"]) for factor in factors]
    assert impacts == sorted(impacts, reverse=True)


def test_unmeasured_values_are_accepted_and_not_explained():
    factors = predict(skin_thickness=None, insulin=None)["factors"]
    assert {factor["feature"] for factor in factors} == set(LAB_PATIENT) - {"skin_thickness", "insulin"}


def test_ages_are_not_compared():
    data = client.post("/predict-diabetes", json=LAB_PATIENT).json()["data"]
    assert data["age_average"] is None and data["high_for_age"] is False


def test_the_message_is_not_a_diagnosis():
    message = client.post("/predict-diabetes", json={**LAB_PATIENT, "glucose": 199}).json()["message"]
    assert message == "Higher estimated risk"
