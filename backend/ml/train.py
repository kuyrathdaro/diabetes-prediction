"""Trains and saves the models. Run from backend/: python -m ml.train [lab|survey]"""
from datetime import datetime, timezone

import sklearn

from ml import artifacts
from ml.base import ModelSpec
from ml.cli import run_for_models
from ml.data import dataset_fingerprint, load_dataset
from ml.evaluate import cross_validate, describe


def train(spec: ModelSpec):
    X, y = load_dataset(spec)
    metrics = cross_validate(spec, X, y)

    # The saved model learns from everyone; the metrics above come from held-out people.
    pipeline = spec.build().fit(X, y)
    trained = artifacts.TrainedModel(
        pipeline=pipeline,
        cutoff=spec.choose_cutoff(y),
        average=pipeline[:-1].transform(X).mean(axis=0),
    )
    artifacts.save(spec.name, trained, {
        "model": spec.name,
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dataset": spec.dataset,
        "dataset_sha256": dataset_fingerprint(spec),
        "rows": len(y),
        "cutoff": trained.cutoff,
        "metrics": metrics,
        "scikit_learn": sklearn.__version__,
    })
    print(f"{spec.name}: trained on {len(y):,} people, saved to {artifacts.model_dir(spec.name)}")
    print(describe(metrics, y))


if __name__ == "__main__":
    run_for_models(train, "Train the prediction models.")
