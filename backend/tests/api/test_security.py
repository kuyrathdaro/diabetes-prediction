import pytest
from fastapi.testclient import TestClient

from app.main import app
from ml import artifacts
from ml.inference import loader
from tests.people import LAB_PATIENT, SURVEY_PERSON

client = TestClient(app)


def fail_with(error):
    def fail(*args):
        raise error
    return fail


def test_training_is_not_exposed():
    assert client.post("/train-model").status_code == 404


@pytest.mark.parametrize("field, low, high", [
    ("pregnancies", -1, 21),
    ("glucose", 39, 301),
    ("blood_pressure", 19, 201),
    ("skin_thickness", 0, 101),
    ("insulin", 0, 901),
    ("bmi", 9.9, 80.1),
    ("diabetes_pedigree", 0.04, 2.51),
    ("age", 17, 121),
])
def test_out_of_range_values_are_rejected(field, low, high):
    for value in (low, high):
        response = client.post("/predict-diabetes", json={**LAB_PATIENT, field: value})
        assert response.status_code == 422


@pytest.mark.parametrize("origin, allowed", [
    ("http://localhost:3000", "http://localhost:3000"),
    ("https://evil.example", None),
])
def test_only_known_sites_may_call_the_api(origin, allowed):
    response = client.options("/predict-diabetes", headers={
        "Origin": origin,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type",
    })
    assert response.headers.get("access-control-allow-origin") == allowed


@pytest.mark.parametrize("path, body", [
    ("/predict-diabetes", LAB_PATIENT),
    ("/predict-diabetes/survey", SURVEY_PERSON),
])
@pytest.mark.parametrize("error, status", [
    (FileNotFoundError("/secret/path"), 503),
    (RuntimeError("/secret/path"), 500),
])
def test_errors_hide_internal_details(monkeypatch, error, status, path, body):
    monkeypatch.setattr(loader, "_loaded", {})
    monkeypatch.setattr(artifacts, "load", fail_with(error))
    response = client.post(path, json=body)
    assert response.status_code == status
    assert "secret" not in response.text
