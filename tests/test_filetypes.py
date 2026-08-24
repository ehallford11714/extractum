"""Scanning every file type: identification, honest reading, coverage."""

from __future__ import annotations

import json
import zipfile

from extractum.filetypes import archive_listing, describe, notebook_text, office_text, sniff
from extractum.pageindex import build_pageindex, index_file
from extractum.paths import looks_binary, modality_of, scan_tree
from extractum.pipeline import analyze_project

PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000a49444154789c636000000200010005fe02fe0000000049454e44ae426082"
)


def test_modality_covers_formats_that_used_to_fall_through():
    from pathlib import Path

    assert modality_of(Path("a.ipynb")) == "notebook"
    assert modality_of(Path("a.docx")) == "office"
    assert modality_of(Path("a.zip")) == "archive"
    assert modality_of(Path("a.parquet")) == "data"
    assert modality_of(Path("a.woff2")) == "font"
    assert modality_of(Path("a.so")) == "binary"
    assert modality_of(Path("a.safetensors")) == "model"
    assert modality_of(Path("a.mp3")) == "audio"
    assert modality_of(Path("a.fa")) == "sequence"
    assert modality_of(Path("a.fasta")) == "sequence"
    assert modality_of(Path(".gitignore")) == "text"
    assert modality_of(Path("Jenkinsfile")) == "text"


def test_binary_detection_needs_more_than_a_null_byte():
    assert looks_binary(b"\x00") is True
    assert looks_binary(bytes(range(0, 32)) * 40) is True
    assert looks_binary(b"plain ascii text, nothing unusual here") is False
    assert looks_binary(b"") is False


def test_bytes_beat_the_extension(tmp_path):
    lying = tmp_path / "notes.txt"
    lying.write_bytes(PNG)
    ft = sniff(lying)
    assert ft.fmt == "png"
    assert ft.source == "magic"
    assert ft.modality == "image"
    assert ft.mismatch is True


def test_extensionless_file_is_typed_by_content(tmp_path):
    p = tmp_path / "blob"
    p.write_bytes(b"\x7fELF\x02\x01\x01" + b"\x00" * 64)
    ft = sniff(p)
    assert ft.fmt == "elf"
    assert ft.modality == "binary"


def test_zip_flavor_reads_the_container(tmp_path):
    docx = tmp_path / "report.docx"
    with zipfile.ZipFile(docx, "w") as zf:
        zf.writestr("word/document.xml", "<w:t>quarterly summary</w:t>")
    ft = sniff(docx)
    assert ft.fmt == "docx"
    assert ft.modality == "office"


def test_office_and_zip_are_not_called_a_mismatch(tmp_path):
    z = tmp_path / "bundle.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("a.txt", "hi")
    assert sniff(z).mismatch is False


def test_empty_file_is_stated_not_guessed(tmp_path):
    p = tmp_path / "empty.log"
    p.write_text("", encoding="utf-8")
    assert sniff(p).fmt == "empty"
    page = index_file(tmp_path, p)[0]
    assert page.stance == "insufficient"
    assert "empty" in page.text


# --- readers ---------------------------------------------------------------


def test_notebook_yields_its_cells(tmp_path):
    nb = tmp_path / "study.ipynb"
    nb.write_text(
        json.dumps(
            {
                "cells": [
                    {"cell_type": "markdown", "source": ["# Findings\n", "Signal is periodic.\n"]},
                    {"cell_type": "code", "source": "import numpy as np\n"},
                    {"cell_type": "code", "source": ""},
                ]
            }
        ),
        encoding="utf-8",
    )
    text = notebook_text(nb)
    assert "Findings" in text
    assert "import numpy" in text

    pages = index_file(tmp_path, nb)
    assert pages[0].modality == "notebook"
    assert "Findings" in " ".join(p.text for p in pages)


def test_corrupt_notebook_does_not_crash_the_scan(tmp_path):
    nb = tmp_path / "broken.ipynb"
    nb.write_text("{not json", encoding="utf-8")
    assert notebook_text(nb) == ""
    assert index_file(tmp_path, nb)


