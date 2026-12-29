import logging

from fastapi import APIRouter, HTTPException, Body
from app.schemas.diabetes import DiabetesInput
from app.core.model import load_model_and_scaler, make_prediction
from app.utils.response import api_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/predict-diabetes")
def predict(data: DiabetesInput = Body(...)):
    try:
        model, scaler = load_model_and_scaler()
        result = make_prediction(model, scaler, data)
    except FileNotFoundError:
        logger.error("Model files are missing. Train the model with: python -m app.train")
        raise HTTPException(status_code=503, detail="The model has not been trained yet.")
    except Exception:
        # Details go to the server log only, never to the client.
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="The prediction failed.")

    message = "The person is diabetic" if result["prediction"] == 1 else "The person is not diabetic"
    return api_response(message=message, data=result)
