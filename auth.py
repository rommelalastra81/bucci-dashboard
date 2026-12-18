import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv

from database import get_connection


load_dotenv(Path(__file__).resolve().with_name(".env"))

_PASSWORD_HASH_ITERATIONS = 100_000
_JWT_ALGORITHM = "HS256"
_JWT_ISSUER = "bucci-dashboard"
_JWT_LIFETIME = timedelta(hours=8)


def _jwt_secret() -> str:
    secret = os.environ.get("JWT_SECRET", "")
    if len(secret.encode("utf-8")) < 32:
        raise RuntimeError(
            "Set JWT_SECRET in the project .env file to a random secret of at least 32 bytes."
        )
    return secret


def verify_password(password: str, password_hash: str) -> bool:
    try:
        salt, expected_hex = password_hash.split("$", 1)
        expected = bytes.fromhex(expected_hex)
        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("ascii"),
            _PASSWORD_HASH_ITERATIONS,
        )
    except (UnicodeEncodeError, ValueError):
        return False
    return hmac.compare_digest(actual, expected)


def authenticate_user(username: str, password: str) -> bool:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT password FROM users WHERE username = ?", (username,)
        ).fetchone()
    return row is not None and verify_password(password, row["password"])


def create_access_token(username: str) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": username,
            "iss": _JWT_ISSUER,
            "iat": now,
            "exp": now + _JWT_LIFETIME,
        },
        _jwt_secret(),
        algorithm=_JWT_ALGORITHM,
    )


def get_authenticated_user(token: str) -> str | None:
    try:
        payload = jwt.decode(
            token,
            _jwt_secret(),
            algorithms=[_JWT_ALGORITHM],
            issuer=_JWT_ISSUER,
            options={"require": ["exp", "iat", "iss", "sub"]},
        )
    except jwt.InvalidTokenError:
        return None

    username = payload.get("sub")
    return username if isinstance(username, str) and username else None


def has_users() -> bool:
    with get_connection() as connection:
        return connection.execute("SELECT 1 FROM users LIMIT 1").fetchone() is not None
