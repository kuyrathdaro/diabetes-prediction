import logging
from contextlib import contextmanager

from fastapi import APIRouter, HTTPException, Body
from app.schemas.lab import LabInput
from app.schemas.survey import SurveyInput
from app.utils.response import api_response
from ml.lab import LAB
from ml.predict import predict
from ml.survey import SURVEY

logger = logging.getLogger(__name__)
router = APIRouter()


@contextmanager
def safe_errors():
    """Logs failures and answers without internal details."""
    try:
        yield
    except FileNotFoundError:
        logger.error("Model files are missing. Train the models with: python -m ml.train")
        raise HTTPException(status_code=503, detail="The model has not been trained yet.")
    except Exception:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="The prediction failed.")


@router.post("/predict-diabetes")
def predict_from_lab_results(data: LabInput = Body(...)):
    """Estimates risk from lab results (Pima model)."""
    with safe_errors():
        result = predict(LAB, data.model_dump(by_alias=True))
    message = "The person is diabetic" if result["prediction"] == 1 else "The person is not diabetic"
    return api_response(message=message, data={"input": data.model_dump(), **result})


@router.post("/predict-diabetes/survey")
def predict_from_survey(data: SurveyInput = Body(...)):
    """Estimates risk from survey answers, without a blood test (CDC model)."""
    with safe_errors():
        result = predict(SURVEY, data.model_dump())
    message = "Above the survey average" if result["prediction"] == 1 else "Below the survey average"
    return api_response(message=message, data={"input": data.model_dump(), **result})
