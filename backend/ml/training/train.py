"""Trains a model and saves it as a new version."""
import numpy as np
import sklearn

from ml import artifacts
from ml.base import ModelSpec
from ml.data import dataset_fingerprint, load_dataset
from ml.decision import averages_by_age
from ml.training.evaluate import cross_validate, describe, fit

# More people give steadier explanations, but slow down every prediction.
BACKGROUND_PEOPLE = 100


def train(spec: ModelSpec, algorithm: str, make_live: bool = True) -> str:
    """Trains and saves a new version, and returns its id. The first version always goes live."""
    X, y, weights = load_dataset(spec)
    metrics, groups = cross_validate(spec, X, y, weights, algorithm)

    # The saved model learns from everyone; the metrics above come from held-out people.
    pipeline = fit(spec, algorithm, X, y, weights)
    if algorithm == "logistic":
        reference = {"average": np.average(pipeline[:-1].transform(X), axis=0, weights=weights)}
    else:
        reference = {"background": X.sample(min(BACKGROUND_PEOPLE, len(X)), weights=weights, random_state=0).to_numpy()}
    trained = artifacts.TrainedModel(
        pipeline=pipeline, cutoff=spec.choose_cutoff(y, weights), **reference,
        age_averages=averages_by_age(spec, X, y, weights), age_factor=spec.age_factor, dataset=spec.dataset,
    )
    version = artifacts.save(spec.name, trained, {
        "model": spec.name,
        "algorithm": algorithm,
        "dataset": spec.dataset,
        "dataset_sha256": dataset_fingerprint(spec),
        "rows": len(y),
        "cutoff": trained.cutoff,
        "age_factor": trained.age_factor,
        "metrics": metrics,
        "groups": groups,
        "scikit_learn": sklearn.__version__,
    })
    if make_live or artifacts.live_version(spec.name) is None:
        artifacts.set_live(spec.name, version)

    print(f"{spec.name}, {algorithm}: trained version {version} on {len(y):,} people")
    print(describe(metrics, y))
    return version
