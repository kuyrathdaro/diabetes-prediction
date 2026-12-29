"""Trains the model from data/diabetes.csv. Run from backend/: python -m app.train"""
import sys

from app.core.config import DATA_PATH, MODEL_PATH
from app.core.model import train_model


def main():
    try:
        train_model()
    except FileNotFoundError:
        sys.exit(f"Dataset not found. Download it to {DATA_PATH} first (see README.md).")
    print(f"Model trained and saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