def test_docx_text_is_extracted_without_a_dependency(tmp_path):
    docx = tmp_path / "spec.docx"
    with zipfile.ZipFile(docx, "w") as zf:
        zf.writestr(
            "word/document.xml",
            "<w:document><w:body><w:p><w:t>Retention policy</w:t>"
            "<w:t>is ninety days</w:t></w:p></w:body></w:document>",
        )
    assert "Retention policy" in office_text(docx, "docx")
    pages = index_file(tmp_path, docx)
    assert pages[0].modality == "office"
    assert "ninety days" in pages[0].text


def test_pptx_reads_every_slide(tmp_path):
    pptx = tmp_path / "deck.pptx"
    with zipfile.ZipFile(pptx, "w") as zf:
        zf.writestr("ppt/presentation.xml", "<p:presentation/>")
        zf.writestr("ppt/slides/slide1.xml", "<a:t>Roadmap</a:t>")
        zf.writestr("ppt/slides/slide2.xml", "<a:t>Hiring plan</a:t>")
    text = office_text(pptx, "pptx")
    assert "Roadmap" in text and "Hiring plan" in text


def test_office_with_no_readable_part_stays_insufficient(tmp_path):
    docx = tmp_path / "odd.docx"
    with zipfile.ZipFile(docx, "w") as zf:
        zf.writestr("word/document.xml", "<w:document/>")
    page = index_file(tmp_path, docx)[0]
    assert page.stance == "insufficient"


def test_archive_lists_members_without_extracting(tmp_path):
    z = tmp_path / "bundle.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("src/main.py", "print(1)")
        zf.writestr("docs/readme.md", "# hi")
    assert set(archive_listing(z)) == {"src/main.py", "docs/readme.md"}
    page = index_file(tmp_path, z)[0]
    assert page.stance == "insufficient"
    assert "main.py" in page.text
    assert "2 member(s)" in page.text


# --- honesty ---------------------------------------------------------------


def test_opaque_file_is_not_indexed_as_its_filename(tmp_path):
    p = tmp_path / "sunset_beach_2019.bin"
    p.write_bytes(b"\x00\x01\x02\x03" * 400)
    page = index_file(tmp_path, p)[0]

    assert page.stance == "insufficient"
    assert "carries no text to read" in page.text
    # The name may appear as the file's label, but never as a reading of it.
    assert "[insufficient:" in page.text


def test_description_states_what_was_measured(tmp_path):
    p = tmp_path / "model.safetensors"
    p.write_bytes(b"\x00" * 5000)
    text = describe(p, sniff(p))
    assert "4.9KB" in text or "5.0KB" in text
    assert "insufficient" in text


def test_mismatch_is_reported_to_the_reader(tmp_path):
    p = tmp_path / "config.json"
    p.write_bytes(PNG)
    text = describe(p, sniff(p))
    assert "extension says .json, bytes say png" in text


# --- whole-tree scan -------------------------------------------------------


def test_scan_reports_truncation_instead_of_hiding_it(tmp_path):
    for i in range(12):
        (tmp_path / f"f{i}.txt").write_text("x", encoding="utf-8")

    full = scan_tree(tmp_path)
    assert full.truncated is False
    assert len(full.files) == 12

    clipped = scan_tree(tmp_path, max_files=5)
    assert clipped.truncated is True
    assert len(clipped.files) == 5
    assert clipped.total_seen == 12


