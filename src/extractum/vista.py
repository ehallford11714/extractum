"""VISTA — Visible Internal State for Tool Agents (Xu, Li, Zhang 2026).

Frontier models are proprioceptively blind to their own context: from the
prompt they cannot see how large, old, or used each block is. This layer
makes working memory typed, addressable blocks, surfaces a dashboard of
token cost / recency / access, and archives bulky blocks as recoverable
full-fidelity payloads. Archiving is not summarization.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from extractum.paths import store_dir

_TOKEN = 4


def _tokens(text: str) -> int:
    return max(1, len(text) // _TOKEN) if text else 0


def _checksum(text: str) -> str:
    return hashlib.sha1((text or "").encode("utf-8")).hexdigest()[:12]


def archive_dir(root: Path) -> Path:
    dest = store_dir(Path(root)) / "repl" / "archive"
    dest.mkdir(parents=True, exist_ok=True)
    return dest


@dataclass
class Block:
    id: str
    kind: str  # task | evidence | tool | trace | mcp | stdout
    tokens: int
    chars: int
    created: int
    accessed: int
    hits: int = 0
    visible: bool = True
    archived: bool = False
    handle: str | None = None
    checksum: str = ""
    summary: str = ""  # size/kind label, not a paraphrase of evidence
    var: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "kind": self.kind,
            "tokens": self.tokens,
            "chars": self.chars,
            "age": max(0, self.created),
            "recency": max(0, self.accessed),
            "hits": self.hits,
            "visible": self.visible,
            "archived": self.archived,
            "handle": self.handle,
            "checksum": self.checksum,
            "summary": self.summary,
            "var": self.var,
        }


@dataclass
class Workspace:
    """W_t = (visible blocks, archived payloads, blocked oversized inserts)."""

    root: Path
    budget: int
    turn: int = 0
    blocks: list[Block] = field(default_factory=list)
    payloads: dict[str, str] = field(default_factory=dict)
    _n: int = 0

    def register(
        self,
        kind: str,
        text: str,
        *,
        visible: bool = True,
        archived: bool = False,
        summary: str = "",
        var: str | None = None,
    ) -> Block:
        self.turn += 1
        self._n += 1
        bid = f"B{self._n}"
        raw = text if isinstance(text, str) else json.dumps(text, default=str)
        block = Block(
            id=bid,
            kind=kind,
            tokens=_tokens(raw),
            chars=len(raw),
            created=self.turn,
            accessed=self.turn,
            hits=1,
            visible=visible and not archived,
            archived=archived,
            checksum=_checksum(raw),
            summary=summary or f"{kind} {len(raw)} chars",
            var=var,
        )
        if archived:
            block.handle = self._write(bid, raw)
            block.visible = False
        else:
            self.payloads[bid] = raw
        self.blocks.append(block)
        return block

    def touch(self, bid: str) -> Block | None:
        block = self._get(bid)
        if not block:
            return None
        self.turn += 1
        block.accessed = self.turn
        block.hits += 1
        return block

    def dashboard(self) -> dict[str, Any]:
        """Proprioception: metadata only. No block bodies."""
        visible = [b for b in self.blocks if b.visible and not b.archived]
        used = sum(b.tokens for b in visible)
        overflow = used > self.budget
        rows = []
        for b in self.blocks[-24:]:
            row = b.to_dict()
            row["age_turns"] = max(0, self.turn - b.created)
            row["recency_turns"] = max(0, self.turn - b.accessed)
            rows.append(row)
        return {
            "budget": self.budget,
            "used": used,
            "remain": max(0, self.budget - used),
            "overflow": overflow,
            "visible": len(visible),
            "archived": sum(1 for b in self.blocks if b.archived),
            "blocks": rows,
            "note": (
                "archive(id) moves exact bytes off the window; recover(id) restores them. "
                "Do not summarize. MCP payloads stay archived until you recover a slice."
            ),
        }

    def dashboard_md(self) -> str:
        d = self.dashboard()
        bar = f"{d['used']}/{d['budget']}"
        flag = " OVERFLOW — archive bulky blocks before more tools" if d["overflow"] else ""
        lines = [
            f"## vista (proprioception){flag}",
            f"- budget: {bar} remain={d['remain']} visible={d['visible']} archived={d['archived']}",
        ]
        for b in d["blocks"][-8:]:
            state = "archived" if b["archived"] else ("visible" if b["visible"] else "hidden")
            lines.append(
                f"- {b['id']} {b['kind']} tokens={b['tokens']} age={b['age_turns']} "
                f"recency={b['recency_turns']} hits={b['hits']} {state} {b['summary']}"
            )
        return "\n".join(lines)

    def archive(self, bid: str, rho: str = "") -> dict[str, Any]:
        """Lossless: exact payload to disk, handle stays in the dashboard."""
        block = self._get(bid)
        if not block:
            return {"id": bid, "stance": "insufficient", "reason": "not a block"}
        raw = self.payloads.get(bid) or self._read(bid)
        if raw is None:
            return {"id": bid, "stance": "insufficient", "reason": "payload missing"}
        block.handle = self._write(bid, raw)
        self.payloads.pop(bid, None)
        block.archived = True
        block.visible = False
        if rho:
            block.summary = rho[:120]
        self.touch(bid)
        return {
            "id": bid,
            "handle": block.handle,
            "checksum": block.checksum,
            "tokens_freed": block.tokens,
            "stance": "ok",
        }

    def recover(self, bid: str, *, n: int | None = None) -> dict[str, Any]:
        """Exact bytes. Optional cap so recovery cannot refill the window."""
        block = self._get(bid)
        if not block:
            return {"id": bid, "stance": "insufficient", "reason": "not a block"}
        raw = self.payloads.get(bid)
        if raw is None:
            raw = self._read(bid)
        if raw is None:
            return {"id": bid, "stance": "insufficient", "reason": "archive missing"}
        self.touch(bid)
        if n is not None:
            return {
                "id": bid,
                "text": raw[: max(0, int(n))],
                "chars": len(raw),
                "checksum": block.checksum,
                "stance": "ok",
            }
        block.archived = False
        block.visible = True
        self.payloads[bid] = raw
        return {"id": bid, "chars": len(raw), "checksum": block.checksum, "stance": "ok", "text": raw}

    def visible_tokens(self) -> int:
        return sum(b.tokens for b in self.blocks if b.visible and not b.archived)

    def _get(self, bid: str) -> Block | None:
        want = str(bid or "").strip()
        for b in self.blocks:
            if b.id == want or b.handle == want:
                return b
        return None

    def _write(self, bid: str, raw: str) -> str:
        dest = archive_dir(self.root)
        (dest / f"{bid}.txt").write_text(raw, encoding="utf-8")
        meta = {"id": bid, "checksum": _checksum(raw), "chars": len(raw), "saved": time.time()}
        (dest / f"{bid}.json").write_text(json.dumps(meta), encoding="utf-8")
        return f".extractum/repl/archive/{bid}.txt"

    def _read(self, bid: str) -> str | None:
        path = archive_dir(self.root) / f"{bid}.txt"
        if not path.is_file():
            return None
        try:
            return path.read_text(encoding="utf-8")
        except OSError:
            return None
