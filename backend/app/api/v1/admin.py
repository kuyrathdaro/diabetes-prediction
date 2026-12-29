from fastapi import APIRouter, Depends, HTTPException, Request

from app.core import auth
from app.core.training import AlreadyTraining, current_job, start_training
from app.schemas.admin import LiveInput, LoginInput, TrainInput, VisibleInput
from app.utils.response import api_response
from db.records import daily_totals, recent_activity, record_activity, totals_by_version
from db.settings import LastVisibleModel, read_settings, set_visible
from ml import artifacts, config
from ml.base import ModelSpec
from ml.data import dataset_path
from ml.registry import MODELS

router = APIRouter(prefix="/admin", tags=["admin"])


def find_model(name: str) -> ModelSpec:
    if name not in MODELS:
        raise HTTPException(status_code=404, detail="Unknown model.")
    return MODELS[name]


@router.post("/login", dependencies=[Depends(auth.require_enabled)])
def login(data: LoginInput, request: Request):
    token = auth.login(data.password, request)
    record_activity("signed_in", "admin")
    return api_response(message="Signed in", data={"token": token})


@router.post("/logout")
def logout(token: str = Depends(auth.require_admin)):
    auth.logout(token)
    return api_response(message="Signed out")


@router.get("/models", dependencies=[Depends(auth.require_admin)])
def list_models():
    """Every model with its saved versions and use, recent activity, and the running or last training."""
    settings = read_settings()
    return api_response(message="Success", data={
        "models": [
            {
                "name": spec.name,
                "dataset": spec.dataset,
                "dataset_ready": dataset_path(spec).exists(),
                "algorithms": list(spec.algorithms),
                "visible": settings[spec.name].visible,
                "live": settings[spec.name].live_version,
                "versions": artifacts.list_versions(spec.name),
                "daily_estimates": daily_totals(spec.name),
                "estimates_by_version": totals_by_version(spec.name),
            }
            for spec in MODELS.values()
        ],
        "activity": recent_activity(),
        "job": current_job(),
        "demo": config.DEMO,
    })


@router.post("/models/{name}/train", dependencies=[Depends(auth.require_admin)])
def train(data: TrainInput, spec: ModelSpec = Depends(find_model)):
    """Starts training a new version. It does not go live unless it is the first."""
    if data.algorithm not in spec.algorithms:
        raise HTTPException(status_code=422, detail="Unknown algorithm.")
    if not dataset_path(spec).exists():
        raise HTTPException(status_code=409, detail="The dataset is missing on the server.")
    try:
        start_training(spec, data.algorithm)
    except AlreadyTraining:
        raise HTTPException(status_code=409, detail="Another training is still running.")
    return api_response(message="Training started", status_code=202)


@router.post("/models/{name}/live", dependencies=[Depends(auth.require_admin)])
def make_live(data: LiveInput, spec: ModelSpec = Depends(find_model)):
    """Switches predictions to another saved version."""
    try:
        artifacts.set_live(spec.name, data.version)
    except KeyError:
        raise HTTPException(status_code=404, detail="Unknown version.")
    record_activity("made_live", "admin", spec.name, data.version)
    return api_response(message="Version is live")


@router.post("/models/{name}/visible", dependencies=[Depends(auth.require_admin)])
def change_visibility(data: VisibleInput, spec: ModelSpec = Depends(find_model)):
    """Turns a model on or off for visitors."""
    try:
        set_visible(spec.name, data.visible)
    except LastVisibleModel:
        raise HTTPException(status_code=409, detail="At least one option must stay on.")
    record_activity("shown" if data.visible else "hidden", "admin", spec.name)
    return api_response(message="Saved")
