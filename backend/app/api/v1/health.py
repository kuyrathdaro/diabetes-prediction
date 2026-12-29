from fastapi import APIRouter

from app.utils.response import api_response
from db.engine import is_reachable
from db.settings import read_settings
from ml.inference.loader import ready_version

router = APIRouter()


@router.get("/health")
def health():
    """Says that the server runs, whether the database answers, and whether the models visitors can use are loaded.

    Always answers 200: an untrained server must keep running, so the admin can train it.
    """
    database = is_reachable()
    models = {name: ready_version(name) for name, settings in read_settings().items() if settings.visible}
    ready = database and all(models.values())
    return api_response(message="Running", data={"ready": ready, "database": database, "models": models})
