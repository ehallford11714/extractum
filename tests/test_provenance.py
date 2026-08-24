"""Provenance degrees, the second pass, and morpheme explanations."""

from __future__ import annotations

from extractum.enrich import collect_references, describe_asset, second_pass
from extractum.morpheme import extract_morphemes
from extractum.pipeline import analyze_project
from extractum.provenance import (
    ATTRIBUTED,
    DERIVED,
    INSUFFICIENT,
    OBSERVED,
    annotate_morphemes,
    degree_histogram,
    describe,
)


def _page(pid, path, text, *, modality="text", stance="ok", heading="", source=""):
    return {
        "id": pid,
        "path": path,
        "text": text,
        "modality": modality,
        "stance": stance,
        "heading": heading,
        "source": source,
    }


def test_degree_reports_closest_evidence_and_keeps_weaker_rules():
    prov = describe(["filename.stem", "ident.declaration"], ["a.py#p1", "b.py#p1"])
    assert prov.degree == DERIVED
    assert prov.label == "derived"
    assert set(prov.rules) == {"filename.stem", "ident.declaration"}
    assert prov.corroboration == 2
    assert "corroborated across 2 independent files" in prov.explanation


def test_external_sits_further_than_observed():
    observed = describe(["visual.decode"], ["clip.mp4#visual"])
    external = describe(["visual.prior"], ["clip.mp4#visual"])
    assert observed.degree == OBSERVED
    assert external.degree > observed.degree
    assert "assumption" in external.explanation.lower()


def test_corroboration_counts_files_not_repeats():
    prov = describe(["heading.text"], ["a.md#p1", "a.md#p2", "a.md#p3"])
    assert prov.corroboration == 1
    assert "single source" in prov.explanation


def test_no_sources_is_insufficient_not_a_low_degree():
    prov = describe(["heading.text"], [])
    assert prov.degree is None
    assert prov.label == INSUFFICIENT
    assert prov.stance == INSUFFICIENT
    assert "insufficient" in prov.explanation


def test_morpheme_whose_every_source_is_unresolved_is_insufficient():
    pages = [_page("img.png#p1", "img.png", "img", modality="image", stance=INSUFFICIENT)]
    morphemes = [
        {"id": "m1", "stem": "img", "kind": "filename", "sources": ["img.png#p1"], "rules": ["filename.stem"]}
    ]
    out = annotate_morphemes(morphemes, pages)
    assert out[0]["stance"] == INSUFFICIENT
    assert out[0]["degree"] is None
    assert "unresolved" in out[0]["explanation"]


def test_frequency_alone_does_not_promote_a_morpheme():
    pages = [
        _page(f"img{i}.png#p1", f"img{i}.png", "x", modality="image", stance=INSUFFICIENT)
        for i in range(5)
    ]
    morphemes = [
        {
            "id": "m1",
            "stem": "img",
            "kind": "filename",
            "weight": 99.0,
            "sources": [p["id"] for p in pages],
            "rules": ["filename.stem"],
        }
    ]
    assert annotate_morphemes(morphemes, pages)[0]["stance"] == INSUFFICIENT


def test_filename_morpheme_carries_its_caveat():
    pages = [_page("a.md#p1", "a.md", "hello world")]
    morphemes = [
        {"id": "m1", "stem": "notes", "kind": "filename", "sources": ["a.md#p1"], "rules": ["filename.stem"]}
    ]
    explanation = annotate_morphemes(morphemes, pages)[0]["explanation"]
    assert "not a description of content" in explanation


def test_extract_records_the_rule_that_fired():
    pages = [
        _page("m.py#p1", "m.py", "def retrieve(query):\n    return 1\n", modality="code", heading="m"),
        _page("d.md#p1", "d.md", "# Retrieval\n\nThe Context Graph holds pages.\n", heading="Retrieval"),
    ]
    by_kind = {(m.kind, m.stem): m for m in extract_morphemes(pages)}
    ident = next(m for (k, _), m in by_kind.items() if k == "ident")
    assert "ident.declaration" in ident.rules or "ident.module" in ident.rules
    heading = next(m for (k, _), m in by_kind.items() if k == "heading")
    assert "heading.text" in heading.rules


