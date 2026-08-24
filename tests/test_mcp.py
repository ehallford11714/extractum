from __future__ import annotations

import io
import json
from pathlib import Path

from extractum.cli import main
from extractum.mcp.protocol import mcp_result_text, read_message, write_message
from extractum.mcp.server import (
    MCP_TOOLS,
    _SESSIONS,
    dispatch,
    get_prompt,
    handle_jsonl,
    list_prompts,
    list_resources,
    read_resource,
)


def _reset() -> None:
    _SESSIONS.clear()


def _seed(root: Path) -> Path:
    dest = root / ".extractum"
    dest.mkdir()
    (dest / "context_map.md").write_text(
        "## this project\n\npurpose: enrich this project\n\nOAuth notes.\n",
        encoding="utf-8",
    )
    (dest / "context_map.json").write_text(
        json.dumps(
            {
                "meaning": {
                    "entities": [
                        {"text": "OAuth", "stance": "ok", "degree": 0, "evidence": ["README.md#L1-3"]}
                    ]
                }
            }
        ),
        encoding="utf-8",
    )
    (dest / "pageindex").mkdir()
    (dest / "pageindex" / "index.json").write_text(
        json.dumps(
            {
                "pages": [
                    {
                        "id": "README.md#L1-3",
                        "path": "README.md",
                        "heading": "notes",
                        "text": "This knowledge-base documents OAuth login flows.",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    (dest / "graph.json").write_text(
        json.dumps(
            {
                "nodes": [
                    {
                        "id": "page:README.md#L1-3",
                        "kind": "page",
                        "label": "README",
                        "text": "OAuth login flows",
                    }
                ],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )
    (dest / "model.json").write_text(json.dumps({"predict": {}}), encoding="utf-8")
    return root


def test_tool_catalog_is_rlm_native():
    names = {t["name"] for t in MCP_TOOLS}
    assert "graph" in names
    assert "rlm_window" in names
    assert "rlm_exec" in names
    assert "rlm_ingest" in names
    assert "rlm_query" in names
    assert "rlm_dashboard" in names
    assert "rlm_provenance" in names
    listed = handle_jsonl({"method": "tools/list"})
    assert {t["name"] for t in listed["tools"]} == names


def test_mcp_grep_returns_snippets_not_payload(tmp_path: Path):
    _reset()
    _seed(tmp_path)
    out = dispatch("rlm_grep", {"repo": str(tmp_path), "term": "OAuth"})
    assert out["hits"]
    assert out["hits"][0]["id"] == "README.md#L1-3"
    assert len(out["hits"][0]["snippet"]) <= 81
    blob = json.dumps(out)
    assert "--- README.md#L1-3 ---" not in blob


def test_mcp_ingest_returns_handle_not_body(tmp_path: Path):
    _reset()
    _seed(tmp_path)
    body = "secret-payload-token " * 200
    out = dispatch("rlm_ingest", {"repo": str(tmp_path), "name": "MCP", "text": body})
    assert out.get("var") == "MCP"
    assert out.get("window") is False
    dumped = json.dumps(out)
    assert "secret-payload-token" not in dumped
    window = dispatch("rlm_window", {"repo": str(tmp_path)})
    assert body not in json.dumps(window)


def test_mcp_exec_is_stateful(tmp_path: Path):
    _reset()
    _seed(tmp_path)
    dispatch("rlm_exec", {"repo": str(tmp_path), "code": "hits = grep('OAuth')"})
    again = dispatch("rlm_exec", {"repo": str(tmp_path), "code": "hits[0]['id']"})
    assert again.get("ok")
    assert "README.md#L1-3" in (again.get("stdout") or "")


def test_mcp_missing_map(tmp_path: Path):
    _reset()
    out = dispatch("rlm_window", {"repo": str(tmp_path)})
    assert "error" in out
    assert "graph" in (out.get("hint") or "")


def test_mcp_resources_and_prompts_exclude_p(tmp_path: Path):
    _reset()
    _seed(tmp_path)
    uris = {r["uri"] for r in list_resources()}
    assert any("instructions" in u for u in uris)
    assert any("map" in u for u in uris)
    assert not any(u.endswith("://P") or u.endswith("/P") for u in uris)
    inst = read_resource("extractum://instructions")
    text = inst["contents"][0]["text"]
    assert "variable" in text.lower() or "REPL" in text
    names = {p["name"] for p in list_prompts()}
    assert "rlm_loop" in names
    prompt = get_prompt("briefing", {})
    dumped = json.dumps(prompt).lower()
    assert "rlm_window" in dumped
    assert "context.md" in dumped


def test_content_length_roundtrip():
    class _Out:
        def __init__(self) -> None:
            self._parts: list[str] = []
            self.buffer = io.BytesIO()

        def write(self, s: str) -> int:
            self._parts.append(s)
            return len(s)

        def flush(self) -> None:
            pass

    out = _Out()
    write_message({"jsonrpc": "2.0", "id": 1, "result": {"ok": True}}, out)  # type: ignore[arg-type]
    framed = "".join(out._parts).encode("utf-8") + out.buffer.getvalue()
    stdin = io.TextIOWrapper(io.BytesIO(framed), encoding="utf-8", newline="")
    msg = read_message(stdin)
    assert msg is not None
    assert msg["result"]["ok"] is True
    packed = mcp_result_text({"a": 1})
    assert packed["content"][0]["type"] == "text"


def test_cli_mcp_help(capsys):
    try:
        main(["mcp", "--help"])
    except SystemExit as exc:
        assert exc.code == 0
    text = capsys.readouterr().out
    assert "jsonl" in text.lower() or "MCP" in text
