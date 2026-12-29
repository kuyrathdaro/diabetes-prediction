"""Creates the tables, or updates them to the latest version."""
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from db import engine as database


def upgrade():
    alembic = Config()
    alembic.set_main_option("script_location", str(Path(__file__).parent / "migrations"))
    with database.engine().begin() as connection:
        # Only one process updates the tables at a time. The others wait here.
        connection.execute(text("SELECT pg_advisory_xact_lock(748213)"))
        if database.SCHEMA:
            connection.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{database.SCHEMA}"'))
        alembic.attributes["connection"] = connection
        command.upgrade(alembic, "head")
