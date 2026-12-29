"""The tables. After a change, add a migration: alembic revision --autogenerate -m "what changed"

No table holds health values. Visitors' answers are never saved on the server.
"""
from sqlalchemy import (
    Boolean, Column, Date, DateTime, Float, ForeignKeyConstraint, Identity, Integer, MetaData, String, Table, true,
)
from sqlalchemy.dialects.postgresql import JSONB

metadata = MetaData()

model_versions = Table(
    "model_versions", metadata,
    Column("model", String, primary_key=True),
    Column("version", String, primary_key=True),
    Column("algorithm", String, nullable=False),
    Column("trained_at", DateTime(timezone=True), nullable=False),
    Column("dataset", String, nullable=False),
    Column("dataset_sha256", String, nullable=False),
    Column("rows", Integer, nullable=False),
    Column("cutoff", Float, nullable=False),
    Column("age_factor", Float),
    Column("metrics", JSONB, nullable=False),
    # Counts per age group and sex in the dataset. Missing for older versions.
    Column("groups", JSONB(none_as_null=True)),
    Column("scikit_learn", String, nullable=False),
)

model_settings = Table(
    "model_settings", metadata,
    Column("model", String, primary_key=True),
    Column("live_version", String),
    Column("visible", Boolean, nullable=False, server_default=true()),
    ForeignKeyConstraint(["model", "live_version"], ["model_versions.model", "model_versions.version"], name="live_version_exists"),
)

admin_sessions = Table(
    "admin_sessions", metadata,
    Column("token_hash", String, primary_key=True),
    Column("expires_at", DateTime(timezone=True), nullable=False),
)

activity = Table(
    "activity", metadata,
    Column("id", Integer, Identity(), primary_key=True),
    Column("at", DateTime(timezone=True), nullable=False),
    Column("action", String, nullable=False),
    Column("source", String, nullable=False),
    Column("model", String),
    Column("version", String),
)

daily_estimates = Table(
    "daily_estimates", metadata,
    Column("day", Date, primary_key=True),
    Column("model", String, primary_key=True),
    Column("version", String, primary_key=True),
    Column("count", Integer, nullable=False),
)
