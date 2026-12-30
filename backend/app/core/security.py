from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

ALGORITHM = "HS256"
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


def create_access_token(user_id: int, logged_in_at: datetime | None = None) -> str:
    """A token for 30 minutes. logged_in_at is kept from the original login when the token is refreshed."""
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "exp": now + timedelta(minutes=settings.access_token_minutes),
        "auth_time": int((logged_in_at or now).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key.get_secret_value(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    try:
        return jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError:
        return None


def read_access_token(token: str) -> int | None:
    payload = decode_access_token(token)
    try:
        return int(payload["sub"]) if payload else None
    except ValueError:
        return None


def refresh_access_token(token: str) -> str | None:
    """A new 30-minute token for a valid one, unless the login is older than the session limit.

    The limit means a stolen token can't be kept alive forever by refreshing it.
    """
    payload = decode_access_token(token)
    user_id = read_access_token(token)
    if user_id is None or "auth_time" not in payload:
        return None
    logged_in_at = datetime.fromtimestamp(payload["auth_time"], UTC)
    if datetime.now(UTC) - logged_in_at > timedelta(hours=settings.max_session_hours):
        return None
    return create_access_token(user_id, logged_in_at)
