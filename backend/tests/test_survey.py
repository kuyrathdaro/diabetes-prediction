import pytest
from fastapi.testclient import TestClient
from app.api.v1 import predict as predict_module
from app.core.survey import age_group
from app.main import app

client = TestClient(app)

PERSON = {
    "age": 62,
    "sex": "female",
    "bmi": 31.5,
    "general_health": 3,
    "high_blood_pressure": True,
    "high_cholesterol": True,
    "heart_disease": False,
    "difficulty_walking": False,
    "physical_activity": True,
}


def post(**changes):
    return client.post("/predict-diabetes/survey", json={**PERSON, **changes})


def predict(**changes):
    response = post(**changes)
    assert response.status_code == 200
    return response.json()["data"]


@pytest.mark.parametrize("age, group", [(18, 1), (24, 1), (25, 2), (29, 2), (30, 3), (64, 9), (65, 10), (79, 12), (80, 13), (120, 13)])
def test_ages_map_to_the_survey_groups(age, group):
    assert age_group(age) == group


def test_prediction_compares_with_the_survey_average():
    high = predict()
    low = predict(age=22, bmi=21, general_health=1, high_blood_pressure=False, high_cholesterol=False)
    assert high["cutoff"] == low["cutoff"] == pytest.approx(0.1393, abs=0.001)
    assert high["prediction"] == 1 and high["probability"] > high["cutoff"]
    assert low["prediction"] == 0 and low["probability"] < 0.02


def test_every_answer_is_explained_strongest_first():
    factors = predict()["factors"]
    assert {factor["feature"] for factor in factors} == set(PERSON)
    impacts = [abs(factor["impact"]) for factor in factors]
    assert impacts == sorted(impacts, reverse=True)


@pytest.mark.parametrize("change", [
    {"high_blood_pressure": True}, {"high_cholesterol": True}, {"heart_disease": True}, {"general_health": 5}, {"bmi": 40}, {"age": 70},
])
def test_known_risk_factors_raise_the_estimate(change):
    healthy = dict(age=35, bmi=23, general_health=1, high_blood_pressure=False, high_cholesterol=False)
    assert predict(**{**healthy, **change})["probability"] > predict(**healthy)["probability"]


@pytest.mark.parametrize("change", [
    {"age": 17}, {"age": 121}, {"bmi": 11}, {"bmi": 81}, {"general_health": 0}, {"general_health": 6}, {"sex": "x"}, {"heart_disease": 2}, {"heart_disease": None},
])
def test_invalid_answers_are_rejected(change):
    assert post(**change).status_code == 422


def test_untrained_model_is_reported(monkeypatch):
    def missing():
        raise FileNotFoundError("/secret/path")
    monkeypatch.setattr(predict_module, "load_survey_model", missing)
    response = post()
    assert response.status_code == 503
    assert "secret" not in response.text
