from extractum.pageindex import build_pageindex, search_pages


def test_pageindex_md_txt_image(mini_project):
    idx = build_pageindex(mini_project, persist=False)
    mods = {p["modality"] for p in idx["pages"]}
    assert "text" in mods
    assert "image" in mods or "code" in mods
    hits = search_pages(idx, "oauth")
    assert hits
    assert any(h["id"] for h in hits)
