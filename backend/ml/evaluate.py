"""Measures how good the models are, and saves nothing.

Run from backend/: python -m ml.evaluate [lab|survey] [--algorithm logistic|boosting]
"""
from ml.cli import run_for_models
from ml.training.evaluate import evaluate

if __name__ == "__main__":
    run_for_models(evaluate, "Measure how good the models are.")
