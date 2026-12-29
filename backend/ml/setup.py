"""Gets everything ready before the server starts. Safe to run again.

Run from backend/: python -m ml.setup
Updates the database tables, and trains each model that was never trained and whose dataset is present.
"""
import logging

from db.migrate import upgrade
from db.records import record_activity
from ml import artifacts, config
from ml.data import dataset_path
from ml.demo import write_datasets
from ml.registry import MODELS
from ml.training.train import train

logger = logging.getLogger(__name__)


def prepare_storage():
    """Updates the tables, and adds model versions that are only on disk."""
    upgrade()
    artifacts.import_files(list(MODELS))


def train_missing():
    for spec in MODELS.values():
        if artifacts.live_version(spec.name) is not None:
            continue
        if not dataset_path(spec).exists():
            print(f"{spec.name}: not trained. Save the dataset as {dataset_path(spec)} (see README.md).")
            continue
        try:
            version = train(spec, spec.default_algorithm)
            record_activity("trained", "command", spec.name, version)
        except Exception:
            # The server still starts, so the admin can see what is wrong.
            logger.exception("Training the %s model failed", spec.name)


if __name__ == "__main__":
    prepare_storage()
    if config.DEMO:
        write_datasets(config.DATA_DIR)
    train_missing()
