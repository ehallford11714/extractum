from extractum.search import search_project


def test_search_finds_auth(mini_project):
    out = search_project(mini_project, "auth")
    assert out["hit_count"] >= 1
    paths = {h["path"] for h in out["hits"]}
    assert any("auth.py" in p or "README" in p for p in paths)
    assert out["structure"]["file_count"] >= 4
