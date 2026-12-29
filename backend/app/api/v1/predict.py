import logging
from contextlib import contextmanager

from fastapi import APIRouter, HTTPException, Body
from app.schemas.diabetes import DiabetesInput
from app.schemas.survey import SurveyInput
from app.core.model import load_model_and_scaler, make_prediction
from app.core.survey import load_survey_model, predict_survey
from app.utils.response import api_response

logger = logging.getLogger(__name__)
router = APIRouter()


@contextmanager
def safe_errors():
    """Logs failures and answers without internal details."""
    try:
        yield
    except FileNotFoundError:
        logger.error("Model files are missing. Train the models with: python -m app.train")
        raise HTTPException(status_code=503, detail="The model has not been trained yet.")
    except Exception:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="The prediction failed.")


@router.post("/predict-diabetes")
def predict(data: DiabetesInput = Body(...)):
    """Estimates risk from lab results (Pima model)."""
    with safe_errors():
        model, scaler = load_model_and_scaler()
        result = make_prediction(model, scaler, data)
    message = "The person is diabetic" if result["prediction"] == 1 else "The person is not diabetic"
    return api_response(message=message, data=result)


@router.post("/predict-diabetes/survey")
def predict_from_survey(data: SurveyInput = Body(...)):
    """Estimates risk from survey answers, without a blood test (CDC model)."""
    with safe_errors():
        result = predict_survey(load_survey_model(), data)
    message = "Above the survey average" if result["prediction"] == 1 else "Below the survey average"
    return api_response(message=message, data=result)
