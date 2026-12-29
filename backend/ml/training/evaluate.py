"""Measures how good the models are on people they have not seen.

Uses 5-fold cross-validation. Training runs the same check.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from ml.base import ModelSpec
from ml.data import load_dataset
from ml.decision import average_for_age, averages_by_age, counts_as_higher

FOLDS = 5


def cross_validate(spec: ModelSpec, X: pd.DataFrame, y: pd.Series, algorithm: str) -> tuple[dict, list[dict]]:
    """Trains on four fifths, tests on the rest, five times.

    Returns the average scores, and the results of each group of people.
    """
    scores = []
    all_flagged = pd.Series(False, index=X.index)
    for train, test in StratifiedKFold(FOLDS, shuffle=True, random_state=0).split(X, y):
        pipeline = spec.algorithms[algorithm]().fit(X.iloc[train], y.iloc[train])
        probability = pipeline.predict_proba(X.iloc[test])[:, 1]
        # The cut-off and the averages come from the training part only, as they do in real use.
        averages = averages_by_age(spec, X.iloc[train], y.iloc[train])
        flagged = counts_as_higher(
            probability, spec.choose_cutoff(y.iloc[train]), average_for_age(spec, X.iloc[test], averages), spec.age_factor,
        )
        all_flagged.iloc[test] = flagged
        actual = y.iloc[test]
        scores.append({
            "recall": recall_score(actual, flagged),
            "precision": precision_score(actual, flagged, zero_division=0),
            "accuracy": accuracy_score(actual, flagged),
            "roc_auc": roc_auc_score(actual, probability),
        })
    metrics = {name: round(float(np.mean([score[name] for score in scores])), 4) for name in scores[0]}
    return metrics, count_by_group(spec, X, y == 1, all_flagged)


def count_by_group(spec: ModelSpec, X: pd.DataFrame, actual: pd.Series, flagged: pd.Series) -> list[dict]:
    """Counts instead of percentages, so that small groups can be recognised."""
    people = pd.DataFrame({"people": 1, "cases": actual, "flagged": flagged, "found": actual & flagged}).astype(int)
    return [
        {"by": by, "group": group, **counts}
        for by, name_groups in spec.groups.items()
        for group, counts in people.groupby(name_groups(X), observed=True).sum().to_dict("index").items()
    ]


def describe(metrics: dict, y: pd.Series) -> str:
    return "\n".join([
        f"  recall     {metrics['recall']:.1%}  of people with diabetes are found",
        f"  precision  {metrics['precision']:.1%}  of flagged people have diabetes",
        f"  accuracy   {metrics['accuracy']:.1%}  (always answering \"no\" scores {1 - y.mean():.1%})",
        f"  ROC AUC    {metrics['roc_auc']:.3f}  (0.5 is guessing, 1 is perfect)",
    ])


def describe_groups(groups: list[dict]) -> str:
    def share(part: int, whole: int) -> str:
        return f"{part / whole:.1%}" if whole else "-"

    lines = [f"  {'':18}{'with diabetes':>15}{'found':>9}{'flagged and right':>19}"]
    for group in groups:
        lines.append(
            f"  {group['by'] + ' ' + group['group']:18}{group['cases']:>15,}"
            f"{share(group['found'], group['cases']):>9}{share(group['found'], group['flagged']):>19}"
        )
    return "\n".join(lines)


def evaluate(spec: ModelSpec, algorithm: str):
    X, y = load_dataset(spec)
    print(f"{spec.name}, {algorithm}: {len(y):,} people, {FOLDS}-fold cross-validation")
    metrics, groups = cross_validate(spec, X, y, algorithm)
    print(describe(metrics, y))
    print(describe_groups(groups))
