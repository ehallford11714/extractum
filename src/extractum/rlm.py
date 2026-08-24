"""Recursive Language Model primitives (Zhang, Kraska, Khattab 2025–26).

The prompt is a variable in a REPL, not tokens in the root window. Sub-calls
are programmatic (loops / batches). Default depth is 1: sub-calls are LMs,
not nested RLMs — deeper recursion overthinks (arXiv:2603.02615).
"""

from __future__ import annotations

import json
import re
from typing import Any

# Paper: root sees length + short prefix, never P.
PREFIX = 200
# Observation 4 / Appendix B: batch related work; cap runaway O(|P|) loops.
MAX_CHUNKS = 256
MAX_SUBCALLS = 64
MAX_DEPTH = 1  # Zhang et al. default; 2603.02615: depth=2 collapses
CHUNK = 4000
# Decocted experience (arXiv:2604.04373): intermediate memory beats full dump.
LESSON_MEMORY = 16
LESSON_K = 4

_SENT = re.compile(r"(?<=[.!?])\s+|\n+")
_WORD = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{2,}")


def payload_text(pages: list[dict[str, Any]]) -> str:
    """P: the prompt as a string the model can slice. Never put this in hist."""
    parts: list[str] = []
    for page in pages:
        pid = str(page.get("id") or "")
        parts.append(f"--- {pid} ---\n{page.get('text') or ''}\n")
    return "\n".join(parts)


def stdout_meta(text: str, *, cap: int = PREFIX) -> dict[str, Any]:
    """Algorithm 1: only metadata about stdout re-enters the root history."""
    raw = text or ""
    return {
        "chars": len(raw),
        "lines": raw.count("\n") + (1 if raw else 0),
        "prefix": raw[:cap],
        "truncated": len(raw) > cap,
    }


def split_prompt(prompt: str) -> tuple[str, str]:
    """Question vs evidence slice. Paper style: '… Here is the chunk: {chunk}'."""
    text = prompt or ""
    for mark in ("Here is the chunk:", "Here is the section:", "Here are the documents:", "Here is"):
        i = text.find(mark)
        if i >= 0:
            return text[:i].strip(), text[i + len(mark) :].strip()
    if len(text) > 240:
        return text[:200].strip(), text[200:].strip()
    return text.strip(), ""


def extractive_query(prompt: str, *, evidence: str = "") -> str:
    """Depth-1 sub-LM without a model: quote sentences, do not invent."""
    question, chunk = split_prompt(prompt)
    body = (chunk or evidence or "").strip()
    if not body:
        return "insufficient: llm_query needs a slice (chunk or ids); will not invent a summary"
    terms = {w.lower() for w in _WORD.findall(question) if w.lower() not in _STOP}
    sents = [s.strip() for s in _SENT.split(body) if s.strip()]
    if not sents:
        sents = [body[:400]]
    picked: list[str] = []
    for sent in sents:
        low = sent.lower()
        if terms and not any(t in low for t in terms):
            continue
        picked.append(sent if len(sent) <= 240 else sent[:239] + "…")
        if len(picked) >= 4:
            break
    if not picked:
        return "insufficient: no sentence in the slice matched the query"
    return "quoted (depth=1, no nested RLM): " + " | ".join(picked)


def chunk_payload(text: str, n: int = CHUNK) -> list[str]:
    size = max(200, int(n or CHUNK))
    raw = text or ""
    if not raw:
        return []
    out = [raw[i : i + size] for i in range(0, len(raw), size)]
    return out[:MAX_CHUNKS]


def score_lesson(lesson: str, query: str) -> int:
    q = {w.lower() for w in _WORD.findall(query or "")}
    t = {w.lower() for w in _WORD.findall(lesson or "")}
    return len(q & t)


def retrieve_lessons(lessons: list[str], query: str = "", *, k: int = LESSON_K) -> list[str]:
    """Relevance then diversity. Dumping every lesson is the failure mode 2604.04373 warns about."""
    pool = list(lessons or [])
    if not pool:
        return []
    if not (query or "").strip():
        return pool[-k:]
    ranked = sorted(pool, key=lambda x: (-score_lesson(x, query), -len(x)))
    picked: list[str] = []
    seen: set[str] = set()
    for lesson in ranked:
        terms = {w.lower() for w in _WORD.findall(lesson)}
        if picked and terms and len(terms & seen) / max(1, len(terms)) > 0.85:
            continue
        picked.append(lesson)
        seen |= terms
        if len(picked) >= k:
            break
    return picked


def consolidate(lessons: list[str], *, cap: int = LESSON_MEMORY) -> list[str]:
    """Sweet-spot memory: drop exact duplicates, keep the most recent cap."""
    out: list[str] = []
    seen: set[str] = set()
    for lesson in reversed(lessons or []):
        key = " ".join((lesson or "").lower().split())
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(lesson)
        if len(out) >= cap:
            break
    out.reverse()
    return out


def jsonable(value: Any) -> bool:
    try:
        json.dumps(value)
    except (TypeError, ValueError, OverflowError):
        return False
    return True


_STOP = {
    "the",
    "and",
    "for",
    "with",
    "this",
    "that",
    "from",
    "what",
    "which",
    "here",
    "chunk",
    "section",
    "context",
    "query",
    "answer",
    "summarize",
    "extract",
    "given",
    "these",
    "those",
    "into",
    "about",
    "only",
    "based",
}


ROOT_INSTRUCTIONS = (
    "You are a Recursive Language Model. P and MCP are variables in the REPL, not this prompt. "
    "Write Python: peek, slice P, grep, get(id), chunks(n), dashboard(), archive(id), recover(id). "
    "Farm slices with rlm_query / llm_query_batched (depth-1 child, no tools). "
    "Local child quotes slices; cloud root synthesizes from those quotes — never from P. "
    "provenance(id) reads graph stance; provenance(id, codeevolve=True) may add git-derived nodes. "
    "When done: FINAL(answer) or FINAL_VAR(name). Do not paste P into the root window."
)


def child_route() -> dict[str, Any]:
    """Local child vs cloud root. Child never receives the full payload."""
    import os

    from extractum.device import assess_hardware, skip_hf

    hw = assess_hardware()
    child = os.environ.get("EXTRACTUM_RLM_CHILD_MODEL") or hw.recommended_model
    sublm = os.environ.get("EXTRACTUM_RLM_SUBLM", "").lower() in {"1", "true", "yes"}
    root_cloud = os.environ.get("EXTRACTUM_RLM_ROOT", "").lower() in {"1", "true", "yes"}
    kind = "local-slm" if (sublm and hw.slm_ok and not skip_hf()) else "extractive"
    return {
        "child_model": child,
        "child_kind": kind,
        "child_vram_gb": hw.vram_gb,
        "root_kind": "cloud" if root_cloud else "map",
        "depth": MAX_DEPTH,
        "note": (
            "Child processes REPL slices (extractive by default; local Qwen if "
            "EXTRACTUM_RLM_SUBLM=1). Root stays on the map. Do not send P to the API."
        ),
    }
