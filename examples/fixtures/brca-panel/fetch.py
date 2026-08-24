"""Recorded public web responses for the BRCA panel. No live network."""

from __future__ import annotations

import json
from pathlib import Path

_DIR = Path(__file__).resolve().parent
_TABLE = json.loads((_DIR / "web.json").read_text(encoding="utf-8"))


def fixture_fetch(url: str) -> str:
    url = str(url)
    if "europepmc" in url:
        key = "europepmc_tp53" if "TP53" in url else "europepmc_brca1"
        body = _TABLE[key]
        return body if isinstance(body, str) else json.dumps(body)
    ranked = sorted(
        ((k, v) for k, v in _TABLE.items() if not k.startswith("europepmc_")),
        key=lambda kv: -len(kv[0]),
    )
    for key, body in ranked:
        if key and key in url:
            return body if isinstance(body, str) else json.dumps(body)
    if "arxiv.org" in url:
        return "<feed xmlns='http://www.w3.org/2005/Atom'></feed>"
    return json.dumps({})
