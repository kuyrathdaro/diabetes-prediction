"""Trains the models and makes them live. Run from backend/: python -m ml.train [lab|survey] [--algorithm logistic|boosting]"""
import sklearn

from ml import artifacts
from ml.base import ModelSpec
from ml.cli import run_for_models
from ml.data import dataset_fingerprint, load_dataset
from ml.evaluate import cross_validate, describe

# More people give steadier explanations, but slow down every prediction.
BACKGROUND_PEOPLE = 100


def train(spec: ModelSpec, algorithm: str, make_live: bool = True) -> str:
    """Trains and saves a new version, and returns its id. The first version always goes live."""
    X, y = load_dataset(spec)
    metrics = cross_validate(spec, X, y, algorithm)

    # The saved model learns from everyone; the metrics above come from held-out people.
    pipeline = spec.algorithms[algorithm]().fit(X, y)
    if algorithm == "logistic":
        reference = {"average": pipeline[:-1].transform(X).mean(axis=0)}
    else:
        reference = {"background": X.sample(min(BACKGROUND_PEOPLE, len(X)), random_state=0).to_numpy()}
    trained = artifacts.TrainedModel(pipeline=pipeline, cutoff=spec.choose_cutoff(y), **reference)
    version = artifacts.save(spec.name, trained, {
        "model": spec.name,
        "algorithm": algorithm,
        "dataset": spec.dataset,
        "dataset_sha256": dataset_fingerprint(spec),
        "rows": len(y),
        "cutoff": trained.cutoff,
        "metrics": metrics,
        "scikit_learn": sklearn.__version__,
    })
    if make_live or artifacts.live_version(spec.name) is None:
        artifacts.set_live(spec.name, version)

    print(f"{spec.name}, {algorithm}: trained version {version} on {len(y):,} people")
    print(describe(metrics, y))
    return version


if __name__ == "__main__":
    run_for_models(train, "Train the prediction models and make them live.")
