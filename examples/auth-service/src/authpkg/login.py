"""Password check, then a session token."""

from __future__ import annotations

from authpkg.tokens import mint_token


def check_password(user: str, password: str) -> bool:
    # Demo only — a real store would hash and compare.
    return bool(user) and bool(password) and password != "wrong"


def login(user: str, password: str) -> str | None:
    if not check_password(user, password):
        return None
    return mint_token(user)
