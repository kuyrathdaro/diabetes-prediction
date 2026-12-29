import time
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update

from app.core import auth, config as app_config, training
from app.main import app
from db.engine import engine
from db.tables import admin_sessions
from ml import artifacts, config
from tests.people import LAB_PATIENT, SURVEY_PERSON

PASSWORD = "correct horse battery"
client = TestClient(app)


@pytest.fixture(autouse=True)
def admin_enabled(monkeypatch):
    monkeypatch.setattr(app_config, "ADMIN_PASSWORD", PASSWORD)
    monkeypatch.setattr(training, "_job", None)
    auth._failures.clear()


@pytest.fixture
def admin():
    token = client.post("/admin/login", json={"password": PASSWORD}).json()["data"]["token"]
    return {"Authorization": f"Bearer {token}"}


def state(admin):
    data = client.get("/admin/models", headers=admin).json()["data"]
    return {model["name"]: model for model in data["models"]}, data["job"]


def wait_for_training(admin):
    for _ in range(200):
        job = state(admin)[1]
        if job["status"] != "running":
            return job
        time.sleep(0.05)
    raise AssertionError("Training did not finish")


ROUTES = [
    ("GET", "/admin/models", None),
    ("POST", "/admin/models/lab/train", {"algorithm": "logistic"}),
    ("POST", "/admin/models/lab/visible", {"visible": False}),
    ("POST", "/admin/models/lab/live", {"version": "x"}),
    ("POST", "/admin/logout", None),
]


@pytest.mark.parametrize("method, path, body", ROUTES)
@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}, {"Authorization": "Bearer "}])
def test_every_admin_route_needs_a_login(method, path, body, headers):
    assert client.request(method, path, json=body, headers=headers).status_code == 401


def test_all_admin_routes_are_covered_above():
    paths = {path for path in app.openapi()["paths"] if path.startswith("/admin")}
    assert paths - {"/admin/login"} == {path.replace("/lab/", "/{name}/") for _, path, _ in ROUTES}


@pytest.mark.parametrize("password", ["", "short"])
def test_admin_is_off_without_a_strong_password(monkeypatch, password):
    monkeypatch.setattr(app_config, "ADMIN_PASSWORD", password)
    assert client.post("/admin/login", json={"password": password}).status_code == 503
    assert client.get("/admin/models").status_code == 503


def test_wrong_passwords_lock_the_login():
    for _ in range(auth.MAX_FAILURES):
        assert client.post("/admin/login", json={"password": "wrong"}).status_code == 401
    assert client.post("/admin/login", json={"password": PASSWORD}).status_code == 429


def test_sessions_end(admin):
    assert client.post("/admin/logout", headers=admin).status_code == 200
    assert client.get("/admin/models", headers=admin).status_code == 401


def test_sessions_expire(admin):
    with engine().begin() as connection:
        connection.execute(update(admin_sessions).values(expires_at=datetime.now(timezone.utc)))
    assert client.get("/admin/models", headers=admin).status_code == 401


def test_sessions_survive_a_restart(admin):
    engine().dispose()
    with TestClient(app) as restarted:
        assert restarted.get("/admin/models", headers=admin).status_code == 200


def test_changing_the_password_ends_every_session(admin, monkeypatch):
    monkeypatch.setattr(app_config, "ADMIN_PASSWORD", "another long password")
    assert client.get("/admin/models", headers=admin).status_code == 401


def test_the_session_token_itself_is_not_stored(admin):
    token = admin["Authorization"].removeprefix("Bearer ")
    with engine().connect() as connection:
        assert token not in connection.execute(select(admin_sessions.c.token_hash)).scalars().all()


def test_activity_lists_what_the_admin_did(admin):
    live = state(admin)[0]["lab"]["live"]
    client.post("/admin/models/lab/live", json={"version": live}, headers=admin)
    client.post("/admin/models/survey/visible", json={"visible": False}, headers=admin)
    client.post("/admin/models/survey/visible", json={"visible": True}, headers=admin)
    activity = client.get("/admin/models", headers=admin).json()["data"]["activity"]
    assert [(entry["action"], entry["model"], entry["version"]) for entry in activity[:4]] == [
        ("shown", "survey", None), ("hidden", "survey", None), ("made_live", "lab", live), ("signed_in", None, None),
    ]


