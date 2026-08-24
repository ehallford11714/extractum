import json

from extractum.peripheral import enrich_peripheral, extract_anchors, ground_hits


def test_anchors_come_from_fasta_headers_not_generic_words():
    pages = [
        {
            "id": "data/panel.fa#L1-3",
            "path": "data/panel.fa",
            "modality": "sequence",
            "heading": "BRCA1 NM_007294.4",
            "text": ">NM_007294.4 BRCA1 Homo sapiens\nlength=80 alphabet=DNA",
        },
        {
            "id": "README.md#L1-8",
            "path": "README.md",
            "modality": "text",
            "heading": "panel",
            "text": "A FASTA cancer gene panel with a mutation table.",
        },
    ]
    anchors = extract_anchors(pages, domain={"matched": ["fasta", "cancer", "brca1"], "type_path": ["research", "biology"]})
    terms = {a["term"].upper() for a in anchors}
    assert "BRCA1" in terms
    assert "NM_007294.4" in terms
    assert "FASTA" not in terms
    assert "CANCER" not in terms


def test_unrelated_hit_is_dropped():
    anchors = [{"term": "BRCA1", "kind": "gene", "page": "data/panel.fa#L1-3", "path": "data/panel.fa"}]
    hits = [
        {
            "id": "web:decoy",
            "title": "Photosystem II in green algae",
            "url": "https://example.org/algae",
            "snippet": "chlorophyll binding",
            "source": "decoy",
        },
        {
            "id": "web:wikipedia:BRCA1",
            "title": "BRCA1",
            "url": "https://en.wikipedia.org/wiki/BRCA1",
            "snippet": "BRCA1 is a tumor suppressor gene",
            "source": "wikipedia",
        },
    ]
    validations, related = ground_hits(hits, anchors)
    assert [v["id"] for v in validations] == ["web:wikipedia:BRCA1"]
    assert validations[0]["page"] == "data/panel.fa#L1-3"
    assert related == []


def test_disabled_web_is_insufficient(tmp_path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    pages = [
        {
            "id": "g.fa#L1-2",
            "path": "g.fa",
            "modality": "sequence",
            "heading": "BRCA1",
            "text": ">NM_007294.4 BRCA1\nATGC",
        }
    ]
    out = enrich_peripheral(pages, root=tmp_path, persist=False)
    assert out["stance"] == "insufficient"
    assert "web disabled" in out["reason"]
    assert out["validations"] == []


def test_empty_wikipedia_payload_is_not_a_hit(tmp_path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "0")
    pages = [
        {
            "id": "g.fa#L1-2",
            "path": "g.fa",
            "modality": "sequence",
            "heading": "BRCA1",
            "text": ">NM_007294.4 BRCA1\nATGCATGCAT",
        }
    ]

    def fake_fetch(url: str) -> str:
        return json.dumps({})

    out = enrich_peripheral(pages, root=tmp_path, fetch=fake_fetch, persist=False)
    assert out["validations"] == []
    assert not any("wikipedia.org/wiki/NM_" in str(v.get("url") or "") for v in out["records"])


def test_fixture_fetch_grounds_brca1(tmp_path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "0")
    pages = [
        {
            "id": "data/panel.fa#L1-3",
            "path": "data/panel.fa",
            "modality": "sequence",
            "heading": "BRCA1 NM_007294.4",
            "text": ">NM_007294.4 BRCA1 Homo sapiens breast cancer 1\nlength=80 alphabet=DNA",
        }
    ]

    def fake_fetch(url: str) -> str:
        if "wikipedia" in url and "BRCA1" in url:
            return json.dumps(
                {
                    "title": "BRCA1",
                    "extract": "BRCA1 is a tumor suppressor gene.",
                    "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/BRCA1"}},
                }
            )
        if "europepmc" in url:
            return json.dumps(
                {
                    "resultList": {
                        "result": [
                            {
                                "pmid": "7545954",
                                "doi": "10.1126/science.7545954",
                                "title": "A strong candidate for the breast and ovarian cancer susceptibility gene BRCA1",
                                "pubYear": "1994",
                                "journalTitle": "Science",
                            }
                        ]
                    }
                }
            )
        if "esearch" in url:
            return json.dumps({"esearchresult": {"idlist": ["1"]}})
        if "esummary" in url:
            return json.dumps(
                {
                    "result": {
                        "uids": ["1"],
                        "1": {
                            "title": "Homo sapiens BRCA1 DNA repair associated, mRNA",
                            "accessionversion": "NM_007294.4",
                            "slen": 7088,
                            "organism": "Homo sapiens",
                        },
                    }
                }
            )
        return json.dumps({})

    out = enrich_peripheral(
        pages,
        root=tmp_path,
        domain={"type_path": ["research", "biology", "cancer"], "matched": ["brca1"]},
        fetch=fake_fetch,
        persist=True,
    )
    assert out["stance"] == "external"
    terms = {v["term"] for v in out["validations"]}
    assert "BRCA1" in terms
    assert any(v["url"] for v in out["validations"])
    assert (tmp_path / ".extractum" / "peripheral" / "latest.json").is_file()
    assert all(v.get("degree") == 3 for v in out["validations"])
