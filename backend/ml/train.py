"""Trains the models and makes them live.

Run from backend/: python -m ml.train [lab|survey] [--algorithm logistic|boosting]
"""
from ml.cli import run_for_models
from ml.training.train import train

if __name__ == "__main__":
    run_for_models(train, "Train the prediction models and make them live.")
