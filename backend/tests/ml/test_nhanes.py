import pandas as pd
import pytest

from ml.nhanes import make_dataset
from ml.survey import SURVEY

NAN = float("nan")
# A healthy man of 40, with NHANES's own names and codes: 1 = yes, 2 = no.
PERSON = {
    "RIAGENDR": 1, "RIDAGEYR": 40, "RIDEXPRG": NAN, "WTMEC2YR": 12345.6, "DIQ010": 2, "LBXGH": 5.4, "BMXBMI": 24.04,
    "HUQ010": 2, "BPQ020": 2, "BPQ080": 2, "MCQ160C": 2, "MCQ160E": 2, "MCQ300C": 2, "PAQ650": 2, "PAQ665": 2, "DLQ050": 2,
}


def convert(**changes):
    return make_dataset(pd.DataFrame([{**PERSON, **changes}]))


def test_every_column_of_the_model_is_filled():
    dataset = convert()
    assert set(dataset.columns) == {*SURVEY.columns, SURVEY.weight_column, SURVEY.target}
    assert dataset.iloc[0].to_dict() == {
        "Age": 5, "Sex": 1, "BMI": 24.0, "GenHlth": 2, "HighBP": 0, "HighChol": 0, "HeartDiseaseorAttack": 0,
        "DiffWalk": 0, "PhysActivity": 0, "FamilyHistory": 0, "Weight": 12346, "Diabetes": 0,
    }


@pytest.mark.parametrize("changes, column", [
    ({"DIQ010": 1}, "Diabetes"),
    ({"LBXGH": 6.5}, "Diabetes"),  # Has it without knowing.
    ({"BPQ020": 1}, "HighBP"),
    ({"BPQ080": 1}, "HighChol"),
    ({"MCQ160C": 1}, "HeartDiseaseorAttack"),
    ({"MCQ160E": 1}, "HeartDiseaseorAttack"),
    ({"MCQ300C": 1}, "FamilyHistory"),
    ({"PAQ650": 1}, "PhysActivity"),
    ({"PAQ665": 1}, "PhysActivity"),
    ({"DLQ050": 1}, "DiffWalk"),
    ({"DLQ050": NAN, "PFQ061B": 2, "PFQ061C": NAN}, "DiffWalk"),
])
def test_a_yes_changes_only_its_own_column(changes, column):
    before, after = convert().iloc[0], convert(**changes).iloc[0]
    assert after[column] == 1
    assert after.drop(column).equals(before.drop(column))


@pytest.mark.parametrize("changes", [
    {"RIDAGEYR": 19}, {"RIDEXPRG": 1}, {"LBXGH": NAN}, {"BMXBMI": NAN}, {"DIQ010": 9}, {"HUQ010": 9}, {"BPQ020": 9},
])
def test_people_who_cant_be_used_are_left_out(changes):
    assert convert(**changes).empty


def test_borderline_diabetes_with_a_normal_blood_test_is_not_diabetes():
    assert convert(DIQ010=3)["Diabetes"].tolist() == [0]
