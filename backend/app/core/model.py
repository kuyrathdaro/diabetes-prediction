import pandas as pd
import joblib
import os
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from app.schemas.diabetes import DiabetesInput
from app.core.config import MODEL_PATH, SCALER_PATH, DATA_PATH, FEATURES


def train_model():
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURES]
    y = df["Outcome"]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = LogisticRegression()
    model.fit(X_scaled, y)

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)

def load_model_and_scaler():
    if not os.path.exists(MODEL_PATH) or not os.path.exists(SCALER_PATH):
        raise FileNotFoundError("Model or scaler not found.")
    return joblib.load(MODEL_PATH), joblib.load(SCALER_PATH)

def make_prediction(model, scaler, input_data: DiabetesInput):
    data_dict = input_data.model_dump()
    # The dataset records unmeasured values as 0, so the model expects the same.
    values = {name: 0 if value is None else value for name, value in data_dict.items()}
    input_df = pd.DataFrame([values], columns=FEATURES)
    scaled_input = scaler.transform(input_df)
    return {
        "input": data_dict,
        "prediction": int(model.predict(scaled_input)[0]),
        "probability": round(float(model.predict_proba(scaled_input)[0][1]), 4),
        "cutoff": 0.5,
        "factors": explain_prediction(model, scaled_input[0], data_dict),
    }


def explain_prediction(model, scaled_values, data_dict):
    """How far each measured value moves the score from the dataset average.

    Positive impacts raise the estimated risk. Strongest first.
    """
    aliases = {name: field.alias for name, field in DiabetesInput.model_fields.items()}
    factors = [
        {"feature": aliases[name], "impact": round(float(weight * value), 4)}
        for name, weight, value in zip(FEATURES, model.coef_[0], scaled_values)
        if data_dict[name] is not None
    ]
    return sorted(factors, key=lambda factor: abs(factor["impact"]), reverse=True)
