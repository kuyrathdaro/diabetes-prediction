"""Valid requests that the tests vary."""

LAB_PATIENT = {
    "pregnancies": 6,
    "glucose": 148,
    "blood_pressure": 72,
    "skin_thickness": 35,
    "insulin": 90,
    "bmi": 33.6,
    "diabetes_pedigree": 0.627,
    "age": 50,
}

SURVEY_PERSON = {
    "age": 62,
    "sex": "female",
    "bmi": 31.5,
    "general_health": 3,
    "high_blood_pressure": True,
    "high_cholesterol": True,
    "heart_disease": False,
    "difficulty_walking": False,
    "physical_activity": True,
    "family_history": False,
}

# Far above the average for 22, but below the survey average.
YOUNG_PERSON_AT_RISK = {**SURVEY_PERSON, "age": 22, "bmi": 40, "general_health": 4, "high_cholesterol": False, "family_history": True}

# The questions of the versions trained on the phone survey, before NHANES.
PHONE_SURVEY_PERSON = {name: answer for name, answer in SURVEY_PERSON.items() if name != "family_history"}
