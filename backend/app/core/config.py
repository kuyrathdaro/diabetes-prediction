import os

MODEL_PATH = "models/model.pkl"
SCALER_PATH = "models/scaler.pkl"
DATA_PATH = "data/diabetes.csv"

FEATURES = [
    "Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
    "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"
]

# Sites allowed to call the API from a browser, separated by commas.
ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
    if origin.strip()
]

# Survey model: CDC Diabetes Health Indicators (BRFSS 2015).
SURVEY_MODEL_PATH = "models/survey_model.pkl"
SURVEY_DATA_PATH = "data/cdc_diabetes.csv"
