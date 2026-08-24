"""Stdio MCP server so an agent can run Extractum as an RLM.

  python -m extractum.mcp
  extractum mcp

No extra dependency. Same Python as the IDE host.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from extractum.__version__ import __version__
from extractum.ingest import resolve_project
from extractum.mcp.protocol import run_mcp_loop
from extractum.repl import Session, open_session, tradeoffs
from extractum.rlm import ROOT_INSTRUCTIONS, child_route

_SESSIONS: dict[str, Session] = {}

_REPO = {
    "type": "string",
    "description": "Project path, owner/name, or GitHub URL (default: cwd / EXTRACTUM_ROOT)",
}


def _repo(args: dict[str, Any]) -> str:
    return str(args.get("repo") or os.environ.get("EXTRACTUM_ROOT") or args.get("spec") or ".")


def _session(args: dict[str, Any]) -> Session:
    spec = _repo(args)
    root = str(resolve_project(spec).root.resolve())
    budget = int(args.get("budget") or 2500)
    key = f"{root}:{budget}"
    sess = _SESSIONS.get(key)
    if sess is None:
        sess = open_session(root, budget=budget)
        _SESSIONS[key] = sess
    return sess


def _need_map(session: Session) -> dict[str, Any] | None:
    if session.store.loaded():
        return None
    return {
        "error": "insufficient: no .extractum briefing",
        "hint": "Call graph first (extractum graph / MCP tool graph).",
    }


def _clip(obj: Any, n: int = 8000) -> Any:
    text = obj if isinstance(obj, str) else json.dumps(obj, default=str)
    if len(text) <= n:
        return obj
    if isinstance(obj, str):
        return text[: n - 20] + "\n…[truncated]\n"
    return {"truncated": True, "chars": len(text), "prefix": text[: n - 40]}


def tool_health(_: dict[str, Any]) -> dict[str, Any]:
    return {"ok": True, "service": "extractum", "version": __version__, "route": child_route()}


def tool_graph(args: dict[str, Any]) -> dict[str, Any]:
    from extractum.pipeline import analyze_project

    spec = _repo(args)
    root = resolve_project(spec).root
    dest = root / ".extractum" / "context_map.md"
    if dest.is_file() and not bool(args.get("force")):
        _SESSIONS.pop(f"{root.resolve()}:{int(args.get('budget') or 2500)}", None)
        open_session(root)
        return {
            "cached": True,
            "context_map": str(dest),
            "hint": "Briefing already on disk. Call rlm_window. Pass force=true to rebuild.",
        }
    result = analyze_project(
        spec,
        research=bool(args.get("research")),
        write_md=True,
        write_viz=bool(args.get("viz")),
        visual=not bool(args.get("no_visual")),
        visual_video=not bool(args.get("no_video")),
        enrich=not bool(args.get("no_enrich")),
        max_files=int(args.get("max_files") or 20000),
        budget=int(args.get("md_budget") or args.get("budget") or 12000),
    )
    _SESSIONS.clear()
    return {
        "cached": False,
        "context_map": result.get("context_map"),
        "context_md": result.get("context_md"),
        "domain": result.get("domain"),
        "coverage": result.get("coverage"),
        "hint": "Load rlm_window next. Do not paste context.md.",
    }


def tool_window(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    return {"window": session.root_view(), "peek": session.store.peek(), "dashboard": session.dashboard()}


def tool_exec(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    code = str(args.get("code") or args.get("exec") or "").strip()
    if not code:
        return {"error": "code is required"}
    result = session.execute(code)
    out = {
        "ok": result.get("ok"),
        "stdout": result.get("stdout"),
        "error": result.get("error"),
        "kind": result.get("kind"),
        "truncated": result.get("truncated"),
        "lessons": result.get("lessons"),
        "stdout_meta": result.get("stdout_meta"),
        "final": result.get("final"),
        "latency_ms": result.get("latency_ms"),
        "overlay_tokens": result.get("overlay_tokens"),
    }
    if args.get("window"):
        out["window"] = session.root_view()
    return out


def tool_grep(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    term = str(args.get("term") or args.get("query") or "")
    cap = int(args.get("cap") or 12)
    hits = session.store.grep(term, cap=cap)
    return {"term": term, "hits": hits, "count": len(hits), "note": "snippets only; get(id) for one page"}


def tool_get(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    nid = str(args.get("id") or "")
    n = int(args.get("n") or 400)
    return session.store.get(nid, n=n)


def tool_section(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    return {"name": args.get("name"), "rows": session.store.section(str(args.get("name") or ""))}


def tool_neighbors(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    return {"id": args.get("id"), "edges": session.store.neighbors(str(args.get("id") or ""))}


def tool_predict(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    return session.store.predict(str(args.get("path") or ""))


def tool_peek(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    return session.store.peek()


def tool_ingest(args: dict[str, Any]) -> dict[str, Any]:
    """Payload flip: MCP/fetch body becomes a REPL variable, not prompt tokens."""
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    name = str(args.get("name") or "MCP")
    text = args.get("text")
    path = args.get("path")
    if path and text is None:
        p = Path(str(path))
        if not p.is_file():
            return {"error": f"not a file: {p}"}
        text = p.read_text(encoding="utf-8", errors="replace")
    if text is None:
        return {"error": "text or path is required"}
    return session.ingest(name, str(text))


def tool_query(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    prompt = str(args.get("prompt") or args.get("query") or "")
    ids = args.get("ids")
    if isinstance(ids, str):
        ids = [ids]
    if args.get("batched"):
        prompts = args.get("prompts") or []
        if not isinstance(prompts, list):
            return {"error": "prompts must be a list"}
        return {"answers": session.llm_query_batched([str(p) for p in prompts])}
    return {"answer": session.rlm_query(prompt, ids=list(ids) if ids else None)}


def tool_dashboard(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    return session.dashboard()


def tool_archive(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    bid = str(args.get("id") or "")
    if not bid:
        return {"error": "id is required (e.g. B3)"}
    return session.archive(bid, str(args.get("summary") or ""))


def tool_recover(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    bid = str(args.get("id") or "")
    n = args.get("n")
    return session.recover(bid, n=int(n) if n is not None else None)


def tool_provenance(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    return session.provenance(str(args.get("id") or ""), codeevolve=bool(args.get("codeevolve")))


def tool_latency(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    return tradeoffs(session)


def tool_chunks(args: dict[str, Any]) -> dict[str, Any]:
    session = _session(args)
    miss = _need_map(session)
    if miss:
        return miss
    from extractum.rlm import chunk_payload

    n = int(args.get("n") or 4000)
    parts = chunk_payload(session.store.P, n)
    return {
        "n": n,
        "count": len(parts),
        "chars": [len(p) for p in parts[:32]],
        "note": "Chunks stay in the REPL. Farm with rlm_query; do not paste them here.",
    }


MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "health",
        "description": "Extractum version, child/root RLM route, liveness.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "graph",
        "description": (
            "Run Extractum once on a project. Writes .extractum/context_map.md (the briefing). "
            "Call this first. Then rlm_window. Does not return the net — do not stuff context.md."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo": _REPO,
                "force": {"type": "boolean", "description": "Rebuild even if a map exists"},
                "research": {"type": "boolean"},
                "viz": {"type": "boolean"},
                "no_visual": {"type": "boolean"},
                "no_video": {"type": "boolean"},
                "no_enrich": {"type": "boolean"},
                "max_files": {"type": "integer"},
                "budget": {"type": "integer"},
            },
        },
    },
    {
        "name": "rlm_window",
        "description": (
            "Root RLM window: context map + peek metadata + VISTA dashboard. "
            "This is what the root model should hold. P is not included."
        ),
        "inputSchema": {"type": "object", "properties": {"repo": _REPO, "budget": {"type": "integer"}}},
    },
    {
        "name": "rlm_peek",
        "description": "Metadata about the REPL payload (size, prefix, route). Not the payload.",
        "inputSchema": {"type": "object", "properties": {"repo": _REPO}},
    },
    {
        "name": "rlm_exec",
        "description": (
            "Execute Python in the persistent RLM REPL. P, grep, get, chunks, rlm_query, "
            "dashboard, archive, recover, provenance, FINAL/FINAL_VAR are in scope. "
            "Stdout is capped; bind results to names."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["code"],
            "properties": {
                "repo": _REPO,
                "code": {"type": "string"},
                "window": {"type": "boolean"},
                "budget": {"type": "integer"},
            },
        },
    },
    {
        "name": "rlm_grep",
        "description": "Grep the payload in the REPL. Returns ids + 80-char snippets, not full pages.",
        "inputSchema": {
            "type": "object",
            "required": ["term"],
            "properties": {
                "repo": _REPO,
                "term": {"type": "string"},
                "cap": {"type": "integer"},
            },
        },
    },
    {
        "name": "rlm_get",
        "description": "Fetch one page or node by id. Capped text. Cite this id.",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "properties": {
                "repo": _REPO,
                "id": {"type": "string"},
                "n": {"type": "integer", "description": "Max chars (default 400)"},
            },
        },
    },
    {
        "name": "rlm_section",
        "description": "Meaning layer already in the map: entities, grain, limits, questions, …",
        "inputSchema": {
            "type": "object",
            "required": ["name"],
            "properties": {"repo": _REPO, "name": {"type": "string"}},
        },
    },
    {
        "name": "rlm_neighbors",
        "description": "Graph edges for one id.",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "properties": {"repo": _REPO, "id": {"type": "string"}},
        },
    },
    {
        "name": "rlm_predict",
        "description": "If this file changes, these files move (reverse imports).",
        "inputSchema": {
            "type": "object",
            "required": ["path"],
            "properties": {"repo": _REPO, "path": {"type": "string"}},
        },
    },
    {
        "name": "rlm_ingest",
        "description": (
            "Load an MCP/fetch payload as a REPL string variable (default name MCP). "
            "Archived off the root window. Returns handle + size, never the body."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo": _REPO,
                "name": {"type": "string", "description": "REPL variable name (default MCP)"},
                "text": {"type": "string", "description": "Raw payload; do not also put this in the prompt"},
                "path": {"type": "string", "description": "Read payload from a local file instead"},
            },
        },
    },
    {
        "name": "rlm_query",
        "description": (
            "Depth-1 recursive child over a slice or ids. Quotes evidence; does not invent. "
            "Pass ids from rlm_grep, or a prompt that includes 'Here is the chunk: …'. "
            "batched=true with prompts=[] farms many slices."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo": _REPO,
                "prompt": {"type": "string"},
                "ids": {"type": "array", "items": {"type": "string"}},
                "batched": {"type": "boolean"},
                "prompts": {"type": "array", "items": {"type": "string"}},
            },
        },
    },
    {
        "name": "rlm_chunks",
        "description": "How the payload partitions (counts only). Farm chunks inside rlm_exec, not in the prompt.",
        "inputSchema": {
            "type": "object",
            "properties": {"repo": _REPO, "n": {"type": "integer"}},
        },
    },
    {
        "name": "rlm_dashboard",
        "description": "VISTA proprioception: per-block tokens, recency, access, budget. No block bodies.",
        "inputSchema": {"type": "object", "properties": {"repo": _REPO}},
    },
    {
        "name": "rlm_archive",
        "description": "Move a VISTA block off the window as a lossless archive handle.",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "properties": {
                "repo": _REPO,
                "id": {"type": "string"},
                "summary": {"type": "string", "description": "Size/kind label, not a paraphrase"},
            },
        },
    },
    {
        "name": "rlm_recover",
        "description": "Restore exact archived bytes. Pass n to read a slice without refilling the window.",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "properties": {
                "repo": _REPO,
                "id": {"type": "string"},
                "n": {"type": "integer"},
            },
        },
    },
    {
        "name": "rlm_provenance",
        "description": (
            "Stance/degree for an id from the Extractum graph. "
            "codeevolve=true may add git-derived nodes (degree 1, not why a line exists)."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "properties": {
                "repo": _REPO,
                "id": {"type": "string"},
                "codeevolve": {"type": "boolean"},
            },
        },
    },
    {
        "name": "rlm_latency",
        "description": "Measured local costs vs stuffing the payload into the root window.",
        "inputSchema": {"type": "object", "properties": {"repo": _REPO}},
    },
]

_DISPATCH = {
    "health": tool_health,
    "graph": tool_graph,
    "rlm_window": tool_window,
    "rlm_peek": tool_peek,
    "rlm_exec": tool_exec,
    "rlm_grep": tool_grep,
    "rlm_get": tool_get,
    "rlm_section": tool_section,
    "rlm_neighbors": tool_neighbors,
    "rlm_predict": tool_predict,
    "rlm_ingest": tool_ingest,
    "rlm_query": tool_query,
    "rlm_chunks": tool_chunks,
    "rlm_dashboard": tool_dashboard,
    "rlm_archive": tool_archive,
    "rlm_recover": tool_recover,
    "rlm_provenance": tool_provenance,
    "rlm_latency": tool_latency,
}


def dispatch(name: str, arguments: dict[str, Any] | None = None) -> Any:
    fn = _DISPATCH.get(name)
    if not fn:
        return {"error": f"unknown tool: {name}", "tools": [t["name"] for t in MCP_TOOLS]}
    return fn(dict(arguments or {}))


def list_resources() -> list[dict[str, Any]]:
    spec = os.environ.get("EXTRACTUM_ROOT") or "."
    try:
        root = resolve_project(spec).root
    except Exception:
        root = Path.cwd()
    return [
        {
            "uri": "extractum://instructions",
            "name": "RLM instructions",
            "mimeType": "text/plain",
            "description": "How the root model must treat P as a variable.",
        },
        {
            "uri": f"extractum://map?root={root}",
            "name": "context map",
            "mimeType": "text/markdown",
            "description": "The briefing. Start at ## this project. Not the net.",
        },
        {
            "uri": "extractum://dashboard",
            "name": "VISTA dashboard",
            "mimeType": "application/json",
            "description": "Per-block token costs and recency. No payloads.",
        },
    ]


def read_resource(uri: str) -> dict[str, Any]:
    raw = str(uri or "")
    if raw.startswith("extractum://instructions"):
        text = ROOT_INSTRUCTIONS
        return {"contents": [{"uri": uri, "mimeType": "text/plain", "text": text}]}
    if raw.startswith("extractum://dashboard"):
        session = _session({})
        miss = _need_map(session)
        text = json.dumps(miss or session.dashboard(), indent=2, default=str)
        return {"contents": [{"uri": uri, "mimeType": "application/json", "text": text}]}
    if raw.startswith("extractum://map"):
        session = _session({})
        miss = _need_map(session)
        text = (miss and json.dumps(miss)) or session.store.map_md
        return {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": text}]}
    return {
        "contents": [
            {
                "uri": uri,
                "mimeType": "text/plain",
                "text": "insufficient: unknown resource. P is not exposed as a resource.",
            }
        ]
    }


def list_prompts() -> list[dict[str, Any]]:
    return [
        {
            "name": "rlm_loop",
            "description": "Algorithm 1: metadata first, code against P, FINAL when done.",
            "arguments": [{"name": "question", "description": "What to answer from this tree", "required": False}],
        },
        {
            "name": "briefing",
            "description": "Read the context map first. Do not start from RAG.",
            "arguments": [],
        },
    ]


def get_prompt(name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    args = dict(arguments or {})
    q = str(args.get("question") or "")
    if name == "briefing":
        text = (
            "Call graph if needed, then rlm_window. Start at ## this project. "
            "Read entities, grain, limits, questions. Deeper lookups: rlm_grep then rlm_get. "
            "Do not paste context.md. Do not start from search/rag."
        )
        return {"description": "Briefing-first loop", "messages": [{"role": "user", "content": {"type": "text", "text": text}}]}
    text = ROOT_INSTRUCTIONS
    if q:
        text += f"\n\nQuestion: {q}\nCall rlm_window, then rlm_exec/rlm_grep. Bind FINAL when done."
    return {
        "description": "RLM root loop",
        "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
    }


def handle_jsonl(message: dict[str, Any]) -> dict[str, Any]:
    method = message.get("method") or message.get("action")
    if method in {"tools/list", "list_tools", "schemas"}:
        return {"tools": MCP_TOOLS}
    if method in {"tools/call", "call"}:
        name = message.get("name") or (message.get("params") or {}).get("name")
        args = message.get("arguments") or (message.get("params") or {}).get("arguments") or {}
        if not name:
            return {"error": "tool name required"}
        return {"result": dispatch(str(name), dict(args))}
    if method == "resources/list":
        return {"resources": list_resources()}
    if method == "resources/read":
        return read_resource(str((message.get("params") or message).get("uri") or ""))
    if method == "prompts/list":
        return {"prompts": list_prompts()}
    if method == "prompts/get":
        params = message.get("params") or message
        return get_prompt(str(params.get("name") or ""), dict(params.get("arguments") or {}))
    return {"error": f"unknown method: {method}", "methods": ["tools/list", "tools/call"]}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Extractum MCP server (RLM tools over stdio)")
    p.add_argument("--jsonl", action="store_true", help="Newline JSON instead of Content-Length framing")
    args = p.parse_args(argv)
    if args.jsonl:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError as exc:
                print(json.dumps({"error": f"invalid json: {exc}"}), flush=True)
                continue
            print(json.dumps(handle_jsonl(msg), default=str), flush=True)
        return 0
    return run_mcp_loop(
        server_name="extractum",
        server_version=__version__,
        list_tools=lambda: MCP_TOOLS,
        call_tool=dispatch,
        list_resources=list_resources,
        read_resource=read_resource,
        list_prompts=list_prompts,
        get_prompt=get_prompt,
    )


if __name__ == "__main__":
    raise SystemExit(main())