# --- second pass -----------------------------------------------------------


def test_alt_text_resolves_an_image_the_first_pass_could_not_read():
    pages = [
        _page(
            "docs/guide.md#p1",
            "docs/guide.md",
            "See ![the deployment topology diagram](../assets/topo.png) for detail.",
        ),
        _page("assets/topo.png#p1", "assets/topo.png", "topo.png\n[insufficient: no caption]",
              modality="image", stance=INSUFFICIENT),
    ]
    report = second_pass(pages)

    img = pages[1]
    assert img["stance"] == "ok"
    assert img["text"] == "the deployment topology diagram"
    assert img["source"] == "reference:docs/guide.md#p1"
    assert img["enrichment"]["resolved"] is True
    assert img["enrichment"]["degree"] == ATTRIBUTED
    assert report["resolved_count"] == 1


def test_resolved_image_is_attributed_not_observed():
    pages = [
        _page("r.md#p1", "r.md", "![a red bicycle](bike.png)"),
        _page("bike.png#p1", "bike.png", "bike.png", modality="image", stance=INSUFFICIENT),
    ]
    second_pass(pages)
    assert pages[1]["provenance"]["label"] == "attributed"
    assert "the pixels were not read" in pages[1]["provenance"]["explanation"]


def test_alt_text_beats_a_passing_mention():
    pages = [
        _page("a.md#p1", "a.md", "We store chart.png in assets."),
        _page("b.md#p1", "b.md", "![quarterly revenue chart](chart.png)"),
        _page("chart.png#p1", "chart.png", "chart.png", modality="image", stance=INSUFFICIENT),
    ]
    second_pass(pages)
    assert pages[2]["text"] == "quarterly revenue chart"


def test_unresolved_asset_keeps_stance_and_gains_a_reason():
    pages = [
        _page("readme.md#p1", "readme.md", "Nothing relevant here."),
        _page("x.png#p1", "x.png", "x.png", modality="image", stance=INSUFFICIENT),
    ]
    report = second_pass(pages)
    assert pages[1]["stance"] == INSUFFICIENT
    assert pages[1]["enrichment"]["resolved"] is False
    assert "no vision model ran" in pages[1]["enrichment"]["reason"]
    assert report["unresolved_count"] == 1


def test_second_pass_never_invents_from_the_filename_alone():
    pages = [_page("sunset_beach.png#p1", "sunset_beach.png", "sunset_beach.png",
                   modality="image", stance=INSUFFICIENT)]
    second_pass(pages)
    assert pages[0]["stance"] == INSUFFICIENT
    assert "sunset" not in str(pages[0].get("text") or "").lower() or pages[0]["text"] == "sunset_beach.png"


def test_asset_does_not_describe_itself():
    """A page must not be resolved by a reference living on that same page."""
    pages = [
        _page("self.md#p1", "self.md", "![self](self.md)", modality="image", stance=INSUFFICIENT),
    ]
    second_pass(pages)
    assert pages[0]["stance"] == INSUFFICIENT


def test_html_img_alt_is_seen():
    pages = [
        _page("p.md#p1", "p.md", '<img src="ui/panel.png" alt="the settings panel">'),
        _page("ui/panel.png#p1", "ui/panel.png", "panel.png", modality="image", stance=INSUFFICIENT),
    ]
    second_pass(pages)
    assert pages[1]["text"] == "the settings panel"


def test_reference_collection_ignores_binary_pages():
    pages = [
        _page("a.md#p1", "a.md", "![x](y.png)"),
        _page("y.png#p1", "y.png", "![not a real reference](z.png)", modality="image"),
    ]
    refs = collect_references(pages)
    assert all(r["source"] == "a.md#p1" for r in refs)


