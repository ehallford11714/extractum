"""REPL as the context manager: payload in memory, tiny window on the model.

The map stays the briefing. The net, pages, and model live here as variables.
The root agent writes Python to peek, grep, and fetch one id — it does not
stuff context.md into the prompt. Sub-LM calls, when enabled, see only the
slices already fetched. Eviction is deterministic and LLM-free.
"""

from __future__ import annotations

import ast
import io
import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from extractum.paths import store_dir
from extractum.rlm import (
    MAX_DEPTH,
    MAX_SUBCALLS,
    ROOT_INSTRUCTIONS,
    child_route,
    chunk_payload,
    consolidate,
    extractive_query,
    jsonable,
    payload_text,
    retrieve_lessons,
    stdout_meta,
)
from extractum.vista import Workspace

STDOUT_CAP = 2000
SNIPPET = 80
GET_CAP = 400
GREP_CAP = 12
LESSON_CAP = 240
DEFAULT_BUDGET = 2500  # overlay only; the map is the briefing, not this budget
_TOKEN = 4  # chars per token, rough

_BULK_CALLS = ("grep(", "neighbors(", "section(")
_ARTIFACT_CALLS = ("get(",)


def _tokens(text: str) -> int:
    return max(1, len(text) // _TOKEN) if text else 0


def _trim(text: str, n: int) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= n else t[: n - 1] + "…"


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _read_text(path: Path) -> str:
    if not path.is_file():
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


class Store:
    """The payload. Never serialized into the root prompt as a whole."""

    def __init__(self, root: Path) -> None:
        t0 = time.perf_counter()
        self.root = Path(root)
        dest = Path(root) / ".extractum"
        cmap = _read_json(dest / "context_map.json")
        self.map_md = _read_text(dest / "context_map.md") or str(cmap.get("pack_md") or "")
        self.meaning = cmap.get("meaning") or {}
        self.coverage = cmap.get("coverage") or {}
        self.pages = list((_read_json(dest / "pageindex" / "index.json").get("pages") or []))
        if not self.pages:
            self.pages = list(cmap.get("pages") or [])
        self.graph = _read_json(dest / "graph.json")
        self.model = _read_json(dest / "model.json")
        self.peripheral = _read_json(dest / "peripheral" / "latest.json")
        self.P = payload_text(self.pages)
        self.load_ms = round((time.perf_counter() - t0) * 1000, 3)

    def loaded(self) -> bool:
        return bool(self.map_md or self.pages or self.graph)

    def peek(self) -> dict[str, Any]:
        """Metadata only — what the root is allowed to see of the payload size."""
        nodes = self.graph.get("nodes") or []
        return {
            "root": str(self.root),
            "map_chars": len(self.map_md),
            "map_tokens": _tokens(self.map_md),
            "pages": len(self.pages),
            "nodes": len(nodes),
            "edges": len(self.graph.get("edges") or []),
            "meaning_keys": [k for k, v in self.meaning.items() if v and k != "stance"],
            "hubs": [h.get("path") for h in ((self.model.get("salience") or {}).get("hubs") or [])[:4]],
            "load_ms": self.load_ms,
            "P_chars": len(self.P),
            "P_tokens": _tokens(self.P),
            "P_prefix": (self.P or "")[:200],
            "route": child_route(),
            "note": "P is a REPL string. Slice / grep / rlm_query it. Do not dump pages into the prompt.",
        }

    def grep(self, term: str, *, cap: int = GREP_CAP) -> list[dict[str, str]]:
        q = (term or "").strip().lower()
        if not q:
            return []
        hits: list[dict[str, str]] = []
        for page in self.pages:
            blob = " ".join(str(page.get(k) or "") for k in ("id", "path", "heading", "text"))
            if q not in blob.lower():
                continue
            hits.append(
                {
                    "id": str(page.get("id") or ""),
                    "path": str(page.get("path") or ""),
                    "heading": _trim(str(page.get("heading") or ""), 40),
                    "snippet": _trim(str(page.get("text") or ""), SNIPPET),
                }
            )
            if len(hits) >= cap:
                break
        return hits

    def get(self, nid: str, *, n: int = GET_CAP) -> dict[str, Any]:
        raw = str(nid or "").strip()
        want = raw[5:] if raw.startswith("page:") else raw
        for page in self.pages:
            pid = str(page.get("id") or "")
            if pid == want or pid == raw or f"page:{pid}" == raw:
                return {
                    "id": pid,
                    "path": page.get("path"),
                    "heading": page.get("heading"),
                    "stance": page.get("stance") or "ok",
                    "text": _trim(str(page.get("text") or ""), n),
                    "chars": len(str(page.get("text") or "")),
                }
        for node in self.graph.get("nodes") or []:
            if str(node.get("id") or "") == raw:
                return {
                    "id": node.get("id"),
                    "kind": node.get("kind"),
                    "label": node.get("label"),
                    "stance": node.get("stance"),
                    "text": _trim(str(node.get("text") or ""), n),
                }
        return {"id": raw, "stance": "insufficient", "reason": "not in index"}

    def section(self, name: str) -> list[dict[str, Any]]:
        rows = list(self.meaning.get(name) or [])
        out: list[dict[str, Any]] = []
        for row in rows[:8]:
            if isinstance(row, dict):
                out.append(
                    {
                        "text": _trim(str(row.get("text") or ""), 160),
                        "stance": row.get("stance"),
                        "degree": row.get("degree"),
                        "evidence": (row.get("evidence") or [])[:2],
                    }
                )
        return out

    def neighbors(self, nid: str, *, cap: int = 16) -> list[dict[str, str]]:
        raw = str(nid or "").strip()
        alts = {raw, f"page:{raw}", f"file:{raw}"}
        hits: list[dict[str, str]] = []
        for e in self.graph.get("edges") or []:
            src, tgt = str(e.get("source") or ""), str(e.get("target") or "")
            if src in alts or tgt in alts:
                hits.append({"source": src, "rel": str(e.get("rel") or ""), "target": tgt})
            if len(hits) >= cap:
                break
        return hits

    def predict(self, path: str) -> dict[str, Any]:
        rel = str(path or "").replace("\\", "/")
        for row in (self.model.get("salience") or {}).get("predict") or []:
            if str(row.get("path") or "") == rel:
                return {
                    "path": rel,
                    "if_changed": list(row.get("if_changed") or [])[:8],
                }
        return {"path": rel, "if_changed": [], "stance": "insufficient"}


@dataclass
class Turn:
    kind: str  # trace | bulk | artifact | code | lesson
    text: str
    episode: str
    recoverable: bool = True


@dataclass
class Episode:
    id: str
    label: str
    depends_on: list[str] = field(default_factory=list)
    closed: bool = False


class Session:
    """CWL + VISTA + decocted lessons over one Store. The root sees root_view(), not P."""

    def __init__(self, store: Store, *, budget: int = DEFAULT_BUDGET) -> None:
        self.store = store
        self.budget = max(1, int(budget))
        self.turns: list[Turn] = []
        self.episodes: list[Episode] = []
        self.lessons: list[str] = []
        self.hist: list[dict[str, Any]] = []
        self.vista = Workspace(store.root, budget=self.budget)
        self._ns: dict[str, Any] | None = None
        self._depth = 0
        self.subcalls = 0
        self.final: str | None = None
        self._ce: dict[str, Any] | None = None
        self._n = 0
        self.begin("root")
        self.vista.register("task", store.map_md[:1200], visible=True, summary="briefing map (not P)")

    def begin(self, label: str, *, depends_on: list[str] | None = None) -> str:
        self._n += 1
        eid = f"ep{self._n}"
        self.episodes.append(Episode(id=eid, label=label[:80], depends_on=list(depends_on or [])))
        return eid

    def end(self) -> None:
        if self.episodes:
            self.episodes[-1].closed = True

    def _eid(self) -> str:
        return self.episodes[-1].id if self.episodes else "ep0"

    def record(self, kind: str, text: str, *, recoverable: bool = True) -> None:
        self.turns.append(
            Turn(kind=kind, text=_trim(text, 2000), episode=self._eid(), recoverable=recoverable)
        )

    def overlay_tokens(self) -> int:
        bits = [t.text for t in self.turns]
        bits.extend(self.lessons)
        return _tokens("\n".join(bits))

    def window_tokens(self) -> int:
        return _tokens(self.store.map_md) + self.overlay_tokens()

    def decoct(self, event: str) -> str:
        """~50-token lesson. Not the log."""
        e = " ".join((event or "").split())
        low = e.lower()
        if "not defined" in low or "nameerror" in low:
            lesson = "NameError: use grep(term), get(id), section(name), neighbors(id), peek()."
        elif "0 hits" in low or low.startswith("grep empty"):
            lesson = _trim(e, LESSON_CAP) or "grep empty: try section('entities') or peek()."
        elif "syntaxerror" in low:
            lesson = "SyntaxError in REPL code. Bind results to names; print one id, not dumps."
        elif "truncated" in low:
            lesson = "stdout truncated. Assign to a variable, then get() one id."
        elif "not in index" in low:
            lesson = _trim(e, LESSON_CAP)
        elif "importerror" in low:
            lesson = "No imports in the REPL. Payload is already loaded as grep/get/section."
        else:
            lesson = _trim(e, LESSON_CAP)
        if lesson and lesson not in self.lessons:
            self.lessons.append(lesson)
            self.record("lesson", lesson, recoverable=False)
        return lesson

    def evict(self) -> dict[str, int]:
        """Deterministic, LLM-free. Order: traces → bulk → artifacts → oldest free episode."""
        removed = {"trace": 0, "bulk": 0, "artifact": 0, "episode": 0}

        def drop(kind: str) -> None:
            keep: list[Turn] = []
            for t in self.turns:
                if t.kind == kind and t.recoverable:
                    removed[kind] += 1
                else:
                    keep.append(t)
            self.turns[:] = keep

        drop("trace")
        if self.overlay_tokens() > self.budget:
            drop("bulk")
        if self.overlay_tokens() > self.budget:
            drop("artifact")
        if self.overlay_tokens() > self.budget:
            live = {e.id for e in self.episodes if not e.closed}
            needed = {d for e in self.episodes if not e.closed for d in e.depends_on}
            for ep in self.episodes:
                if self.overlay_tokens() <= self.budget:
                    break
                if not ep.closed or ep.id in live or ep.id in needed:
                    continue
                before = len(self.turns)
                self.turns = [t for t in self.turns if t.episode != ep.id or not t.recoverable]
                removed["episode"] += before - len(self.turns)
        return removed

    def root_view(self) -> str:
        """What the root model is allowed to hold. Payload stays in the store."""
        peek = json.dumps(self.store.peek(), default=str)
        lines = [
            self.store.map_md.strip() or "insufficient: no context map — run extractum graph first",
            "",
            "## repl (payload is a variable, not this prompt)",
            f"- peek: {peek[:400]}",
            f"- tokens: map={_tokens(self.store.map_md)} overlay={self.overlay_tokens()}/{self.budget}",
            "- query: grep('TERM'); get(id); chunks(8000); rlm_query(prompt, ids=[...]); FINAL_VAR(name)",
            f"- P: chars={len(self.store.P)} prefix={_trim(self.store.P[:200], 180)}",
            f"- depth: {MAX_DEPTH} (sub-calls are LMs, not nested RLMs)",
        ]
        lines.append(self.vista.dashboard_md())
        picked = retrieve_lessons(consolidate(self.lessons), k=4)
        if picked:
            lines.append("- lessons: " + " | ".join(picked))
        recent = [t for t in self.turns if t.kind in {"code", "lesson"}][-3:]
        for t in recent:
            lines.append(f"- last {t.kind}: {_trim(t.text, 160)}")
        return "\n".join(lines)

    def dashboard(self) -> dict[str, Any]:
        return self.vista.dashboard()

    def archive(self, bid: str, rho: str = "") -> dict[str, Any]:
        return self.vista.archive(bid, rho)

    def recover(self, bid: str, *, n: int | None = None) -> dict[str, Any]:
        return self.vista.recover(bid, n=n)

    def ingest(self, name: str, text: str) -> dict[str, Any]:
        """MCP/fetch body → REPL variable. Archived off the root window."""
        raw = text if isinstance(text, str) else json.dumps(text, default=str)
        var = str(name or "MCP")
        ns = self.namespace()
        ns[var] = raw
        block = self.vista.register(
            "mcp",
            raw,
            archived=True,
            visible=False,
            var=var,
            summary=f"mcp {var} {len(raw)} chars",
        )
        return {
            "var": var,
            "block": block.id,
            "handle": block.handle,
            "chars": len(raw),
            "tokens": block.tokens,
            "checksum": block.checksum,
            "window": False,
            "note": "Payload is a REPL variable. Slice it in rlm_exec; do not paste it.",
        }

    def provenance(self, nid: str, *, codeevolve: bool = False) -> dict[str, Any]:
        row = self.store.get(nid)
        out: dict[str, Any] = {
            "id": nid,
            "engine": "extractum",
            "stance": row.get("stance"),
            "text": row.get("text") or row.get("reason"),
            "degree": None,
        }
        want = {str(nid), f"page:{nid}", f"file:{nid}"}
        if str(nid).startswith("page:"):
            want.add(str(nid)[5:])
        for node in self.store.graph.get("nodes") or []:
            nid_n = str(node.get("id") or "")
            if nid_n in want:
                src = str(node.get("source") or "extractum")
                out["source"] = src
                out["kind"] = node.get("kind")
                out["stance"] = node.get("stance") or out.get("stance")
                if src in {"web", "lit"}:
                    out["degree"] = 3
                elif src == "codeevolve":
                    out["degree"] = 1
                else:
                    out["degree"] = 0
                break
        if not codeevolve:
            return out
        probe = self._codeevolve()
        if probe.get("backend") != "codeevolve":
            out["codeevolve"] = {
                "stance": "insufficient",
                "reason": probe.get("error") or "CodeEvolve not installed",
            }
            return out
        hits: list[dict[str, Any]] = []
        needle = str(nid).replace("page:", "").replace("file:", "")
        for node in (probe.get("graph") or {}).get("nodes") or []:
            nid_n = str(node.get("id") or "")
            if needle and needle in nid_n:
                hits.append(
                    {
                        "id": nid_n,
                        "kind": node.get("kind"),
                        "source": "codeevolve",
                        "degree": 1,
                        "stance": "ok",
                    }
                )
            if len(hits) >= 6:
                break
        out["codeevolve"] = hits or {
            "stance": "insufficient",
            "reason": "no CodeEvolve node for this id",
        }
        out["caveat"] = (
            "CodeEvolve is derived from history (degree 1), not observed bytes. "
            "It does not establish why a line exists."
        )
        return out

    def _codeevolve(self) -> dict[str, Any]:
        if self._ce is not None:
            return self._ce
        try:
            from extractum.graph import _try_codeevolve

            self._ce = _try_codeevolve(self.store.root, max_commits=40) or {
                "backend": "unavailable",
                "error": "CodeEvolve not installed",
            }
        except Exception as exc:
            self._ce = {"backend": "unavailable", "error": str(exc)[:200]}
        return self._ce

    def llm_query(self, prompt: str, ids: list[str] | None = None, model: str | None = None) -> str:
        """Depth-1 child. Quote slices. Do not invent."""
        return self.rlm_query(prompt, ids=ids, model=model)

    def rlm_query(
        self,
        prompt: str,
        ids: list[str] | None = None,
        model: str | None = None,
    ) -> str:
        if self._depth >= MAX_DEPTH:
            return "insufficient: nested rlm_query disabled (depth>1 overthinks; arXiv:2603.02615)"
        if self.subcalls >= MAX_SUBCALLS:
            return "insufficient: subcall cap reached"
        self._depth += 1
        self.subcalls += 1
        try:
            id_list = [str(i) for i in (ids or [])[:6]]
            if id_list:
                chunks = [self.store.get(i) for i in id_list]
                quoted = []
                for row in chunks:
                    quoted.append(f"`{row.get('id')}` {row.get('text') or row.get('reason') or ''}")
                return _trim("quoted (depth=1, no nested RLM): " + " ".join(quoted), 400)
            return extractive_query(prompt)
        finally:
            self._depth -= 1

    def llm_query_batched(self, prompts: list[str]) -> list[str]:
        return [self.rlm_query(str(p)) for p in list(prompts or [])[:MAX_SUBCALLS]]

    def namespace(self) -> dict[str, Any]:
        if self._ns is None:
            self._ns = _namespace(self)
        self._ns["P"] = self.store.P
        self._ns["MAP"] = self.store.map_md
        return self._ns

    def execute(self, code: str) -> dict[str, Any]:
        src = (code or "").strip()
        if not src:
            return {"ok": False, "stdout": "", "error": "empty", "latency_ms": 0}
        traces = [ln[1:].strip() for ln in src.splitlines() if ln.strip().startswith("#") and ln.strip()[1:].strip()]
        if traces:
            self.record("trace", "; ".join(traces))
            self.vista.register("trace", "; ".join(traces), visible=True, summary="reasoning trace")
        buf = io.StringIO()
        ns = self.namespace()
        err = ""
        value: Any = None
        t0 = time.perf_counter()
        old = sys.stdout
        try:
            sys.stdout = buf
            tree = ast.parse(src, mode="exec")
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                *body, last = tree.body
                if body:
                    exec(compile(ast.Module(body, []), "<repl>", "exec"), ns, ns)  # noqa: S102
                value = eval(compile(ast.Expression(last.value), "<repl>", "eval"), ns, ns)  # noqa: S307
                if value is not None:
                    print(value)
            else:
                exec(compile(tree, "<repl>", "exec"), ns, ns)  # noqa: S102
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
        finally:
            sys.stdout = old
        latency_ms = round((time.perf_counter() - t0) * 1000, 3)
        out = buf.getvalue()
        truncated = False
        if len(out) > STDOUT_CAP:
            out = out[: STDOUT_CAP - 20] + "\n…[truncated]\n"
            truncated = True
        kind = "artifact" if err else "code"
        if not err:
            low = src.lstrip()
            if truncated or any(low.startswith(p) for p in _BULK_CALLS):
                kind = "bulk"
            elif any(low.startswith(p) for p in _ARTIFACT_CALLS):
                kind = "artifact"
        shown = err or _trim(out, 400)
        self.record(kind, shown)
        if err:
            self.decoct(err)
        elif any(src.lstrip().startswith(p) for p in _BULK_CALLS) and (
            out.strip() in {"[]", ""} or out.strip() == "[]"
        ):
            self.decoct(f"grep empty for {src!r}: 0 page hits")
        if truncated:
            self.decoct("truncated")
        if self.overlay_tokens() > self.budget:
            self.evict()
        persist_lessons(self)
        meta = stdout_meta(out)
        self.hist.append({"kind": kind, **meta, "error": err})
        if not err and len(out) > 400:
            self.vista.register("stdout", out, visible=True, summary=f"stdout {len(out)} chars")
        return {
            "ok": not bool(err),
            "stdout": out,
            "error": err,
            "kind": kind,
            "truncated": truncated,
            "lessons": list(self.lessons[-4:]),
            "overlay_tokens": self.overlay_tokens(),
            "view_tokens": self.window_tokens(),
            "latency_ms": latency_ms,
            "stdout_meta": meta,
            "final": self.final,
        }


_SAFE_BUILTINS: dict[str, Any] = {
    "len": len,
    "str": str,
    "int": int,
    "float": float,
    "list": list,
    "dict": dict,
    "set": set,
    "tuple": tuple,
    "min": min,
    "max": max,
    "sum": sum,
    "sorted": sorted,
    "enumerate": enumerate,
    "range": range,
    "print": print,
    "True": True,
    "False": False,
    "None": None,
    "any": any,
    "all": all,
    "zip": zip,
    "isinstance": isinstance,
    "bool": bool,
    "repr": repr,
    "abs": abs,
    "round": round,
    "slice": slice,
}


def _namespace(session: Session) -> dict[str, Any]:
    import re as _re

    store = session.store

    def grep(term: str, cap: int = GREP_CAP) -> list[dict[str, str]]:
        return store.grep(term, cap=cap)

    def get(nid: str, n: int = GET_CAP) -> dict[str, Any]:
        return store.get(nid, n=n)

    def section(name: str) -> list[dict[str, Any]]:
        return store.section(name)

    def neighbors(nid: str, cap: int = 16) -> list[dict[str, str]]:
        return store.neighbors(nid, cap=cap)

    def predict(path: str) -> dict[str, Any]:
        return store.predict(path)

    def peek() -> dict[str, Any]:
        return store.peek()

    def llm_query(prompt: str, ids: list[str] | None = None, model: str | None = None) -> str:
        return session.rlm_query(prompt, ids=ids, model=model)

    def rlm_query(prompt: str, ids: list[str] | None = None, model: str | None = None) -> str:
        return session.rlm_query(prompt, ids=ids, model=model)

    def llm_query_batched(prompts: list[str]) -> list[str]:
        return session.llm_query_batched(prompts)

    def FINAL(value: Any) -> str:
        session.final = "" if value is None else str(value)
        return session.final

    def FINAL_VAR(name: Any) -> str:
        ns = session._ns or {}
        if isinstance(name, str) and name in ns:
            val = ns[name]
        else:
            val = name
        session.final = "" if val is None else (val if isinstance(val, str) else json.dumps(val, default=str))
        return session.final

    return {
        "__builtins__": dict(_SAFE_BUILTINS),
        "context": store,
        "store": store,
        "MAP": store.map_md,
        "P": store.P,
        "MCP": "",
        "re": _re,
        "grep": grep,
        "get": get,
        "section": section,
        "neighbors": neighbors,
        "predict": predict,
        "peek": peek,
        "chunks": lambda n=4000: chunk_payload(store.P, n),
        "llm_query": llm_query,
        "rlm_query": rlm_query,
        "llm_query_batched": llm_query_batched,
        "dashboard": session.dashboard,
        "archive": session.archive,
        "recover": session.recover,
        "ingest": session.ingest,
        "provenance": session.provenance,
        "FINAL": FINAL,
        "FINAL_VAR": FINAL_VAR,
        "lessons": session.lessons,
        "episode": session.begin,
        "end": session.end,
        "evict": session.evict,
        "decoct": session.decoct,
        "tradeoffs": lambda: tradeoffs(session),
    }


def tradeoffs(session: Session) -> dict[str, Any]:
    """Measured local costs vs stuffing the payload into the root window."""
    store = session.store
    payload_chars = sum(len(str(p.get("text") or "")) for p in store.pages)
    payload_chars += len(json.dumps(store.graph, default=str))
    map_tokens = _tokens(store.map_md)
    payload_tokens = max(1, payload_chars // _TOKEN)

    def _ms(fn) -> float:
        t0 = time.perf_counter()
        fn()
        return round((time.perf_counter() - t0) * 1000, 3)

    term = "a"
    if store.pages:
        text = str(store.pages[0].get("text") or "a")
        term = (text.split() or ["a"])[0][:24] or "a"
    grep_ms = _ms(lambda: store.grep(term))
    peek_ms = _ms(store.peek)
    get_id = str((store.pages[0] or {}).get("id") or "") if store.pages else ""
    get_ms = _ms(lambda: store.get(get_id)) if get_id else 0.0
    return {
        "load_store_ms": store.load_ms,
        "peek_ms": peek_ms,
        "grep_ms": grep_ms,
        "get_ms": get_ms,
        "cwl_evict_ms": _ms(session.evict),
        "root_window_tokens": map_tokens,
        "payload_tokens_if_stuffed": payload_tokens,
        "compression": round(payload_tokens / max(1, map_tokens), 1),
        "note": (
            "Root TTFT tracks the map, not the net. grep/get are local. "
            "CWL eviction is LLM-free. rlm_query quotes slices (depth=1). "
            "VISTA archive/recover is lossless. Re-run graph only when the tree changed."
        ),
    }


def persist_lessons(session: Session) -> Path:
    dest = store_dir(session.store.root) / "repl"
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / "lessons.json"
    path.write_text(json.dumps({"lessons": session.lessons[-24:]}, indent=2), encoding="utf-8")
    return path


def load_lessons(session: Session) -> None:
    path = store_dir(session.store.root) / "repl" / "lessons.json"
    data = _read_json(path)
    for lesson in data.get("lessons") or []:
        text = str(lesson)
        if text and text not in session.lessons:
            session.lessons.append(text)


def open_session(root: Path | str, *, budget: int = DEFAULT_BUDGET) -> Session:
    session = Session(Store(Path(root)), budget=budget)
    load_lessons(session)
    return session
