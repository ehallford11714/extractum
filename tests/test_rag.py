from extractum.pageindex import build_pageindex
from extractum.rag import retrieve


def test_morpheme_rag_retrieves(mini_project):
    pages = build_pageindex(mini_project, persist=False)["pages"]
    out = retrieve(mini_project, "authentication oauth", pages=pages)
    assert out["morphemes"] or out["pages"]
    stems = {m.get("stem") for m in out["morphemes"]}
    blob = " ".join(stems) + " " + " ".join(str(p.get("text") or "") for p in out["pages"])
    assert "auth" in blob.lower() or "oauth" in blob.lower() or "login" in blob.lower()