def test_pageindex_counts_every_modality(tmp_path):
    (tmp_path / "a.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (tmp_path / "b.md").write_text("# Title\n", encoding="utf-8")
    (tmp_path / "c.png").write_bytes(PNG)
    (tmp_path / "d.bin").write_bytes(b"\x00\xff" * 300)
    with zipfile.ZipFile(tmp_path / "e.zip", "w") as zf:
        zf.writestr("x.txt", "hi")

    index = build_pageindex(tmp_path, persist=False)
    assert index["truncated"] is False
    assert index["file_count"] == 5
    mods = index["modalities"]
    assert {"code", "text", "image", "binary", "archive"} <= set(mods)


def test_unreadable_file_does_not_blank_the_scan(tmp_path, monkeypatch):
    (tmp_path / "good.md").write_text("# fine\n", encoding="utf-8")
    (tmp_path / "bad.xyz").write_bytes(b"\x00\x01")

    import extractum.pageindex as pageindex

    real = pageindex.index_file

    def explode(root, path):
        if path.name == "bad.xyz":
            raise OSError("device not ready")
        return real(root, path)

    monkeypatch.setattr(pageindex, "index_file", explode)
    index = pageindex.build_pageindex(tmp_path, persist=False)

    assert any(p["path"] == "good.md" for p in index["pages"])
    assert "bad.xyz" in index["unreadable"]


def test_coverage_accounts_for_files_it_could_not_read(tmp_path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    (tmp_path / "README.md").write_text("# Corpus\n\nMixed media bundle.\n", encoding="utf-8")
    (tmp_path / "weights.safetensors").write_bytes(b"\x00" * 2048)
    (tmp_path / "sheet.parquet").write_bytes(b"PAR1" + b"\x00" * 400)
    (tmp_path / "clip.mp3").write_bytes(b"ID3" + b"\x00" * 400)

    result = analyze_project(tmp_path, research=False, use_codeevolve=False, visual=False)

    cov = result["coverage"]
    assert cov["files_indexed"] == 4
    assert cov["truncated"] is False
    assert cov["opaque"] == 3
    assert cov["readable"] == 1
    assert {"model", "data", "audio"} <= set(cov["modalities"])
    assert cov["modalities"]["model"]["opaque"] == 1

    assert "## coverage" in result["map"]["pack_md"]
    assert "opaque" in result["map"]["pack_md"]

    kinds = result["graph"]["kinds"]
    assert {"model", "dataset", "audio"} <= set(kinds)


def test_truncated_scan_says_so_in_the_map(tmp_path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    for i in range(10):
        (tmp_path / f"n{i}.md").write_text(f"# Note {i}\n", encoding="utf-8")

    result = analyze_project(
        tmp_path, research=False, use_codeevolve=False, visual=False, max_files=4
    )
    assert result["coverage"]["truncated"] is True
    assert "TRUNCATED" in result["map"]["pack_md"]


def test_unresolved_reason_names_the_format_not_a_generic_apology(tmp_path, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    (tmp_path / "README.md").write_text("# Bundle\n", encoding="utf-8")
    (tmp_path / "clip.mp3").write_bytes(b"ID3" + b"\x00" * 400)
    (tmp_path / "empty.log").write_text("", encoding="utf-8")

    result = analyze_project(tmp_path, research=False, use_codeevolve=False, visual=False)
    reasons = {row["path"]: row["reason"] for row in result["enrichment"]["unresolved"]}

    assert reasons["clip.mp3"] == "mp3 carries no text to read and nothing in the project describes it"
    assert reasons["empty.log"] == "the file is empty"


def test_opaque_file_can_still_be_resolved_by_project_prose(tmp_path, monkeypatch):
    """The second pass and the file scanner have to meet correctly."""
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    (tmp_path / "README.md").write_text(
        "# Bundle\n\nThe [trained sentiment classifier](model.safetensors) ships here.\n",
        encoding="utf-8",
    )
    (tmp_path / "model.safetensors").write_bytes(b"\x00" * 1024)

    result = analyze_project(tmp_path, research=False, use_codeevolve=False, visual=False)

    assert result["enrichment"]["resolved_count"] == 1
    page = next(n for n in result["graph"]["nodes"] if n["id"] == "page:model.safetensors#p1")
    assert page["stance"] == "ok"
    assert page["meta"]["provenance"]["label"] == "attributed"
