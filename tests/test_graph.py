from extractum.context_map import build_context_map
from extractum.graph import construct_graph
from extractum.markdown import render_context_md
from extractum.pageindex import build_pageindex
from extractum.pipeline import analyze_project
from extractum.rag import build_rag
from extractum.viz import render_graph_html


def test_graph_has_image_text_page_nodes(mini_project, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    pages = build_pageindex(mini_project, persist=False)["pages"]
    morph = build_rag(mini_project, pages=pages)["morphemes"]
    g = construct_graph(mini_project, pages=pages, morphemes=morph, use_codeevolve=False, persist=False)
    kinds = set(g["kinds"])
    assert "page" in kinds
    assert "image" in kinds or "text" in kinds
    md = render_context_md(g, root=mini_project)
    assert "project:root" in md
    assert "contains" in md or "neighbors" in md
    html = render_graph_html(g, title="mini")
    assert "project:root" in html
    assert 'id="zoomIn"' in html
    assert "viewBox" in html


def test_map_under_budget_cites_ids(mini_project, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    result = analyze_project(
        mini_project,
        research=False,
        use_codeevolve=False,
        write_viz=True,
        budget=6000,
        captioner=lambda p: {
            "caption": "a simple logo mark",
            "source": "mock:vision",
            "confidence": 0.8,
            "stance": "ok",
            "labels": ["logo"],
        },
    )
    cmap = result["map"]
    assert cmap["chars"] <= 6000
    assert cmap["evidence"]
    assert "## this project" in cmap["pack_md"]
    assert "purpose: enrich this project" in cmap["pack_md"]
    assert cmap.get("briefing")
    g = result["graph"]
    lit_ids = [n["id"] for n in g["nodes"] if n["kind"] == "lit"]
    file_ids = {n["id"] for n in g["nodes"] if n["kind"] in {"file", "image", "text"}}
    for lid in lit_ids:
        for e in g["edges"]:
            if e["source"] == lid:
                assert e["target"] not in file_ids or e["rel"] not in {"contains"}
    md = (mini_project / ".extractum" / "context.md").read_text(encoding="utf-8")
    # The net has to teach its own format: an agent that loads only this file
    # still needs the id grammar and the misreadings it invites.
    assert "## How to read this" in md
    assert "page:<path>#L<a>-<b>" in md
    assert "corroboration is a floor" in md
    html = (mini_project / ".extractum" / "graph.html").read_text(encoding="utf-8")
    assert "zoomIn" in html
    visual_map = mini_project / ".extractum" / "visual" / "assets_logo.png" / "context_map.md"
    assert visual_map.is_file()
    visual_md = visual_map.read_text(encoding="utf-8")
    assert "# extractum visual scaffold" in visual_md
    assert "## scene" in visual_md
    assert "## surroundings" in visual_md
    assert (mini_project / ".extractum" / "visual" / "assets_logo.png" / "context.md").is_file()
    assert "a simple logo mark" in visual_md
