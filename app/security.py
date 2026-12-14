import hashlib
import hmac
import os
import secrets
import time
from datetime import datetime, timedelta, timezone

from fastapi import Cookie, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import LoginSession, User

COOKIE_NAME = "belajar_membaca_sesi"
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "false").lower() == "true"
SESSION_DAYS = 30

_N, _R, _P = 2**14, 8, 5
MAX_FAILURES = 10
FAILURE_WINDOW = 5 * 60
_failures: dict[str, list[float]] = {}


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    _, n, r, p, salt, digest = stored.split("$")
    actual = hashlib.scrypt(
        password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p)
    )
    return hmac.compare_digest(actual, bytes.fromhex(digest))


# Dipakai saat email tidak terdaftar, supaya waktu respons tidak membocorkan hal itu.
DUMMY_HASH = hash_password(secrets.token_hex(8))


def check_login_limit(key: str) -> None:
    now = time.monotonic()
    for old in [k for k, times in _failures.copy().items() if now - times[-1] > FAILURE_WINDOW]:
        _failures.pop(old, None)
    recent = [t for t in _failures.get(key, []) if now - t < FAILURE_WINDOW]
    if len(recent) >= MAX_FAILURES:
        raise HTTPException(429, "Terlalu banyak percobaan masuk. Coba lagi dalam 5 menit.")


def record_login_failure(key: str) -> None:
    _failures[key] = [*_failures.get(key, []), time.monotonic()][-MAX_FAILURES:]


def clear_login_failures(key: str) -> None:
    _failures.pop(key, None)


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(db: Session, user: User) -> str:
    token = secrets.token_urlsafe(32)
    db.add(
        LoginSession(
            user_id=user.id,
            token_hash=_token_hash(token),
            expires_at=datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS),
        )
    )
    db.commit()
    return token


def current_session(
    token: str | None = Cookie(default=None, alias=COOKIE_NAME), db: Session = Depends(get_db)
) -> LoginSession:
    if token:
        found = db.scalar(
            select(LoginSession).where(
                LoginSession.token_hash == _token_hash(token),
                LoginSession.expires_at > datetime.now(timezone.utc),
            )
        )
        if found:
            return found
    raise HTTPException(401, "Silakan masuk terlebih dahulu.")
