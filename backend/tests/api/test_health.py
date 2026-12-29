from fastapi.testclient import TestClient

from app.main import app
from ml import artifacts, config
from ml.inference import loader


def test_models_are_loaded_at_startup(monkeypatch):
    monkeypatch.setattr(loader, "_loaded", {})
    with TestClient(app):
        assert set(loader._loaded) == {"lab", "survey"}


def test_health_names_the_loaded_versions():
    data = TestClient(app).get("/health").json()["data"]
    assert data == {"ready": True, "models": {name: artifacts.live_version(name) for name in ("lab", "survey")}}


def test_an_untrained_server_starts_and_says_it_is_not_ready(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["data"] == {"ready": False, "models": {"lab": None, "survey": None}}
