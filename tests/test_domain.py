from extractum.domain import classify_domain
from extractum.pageindex import build_pageindex
from extractum.rag import build_rag
from extractum.search import structure_index


def test_domain_from_readme(mini_project):
    pages = build_pageindex(mini_project, persist=False)["pages"]
    morph = build_rag(mini_project, pages=pages)["morphemes"]
    guess = classify_domain(
        structure=structure_index(mini_project),
        pages=pages,
        morphemes=morph,
        readme=(mini_project / "README.md").read_text(encoding="utf-8"),
        root=mini_project,
        persist=False,
    )
    d = guess.to_dict()
    assert d["type_path"]
    assert d["label"]
    assert d["stance"] in {"ok", "insufficient"}
