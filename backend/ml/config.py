import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
DEMO = bool(os.getenv("DEMO"))
"""Made-up data, to try the app without the datasets. Kept apart from the real files."""

_folder = "demo" if DEMO else "."
DATA_DIR = BACKEND_DIR / "data" / _folder
MODELS_DIR = BACKEND_DIR / "models" / _folder
