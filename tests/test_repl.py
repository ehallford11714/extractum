from __future__ import annotations

import json
from pathlib import Path

from extractum.cli import main
from extractum.repl import Session, Store, open_session, tradeoffs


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
                        {
                            "text": "OAuth",
                            "stance": "ok",
                            "degree": 0,
                            "evidence": ["README.md#L1-3"],
                        }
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
                    },
                    {
                        "id": "notes.txt#L1-1",
                        "path": "notes.txt",
                        "heading": "",
                        "text": "Session tokens and authentication handbook.",
                    },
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
                "edges": [
                    {
                        "source": "page:README.md#L1-3",
                        "rel": "describes",
                        "target": "file:README.md",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (dest / "model.json").write_text(
        json.dumps(
            {
                "salience": {
                    "hubs": [{"path": "src/auth.py", "importers": 2}],
                    "predict": [{"path": "src/auth.py", "if_changed": ["tests/test_login.py"]}],
                }
            }
        ),
        encoding="utf-8",
    )
    return root


def test_store_grep_returns_snippets_not_pages(tmp_path: Path):
    store = Store(_seed(tmp_path))
    hits = store.grep("OAuth")
    assert hits
    assert hits[0]["id"] == "README.md#L1-3"
    assert "OAuth" in hits[0]["snippet"]
    assert len(hits[0]["snippet"]) <= 81
    body = store.get(hits[0]["id"])
    assert body["stance"] == "ok"
    assert "OAuth" in body["text"]
    missing = store.get("no-such-id")
    assert missing["stance"] == "insufficient"


def test_root_view_is_the_map_not_the_payload(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    view = session.root_view()
    assert "## this project" in view
    assert "payload is a variable" in view
    peek = session.store.peek()
    assert peek["pages"] == 2
    assert "Do not dump pages" in peek["note"]


def test_exec_grep_and_section(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    result = session.execute("grep('OAuth')")
    assert result["ok"]
    assert "README.md#L1-3" in result["stdout"]
    assert result["kind"] == "bulk"
    assert result["latency_ms"] >= 0
    sec = session.execute("section('entities')")
    assert sec["ok"]
    assert "OAuth" in sec["stdout"]


def test_empty_grep_decocts_a_lesson(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    result = session.execute("grep('zzzz-not-a-term')")
    assert result["ok"]
    assert result["stdout"].strip() == "[]"
    assert any("0 page hits" in x or "grep empty" in x for x in result["lessons"])
    view = session.root_view()
    assert "lessons:" in view
    assert "zzzz" in view or "0 page hits" in view


def test_nameerror_decocts_without_import(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    blocked = session.execute("import os")
    assert not blocked["ok"]
    assert "ImportError" in blocked["error"] or "import" in blocked["error"].lower()
    bad = session.execute("open('x')")
    assert not bad["ok"]
    assert session.lessons


def test_stdout_truncation_decocts(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    result = session.execute("print('A' * 5000)")
    assert result["truncated"]
    assert "[truncated]" in result["stdout"]
    assert any("truncated" in x.lower() for x in result["lessons"])


def test_cwl_strips_traces_then_bulk(tmp_path: Path):
    session = Session(Store(_seed(tmp_path)), budget=80)
    session.record("trace", "I am considering whether OAuth is in the README " * 4)
    session.record("bulk", "grep dump " * 80)
    session.record("code", "kept")
    removed = session.evict()
    assert removed["trace"] >= 1
    kinds = {t.kind for t in session.turns}
    assert "trace" not in kinds
    assert "code" in kinds
    if session.overlay_tokens() > session.budget:
        assert "bulk" not in kinds


def test_cwl_drops_closed_episode(tmp_path: Path):
    session = Session(Store(_seed(tmp_path)), budget=60)
    session.begin("explore")
    session.record("bulk", "directory listing " * 40)
    session.end()
    session.begin("next", depends_on=[])
    session.record("code", "live")
    removed = session.evict()
    assert removed["bulk"] or removed["episode"]
    assert any(t.text == "live" for t in session.turns)


def test_llm_query_quotes_ids_only(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    assert "insufficient" in session.llm_query("summarize the project")
    quoted = session.llm_query("what is this", ids=["README.md#L1-3"])
    assert "quoted" in quoted
    assert "OAuth" in quoted
    assert "invent" not in quoted.lower() or "no sub-LM" in quoted


def test_predict_from_model(tmp_path: Path):
    store = Store(_seed(tmp_path))
    row = store.predict("src/auth.py")
    assert "tests/test_login.py" in row["if_changed"]


def test_tradeoffs_compare_map_to_payload(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    stats = tradeoffs(session)
    assert stats["payload_tokens_if_stuffed"] >= 1
    assert stats["grep_ms"] < 500
    assert stats["load_store_ms"] < 500
    assert "map" in stats["note"].lower() or "CWL" in stats["note"]


def test_cli_repl_exec(tmp_path: Path, capsys):
    _seed(tmp_path)
    assert main(["repl", str(tmp_path), "--exec", "grep('OAuth')"]) == 0
    out = capsys.readouterr()
    assert "README.md#L1-3" in out.out


def test_cli_repl_requires_briefing(tmp_path: Path, capsys):
    assert main(["repl", str(tmp_path)]) == 2
    err = capsys.readouterr().err
    assert "graph first" in err


def test_cli_repl_latency(tmp_path: Path, capsys):
    _seed(tmp_path)
    assert main(["repl", str(tmp_path), "--latency", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert "root_window_tokens" in payload
    assert "grep_ms" in payload


def test_repl_state_persists_across_exec(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    session.execute("hits = grep('OAuth')")
    again = session.execute("hits[0]['id']")
    assert again["ok"]
    assert "README.md#L1-3" in again["stdout"]


def test_ingest_is_archived_not_in_window(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    bulky = "BRCA1 " * 4000
    info = session.ingest("MCP", bulky)
    assert info["window"] is False
    assert info["chars"] == len(bulky)
    dash = session.dashboard()
    assert dash["archived"] >= 1
    view = session.root_view()
    assert bulky not in view
    rec = session.recover(info["block"], n=40)
    assert rec["text"].startswith("BRCA1")
    assert rec["chars"] == len(bulky)


def test_vista_archive_is_lossless(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    session.execute("print('X' * 500)")
    bid = [b.id for b in session.vista.blocks if b.kind == "stdout"][-1]
    archived = session.archive(bid, "stdout dump")
    assert archived["stance"] == "ok"
    back = session.recover(bid, n=20)
    assert back["text"].startswith("X")
    assert back["checksum"] == archived["checksum"]


def test_rlm_query_depth_cap(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    session._depth = 1
    assert "depth>1" in session.rlm_query("Here is the chunk: OAuth login")


def test_final_var_binds_answer(tmp_path: Path):
    session = open_session(_seed(tmp_path))
    session.execute("answer = grep('OAuth')[0]['id']\nFINAL_VAR('answer')")
    assert session.final and "README.md" in session.final
