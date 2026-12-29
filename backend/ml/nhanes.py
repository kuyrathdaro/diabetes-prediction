"""Downloads the NHANES survey from the CDC and saves it as the survey model's dataset.

Run from backend/: python -m ml.nhanes
About 140 MB of downloads become one small file, data/nhanes.csv.

NHANES interviews people and also tests their blood, so it shows who has diabetes without knowing it.
Uses six rounds, 2007 to 2018: earlier ones ask about exercise differently, later ones not about family.
"""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from urllib.request import urlopen

import pandas as pd

from ml import config
from ml.data import dataset_path
from ml.survey import SURVEY, age_group

URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{file}_{letter}.xpt"
ROUNDS = {"E": 2007, "F": 2009, "G": 2011, "H": 2013, "I": 2015, "J": 2017}
FILES = {
    "DEMO": ["RIAGENDR", "RIDAGEYR", "RIDEXPRG", "WTMEC2YR"],
    "DIQ": ["DIQ010"],
    "GHB": ["LBXGH"],
    "BMX": ["BMXBMI"],
    "HUQ": ["HUQ010"],
    "BPQ": ["BPQ020", "BPQ080"],
    "MCQ": ["MCQ160C", "MCQ160E", "MCQ300C"],
    "PAQ": ["PAQ650", "PAQ665"],
}
# The question about walking changed in 2013.
WALKING = {letter: ("DLQ", ["DLQ050"]) if year >= 2013 else ("PFQ", ["PFQ061B", "PFQ061C"]) for letter, year in ROUNDS.items()}
DIABETES_HBA1C = 6.5
"""Percent. From here, the blood test counts as diabetes."""
YES = 1


def download(file: str, letter: str, columns: list[str]) -> pd.DataFrame:
    url = URL.format(year=ROUNDS[letter], file=file, letter=letter)
    for attempt in range(3):
        try:
            with urlopen(url, timeout=120) as response:
                content = response.read()
            break
        except OSError:
            if attempt == 2:
                raise
    if not content.startswith(b"HEADER RECORD"):
        raise ValueError(f"{url} is not a data file")
    return pd.read_sas(BytesIO(content), format="xport", encoding="infer").set_index("SEQN")[columns]


def download_round(letter: str) -> pd.DataFrame:
    """One row per person, with NHANES's own column names."""
    files = {**FILES, **dict([WALKING[letter]])}
    people, *others = [download(file, letter, columns) for file, columns in files.items()]
    return people.join(others)


def make_dataset(raw: pd.DataFrame) -> pd.DataFrame:
    """Turns NHANES answers into the columns of the survey model."""
    raw = raw.reindex(columns=sorted({*raw.columns, "DLQ050", "PFQ061B", "PFQ061C"}))
    usable = (
        (raw.RIDAGEYR >= 20)  # Younger people aren't asked about heart disease or family.
        & (raw.RIDEXPRG != YES)  # Pregnancy can raise blood sugar for a while.
        & raw.LBXGH.notna() & raw.BMXBMI.notna()
        & raw.DIQ010.isin([1, 2, 3]) & raw.HUQ010.isin([1, 2, 3, 4, 5]) & raw.BPQ020.isin([1, 2])
    )
    raw = raw[usable]
    # 2, 3 and 4 mean some difficulty, much difficulty and unable. People without any weren't asked.
    walking = (raw.DLQ050 == YES) | raw.PFQ061B.isin([2, 3, 4]) | raw.PFQ061C.isin([2, 3, 4])
    return pd.DataFrame({
        "Age": raw.RIDAGEYR.astype(int).map(age_group),
        "Sex": raw.RIAGENDR == 1,
        "BMI": raw.BMXBMI.round(1),
        "GenHlth": raw.HUQ010.astype(int),
        "HighBP": raw.BPQ020 == YES,
        "HighChol": raw.BPQ080 == YES,
        "HeartDiseaseorAttack": (raw.MCQ160C == YES) | (raw.MCQ160E == YES),
        "DiffWalk": walking,
        "PhysActivity": (raw.PAQ650 == YES) | (raw.PAQ665 == YES),
        "FamilyHistory": raw.MCQ300C == YES,
        SURVEY.weight_column: raw.WTMEC2YR.round().astype(int),
        SURVEY.target: (raw.DIQ010 == YES) | (raw.LBXGH >= DIABETES_HBA1C),
    }).astype({"BMI": float}).replace({True: 1, False: 0})


def main():
    if config.DEMO:
        raise SystemExit("Demo mode uses made-up data. Unset DEMO first.")
    print("Downloading NHANES from the CDC, about 140 MB...")
    with ThreadPoolExecutor(len(ROUNDS)) as pool:
        dataset = make_dataset(pd.concat(pool.map(download_round, ROUNDS)))
    path = dataset_path(SURVEY)
    path.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(path, index=False)
    print(f"Saved {len(dataset):,} people, {dataset[SURVEY.target].sum():,} with diabetes, as {path}")


if __name__ == "__main__":
    main()
