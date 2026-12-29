import pytest
from fastapi.testclient import TestClient
from app.api.v1 import predict as predict_module
from app.main import app
from tests.test_prediction_details import PATIENT

client = TestClient(app)


def fail_with(error):
    def fail():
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
        response = client.post("/predict-diabetes", json={**PATIENT, field: value})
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


@pytest.mark.parametrize("error, status", [
    (FileNotFoundError("/secret/path"), 503),
    (RuntimeError("/secret/path"), 500),
])
def test_errors_hide_internal_details(monkeypatch, error, status):
    monkeypatch.setattr(predict_module, "load_model_and_scaler", fail_with(error))
    response = client.post("/predict-diabetes", json=PATIENT)
    assert response.status_code == status
    assert "secret" not in response.text
