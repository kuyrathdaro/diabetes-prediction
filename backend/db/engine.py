"""Connection to Postgres. Set DATABASE_URL, for example postgresql://user:password@localhost:5432/diabetes"""
import os
from functools import cache

from sqlalchemy import Engine, create_engine, make_url, text
from sqlalchemy.exc import OperationalError

# Everything lives in one Postgres schema. Demo mode and the tests use their own,
# so made-up data never mixes with the real records.
SCHEMA = "demo" if os.getenv("DEMO") else None


class MissingDatabase(Exception):
    pass


@cache
def engine() -> Engine:
    address = os.getenv("DATABASE_URL")
    if not address:
        raise MissingDatabase("Set DATABASE_URL to the address of a Postgres database (see README.md).")
    # Hosting services often write postgres://, which SQLAlchemy doesn't know.
    url = make_url(address.replace("postgres://", "postgresql://", 1)).set(drivername="postgresql+psycopg")
    options = {"options": f"-csearch_path={SCHEMA}"} if SCHEMA else {}
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 5, **options})


def is_reachable() -> bool:
    try:
        with engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except OperationalError:
        return False
