import json

from extractum.research import research_domain


def test_lit_mocked_no_network(mini_project, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "0")

    def fake_fetch(url: str) -> str:
        if "openalex" in url:
            return json.dumps(
                {
                    "results": [
                        {
                            "id": "https://openalex.org/W1",
                            "display_name": "A Survey of OAuth",
                            "publication_year": 2020,
                            "primary_location": {
                                "landing_page_url": "https://example.org/oauth",
                                "source": {"display_name": "Surveys"},
                            },
                        }
                    ]
                }
            )
        if "crossref" in url:
            return json.dumps({"message": {"items": []}})
        return "<feed xmlns='http://www.w3.org/2005/Atom'></feed>"

    lit = research_domain("oauth authentication", root=mini_project, fetch=fake_fetch, persist=True)
    assert lit["records"]
    rec = lit["records"][0]
    assert rec["id"].startswith("lit:")
    assert rec["url"]
    assert (mini_project / ".extractum" / "lit").is_dir()
