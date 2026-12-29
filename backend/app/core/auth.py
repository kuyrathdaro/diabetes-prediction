"""Login for the admin page: one password, set on the server.

Sessions are in the database, so a restart doesn't sign the admin out. Failed attempts are
kept in memory only, because they include addresses. Run the API with one worker, or each
worker would count its own.
"""
import hashlib
import hmac
import logging
import secrets
import time
from datetime import datetime, timedelta, timezone
from threading import Lock

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete, insert, select

from app.core import config
from db.engine import engine
from db.tables import admin_sessions

logger = logging.getLogger(__name__)

MIN_PASSWORD_LENGTH = 12
SESSION_LENGTH = timedelta(hours=8)
MAX_FAILURES = 5
FAILURE_WINDOW_SECONDS = 15 * 60

_lock = Lock()
_failures: dict[str, list[float]] = {}
"""Client address -> times of recent wrong passwords."""


def require_enabled():
    if len(config.ADMIN_PASSWORD) < MIN_PASSWORD_LENGTH:
        if config.ADMIN_PASSWORD:
            logger.error("ADMIN_PASSWORD is too short. Use %s characters or more.", MIN_PASSWORD_LENGTH)
        raise HTTPException(status_code=503, detail="The admin page is turned off.")


def _drop_old_failures(now: float):
    for client, times in list(_failures.items()):
        recent = [moment for moment in times if moment > now - FAILURE_WINDOW_SECONDS]
        if recent:
            _failures[client] = recent
        else:
            del _failures[client]


def _check_password(password: str, client: str):
    now = time.monotonic()
    with _lock:
        _drop_old_failures(now)
        if len(_failures.get(client, [])) >= MAX_FAILURES:
            raise HTTPException(status_code=429, detail="Too many wrong passwords. Try again in 15 minutes.")
        if not hmac.compare_digest(password.encode(), config.ADMIN_PASSWORD.encode()):
            _failures.setdefault(client, []).append(now)
            logger.warning("Wrong admin password from %s", client)
            raise HTTPException(status_code=401, detail="Wrong password.")
        _failures.pop(client, None)


def _hash(token: str) -> str:
    """Only this is stored. It depends on the password, so changing the password ends every session."""
    return hmac.new(config.ADMIN_PASSWORD.encode(), token.encode(), hashlib.sha256).hexdigest()


def login(password: str, request: Request) -> str:
    """Returns a session token, or raises 401 or 429."""
    _check_password(password, request.client.host if request.client else "unknown")
    token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    with engine().begin() as connection:
        connection.execute(delete(admin_sessions).where(admin_sessions.c.expires_at <= now))
        connection.execute(insert(admin_sessions).values(token_hash=_hash(token), expires_at=now + SESSION_LENGTH))
    return token


def logout(token: str):
    with engine().begin() as connection:
        connection.execute(delete(admin_sessions).where(admin_sessions.c.token_hash == _hash(token)))


def require_admin(credentials: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False))) -> str:
    """Guards a route. Returns the session token."""
    require_enabled()
    token = credentials.credentials if credentials else ""
    query = select(admin_sessions.c.token_hash).where(
        admin_sessions.c.token_hash == _hash(token),
        admin_sessions.c.expires_at > datetime.now(timezone.utc),
    )
    with engine().connect() as connection:
        if connection.execute(query).first() is None:
            raise HTTPException(status_code=401, detail="Sign in first.")
    return token
