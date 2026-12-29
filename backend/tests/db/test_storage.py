import json

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

from app.main import app
from db import settings
from db.engine import engine
from db.tables import metadata
from ml import artifacts, config, setup
from ml.registry import MODELS
from ml.training.train import train
from tests.people import LAB_PATIENT, SURVEY_PERSON

client = TestClient(app)


@pytest.fixture
def database_down(monkeypatch):
    settings.read_settings()
    unreachable = create_engine("postgresql+psycopg://nobody@127.0.0.1:1/none")
    for module in ("db.settings", "db.records", "db.engine", "app.core.auth"):
        monkeypatch.setattr(f"{module}.engine", lambda: unreachable)


def test_migrations_match_the_tables():
    with engine().connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), metadata) == []


def test_versions_from_before_the_database_are_imported(empty_storage):
    setup.prepare_storage()
    first, second = (train(MODELS["lab"], "logistic") for _ in range(2))
    (empty_storage / "lab" / "live.json").write_text(json.dumps({"version": first}))
    (empty_storage / "settings.json").write_text(json.dumps({"hidden": ["survey"]}))
    # Versions trained before these were added don't have them.
    file = empty_storage / "lab" / "versions" / first / "metadata.json"
    file.write_text(json.dumps({key: value for key, value in json.loads(file.read_text()).items() if key not in ("groups", "age_factor")}))
    details = artifacts.list_versions("lab")
    details[1].update(groups=None, age_factor=None)

    # The same files, but a new and empty database.
    with engine().begin() as connection:
        connection.execute(text("TRUNCATE model_settings, model_versions"))
    setup.prepare_storage()
    assert artifacts.list_versions("lab") == details
    assert artifacts.live_version("lab") == first
    assert settings.read_settings()["survey"].visible is False

    # Later starts keep what the admin chose since.
    artifacts.set_live("lab", second)
    settings.set_visible("survey", True)
    setup.prepare_storage()
    assert artifacts.live_version("lab") == second
    assert settings.read_settings()["survey"].visible is True


def test_setup_trains_only_what_is_missing(empty_storage):
    setup.prepare_storage()
    train(MODELS["lab"], "boosting")
    setup.train_missing()
    setup.train_missing()
    assert [version["algorithm"] for version in artifacts.list_versions("lab")] == ["boosting"]
    assert len(artifacts.list_versions("survey")) == 1


def test_setup_goes_on_without_datasets(empty_storage, monkeypatch, capsys):
    monkeypatch.setattr(config, "DATA_DIR", empty_storage)
    setup.prepare_storage()
    setup.train_missing()
    assert "not trained" in capsys.readouterr().out


def test_versions_with_deleted_files_are_not_offered(empty_storage):
    setup.prepare_storage()
    first, second = (train(MODELS["lab"], "logistic") for _ in range(2))
    (empty_storage / "lab" / "versions" / first / "model.joblib").unlink()
    assert [version["version"] for version in artifacts.list_versions("lab")] == [second]
    with pytest.raises(KeyError):
        artifacts.set_live("lab", first)


def test_no_health_values_reach_the_database():
    # Values that appear nowhere else.
    client.post("/predict-diabetes", json={**LAB_PATIENT, "bmi": 47.1234, "diabetes_pedigree": 1.98765})
    client.post("/predict-diabetes/survey", json={**SURVEY_PERSON, "bmi": 47.1234})
    with engine().connect() as connection:
        stored = "".join(str(connection.execute(table.select()).all()) for table in metadata.sorted_tables)
    assert "47.1234" not in stored and "1.98765" not in stored


def test_estimates_keep_working_when_the_database_is_down(database_down):
    assert client.post("/predict-diabetes", json=LAB_PATIENT).status_code == 200
    health = client.get("/health").json()["data"]
    assert health["database"] is False and health["ready"] is False


def test_the_admin_page_says_when_the_database_is_down(database_down, monkeypatch):
    monkeypatch.setattr("app.core.config.ADMIN_PASSWORD", "correct horse battery")
    response = client.get("/admin/models", headers={"Authorization": "Bearer x"})
    assert response.status_code == 503
    assert "127.0.0.1" not in response.text


def test_an_outage_before_any_settings_are_known_is_an_error(monkeypatch, database_down):
    monkeypatch.setattr(settings, "_last_known", {})
    with pytest.raises(OperationalError):
        settings.read_settings()
