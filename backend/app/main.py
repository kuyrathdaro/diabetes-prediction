import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from app.api.v1 import admin, health, predict
from app.core.config import ALLOWED_ORIGINS
from ml.inference.loader import ready_version
from ml.registry import MODELS
from ml.setup import prepare_storage

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Updates the database, and loads the models before the first visitor arrives."""
    prepare_storage()
    for name in MODELS:
        if ready_version(name) is None:
            logger.warning("The %s model isn't ready. Train it with: python -m ml.train %s", name, name)
    yield

app = FastAPI(lifespan=lifespan, swagger_ui_parameters={ "syntaxHighlight.theme": "dracula"})

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.exception_handler(RequestValidationError)
def invalid_values(request: Request, error: RequestValidationError):
    """Says what is wrong, without repeating the values: they are private, and NaN can't be sent back as JSON."""
    detail = [{"type": problem["type"], "loc": problem["loc"], "msg": problem["msg"]} for problem in error.errors()]
    return JSONResponse(status_code=422, content={"detail": detail})


@app.exception_handler(OperationalError)
def database_unreachable(request: Request, error: OperationalError):
    logger.error("The database can't be reached: %s", error)
    return JSONResponse(status_code=503, content={"detail": "The database can't be reached. Try again soon."})


app.include_router(predict.router)
app.include_router(admin.router)
app.include_router(health.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)