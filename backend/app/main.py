import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import admin, health, predict
from app.core.config import ALLOWED_ORIGINS
from ml.inference.loader import ready_version
from ml.registry import MODELS

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Loads the models before the first visitor arrives."""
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

app.include_router(predict.router)
app.include_router(admin.router)
app.include_router(health.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)