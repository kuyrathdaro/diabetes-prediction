import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.people import PHONE_SURVEY_PERSON, SURVEY_PERSON, YOUNG_PERSON_AT_RISK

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


def test_young_people_are_compared_with_their_own_age():
    young = predict(**YOUNG_PERSON_AT_RISK)
    assert 2 * young["age_average"] <= young["probability"] < young["cutoff"]
    assert young["prediction"] == 1 and young["high_for_age"] is True

    healthy = predict(**{**HEALTHY, "age": 22})
    assert healthy["age_average"] == young["age_average"]
    assert healthy["prediction"] == 0 and healthy["high_for_age"] is False


def test_above_the_average_is_not_only_high_for_the_age():
    high = predict(general_health=5, bmi=45)
    assert high["prediction"] == 1 and high["high_for_age"] is False


def test_the_message_says_what_the_estimate_is_compared_with():
    assert post(**YOUNG_PERSON_AT_RISK).json()["message"] == "High for this age"
    assert post(**HEALTHY).json()["message"] == "Below the survey average"
    assert post(general_health=5, bmi=45).json()["message"] == "Above the survey average"


def test_every_answer_is_explained_strongest_first():
    factors = predict()["factors"]
    assert {factor["feature"] for factor in factors} == set(SURVEY_PERSON)
    impacts = [abs(factor["impact"]) for factor in factors]
    assert impacts == sorted(impacts, reverse=True)


@pytest.mark.parametrize("change", [
    {"high_blood_pressure": True}, {"high_cholesterol": True}, {"heart_disease": True}, {"family_history": True}, {"general_health": 5}, {"bmi": 45}, {"age": 75},
])
def test_risk_factors_raise_the_estimate(change):
    assert predict(**{**HEALTHY, **change})["probability"] > predict(**HEALTHY)["probability"]


@pytest.mark.parametrize("change", [
    {"age": 17}, {"age": 121}, {"bmi": 11}, {"bmi": 81}, {"general_health": 0}, {"general_health": 6},
    {"sex": "x"}, {"heart_disease": 2}, {"heart_disease": None}, {"family_history": None}, {"family_history": 2},
])
def test_invalid_answers_are_rejected(change):
    assert post(**change).status_code == 422


def test_a_missing_answer_is_named():
    response = client.post("/predict-diabetes/survey", json=PHONE_SURVEY_PERSON)
    assert response.status_code == 422
    assert response.json()["detail"] == "family_history is required."


def test_a_version_from_the_phone_survey_keeps_its_own_questions(phone_survey_version):
    assert client.get("/models").json()["data"]["datasets"] == {"lab": "diabetes.csv", "survey": None}
    data = client.post("/predict-diabetes/survey", json=PHONE_SURVEY_PERSON).json()["data"]
    assert {factor["feature"] for factor in data["factors"]} == set(PHONE_SURVEY_PERSON)
    # The new question changes nothing for it.
    assert predict(family_history=True)["probability"] == data["probability"]
