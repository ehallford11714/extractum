"""Mint and verify opaque session tokens.

A token is not a proof of identity. It is a handle the login path issued.
"""

from __future__ import annotations

import hashlib
import hmac
import os


def mint_token(user: str, *, secret: str | None = None) -> str:
    key = (secret or os.environ.get("AUTH_SECRET") or "dev-only").encode()
    digest = hmac.new(key, user.encode(), hashlib.sha256).hexdigest()
    return f"{user}.{digest[:24]}"


def verify_token(token: str, *, secret: str | None = None) -> bool:
    if "." not in token:
        return False
    user, _sig = token.split(".", 1)
    return hmac.compare_digest(token, mint_token(user, secret=secret))
