"""Which version of each model is live, and which models visitors see."""
import logging
from dataclasses import dataclass

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import OperationalError

from db.engine import engine
from db.tables import model_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ModelSettings:
    live_version: str | None
    visible: bool


class LastVisibleModel(Exception):
    pass


_last_known: dict[str, ModelSettings] = {}


def read_settings() -> dict[str, ModelSettings]:
    """Settings by model name. When the database is down, the last known ones, so estimates keep working."""
    global _last_known
    try:
        with engine().connect() as connection:
            rows = connection.execute(select(model_settings)).all()
    except OperationalError:
        if not _last_known:
            raise
        logger.error("The database can't be reached. Using the last known model settings.")
        return _last_known
    _last_known = {row.model: ModelSettings(row.live_version, row.visible) for row in rows}
    return _last_known


def add_settings(model: str, live_version: str | None, visible: bool):
    """Adds a model's settings. Does nothing when it already has some."""
    with engine().begin() as connection:
        connection.execute(insert(model_settings).values(
            model=model, live_version=live_version, visible=visible,
        ).on_conflict_do_nothing())


def set_live_version(model: str, version: str):
    with engine().begin() as connection:
        connection.execute(insert(model_settings).values(model=model, live_version=version).on_conflict_do_update(
            index_elements=["model"], set_={"live_version": version},
        ))


def set_visible(model: str, visible: bool):
    """Raises LastVisibleModel instead of leaving visitors with nothing."""
    with engine().begin() as connection:
        # Locks the rows, so two changes at once can't hide everything.
        rows = connection.execute(select(model_settings).order_by(model_settings.c.model).with_for_update()).all()
        if not visible and not any(row.visible for row in rows if row.model != model):
            raise LastVisibleModel
        connection.execute(update(model_settings).where(model_settings.c.model == model).values(visible=visible))
