import argparse
import sys
from typing import Callable

from ml.base import ModelSpec
from ml.data import dataset_path
from ml.registry import MODELS


def run_for_models(action: Callable[[ModelSpec], object], description: str):
    """Runs a command for the model named on the command line, or for all whose dataset is present."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("model", nargs="?", choices=MODELS, help="only this model")
    chosen = parser.parse_args().model

    done = 0
    for spec in [MODELS[chosen]] if chosen else MODELS.values():
        if not dataset_path(spec).exists():
            print(f"{spec.name}: skipped. Save the dataset as {dataset_path(spec)} first (see README.md).", file=sys.stderr)
            continue
        action(spec)
        done += 1
    if not done:
        sys.exit(1)
