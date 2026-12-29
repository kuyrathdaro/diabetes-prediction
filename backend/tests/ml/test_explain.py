import numpy as np
import pytest

from ml.data import load_dataset
from ml.inference.explain import shapley
from ml.lab import LAB


def test_shapley_matches_the_weights_of_a_linear_model():
    rng = np.random.default_rng(1)
    weights, person, background = rng.normal(size=5), rng.normal(size=5), rng.normal(size=(20, 5))
    impacts = shapley(lambda rows: rows @ weights, person, background)
    assert impacts == pytest.approx(weights * (person - background.mean(axis=0)))


def test_shapley_adds_up_to_the_change_in_score():
    X, y, _ = load_dataset(LAB)
    model = LAB.algorithms["boosting"]().fit(X.to_numpy(), y)
    person, background = X.to_numpy()[0], X.to_numpy()[1:31]
    impacts = shapley(model.decision_function, person, background)
    change = model.decision_function([person])[0] - model.decision_function(background).mean()
    assert impacts.sum() == pytest.approx(change)
