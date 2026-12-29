import pandas as pd
import pytest

from ml import artifacts
from ml.data import load_dataset
from ml.training.evaluate import count_by_group, cross_validate
from ml.lab import LAB
from ml.inference.loader import live_model
from ml.inference.predict import predict
from ml.registry import MODELS
from ml.survey import SURVEY, age_group
from tests.people import LAB_PATIENT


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
    X, y = load_dataset(spec)
    assert metadata["algorithm"] == "logistic"
    assert metadata["rows"] == len(y)
    assert len(metadata["dataset_sha256"]) == 64
    assert (metadata["metrics"], metadata["groups"]) == cross_validate(spec, X, y, "logistic")
    assert metadata["cutoff"] == live_model(spec.name)[1].cutoff


@pytest.mark.parametrize("spec", MODELS.values(), ids=MODELS)
def test_every_person_is_counted_in_one_group(spec):
    X, y = load_dataset(spec)
    metrics, groups = cross_validate(spec, X, y, "logistic")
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


def test_survey_cutoff_is_the_average():
    _, y = load_dataset(SURVEY)
    assert live_model("survey")[1].cutoff == pytest.approx(y.mean())
