"""Trains the models from the datasets in data/. Run from backend/: python -m app.train

Trains every model whose dataset is present. To train one: python -m app.train lab
"""
import argparse
import os
import sys

from app.core.config import DATA_PATH, MODEL_PATH, SURVEY_DATA_PATH, SURVEY_MODEL_PATH
from app.core.model import train_model
from app.core.survey import train_survey_model

MODELS = {
    "lab": (train_model, DATA_PATH, MODEL_PATH),
    "survey": (train_survey_model, SURVEY_DATA_PATH, SURVEY_MODEL_PATH),
}


def main():
    parser = argparse.ArgumentParser(description="Train the prediction models.")
    parser.add_argument("model", nargs="?", choices=MODELS, help="train only this model")
    chosen = parser.parse_args().model

    trained = 0
    for name in [chosen] if chosen else MODELS:
        train, data_path, model_path = MODELS[name]
        if not os.path.exists(data_path):
            print(f"{name}: skipped. Download the dataset to {data_path} first (see README.md).", file=sys.stderr)
            continue
        train()
        trained += 1
        print(f"{name}: trained and saved to {model_path}")
    if not trained:
        sys.exit(1)


if __name__ == "__main__":
    main()