def test_estimates_are_counted_per_version(admin):
    before = state(admin)[0]["lab"]
    for _ in range(3):
        client.post("/predict-diabetes", json=LAB_PATIENT)
    client.post("/predict-diabetes", json={**LAB_PATIENT, "age": 5})
    after = state(admin)[0]["lab"]
    assert len(after["daily_estimates"]) == 30
    assert after["daily_estimates"][-1]["count"] == before["daily_estimates"][-1]["count"] + 3
    assert after["estimates_by_version"][after["live"]] == before["estimates_by_version"].get(after["live"], 0) + 3


@pytest.mark.parametrize("name, path, body", [
    ("lab", "/predict-diabetes", LAB_PATIENT), ("survey", "/predict-diabetes/survey", SURVEY_PERSON),
])
def test_trying_other_values_is_not_counted(admin, name, path, body):
    before = state(admin)[0][name]["daily_estimates"]
    tried = client.post(f"{path}?what_if=true", json=body)
    assert tried.status_code == 200
    assert state(admin)[0][name]["daily_estimates"] == before
    assert tried.json()["data"] == client.post(path, json=body).json()["data"]


@pytest.mark.parametrize("algorithm", ["logistic", "boosting"])
def test_training_adds_a_version_that_waits_until_it_is_made_live(admin, algorithm):
    before = state(admin)[0]["lab"]
    assert client.post("/admin/models/lab/train", json={"algorithm": algorithm}, headers=admin).status_code == 202
    job = wait_for_training(admin)
    assert job["status"] == "done"

    after = state(admin)[0]["lab"]
    assert after["versions"][0]["algorithm"] == algorithm
    assert after["live"] == before["live"] != job["version"]
    assert [version["version"] for version in after["versions"]] == [job["version"], *(v["version"] for v in before["versions"])]

    for version in (job["version"], before["live"]):
        response = client.post("/admin/models/lab/live", json={"version": version}, headers=admin)
        assert response.status_code == 200
        assert state(admin)[0]["lab"]["live"] == version
        response = client.post("/predict-diabetes", json=LAB_PATIENT)
        assert response.status_code == 200
        assert response.json()["data"]["model_version"] == version
        assert {factor["feature"] for factor in response.json()["data"]["factors"]} == set(LAB_PATIENT)


def test_only_one_training_runs_at_a_time(admin, monkeypatch):
    monkeypatch.setattr(training, "_job", {"model": "survey", "status": "running", "version": None})
    assert client.post("/admin/models/lab/train", json={"algorithm": "logistic"}, headers=admin).status_code == 409


def test_failed_training_hides_details_and_keeps_the_live_model(admin, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("/secret/path")

    monkeypatch.setattr(training, "train", fail)
    live = artifacts.live_version("lab")
    client.post("/admin/models/lab/train", json={"algorithm": "logistic"}, headers=admin)
    assert wait_for_training(admin) == {"model": "lab", "status": "failed", "version": None}
    assert artifacts.live_version("lab") == live


def test_missing_dataset_is_reported(admin, monkeypatch, tmp_path):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    assert state(admin)[0]["lab"]["dataset_ready"] is False
    assert client.post("/admin/models/lab/train", json={"algorithm": "logistic"}, headers=admin).status_code == 409


@pytest.mark.parametrize("name, version, status", [("lab", "../../survey", 404), ("lab", "nope", 404), ("nope", "x", 404)])
def test_unknown_models_and_versions_are_rejected(admin, name, version, status):
    assert client.post(f"/admin/models/{name}/live", json={"version": version}, headers=admin).status_code == status


def test_unknown_algorithms_are_rejected(admin):
    assert client.post("/admin/models/lab/train", json={"algorithm": "magic"}, headers=admin).status_code == 422
    assert state(admin)[1] is None


def test_turning_a_model_off_hides_and_refuses_it(admin):
    def set_visible(name, visible):
        return client.post(f"/admin/models/{name}/visible", json={"visible": visible}, headers=admin).status_code

    def visible():
        return client.get("/models").json()["data"]["models"]

    assert visible() == ["lab", "survey"]
    try:
        assert set_visible("lab", False) == 200
        assert visible() == ["survey"]
        assert state(admin)[0]["lab"]["visible"] is False
        assert client.post("/predict-diabetes", json=LAB_PATIENT).status_code == 403
        assert client.post("/predict-diabetes/survey", json=SURVEY_PERSON).status_code == 200
        assert set_visible("survey", False) == 409
        assert visible() == ["survey"]
    finally:
        assert set_visible("lab", True) == 200
    assert client.post("/predict-diabetes", json=LAB_PATIENT).status_code == 200
