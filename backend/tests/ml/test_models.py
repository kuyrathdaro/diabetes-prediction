import numpy as np
import pandas as pd
import pytest

from ml import artifacts
from ml.data import load_dataset
from ml.decision import MIN_CASES, average_for_age, averages_by_age, counts_as_higher
from ml.training.evaluate import count_by_group, cross_validate, fit
from ml.lab import LAB
from ml.inference import loader
from ml.inference.loader import live_model
from ml.inference.predict import predict
from ml.registry import MODELS
from ml.survey import SURVEY, age_group
from tests.people import LAB_PATIENT, YOUNG_PERSON_AT_RISK


@pytest.mark.parametrize("age, group", [
    (18, 1), (24, 1), (25, 2), (29, 2), (30, 3), (64, 9), (65, 10), (79, 12), (80, 13), (120, 13),
])
def test_ages_map_to_the_survey_groups(age, group):
    assert age_group(age) == group


def test_unmeasured_values_are_scored_as_zero():
    missing = predict(LAB, {**LAB_PATIENT, "skin_thickness": None, "insulin": None})
    zero = predict(LAB, {**LAB_PATIENT, "skin_thickness": 0, "insulin": 0})
    assert missing["probability"] == zero["probability"]


@pytest.mark.parametrize("spec", MODELS.values(), ids=MODELS)
@pytest.mark.parametrize("algorithm", ["logistic", "boosting"])
def test_evaluation_finds_the_pattern_in_the_data(spec, algorithm):
    metrics, _ = cross_validate(spec, *load_dataset(spec), algorithm)
    assert set(metrics) == {"recall", "precision", "accuracy", "roc_auc"}
    assert 0.7 < metrics["roc_auc"] < 1


@pytest.mark.parametrize("spec", MODELS.values(), ids=MODELS)
def test_training_records_how_the_model_was_made(spec):
    metadata = artifacts.list_versions(spec.name)[-1]
    X, y, weights = load_dataset(spec)
    assert metadata["algorithm"] == "logistic"
    assert metadata["rows"] == len(y)
    assert len(metadata["dataset_sha256"]) == 64
    assert (metadata["metrics"], metadata["groups"]) == cross_validate(spec, X, y, weights, "logistic")
    assert metadata["cutoff"] == live_model(spec.name)[1].cutoff


@pytest.mark.parametrize("spec", MODELS.values(), ids=MODELS)
def test_every_person_is_counted_in_one_group(spec):
    X, y, weights = load_dataset(spec)
    metrics, groups = cross_validate(spec, X, y, weights, "logistic")
    for by in spec.groups:
        total = {
            count: sum(group[count] for group in groups if group["by"] == by)
            for count in ("people", "cases", "flagged", "found")
        }
        assert (total["people"], total["cases"]) == (len(y), y.sum())
        assert total["found"] / total["cases"] == pytest.approx(metrics["recall"], abs=0.01)
        assert total["found"] / total["flagged"] == pytest.approx(metrics["precision"], abs=0.02)


def test_groups_count_what_was_found():
    X = pd.DataFrame({"Age": [21, 29, 30, 50, 81]})
    actual, flagged = pd.Series([True, True, False, True, False]), pd.Series([True, False, True, True, False])
    assert count_by_group(LAB, X, actual, flagged) == [
        {"by": "Age", "group": "Under 30", "people": 2, "cases": 2, "flagged": 1, "found": 1},
        {"by": "Age", "group": "30 to 39", "people": 1, "cases": 0, "flagged": 1, "found": 0},
        {"by": "Age", "group": "50 and over", "people": 2, "cases": 1, "flagged": 1, "found": 1},
    ]


def test_a_failed_save_leaves_nothing_behind(monkeypatch):
    before = artifacts.list_versions("lab")

    def fail(*args):
        raise OSError("disk full")

    monkeypatch.setattr(artifacts.joblib, "dump", fail)
    with pytest.raises(OSError):
        artifacts.save("lab", artifacts.TrainedModel(None, 0.5), {})
    assert artifacts.list_versions("lab") == before


def test_ages_with_few_cases_have_no_average():
    X = pd.DataFrame({"Age": [1] * 100 + [2] * 100})
    y = pd.Series([1] * (MIN_CASES - 1) + [0] * (101 - MIN_CASES) + [1] * 20 + [0] * 80)
    averages = averages_by_age(SURVEY, X, y, None)
    assert averages == {2.0: 0.2}
    ages = pd.DataFrame({"Age": [1, 2, 2, 2]})
    higher = counts_as_higher(np.array([0.1, 0.1, 0.39, 0.41]), 0.5, average_for_age(SURVEY, ages, averages), 2)
    assert higher.tolist() == [False, False, False, True]


def test_versions_from_before_the_age_comparison_still_work(monkeypatch):
    version, trained = live_model("survey")
    old = artifacts.TrainedModel(**{
        key: value for key, value in vars(trained).items() if key not in ("age_averages", "age_factor")
    })
    assert predict(SURVEY, YOUNG_PERSON_AT_RISK)["high_for_age"] is True
    monkeypatch.setitem(loader._loaded, "survey", (version, old))
    young = predict(SURVEY, YOUNG_PERSON_AT_RISK)
    assert (young["prediction"], young["age_average"], young["high_for_age"]) == (0, None, False)


def test_survey_cutoff_is_the_average():
    _, y, weights = load_dataset(SURVEY)
    average = (y * weights).sum() / weights.sum()
    assert live_model("survey")[1].cutoff == pytest.approx(average) != pytest.approx(y.mean())


def test_people_count_as_often_as_their_weight():
    X, y = pd.DataFrame({"Age": [1.0] * 20}), pd.Series([1] * 10 + [0] * 10)
    weights = pd.Series([3.0] * 10 + [1.0] * 10)
    assert averages_by_age(SURVEY, X, y, weights) == {1.0: 0.75}
    assert SURVEY.choose_cutoff(y, weights) == 0.75

    # The estimates follow the weights too: on average they match the weighted share.
    X, y, weights = load_dataset(SURVEY)
    heavier = weights.where(y == 0, weights * 3)
    risk = fit(SURVEY, "logistic", X, y, heavier).predict_proba(X)[:, 1]
    assert np.average(risk, weights=heavier) == pytest.approx(np.average(y, weights=heavier), abs=0.01)
