from pathlib import Path

from extractum.filetypes import sniff
from extractum.pageindex import index_file
from extractum.paths import modality_of
from extractum.sequence import describe_record, parse_fasta, parse_header_tokens


FASTA = """>NM_007294.4 BRCA1 Homo sapiens breast cancer 1, CDS fragment
ATGGATTTATCTGCTCTTCGCGTTGAAGAAGTACAAAATGTCATTAATGCTATGCAGAAA
ATCTTAGAGTGTCCCATCTG
"""


def test_modality_treats_fasta_as_sequence():
    assert modality_of(Path("panel.fa")) == "sequence"
    assert modality_of(Path("genes.fasta")) == "sequence"
    assert modality_of(Path("prot.faa")) == "sequence"


def test_parse_measures_bases_and_keeps_the_header_as_a_label():
    recs = parse_fasta(FASTA)
    assert len(recs) == 1
    rec = recs[0]
    assert rec.accession == "NM_007294.4"
    assert rec.gene == "BRCA1"
    assert rec.alphabet == "DNA"
    assert len(rec.sequence) == 80
    assert rec.gc is not None
    text = describe_record(rec)
    assert "length=80" in text
    assert "a FASTA header is a label" in text
    assert "BLAST" in text


def test_header_tokens_do_not_invent_a_gene():
    acc, gene = parse_header_tokens(">seq1 unannotated fragment")
    assert gene == ""
    assert acc in {"", "seq1"}


def test_index_writes_one_page_per_record(tmp_path):
    path = tmp_path / "panel.fa"
    path.write_text(FASTA + ">NM_000546.6 TP53 fragment\nATGGAGGAGCCGCAGTCAGATCCTAGCGTCGAGCCCCCTCTGAGTCAGGAAACATTTTCA\n", encoding="utf-8")
    pages = index_file(tmp_path, path)
    assert len(pages) == 2
    assert all(p.modality == "sequence" for p in pages)
    assert pages[0].id.endswith("#L1-3")
    assert "BRCA1" in pages[0].heading
    assert pages[0].stance == "ok"
    assert "function was not" in pages[0].reason


def test_txt_that_is_fasta_is_typed_by_bytes(tmp_path):
    lying = tmp_path / "notes.txt"
    lying.write_text(FASTA, encoding="utf-8")
    ft = sniff(lying)
    assert ft.fmt == "fasta"
    assert ft.modality == "sequence"
    assert ft.mismatch is True
    pages = index_file(tmp_path, lying)
    assert pages[0].modality == "sequence"
    assert "NM_007294.4" in pages[0].text