def test_describe_asset_matches_relative_paths():
    refs = [{"target": "../assets/a.png", "text": "a diagram", "form": "alt", "source": "d.md#p1"}]
    assert describe_asset("assets/a.png", refs)["text"] == "a diagram"


def test_visual_world_gets_a_reason_it_can_act_on():
    worlds = [
        {
            "path": "clip.mp4",
            "stance": INSUFFICIENT,
            "backend": "extractum-cv2",
            "observation": {"frames": 12, "camera": {"inlier_ratio": 0.1, "tracks": 40}, "objects": []},
        }
    ]
    second_pass([], visual_worlds=worlds)
    assert "background agreement was 0.1" in worlds[0]["reason"]


def test_single_frame_reason_is_specific():
    worlds = [{"path": "a.png", "stance": INSUFFICIENT, "backend": "extractum-cv2",
               "observation": {"frames": 1, "camera": {}, "objects": []}}]
    second_pass([], visual_worlds=worlds)
    assert "single frame" in worlds[0]["reason"]


def test_missing_backend_reason_points_at_the_install():
    worlds = [{"path": "a.mp4", "stance": INSUFFICIENT, "backend": "none", "observation": {}}]
    second_pass([], visual_worlds=worlds)
    assert "extractum[video]" in worlds[0]["reason"]


# --- end to end ------------------------------------------------------------


def test_pipeline_reports_degrees_and_resolves_via_readme(tmp_path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    (tmp_path / "README.md").write_text(
        "# Atlas\n\n![the ingestion pipeline diagram](assets/flow.png)\n",
        encoding="utf-8",
    )
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "flow.png").write_bytes(
        bytes.fromhex(
            "89504e470d0a1a0a0000000d494844520000000100000001080600000"
            "01f15c4890000000a49444154789c6360000002000100" "05fe02fe"
            "0000000049454e44ae426082"
        )
    )

    result = analyze_project(tmp_path, research=False, use_codeevolve=False, visual=False)

    assert result["enrichment"]["resolved_count"] == 1
    assert result["enrichment"]["resolved"][0]["path"] == "assets/flow.png"
    assert result["provenance"]["degrees"]

    page = next(n for n in result["graph"]["nodes"] if n["id"] == "page:assets/flow.png#p1")
    assert page["stance"] == "ok"
    assert page["meta"]["enrichment"]["resolved"] is True

    morph = next(n for n in result["graph"]["nodes"] if n["kind"] == "morpheme")
    assert morph["meta"]["explanation"]
    assert morph["meta"]["degree"] is not None or morph["stance"] == INSUFFICIENT

    assert "## provenance" in result["map"]["pack_md"]
    assert "degree = steps from the asset" in result["map"]["pack_md"]


def test_no_enrich_leaves_the_gap_open(tmp_path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    (tmp_path / "README.md").write_text("![a diagram](d.png)\n", encoding="utf-8")
    (tmp_path / "d.png").write_bytes(b"\x89PNG\r\n\x1a\n")

    result = analyze_project(
        tmp_path, research=False, use_codeevolve=False, visual=False, enrich=False
    )
    assert result["enrichment"]["skipped"] is True
    assert result["enrichment"]["resolved_count"] == 0


def test_degree_histogram_counts_every_morpheme():
    morphemes = annotate_morphemes(
        [
            {"id": "a", "stem": "x", "kind": "ident", "sources": ["a.py#p1"], "rules": ["ident.declaration"]},
            {"id": "b", "stem": "y", "kind": "caption", "sources": ["b.png#p1"], "rules": ["caption.vision"]},
            {"id": "c", "stem": "z", "kind": "label", "sources": [], "rules": ["label.text"]},
        ],
        [],
    )
    hist = degree_histogram(morphemes)
    assert sum(hist.values()) == 3
    assert hist["derived"] == 1
    assert hist["attributed"] == 1
    assert hist[INSUFFICIENT] == 1
