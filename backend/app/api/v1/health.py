from fastapi import APIRouter

from app.core.visibility import visible_models
from app.utils.response import api_response
from ml.inference.loader import ready_version

router = APIRouter()


@router.get("/health")
def health():
    """Says that the server runs, and whether the models visitors can use are loaded.

    Always answers 200: an untrained server must keep running, so the admin can train it.
    """
    models = {name: ready_version(name) for name in visible_models()}
    return api_response(message="Running", data={"ready": all(models.values()), "models": models})
