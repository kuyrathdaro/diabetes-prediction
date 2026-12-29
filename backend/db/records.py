"""What happened and how much the app is used. Holds no health values and nothing about visitors."""
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from db.engine import engine
from db.tables import activity, daily_estimates


def record_activity(action: str, source: str, model: str | None = None, version: str | None = None):
    """action: signed_in, trained, training_failed, made_live, shown or hidden. source: admin or command."""
    with engine().begin() as connection:
        connection.execute(insert(activity).values(
            at=datetime.now(timezone.utc), action=action, source=source, model=model, version=version,
        ))


def recent_activity(limit: int = 20) -> list[dict]:
    """Newest first."""
    with engine().connect() as connection:
        rows = connection.execute(select(activity).order_by(activity.c.id.desc()).limit(limit)).mappings().all()
    return [{**row, "at": row["at"].isoformat(timespec="seconds")} for row in rows]


def count_estimate(model: str, version: str):
    row = insert(daily_estimates).values(day=today(), model=model, version=version, count=1)
    with engine().begin() as connection:
        connection.execute(row.on_conflict_do_update(
            index_elements=["day", "model", "version"], set_={"count": daily_estimates.c.count + 1},
        ))


def daily_totals(model: str, days: int = 30) -> list[dict]:
    """Estimates per day, oldest first, ending today (UTC). Days without any are included as 0."""
    first = today() - timedelta(days=days - 1)
    query = (
        select(daily_estimates.c.day, func.sum(daily_estimates.c.count))
        .where(daily_estimates.c.model == model, daily_estimates.c.day >= first)
        .group_by(daily_estimates.c.day)
    )
    with engine().connect() as connection:
        counts = dict(tuple(row) for row in connection.execute(query))
    dates = (first + timedelta(days=offset) for offset in range(days))
    return [{"day": day.isoformat(), "count": counts.get(day, 0)} for day in dates]


def totals_by_version(model: str) -> dict[str, int]:
    """All estimates each version ever made."""
    query = select(daily_estimates.c.version, func.sum(daily_estimates.c.count)).where(
        daily_estimates.c.model == model).group_by(daily_estimates.c.version)
    with engine().connect() as connection:
        return dict(tuple(row) for row in connection.execute(query))


def today() -> date:
    return datetime.now(timezone.utc).date()
