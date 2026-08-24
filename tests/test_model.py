"""Project model: imports, symbols, calls, tests, surface, salience, scaffold."""

from __future__ import annotations

from pathlib import Path

from extractum.deps import analyze_imports
from extractum.model import build_model
from extractum.morpheme import extract_morphemes
from extractum.pipeline import analyze_project
from extractum.surface import analyze_surface
from extractum.symbols import analyze_symbols


def _tree(tmp: Path) -> Path:
    pkg = tmp / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "b.py").write_text(
        '"""Subject module."""\n\ndef useful():\n    return str(1)\n',
        encoding="utf-8",
    )
    (pkg / "a.py").write_text(
        "from pkg import b\nfrom pkg.b import useful\n\ndef run():\n    return useful()\n",
        encoding="utf-8",
    )
    tests = tmp / "tests"
    tests.mkdir()
    (tests / "test_b.py").write_text(
        "from pkg import b\n\ndef test_useful():\n    assert b.useful() == '1'\n",
        encoding="utf-8",
    )
    (tmp / "pyproject.toml").write_text(
        "[project]\nname='demo'\nversion='0'\n"
        "dependencies=['requests']\n"
        "[project.scripts]\ndemo='pkg.a:run'\n",
        encoding="utf-8",
    )
    (tmp / "README.md").write_text("# Demo\n\nPublic API is useful().\n", encoding="utf-8")
    return tmp


def test_import_edge_is_one_way(tmp_path: Path):
    root = _tree(tmp_path)
    deps = analyze_imports(root)
    internals = [i for i in deps["imports"] if i["kind"] == "internal"]
    pairs = {(i["source"], i["target"]) for i in internals}
    assert ("pkg/a.py", "pkg/b.py") in pairs
    assert ("pkg/b.py", "pkg/a.py") not in pairs


def test_relative_and_optional_and_unresolved(tmp_path: Path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "b.py").write_text("x = 1\n", encoding="utf-8")
    (pkg / "a.py").write_text(
        "from . import b\n"
        "try:\n    import missing_optional\nexcept ImportError:\n    missing_optional = None\n"
        "import missing_mod\n",
        encoding="utf-8",
    )
    deps = analyze_imports(tmp_path)
    by_name = {(i["source"], i["name"]): i for i in deps["imports"]}
    rel = by_name[("pkg/a.py", "pkg.b")]
    assert rel["kind"] == "internal"
    assert rel["target"] == "pkg/b.py"
    opt = by_name[("pkg/a.py", "missing_optional")]
    assert opt["optional"] is True
    assert opt["rule"] == "import.optional"
    miss = by_name[("pkg/a.py", "missing_mod")]
    assert miss["kind"] in {"third_party", "unresolved"}
    assert miss["kind"] == "unresolved" or miss["target"] == ""
    # missing_mod is not a project file and not stdlib — third_party or unresolved
    assert miss["stance"] in {"ok", "insufficient"}


def test_unresolved_internal_tail(tmp_path: Path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "a.py").write_text("import pkg.nope\n", encoding="utf-8")
    deps = analyze_imports(tmp_path)
    row = next(i for i in deps["imports"] if i["name"] == "pkg.nope")
    assert row["kind"] == "unresolved"
    assert row["stance"] == "insufficient"
    assert "no matching file" in row["reason"]


def test_cycle_recorded(tmp_path: Path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "a.py").write_text("from pkg import b\n", encoding="utf-8")
    (pkg / "b.py").write_text("from pkg import a\n", encoding="utf-8")
    deps = analyze_imports(tmp_path)
    members = {frozenset(c["members"]) for c in deps["cycles"]}
    assert frozenset({"pkg/a.py", "pkg/b.py"}) in members


def test_symbol_not_language_token(tmp_path: Path):
    root = _tree(tmp_path)
    model = build_model(root, persist=False)
    names = {s["name"] for s in model["symbols"]}
    assert "useful" in names
    assert "run" in names
    pages = [
        {
            "id": "pkg/b.py#L1-4",
            "path": "pkg/b.py",
            "text": "def useful():\n    return str(1)\n",
            "heading": "def useful():",
            "modality": "code",
        }
    ]
    morphs = extract_morphemes(pages, symbols=model["symbols"])
    stems = {m.stem for m in morphs}
    assert "useful" in stems
    assert "str" not in stems
    assert "def" not in stems


def test_call_and_test_edges(tmp_path: Path):
    root = _tree(tmp_path)
    deps = analyze_imports(root)
    sym = analyze_symbols(root, deps["imports"])
    calls = [c for c in sym["calls"] if c["callee"] and "useful" in c["callee"]]
    assert calls
    subjects = {(t["source"], t["target"]) for t in sym["tests"]}
    assert ("tests/test_b.py", "pkg/b.py") in subjects


def test_console_script_entry(tmp_path: Path):
    root = _tree(tmp_path)
    model = build_model(root, persist=False)
    entries = model["surface"]["entries"]
    demo = next(e for e in entries if e["name"] == "demo")
    assert demo["path"] == "pkg/a.py"
    assert demo["symbol"].endswith(":run")


def test_map_pages_prefer_docstring_not_mid_function(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    root = _tree(tmp_path)
    result = analyze_project(root, research=False, use_codeevolve=False, write_md=False, visual=False)
    headings = [p.get("heading") for p in result["map"]["pages"]]
    joined = " ".join(str(h) for h in headings)
    assert "return str(1)" not in joined
    assert result["map"]["scaffold"]["hubs"] or result["model"]["modules"] >= 1


def test_self_cli_imports_pipeline():
    root = Path(__file__).resolve().parents[1]
    deps = analyze_imports(root)
    pairs = {(i["source"], i["target"]) for i in deps["imports"] if i["kind"] == "internal"}
    assert any(
        src.endswith("cli.py") and tgt.endswith("pipeline.py") for src, tgt in pairs
    )


def test_js_heuristic_import(tmp_path: Path):
    (tmp_path / "util.js").write_text("export function helper() { return 1 }\n", encoding="utf-8")
    (tmp_path / "app.js").write_text("import { helper } from './util.js'\n", encoding="utf-8")
    deps = analyze_imports(tmp_path)
    hit = next(i for i in deps["imports"] if i["source"] == "app.js")
    assert hit["kind"] == "internal"
    assert hit["target"] == "util.js"
    assert hit["parser"] == "heuristic"


def test_scaffold_predicts_blast_radius(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    root = _tree(tmp_path)
    result = analyze_project(root, research=False, use_codeevolve=False, write_md=True, visual=False)
    pack = result["map"]["pack_md"]
    assert "context map" in pack
    assert "## predict" in pack
    assert "Do not start from RAG or PageIndex" in pack
    g = result["graph"]
    rels = {e["rel"] for e in g["edges"]}
    assert "imports" in rels
    assert "defines" in rels
    md = (root / ".extractum" / "context.md").read_text(encoding="utf-8")
    assert "symbol:<path>:<qualname>" in md
    assert result["model"]["imports_internal"] >= 1


def test_declared_vs_imported(tmp_path: Path):
    root = _tree(tmp_path)
    (root / "pkg" / "a.py").write_text(
        (root / "pkg" / "a.py").read_text(encoding="utf-8") + "import requests\n",
        encoding="utf-8",
    )
    deps = analyze_imports(root)
    surface = analyze_surface(root, deps["imports"], [])
    assert "requests" in surface["imported_third_party"]
    assert "requests" in surface["declared"]
