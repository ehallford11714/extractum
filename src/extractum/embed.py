"""Stdlib hash-embedding and token overlap (no extra deps)."""

from __future__ import annotations

import hashlib
import math
import re
from typing import Iterable, Sequence

_TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]{1,}")
_CAMEL = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
_SPLIT = re.compile(r"[/\\._\-\s]+")


def tokenize(text: str) -> list[str]:
    out: list[str] = []
    for piece in _SPLIT.split(text or ""):
        if not piece:
            continue
        camel = _CAMEL.sub(" ", piece)
        for tok in _TOKEN.findall(camel) or [piece]:
            t = tok.lower().strip("_")
            if len(t) >= 2:
                out.append(t)
    return out


def hash_embed(text: str, *, dim: int = 64) -> list[float]:
    vec = [0.0] * dim
    for tok in tokenize(text):
        h = hashlib.sha256(tok.encode("utf-8")).hexdigest()
        idx = int(h[:8], 16) % dim
        sign = 1.0 if int(h[8:10], 16) % 2 == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    return float(sum(x * y for x, y in zip(a, b)))


def token_overlap(query: str, text: str) -> float:
    q = set(tokenize(query))
    t = set(tokenize(text))
    if not q or not t:
        return 0.0
    return len(q & t) / len(q)


def score_text(query: str, text: str) -> float:
    ov = token_overlap(query, text)
    co = cosine(hash_embed(query), hash_embed(text))
    return 0.7 * ov + 0.3 * max(0.0, co)


def unique_terms(parts: Iterable[str], *, cap: int = 40) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for p in parts:
        for tok in tokenize(p):
            if tok in seen or len(tok) < 3:
                continue
            seen.add(tok)
            out.append(tok)
            if len(out) >= cap:
                return out
    return out
