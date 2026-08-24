import importlib.util
from pathlib import Path

import pytest

from extractum.pipeline import analyze_project

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def _run(name: str, **kwargs):
    return analyze_project(
        EXAMPLES / name,
        research=False,
        use_codeevolve=False,
        write_md=False,
        visual=kwargs.pop("visual", False),
        **kwargs,
    )


def test_auth_service_predicts_the_token_hub(monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    result = _run("auth-service")
    pack = result["map"]["pack_md"]
    assert "## this project" in pack
    assert "Session tokens" in pack or "login toolkit" in pack
    assert "src/authpkg/tokens.py" in pack
    assert "## entities" in pack
    assert "## composition" in pack
    assert "## limits" in pack
    assert "## questions" in pack
    assert "## predict" in pack
    assert "authpkg.cli:main" in pack
    tests = result["map"]["scaffold"]["tests"]
    targets = {t.get("target") for t in tests}
    assert "src/authpkg/login.py" in targets


def test_sales_dataset_reads_csv_and_attributes_parquet(monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    result = _run("sales-dataset", visual=True)
    pages = " ".join(p.get("id") or "" for p in result["map"]["pages"])
    assert "data/orders.csv" in pages
    assert "data/returns.csv" in pages
    resolved = {r.get("path") for r in result["enrichment"]["resolved"]}
    assert "data/orders.parquet" in resolved
    assert "assets/warehouse-floor.png" in resolved
    pack = result["map"]["pack_md"]
    assert "## this project" in pack
    assert "Regional orders" in pack or "orders.csv" in pack
    assert "## schema" in pack
    assert "order_id" in pack
    assert "## composition" in pack
    assert "## limits" in pack
    assert "## questions" in pack
    assert "## visual (physics + objects)" in pack
    visual = EXAMPLES / "sales-dataset" / ".extractum" / "visual" / "assets_warehouse-floor.png"
    assert (visual / "context_map.md").is_file()
    assert "## scene" in (visual / "context_map.md").read_text(encoding="utf-8")


def test_lab_bench_stills_get_a_visual_scaffold(monkeypatch):
    pytest.importorskip("cv2")
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    result = _run("lab-bench", visual=True)
    paths = {v.get("path") for v in result["map"]["visual"]}
    assert "assets/lab-bench.png" in paths
    assert "assets/drop-still.png" in paths
    bench = (
        EXAMPLES
        / "lab-bench"
        / ".extractum"
        / "visual"
        / "assets_lab-bench.png"
        / "context_map.md"
    )
    text = bench.read_text(encoding="utf-8")
    assert "# extractum visual scaffold" in text
    assert "## surroundings" in text
    assert "motion: insufficient" in text


def test_mixed_atlas_covers_csv_archive_and_npy(monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    result = _run("mixed-atlas")
    mods = result["map"]["coverage"]["modalities"]
    assert "code" in mods and "text" in mods
    pack = result["map"]["pack_md"]
    assert "data/metrics.csv" in pack
    resolved = {r.get("path") for r in result["enrichment"]["resolved"]}
    assert "artifacts/release.zip" in resolved
    assert "data/metrics.npy" in resolved


def _brca_fetch():
    path = EXAMPLES / "fixtures" / "brca-panel" / "fetch.py"
    spec = importlib.util.spec_from_file_location("brca_web_fetch", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod.fixture_fetch


def test_brca_panel_fasta_and_grounded_peripheral(monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    result = analyze_project(
        EXAMPLES / "brca-panel",
        research=True,
        use_codeevolve=False,
        write_md=False,
        visual=False,
        fetch=_brca_fetch(),
    )
    pack = result["map"]["pack_md"]
    assert "## this project" in pack
    assert "two-gene" in pack and "BRCA1" in pack
    assert "Extractum turns FASTA" not in pack
    assert "## entities" in pack
    assert "## semantics" in pack
    assert "## roles" in pack
    assert "## grain" in pack
    assert "## schema" in pack
    assert "## composition" in pack
    assert "## mechanism" in pack or "## causal" in pack
    assert "## limits" in pack
    assert "## questions" in pack
    assert "caretaker" in pack or "tumor suppressor" in pack or "repairs DNA" in pack
    assert "## elements" in pack
    assert "data/variants.csv" in pack
    assert "## associations" in pack
    assert "## causal" in pack
    assert "same name, not proven same molecule" in pack or "length=80" in pack
    assert "→" in pack
    assert "## sequences" in pack
    assert "data/panel.fa" in pack
    assert "NM_007294.4" in pack
    assert "NM_000546.6" in pack
    assert "## architecture" not in pack
    assert "## claims" not in pack
    assert "## peripheral (external, grounded)" in pack
    assert "tumor suppressor" in pack or "DNA repair" in pack or "caretaker" in pack
    assert "https://en.wikipedia.org/wiki/BRCA1" in pack
    assert "degree=3" in pack
    assert "not prove sequence identity" in pack
    seq_pages = [p for p in result["map"]["pages"] if "panel.fa" in str(p.get("id") or "")]
    assert seq_pages
    assert "sequence" in result["map"]["coverage"]["modalities"]
    domain = "/".join(result["domain"].get("type_path") or [])
    assert "biology" in domain or "cancer" in domain or "sequence" in domain
    meaning = result["map"].get("meaning") or {}
    assert meaning.get("overview")
    assert meaning.get("semantics")
    assert meaning.get("causal")
    web_ids = [n["id"] for n in result["graph"]["nodes"] if n["kind"] == "web"]
    assert web_ids
    file_ids = {n["id"] for n in result["graph"]["nodes"] if n["kind"] in {"file", "sequence"}}
    allowed = {
        "validates_term",
        "informed_by",
        "associated_with",
        "may_cause",
        "describes",
        "prevents",
        "part_of",
        "has_role",
        "alias_of",
        "grain_of",
        "schema_of",
        "mechanism",
    }
    for e in result["graph"]["edges"]:
        if e["source"] in web_ids:
            assert e["rel"] in allowed
            assert e["rel"] != "contains"
            if e["rel"] == "validates_term":
                assert e["target"] not in file_ids
