"""Measures how good the models are on people they have not seen.

Run from backend/: python -m ml.evaluate [lab|survey] [--algorithm logistic|boosting]
Uses 5-fold cross-validation and saves nothing. Training runs the same check.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from ml.base import ModelSpec
from ml.cli import run_for_models
from ml.data import load_dataset

FOLDS = 5


def cross_validate(spec: ModelSpec, X: pd.DataFrame, y: pd.Series, algorithm: str) -> dict:
    """Trains on four fifths, tests on the rest, five times, and averages the scores."""
    scores = []
    for train, test in StratifiedKFold(FOLDS, shuffle=True, random_state=0).split(X, y):
        pipeline = spec.algorithms[algorithm]().fit(X.iloc[train], y.iloc[train])
        probability = pipeline.predict_proba(X.iloc[test])[:, 1]
        # The cut-off comes from the training part only, as it does in real use.
        flagged = probability >= spec.choose_cutoff(y.iloc[train])
        actual = y.iloc[test]
        scores.append({
            "recall": recall_score(actual, flagged),
            "precision": precision_score(actual, flagged, zero_division=0),
            "accuracy": accuracy_score(actual, flagged),
            "roc_auc": roc_auc_score(actual, probability),
        })
    return {name: round(float(np.mean([score[name] for score in scores])), 4) for name in scores[0]}


def describe(metrics: dict, y: pd.Series) -> str:
    return "\n".join([
        f"  recall     {metrics['recall']:.1%}  of people with diabetes are found",
        f"  precision  {metrics['precision']:.1%}  of flagged people have diabetes",
        f"  accuracy   {metrics['accuracy']:.1%}  (always answering \"no\" scores {1 - y.mean():.1%})",
        f"  ROC AUC    {metrics['roc_auc']:.3f}  (0.5 is guessing, 1 is perfect)",
    ])


def evaluate(spec: ModelSpec, algorithm: str):
    X, y = load_dataset(spec)
    print(f"{spec.name}, {algorithm}: {len(y):,} people, {FOLDS}-fold cross-validation")
    print(describe(cross_validate(spec, X, y, algorithm), y))


if __name__ == "__main__":
    run_for_models(evaluate, "Measure how good the models are.")
