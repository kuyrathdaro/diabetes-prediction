"""Trains the models and makes them live.

Run from backend/: python -m ml.train [lab|survey] [--algorithm logistic|boosting]
"""
from db.records import record_activity
from ml.base import ModelSpec
from ml.cli import run_for_models
from ml.setup import prepare_storage
from ml.training.train import train


def train_and_record(spec: ModelSpec, algorithm: str):
    version = train(spec, algorithm)
    record_activity("trained", "command", spec.name, version)
    record_activity("made_live", "command", spec.name, version)


if __name__ == "__main__":
    prepare_storage()
    run_for_models(train_and_record, "Train the prediction models and make them live.")
