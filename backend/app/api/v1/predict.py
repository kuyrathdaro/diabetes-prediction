import logging
from contextlib import contextmanager

from fastapi import APIRouter, Body, Depends, HTTPException

from app.schemas.lab import LabInput
from app.schemas.survey import SurveyInput
from app.utils.response import api_response
from db.records import count_estimate
from db.settings import read_settings
from ml import config
from ml.base import ModelSpec
from ml.lab import LAB
from ml.inference.predict import MissingAnswer, predict
from ml.inference.loader import live_dataset
from ml.registry import MODELS
from ml.survey import SURVEY

logger = logging.getLogger(__name__)
router = APIRouter()


@contextmanager
def safe_errors():
    """Logs failures and answers without internal details."""
    try:
        yield
    except MissingAnswer as missing:
        raise HTTPException(status_code=422, detail=f"{missing} is required.")
    except FileNotFoundError:
        logger.error("Model files are missing. Train the models with: python -m ml.train")
        raise HTTPException(status_code=503, detail="The model has not been trained yet.")
    except Exception:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="The prediction failed.")


def visible_models() -> list[str]:
    settings = read_settings()
    return [name for name in MODELS if name in settings and settings[name].visible]


def estimate(spec: ModelSpec, values: dict, what_if: bool) -> dict:
    """`what_if`: the visitor only tries other values, so it doesn't count as an estimate."""
    with safe_errors():
        result = predict(spec, values)
    if not what_if:
        try:
            count_estimate(spec.name, result["model_version"])
        except Exception:
            # The count is only for the admin. The visitor still gets the estimate.
            logger.exception("Counting the estimate failed")
    return {**result, "demo": config.DEMO}


def require_visible(name: str):
    """Refuses requests for a model that the admin has turned off."""
    def check():
        if name not in visible_models():
            raise HTTPException(status_code=403, detail="This option is turned off.")
    return Depends(check)


@router.get("/models")
def list_visible_models():
    """The models visitors can use, and the data behind each. The survey's questions depend on it."""
    names = visible_models()
    return api_response(message="Success", data={
        "models": names,
        "datasets": {name: live_dataset(name) for name in names},
        "demo": config.DEMO,
    })


@router.post("/predict-diabetes", dependencies=[require_visible(LAB.name)])
def predict_from_lab_results(data: LabInput = Body(...), what_if: bool = False):
    """Estimates risk from lab results (Pima model)."""
    result = estimate(LAB, data.model_dump(by_alias=True), what_if)
    message = "Higher estimated risk" if result["prediction"] == 1 else "Lower estimated risk"
    return api_response(message=message, data={"input": data.model_dump(), **result})


@router.post("/predict-diabetes/survey", dependencies=[require_visible(SURVEY.name)])
def predict_from_survey(data: SurveyInput = Body(...), what_if: bool = False):
    """Estimates risk from survey answers, without a blood test (NHANES model)."""
    result = estimate(SURVEY, data.model_dump(), what_if)
    if result["high_for_age"]:
        message = "High for this age"
    else:
        message = "Above the survey average" if result["prediction"] == 1 else "Below the survey average"
    return api_response(message=message, data={"input": data.model_dump(), **result})
