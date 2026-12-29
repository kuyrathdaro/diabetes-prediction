import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.people import SURVEY_PERSON

client = TestClient(app)
HEALTHY = {"age": 35, "bmi": 23, "general_health": 1, "high_blood_pressure": False, "high_cholesterol": False}


def post(**changes):
    return client.post("/predict-diabetes/survey", json={**SURVEY_PERSON, **changes})


def predict(**changes):
    response = post(**changes)
    assert response.status_code == 200
    return response.json()["data"]


def test_prediction_compares_with_the_average():
    high, low = predict(general_health=5, bmi=45), predict(**HEALTHY)
    assert high["cutoff"] == low["cutoff"] < 0.5
    assert high["prediction"] == 1 and high["probability"] > high["cutoff"]
    assert low["prediction"] == 0 and low["probability"] < low["cutoff"]


def test_every_answer_is_explained_strongest_first():
    factors = predict()["factors"]
    assert {factor["feature"] for factor in factors} == set(SURVEY_PERSON)
    impacts = [abs(factor["impact"]) for factor in factors]
    assert impacts == sorted(impacts, reverse=True)


@pytest.mark.parametrize("change", [
    {"high_blood_pressure": True}, {"high_cholesterol": True}, {"heart_disease": True}, {"general_health": 5}, {"bmi": 45}, {"age": 75},
])
def test_risk_factors_raise_the_estimate(change):
    assert predict(**{**HEALTHY, **change})["probability"] > predict(**HEALTHY)["probability"]


@pytest.mark.parametrize("change", [
    {"age": 17}, {"age": 121}, {"bmi": 11}, {"bmi": 81}, {"general_health": 0}, {"general_health": 6},
    {"sex": "x"}, {"heart_disease": 2}, {"heart_disease": None},
])
def test_invalid_answers_are_rejected(change):
    assert post(**change).status_code == 422
