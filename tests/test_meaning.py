from extractum.meaning import build_meaning, is_meta


def test_is_meta_drops_tool_talk():
    assert is_meta("Load the context map and start at ## this project")
    assert is_meta("A FASTA header is a label, not a BLAST hit")
    assert not is_meta("BRCA1 is a caretaker gene that repairs DNA")


def test_build_meaning_reads_science_not_self_talk():
    pages = [
        {
            "id": "README.md#L1-8",
            "path": "README.md",
            "modality": "text",
            "heading": "panel",
            "text": (
                "# Panel\n\n"
                "This folder is a two-gene hereditary cancer panel. "
                "BRCA1 is a caretaker gene that repairs DNA. "
                "Load the context map first.\n"
            ),
        },
        {
            "id": "data/panel.fa#L1-3",
            "path": "data/panel.fa",
            "modality": "sequence",
            "heading": "BRCA1 NM_007294.4",
            "text": (
                ">NM_007294.4 BRCA1 Homo sapiens breast cancer 1\n"
                "length=80 alphabet=DNA gc=0.375\nATGG\n"
            ),
        },
        {
            "id": "data/variants.csv#L1-3",
            "path": "data/variants.csv",
            "modality": "text",
            "heading": "variants",
            "text": (
                "gene,accession,hgvs_c,consequence,note\n"
                "BRCA1,NM_007294.4,c.68_69del,frameshift,teaching row\n"
            ),
        },
    ]
    peripheral = {
        "validations": [
            {
                "id": "web:wikipedia:BRCA1",
                "term": "BRCA1",
                "page": "data/panel.fa#L1-3",
                "title": "BRCA1",
                "url": "https://en.wikipedia.org/wiki/BRCA1",
                "snippet": (
                    "BRCA1 is a caretaker gene responsible for repairing DNA. "
                    "If BRCA1 is damaged by a mutation, damaged DNA is not repaired "
                    "properly, and this increases the risk for breast cancer."
                ),
            }
        ]
    }
    meaning = build_meaning(pages, model={}, peripheral=peripheral)
    overview = " ".join(r["text"] for r in meaning["overview"])
    assert "two-gene hereditary cancer panel" in overview
    assert "context map" not in overview.lower()
    semantics = " ".join(r["text"] for r in meaning["semantics"])
    assert "caretaker" in semantics
    assert "observed FASTA defline" in semantics
    elements = " ".join(r["text"] for r in meaning["elements"])
    assert "data/panel.fa#L1-3" in elements
    assert "NM_007294.4" in elements
    associations = " ".join(r["text"] for r in meaning["associations"])
    assert "FASTA record" in associations or "discussed by" in associations
    causal = " ".join(r["text"] for r in meaning["causal"])
    assert "→" in causal
    assert any(r.get("rel") == "may_cause" for r in meaning["causal"])
    assert any(r.get("stance") == "external" for r in meaning["causal"])
    entities = " ".join(r["text"] for r in meaning["entities"])
    assert "`BRCA1` gene" in entities
    assert "`NM_007294.4` transcript" in entities
    grain = " ".join(r["text"] for r in meaning["grain"])
    assert "length=80" in grain
    assert meaning["schema"]
    assert any("columns" in r["text"] for r in meaning["schema"])
    assert meaning["composition"]
    assert meaning["limits"]
    assert meaning["questions"]
    assert any("insufficient" in r["text"] for r in meaning["questions"])
