"""Login for the admin page: one password, set on the server.

Sessions and failed attempts are kept in memory, so a restart signs the admin out.
Run the API with one worker, or each worker would keep its own.
"""
import hmac
import logging
import secrets
import time
from threading import Lock

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core import config

logger = logging.getLogger(__name__)

MIN_PASSWORD_LENGTH = 12
SESSION_SECONDS = 8 * 60 * 60
MAX_FAILURES = 5
FAILURE_WINDOW_SECONDS = 15 * 60

_lock = Lock()
_sessions: dict[str, float] = {}
"""Token -> when it expires."""
_failures: dict[str, list[float]] = {}
"""Client address -> times of recent wrong passwords."""


def require_enabled():
    if len(config.ADMIN_PASSWORD) < MIN_PASSWORD_LENGTH:
        if config.ADMIN_PASSWORD:
            logger.error("ADMIN_PASSWORD is too short. Use %s characters or more.", MIN_PASSWORD_LENGTH)
        raise HTTPException(status_code=503, detail="The admin page is turned off.")


def _drop_old(now: float):
    for token in [token for token, expires in _sessions.items() if expires <= now]:
        del _sessions[token]
    for client, times in list(_failures.items()):
        recent = [moment for moment in times if moment > now - FAILURE_WINDOW_SECONDS]
        if recent:
            _failures[client] = recent
        else:
            del _failures[client]


def login(password: str, request: Request) -> str:
    """Returns a session token, or raises 401 or 429."""
    client = request.client.host if request.client else "unknown"
    now = time.monotonic()
    with _lock:
        _drop_old(now)
        if len(_failures.get(client, [])) >= MAX_FAILURES:
            raise HTTPException(status_code=429, detail="Too many wrong passwords. Try again in 15 minutes.")
        if not hmac.compare_digest(password.encode(), config.ADMIN_PASSWORD.encode()):
            _failures.setdefault(client, []).append(now)
            logger.warning("Wrong admin password from %s", client)
            raise HTTPException(status_code=401, detail="Wrong password.")
        _failures.pop(client, None)
        token = secrets.token_urlsafe(32)
        _sessions[token] = now + SESSION_SECONDS
        return token


def logout(token: str):
    with _lock:
        _sessions.pop(token, None)


def require_admin(credentials: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False))) -> str:
    """Guards a route. Returns the session token."""
    require_enabled()
    token = credentials.credentials if credentials else ""
    with _lock:
        _drop_old(time.monotonic())
        if token not in _sessions:
            raise HTTPException(status_code=401, detail="Sign in first.")
    return token
