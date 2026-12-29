"""Trains both models on small made-up datasets, so the tests need no downloads.

They do need Postgres: DATABASE_URL must point at one. The tests work in a schema of their own,
which they remove afterwards, so they never touch the app's records.
"""
import uuid
from contextlib import contextmanager

import pytest
from sqlalchemy import text

from db import engine as database, settings
from ml import config
from ml.artifacts import TrainedModel
from ml.data import load_dataset
from ml.inference import loader
from ml.demo import write_datasets
from ml.registry import MODELS
from ml.survey import SURVEY
from ml.setup import prepare_storage
from ml.training.train import train


@pytest.fixture(scope="session", autouse=True)
def trained_models(tmp_path_factory):
    folder = tmp_path_factory.mktemp("backend")
    patch = pytest.MonkeyPatch()
    patch.setattr(config, "DATA_DIR", folder)
    patch.setattr(config, "MODELS_DIR", folder / "models")
    write_datasets(folder)
    with own_schema():
        prepare_storage()
        for spec in MODELS.values():
            train(spec, spec.default_algorithm)
        yield
    patch.undo()


@pytest.fixture
def phone_survey_version(monkeypatch):
    """Makes the live survey model one that was trained without the question about family."""
    version, trained = loader.live_model("survey")
    X, y, _ = load_dataset(SURVEY)
    X = X.drop(columns="FamilyHistory")
    pipeline = SURVEY.algorithms["logistic"]().fit(X, y)
    old = {key: value for key, value in vars(trained).items() if key != "dataset"}
    old.update(pipeline=pipeline, average=pipeline[:-1].transform(X).mean(axis=0))
    monkeypatch.setitem(loader._loaded, "survey", (version, TrainedModel(**old)))


@pytest.fixture
def empty_storage(monkeypatch, tmp_path):
    """A new database without tables, and an empty models folder. Returns the folder."""
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    monkeypatch.setattr(loader, "_loaded", {})
    monkeypatch.setattr(settings, "_last_known", {})
    with own_schema():
        yield tmp_path


@contextmanager
def own_schema():
    """Points the app at a new, empty schema, and removes it afterwards."""
    before = database.SCHEMA
    database.SCHEMA = f"test_{uuid.uuid4().hex[:12]}"
    database.engine.cache_clear()
    try:
        yield
    finally:
        with database.engine().begin() as connection:
            connection.execute(text(f'DROP SCHEMA IF EXISTS "{database.SCHEMA}" CASCADE'))
        database.engine().dispose()
        database.SCHEMA = before
        database.engine.cache_clear()
