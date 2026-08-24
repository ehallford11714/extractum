"""Project meaning: overview, semantics, elements, associations, attributed causes.

The map was quoting Extractum's own instructions. This module reads the
project's prose, tables, FASTA headers, and grounded peripheral extracts,
and keeps only statements that are about the subject — not about the tool.
"""

from __future__ import annotations

import csv
import io
import re
from pathlib import Path
from typing import Any

from extractum.sequence import parse_header_tokens

_META = re.compile(
    r"extractum|context_map|\.extractum|pageindex|\brag\b|graph\.html|"
    r"##\s+(this project|sequences|peripheral|architecture|predict)|"
    r"load (the )?(context )?map|how to read this|run once|"
    r"header is a label|not a BLAST|degree\s*=?\s*3|falsifier|"
    r"not prove sequence identity|start from RAG|teaching how",
    re.I,
)

_DEF = re.compile(
    r"\b([A-Z][A-Z0-9]{1,10}|p53|P53)\b(?:\s+\([^)]{0,40}\))?\s+"
    r"(?:is encoded by|encodes?(?: the)?|is (?:a|an|the)|are)\s+(.{8,140}?)(?:\.|$)"
)
_ASSOC = re.compile(
    r"(.{3,60}?)\s+(?:associated with|involved in|linked to|participates in|"
    r"\brepairs\b|\bencodes\b)\s+(.{3,80}?)(?:\.|$)",
    re.I,
)
_CAUSAL = [
    (
        "if",
        re.compile(r"If (?P<a>.{8,120}?), (?P<b>.{8,120}?)(?:\.|$)", re.I),
    ),
    (
        "when",
        re.compile(r"When (?P<a>.{8,100}?), (?P<b>.{8,100}?)(?:\.|$)", re.I),
    ),
    (
        "risk",
        re.compile(
            r"(?P<a>.{6,90}?)\s+increase(?:s)? the risk(?: for| of)\s+(?P<b>.{4,60}?)(?:\.|$)",
            re.I,
        ),
    ),
    (
        "causes",
        re.compile(
            r"(?P<a>.{6,90}?)\s+(?:causes?|leads to|results in)\s+(?P<b>.{6,90}?)(?:\.|$)",
            re.I,
        ),
    ),
    (
        "prevents",
        re.compile(r"(?P<a>.{3,80}?)\s+prevents?\s+(?P<b>.{4,60}?)(?:\.|$)", re.I),
    ),
]

_SKIP_ASSOC_LEFT = {"this", "that", "it", "they", "which", "a", "an", "the"}
_SKIP_ASSOC_NOISE = re.compile(
    r"transcript variant|mRNA length|homo sapiens|accessionversion|teaching how",
    re.I,
)
_SYMBOL = re.compile(r"^(?:[A-Z][A-Z0-9]{1,10}|p53|P53)$")


def is_meta(text: str) -> bool:
    return bool(_META.search(text or ""))


def _trim(text: str, n: int) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= n else t[: n - 1] + "…"


def _sentences(text: str) -> list[str]:
    raw = (text or "").strip()
    lines = raw.splitlines()
    if lines and lines[0].lstrip().startswith("#"):
        raw = "\n".join(lines[1:]).strip()
    raw = " ".join(raw.split())
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", raw) if len(p.strip()) > 20]


def _row(
    kind: str,
    text: str,
    evidence: list[str],
    *,
    stance: str = "ok",
    degree: int | None = 0,
    src: str = "",
    tgt: str = "",
    rel: str = "",
) -> dict[str, Any]:
    return {
        "kind": kind,
        "text": _trim(text, 240),
        "evidence": [e for e in evidence if e][:3],
        "stance": stance,
        "degree": degree,
        "source": src,
        "target": tgt,
        "rel": rel,
    }


def _add(bucket: list[dict[str, Any]], seen: set[str], row: dict[str, Any]) -> None:
    text = row.get("text") or ""
    if not text or is_meta(text) or text in seen:
        return
    seen.add(text)
    bucket.append(row)


def _project_prose(pages: list[dict[str, Any]]) -> list[tuple[dict[str, Any], str]]:
    out: list[tuple[dict[str, Any], str]] = []
    for page in pages:
        mod = str(page.get("modality") or "")
        if mod not in {"text", "notebook"}:
            continue
        name = Path(str(page.get("path") or "")).name.lower()
        if name.endswith((".json", ".yml", ".yaml", ".toml")):
            continue
        for sent in _sentences(str(page.get("text") or "")):
            if not is_meta(sent):
                out.append((page, sent))
    return out


def _ok_span(text: str) -> bool:
    t = " ".join((text or "").split())
    if len(t) < 3 or is_meta(t):
        return False
    if t[0].islower() and not t.lower().startswith("p53"):
        return False
    if t.split()[0].lower() in _SKIP_ASSOC_LEFT:
        return False
    return True


def _overview(pages: list[dict[str, Any]], seen: set[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    readme: list[tuple[dict[str, Any], str]] = []
    notes: list[tuple[dict[str, Any], str]] = []
    rest: list[tuple[dict[str, Any], str]] = []
    for page, sent in _project_prose(pages):
        name = Path(str(page.get("path") or "")).name.lower()
        if name.startswith("readme"):
            readme.append((page, sent))
        elif name in {"notes.md", "schema.md"}:
            notes.append((page, sent))
        else:
            rest.append((page, sent))
    for page, sent in readme + notes + rest:
        _add(
            rows,
            seen,
            _row("overview", sent, [str(page.get("id") or "")], stance="ok", degree=0),
        )
        if len(rows) >= 4:
            break
    return rows


def _fasta_semantics(pages: list[dict[str, Any]], seen: set[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for page in pages:
        if str(page.get("modality") or "") != "sequence":
            continue
        text = str(page.get("text") or "")
        header = ""
        for line in text.splitlines():
            if line.startswith(">"):
                header = line[1:].strip()
                break
        acc, gene = parse_header_tokens(">" + header if header else text)
        label = " ".join(p for p in (gene, acc) if p) or str(page.get("heading") or "")
        if header:
            _add(
                rows,
                seen,
                _row(
                    "header",
                    f"{label} — {header} (observed FASTA defline)",
                    [str(page.get("id") or "")],
                    stance="ok",
                    degree=0,
                    src=str(page.get("id") or ""),
                ),
            )
    return rows


def _csv_records(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for page in pages:
        path = str(page.get("path") or "")
        if not path.lower().endswith((".csv", ".tsv")):
            continue
        text = str(page.get("text") or "")
        # Drop a leading filename line the indexer sometimes keeps.
        body = "\n".join(
            ln for ln in text.splitlines() if "," in ln or "\t" in ln
        )
        try:
            dialect = csv.Sniffer().sniff(body[:400], delimiters=",\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(io.StringIO(body), dialect=dialect)
        for rec in reader:
            if not rec:
                continue
            clean = {str(k).strip(): str(v).strip() for k, v in rec.items() if k}
            if clean:
                out.append({"page": page, "path": path, "row": clean})
            if len(out) >= 8:
                return out
    return out


def _peripheral_texts(peripheral: dict[str, Any] | None) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    peri = peripheral or {}
    for row in list(peri.get("validations") or []) + list(peri.get("records") or []):
        snippet = str(row.get("snippet") or row.get("title") or "").strip()
        if not snippet or is_meta(snippet):
            continue
        hits.append(row)
    # de-dupe by id
    seen: set[str] = set()
    uniq: list[dict[str, Any]] = []
    for row in hits:
        rid = str(row.get("id") or "")
        if rid in seen:
            continue
        seen.add(rid)
        uniq.append(row)
    return uniq


def _semantics_from_text(
    pages: list[dict[str, Any]],
    peripheral: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for page, sent in _project_prose(pages):
        for m in _DEF.finditer(sent):
            term = m.group(1)
            if not _SYMBOL.match(term):
                continue
            _add(
                rows,
                seen,
                _row(
                    "definition",
                    f"{term} — {m.group(2).strip()}",
                    [str(page.get("id") or "")],
                    stance="ok",
                    degree=0,
                    src=str(page.get("id") or ""),
                ),
            )
    for hit in _peripheral_texts(peripheral):
        blob = str(hit.get("snippet") or "")
        ev = [str(hit.get("id") or "")]
        page = str(hit.get("page") or "")
        if page:
            ev.append(page)
        for m in _DEF.finditer(blob):
            term = m.group(1)
            if not _SYMBOL.match(term):
                continue
            _add(
                rows,
                seen,
                _row(
                    "definition",
                    f"{term} — {m.group(2).strip()}",
                    ev,
                    stance="external",
                    degree=3,
                    src=str(hit.get("id") or ""),
                    tgt=page,
                    rel="describes",
                ),
            )
        if not any(r.get("source") == hit.get("id") for r in rows) and blob:
            title = str(hit.get("title") or hit.get("term") or "")
            _add(
                rows,
                seen,
                _row(
                    "external",
                    f"{title}: {_trim(blob, 200)}" if title else _trim(blob, 200),
                    ev,
                    stance="external",
                    degree=3,
                    src=str(hit.get("id") or ""),
                    tgt=page,
                    rel="describes",
                ),
            )
        if len(rows) >= 10:
            break
    return rows


def _elements(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    peripheral: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for page in pages:
        if str(page.get("modality") or "") != "sequence":
            continue
        heading = str(page.get("heading") or page.get("path") or "")
        meta = re.search(r"length=(\d+)\s+alphabet=(\S+)(?:\s+gc=([\d.]+))?", str(page.get("text") or ""))
        detail = f"length={meta.group(1)} {meta.group(2)}" if meta else "FASTA record"
        if meta and meta.group(3):
            detail += f" gc={meta.group(3)}"
        _add(
            rows,
            seen,
            _row(
                "sequence",
                f"sequence `{page.get('id')}` {heading} — {detail}",
                [str(page.get("id") or "")],
                stance="ok",
                degree=0,
            ),
        )
    for rec in _csv_records(pages):
        row = rec["row"]
        bits = [f"{k}={v}" for k, v in list(row.items())[:6] if v]
        _add(
            rows,
            seen,
            _row(
                "row",
                f"table `{rec['path']}` " + ", ".join(bits),
                [str(rec["page"].get("id") or "")],
                stance="ok",
                degree=0,
            ),
        )
    for hit in _peripheral_texts(peripheral)[:4]:
        title = str(hit.get("title") or hit.get("term") or "")
        year = str(hit.get("year") or "")
        url = str(hit.get("url") or "")
        _add(
            rows,
            seen,
            _row(
                "source",
                f"{title}" + (f" ({year})" if year else "") + (f" {url}" if url else ""),
                [str(hit.get("id") or "")],
                stance="external",
                degree=3,
            ),
        )
    for entry in ((model.get("surface") or {}).get("entries") or [])[:4]:
        _add(
            rows,
            seen,
            _row(
                "entry",
                f"entry `{entry.get('name')}` → `{entry.get('target')}`",
                [],
                stance=str(entry.get("stance") or "ok"),
                degree=1,
            ),
        )
    return rows[:14]


def _associations(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    peripheral: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for edge in (model.get("imports") or [])[:8]:
        if edge.get("kind") != "internal" or not edge.get("target"):
            continue
        _add(
            rows,
            seen,
            _row(
                "imports",
                f"`{edge.get('source')}` imports `{edge.get('target')}`",
                [f"file:{edge.get('source')}"],
                stance="derived",
                degree=1,
                src=f"file:{edge.get('source')}",
                tgt=f"file:{edge.get('target')}",
                rel="imports",
            ),
        )
    for edge in (model.get("tests") or [])[:6]:
        _add(
            rows,
            seen,
            _row(
                "tests",
                f"`{edge.get('source')}` tests `{edge.get('target')}`",
                [f"file:{edge.get('source')}"],
                stance="derived",
                degree=1,
                src=f"file:{edge.get('source')}",
                tgt=f"file:{edge.get('target')}",
                rel="tests",
            ),
        )

    by_term: dict[str, list[str]] = {}
    for page in pages:
        pid = str(page.get("id") or "")
        blob = f"{page.get('heading') or ''} {page.get('text') or ''}"
        acc, gene = parse_header_tokens(blob)
        for term in (acc, gene):
            if term:
                by_term.setdefault(term.upper(), []).append(pid)
        if str(page.get("modality") or "") == "sequence" and gene and acc:
            _add(
                rows,
                seen,
                _row(
                    "names",
                    f"{gene} is the header name on `{page.get('path')}` for accession {acc}",
                    [pid],
                    stance="ok",
                    degree=0,
                    src=pid,
                    rel="named",
                ),
            )

    for rec in _csv_records(pages):
        row = rec["row"]
        gene = row.get("gene") or row.get("Gene") or ""
        acc = row.get("accession") or row.get("transcript") or ""
        pid = str(rec["page"].get("id") or "")
        for term in (gene, acc):
            if term:
                by_term.setdefault(term.upper(), []).append(pid)
        if gene and acc:
            fasta_hits = [
                p
                for p in pages
                if str(p.get("modality") or "") == "sequence"
                and gene.upper() in str(p.get("text") or "").upper()
            ]
            tgt = str(fasta_hits[0].get("id") or "") if fasta_hits else ""
            _add(
                rows,
                seen,
                _row(
                    "table",
                    f"{gene} / {acc} in `{rec['path']}` refers to the {gene} FASTA record",
                    [pid, tgt],
                    stance="derived",
                    degree=1,
                    src=pid,
                    tgt=tgt,
                    rel="associated_with",
                ),
            )

    grounded = 0
    for hit in _peripheral_texts(peripheral):
        term = str(hit.get("term") or "")
        page = str(hit.get("page") or "")
        snippet = _trim(str(hit.get("snippet") or hit.get("title") or ""), 160)
        if term and page and grounded < 4:
            before = len(rows)
            _add(
                rows,
                seen,
                _row(
                    "grounded",
                    f"{term} on `{page}` is discussed by {hit.get('title') or hit.get('id')}: {snippet}",
                    [str(hit.get("id") or ""), page],
                    stance="external",
                    degree=3,
                    src=str(hit.get("id") or ""),
                    tgt=f"page:{page}" if not str(page).startswith("page:") else page,
                    rel="associated_with",
                ),
            )
            if len(rows) > before:
                grounded += 1
        blob = str(hit.get("snippet") or "")
        for m in _ASSOC.finditer(blob):
            left, right = m.group(1).strip(), m.group(2).strip()
            if left.lower() in _SKIP_ASSOC_LEFT or is_meta(left) or is_meta(right):
                continue
            if _SKIP_ASSOC_NOISE.search(f"{left} {right}") or not _ok_span(left):
                continue
            _add(
                rows,
                seen,
                _row(
                    "phrase",
                    f"{left} — {right}",
                    [str(hit.get("id") or "")],
                    stance="external",
                    degree=3,
                    src=str(hit.get("id") or ""),
                    tgt=page,
                    rel="associated_with",
                ),
            )

    for page, sent in _project_prose(pages):
        for m in _ASSOC.finditer(sent):
            left, right = m.group(1).strip(), m.group(2).strip()
            if left.lower() in _SKIP_ASSOC_LEFT or not _ok_span(left):
                continue
            if _SKIP_ASSOC_NOISE.search(f"{left} {right}"):
                continue
            _add(
                rows,
                seen,
                _row(
                    "phrase",
                    f"{left} — {right}",
                    [str(page.get("id") or "")],
                    stance="ok",
                    degree=0,
                    src=str(page.get("id") or ""),
                    rel="associated_with",
                ),
            )
    return rows[:14]


def _causal(
    pages: list[dict[str, Any]],
    peripheral: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    def harvest(text: str, ev: list[str], stance: str, degree: int, src: str, tgt: str = "") -> None:
        if not text or is_meta(text):
            return
        for kind, pat in _CAUSAL:
            m = pat.search(text)
            if not m:
                continue
            a = " ".join(m.group("a").split())
            b = " ".join(m.group("b").split())
            if not _ok_span(a) or is_meta(b) or len(b) < 4:
                continue
            if kind == "prevents":
                if "because" in a.lower() or len(a) > 40:
                    continue
                phrase = f"{a} prevents {b}"
                rel = "prevents"
            else:
                phrase = f"{a} → {b}"
                rel = "may_cause"
            before = len(rows)
            _add(
                rows,
                seen,
                _row(
                    "causal",
                    phrase,
                    ev,
                    stance=stance,
                    degree=degree,
                    src=src,
                    tgt=tgt,
                    rel=rel,
                ),
            )
            if len(rows) > before:
                return

    for page, sent in _project_prose(pages):
        harvest(sent, [str(page.get("id") or "")], "ok", 0, str(page.get("id") or ""))
    for hit in _peripheral_texts(peripheral):
        blob = str(hit.get("snippet") or "")
        ev = [str(hit.get("id") or ""), str(hit.get("page") or "")]
        for sent in _sentences(blob) or [blob]:
            harvest(
                sent,
                ev,
                "external",
                3,
                str(hit.get("id") or ""),
                str(hit.get("page") or ""),
            )
    return rows[:8]


_ROLE_WORD = re.compile(
    r"\b(caretaker|tumor suppressor|transcription factor|guardian|"
    r"hub|entry|checkpoint|repair(?:s|ing)?)\b",
    re.I,
)
_ALIAS = re.compile(
    r"\b([A-Z][A-Z0-9]{1,10}|p53|P53)\b.{0,80}?\balso known as\b(.{8,80}?)(?:\.|$)",
    re.I,
)
_MECH = [
    re.compile(
        r"(.{3,80}?)\s+participates in\s+(.{6,80}?)(?:\.|$)",
        re.I,
    ),
    re.compile(
        r"(.{3,80}?)\s+(?:via|through)\s+(.{6,80}?)(?:\.|$)",
        re.I,
    ),
    re.compile(
        r"(.{3,80}?)\s+by (?!a |an |the )(\w+ing\b.{4,80}?)(?:\.|$)",
        re.I,
    ),
    re.compile(
        r"(.{8,80}?),\s+then\s+(.{8,80}?)(?:\.|$)",
        re.I,
    ),
]
_NEG = re.compile(
    r"(not a (?:full transcript|diagnostic|clinical call|BLAST hit|proof of identity)|"
    r"not invent(?: its cells)?|filename is not|"
    r"teaching (?:row|schema)|typed, not parsed|"
    r"single frame|no motion)",
    re.I,
)
_MD_CELLS = re.compile(r"^\s*\|(.+)\|\s*$")
_NCBI_LEN = re.compile(r"length=(\d+)")


def _seq_facts(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for page in pages:
        if str(page.get("modality") or "") != "sequence":
            continue
        text = str(page.get("text") or "")
        acc, gene = parse_header_tokens(text)
        meta = re.search(r"length=(\d+)\s+alphabet=(\S+)(?:\s+gc=([\d.]+))?", text)
        out.append(
            {
                "page": page,
                "id": str(page.get("id") or ""),
                "path": str(page.get("path") or ""),
                "gene": gene,
                "acc": acc,
                "length": int(meta.group(1)) if meta else None,
                "alphabet": meta.group(2) if meta else "",
            }
        )
    return out


def _ncbi_lengths(peripheral: dict[str, Any] | None) -> dict[str, tuple[int, str]]:
    found: dict[str, tuple[int, str]] = {}
    for hit in _peripheral_texts(peripheral):
        blob = f"{hit.get('title') or ''} {hit.get('snippet') or ''}"
        acc, _ = parse_header_tokens(blob)
        m = _NCBI_LEN.search(blob)
        if acc and m:
            found[acc.upper()] = (int(m.group(1)), str(hit.get("id") or ""))
    return found


def _md_tables(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tables: list[dict[str, Any]] = []
    for page in pages:
        if str(page.get("modality") or "") not in {"text", "notebook"}:
            continue
        header: list[str] | None = None
        kind = "schema"
        for raw in str(page.get("text") or "").splitlines():
            m = _MD_CELLS.match(raw)
            if not m:
                continue
            cells = [c.strip().strip("`") for c in m.group(1).split("|")]
            cells = [c for c in cells if c]
            if not cells:
                continue
            joined = " ".join(cells).lower()
            if set(joined) <= set("-: |"):
                continue
            if header is None:
                header = [c.lower() for c in cells]
                if "path" in header:
                    kind = "files"
                elif "column" in header or "meaning" in header:
                    kind = "schema"
                continue
            tables.append(
                {
                    "page": page,
                    "kind": kind,
                    "header": header,
                    "cells": cells,
                }
            )
    return tables


def _entities(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    peripheral: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    named: set[str] = set()

    def put(key: str, text: str, ev: list[str], **kw: Any) -> None:
        if key in named:
            return
        named.add(key)
        _add(rows, seen, _row("entity", text, ev, **kw))

    for rec in _seq_facts(pages):
        if rec["gene"]:
            put(
                f"gene:{rec['gene']}",
                f"`{rec['gene']}` gene (symbol)",
                [rec["id"]],
                src=rec["id"],
                rel="named",
            )
        if rec["acc"]:
            put(
                f"acc:{rec['acc']}",
                f"`{rec['acc']}` transcript (accession)",
                [rec["id"]],
                src=rec["id"],
                rel="named",
            )
        put(
            f"rec:{rec['id']}",
            f"`{rec['id']}` sequence record"
            + (f" length={rec['length']}" if rec["length"] else ""),
            [rec["id"]],
        )
    for rec in _csv_records(pages):
        row = rec["row"]
        gene = row.get("gene") or row.get("Gene") or ""
        acc = row.get("accession") or row.get("transcript") or ""
        hgvs = row.get("hgvs_c") or row.get("hgvs") or ""
        pid = str(rec["page"].get("id") or "")
        if gene:
            put(f"gene:{gene}", f"`{gene}` gene (symbol)", [pid])
        if acc:
            put(f"acc:{acc}", f"`{acc}` transcript (accession)", [pid])
        if hgvs:
            put(
                f"var:{gene}:{hgvs}",
                f"`{hgvs}` variant row on {gene or acc} (table, not a call)",
                [pid],
            )
    for hit in _peripheral_texts(peripheral):
        blob = str(hit.get("snippet") or "")
        for m in _ALIAS.finditer(blob):
            put(
                f"alias:{m.group(1)}",
                f"`{m.group(1)}` aliases: {_trim(m.group(2), 80)}",
                [str(hit.get("id") or "")],
                stance="external",
                degree=3,
                src=str(hit.get("id") or ""),
                rel="alias_of",
            )
    for entry in ((model.get("surface") or {}).get("entries") or [])[:4]:
        put(
            f"entry:{entry.get('name')}",
            f"`{entry.get('name')}` entry → `{entry.get('target')}`",
            [],
            stance=str(entry.get("stance") or "ok"),
            degree=1,
        )
    for s in [x for x in (model.get("symbols") or []) if not x.get("private")][:6]:
        put(
            f"sym:{s.get('qualname') or s.get('name')}",
            f"`{s.get('qualname') or s.get('name')}` {s.get('kind')} `{s.get('path')}`",
            [f"file:{s.get('path')}"] if s.get("path") else [],
            degree=1,
            rel="named",
        )
    for page in pages:
        if str(page.get("modality") or "") not in {"image", "video"}:
            continue
        put(
            f"asset:{page.get('path')}",
            f"`{page.get('path')}` {page.get('modality')}"
            + (f" — {_trim(str(page.get('text') or ''), 80)}" if page.get("text") else ""),
            [str(page.get("id") or "")],
            stance=str(page.get("stance") or "ok"),
        )
    return rows[:10]


def _grain(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    peripheral: dict[str, Any] | None,
    enrichment: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    ncbi = _ncbi_lengths(peripheral)
    for rec in _seq_facts(pages):
        obs = rec["length"]
        ext = ncbi.get((rec["acc"] or "").upper())
        if obs and ext:
            _add(
                rows,
                seen,
                _row(
                    "grain",
                    f"observed `{rec['id']}` length={obs} ≠ NCBI `{rec['acc']}` length={ext[0]} "
                    "— same name, not proven same molecule",
                    [rec["id"], ext[1]],
                    stance="derived",
                    degree=1,
                    src=rec["id"],
                    tgt=ext[1],
                    rel="grain_of",
                ),
            )
        elif obs:
            _add(
                rows,
                seen,
                _row(
                    "grain",
                    f"observed `{rec['id']}` length={obs} {rec['alphabet']} prefix — not a full transcript",
                    [rec["id"]],
                ),
            )
    for row in (enrichment or {}).get("resolved") or []:
        form = str(row.get("form") or "link")
        _add(
            rows,
            seen,
            _row(
                "grain",
                f"`{row.get('path')}` typed via {form} in `{row.get('via')}` — contents not parsed",
                [str(row.get("via") or "")],
                stance="derived",
                degree=1,
            ),
        )
    for page in pages:
        if str(page.get("modality") or "") != "image":
            continue
        if str(page.get("stance") or "") == "insufficient":
            _add(
                rows,
                seen,
                _row(
                    "grain",
                    f"`{page.get('path')}` single frame — motion unobserved",
                    [str(page.get("id") or "")],
                    stance="insufficient",
                ),
            )
    for e in ((model.get("surface") or {}).get("entries") or [])[:3]:
        _add(
            rows,
            seen,
            _row(
                "grain",
                f"entry `{e.get('name')}` → `{e.get('target')}` → file `{e.get('path') or e.get('target')}`",
                [],
                degree=1,
            ),
        )
    if _peripheral_texts(peripheral) and _seq_facts(pages):
        _add(
            rows,
            seen,
            _row(
                "grain",
                "web hit shares a project name; it does not prove this file is that locus",
                [],
                stance="derived",
                degree=3,
            ),
        )
    return rows[:6]


def _roles(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    peripheral: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for page, sent in _project_prose(pages):
        for m in _DEF.finditer(sent):
            term, rest = m.group(1), m.group(2)
            if not _SYMBOL.match(term) or not _ROLE_WORD.search(rest):
                continue
            role = _ROLE_WORD.search(rest)
            _add(
                rows,
                seen,
                _row(
                    "role",
                    f"`{term}` role={role.group(1).lower()} — {_trim(rest, 100)}",
                    [str(page.get("id") or "")],
                    src=str(page.get("id") or ""),
                    rel="has_role",
                ),
            )
    for hit in _peripheral_texts(peripheral):
        blob = str(hit.get("snippet") or "")
        for m in _DEF.finditer(blob):
            term, rest = m.group(1), m.group(2)
            if not _SYMBOL.match(term) or not _ROLE_WORD.search(rest):
                continue
            role = _ROLE_WORD.search(rest)
            _add(
                rows,
                seen,
                _row(
                    "role",
                    f"`{term}` role={role.group(1).lower()} — {_trim(rest, 100)}",
                    [str(hit.get("id") or "")],
                    stance="external",
                    degree=3,
                    src=str(hit.get("id") or ""),
                    rel="has_role",
                ),
            )
    sal = model.get("salience") or {}
    for h in (sal.get("hubs") or [])[:4]:
        _add(
            rows,
            seen,
            _row(
                "role",
                f"`{h.get('path')}` role=hub importers={h.get('importers')}",
                [f"file:{h.get('path')}"] if h.get("path") else [],
                stance="derived",
                degree=1,
                rel="has_role",
            ),
        )
    for e in ((model.get("surface") or {}).get("entries") or [])[:3]:
        _add(
            rows,
            seen,
            _row(
                "role",
                f"`{e.get('name')}` role=entry",
                [],
                degree=1,
                rel="has_role",
            ),
        )
    genes = [r["gene"] for r in _seq_facts(pages) if r.get("gene")]
    if len(set(genes)) >= 2:
        _add(
            rows,
            seen,
            _row(
                "role",
                "panel contrast: " + " · ".join(dict.fromkeys(genes)),
                [r["id"] for r in _seq_facts(pages)[:2]],
                stance="derived",
                degree=1,
            ),
        )
    return rows[:6]


def _schema(pages: list[dict[str, Any]], model: dict[str, Any], seen: set[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for table in _md_tables(pages):
        if table["kind"] != "schema":
            continue
        header = table["header"]
        cells = table["cells"]
        name = cells[0]
        meaning = cells[1] if len(cells) > 1 else ""
        if name.lower() in {"column", "path", "name"}:
            continue
        _add(
            rows,
            seen,
            _row(
                "schema",
                f"`{name}` — {meaning}" if meaning else f"`{name}` column",
                [str(table["page"].get("id") or "")],
                rel="schema_of",
            ),
        )
    seen_csv: set[str] = set()
    for rec in _csv_records(pages):
        path = rec["path"]
        if path in seen_csv:
            continue
        seen_csv.add(path)
        cols = [k for k in rec["row"] if k]
        _add(
            rows,
            seen,
            _row(
                "schema",
                f"table `{path}` columns: " + ", ".join(f"`{c}`" for c in cols[:8]),
                [str(rec["page"].get("id") or "")],
                rel="schema_of",
            ),
        )
    env = [e.get("key") for e in ((model.get("surface") or {}).get("env") or [])[:6] if e.get("key")]
    if env:
        _add(
            rows,
            seen,
            _row("schema", "env: " + ", ".join(f"`{k}`" for k in env), [], degree=1),
        )
    return rows[:8]


def _limits(
    pages: list[dict[str, Any]],
    peripheral: dict[str, Any] | None,
    enrichment: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for page, sent in _project_prose(pages):
        path = str(page.get("path") or "").lower()
        if path.endswith((".csv", ".tsv")) or len(sent) > 200:
            continue
        if _NEG.search(sent):
            _add(
                rows,
                seen,
                _row("limit", sent, [str(page.get("id") or "")]),
            )
    mods = {str(p.get("modality") or "") for p in pages}
    if "sequence" in mods:
        _add(
            rows,
            seen,
            _row(
                "limit",
                "FASTA header and bases were measured; function and identity were not",
                [r["id"] for r in _seq_facts(pages)[:2]],
                stance="derived",
                degree=1,
            ),
        )
    if peripheral and _peripheral_texts(peripheral):
        _add(
            rows,
            seen,
            _row(
                "limit",
                "peripheral web is degree 3 — not proof a project file exists or is that locus",
                [],
                stance="derived",
                degree=3,
            ),
        )
    if any(str(p.get("modality")) == "image" for p in pages):
        _add(
            rows,
            seen,
            _row(
                "limit",
                "filename is not a caption; a single frame is not motion",
                [],
                stance="derived",
                degree=1,
            ),
        )
    if any(str(p.get("modality")) == "code" for p in pages):
        _add(
            rows,
            seen,
            _row(
                "limit",
                "import resolution is a rule, not a runtime guarantee",
                [],
                stance="derived",
                degree=1,
            ),
        )
    for row in (enrichment or {}).get("unresolved") or []:
        _add(
            rows,
            seen,
            _row(
                "limit",
                f"insufficient `{row.get('path')}` — {row.get('reason')}",
                [],
                stance="insufficient",
            ),
        )
    return rows[:6]


def _mechanism(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    peripheral: dict[str, Any] | None,
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    def harvest(text: str, ev: list[str], stance: str, degree: int, src: str) -> None:
        if not text or is_meta(text):
            return
        for pat in _MECH:
            m = pat.search(text)
            if not m:
                continue
            a, b = " ".join(m.group(1).split()), " ".join(m.group(2).split())
            if not _ok_span(a) or is_meta(b) or len(b) < 4:
                continue
            _add(
                rows,
                seen,
                _row(
                    "mechanism",
                    f"{a} — {b}",
                    ev,
                    stance=stance,
                    degree=degree,
                    src=src,
                    rel="mechanism",
                ),
            )
            return

    for page, sent in _project_prose(pages):
        harvest(sent, [str(page.get("id") or "")], "ok", 0, str(page.get("id") or ""))
    for hit in _peripheral_texts(peripheral):
        for sent in _sentences(str(hit.get("snippet") or "")) or [str(hit.get("snippet") or "")]:
            harvest(sent, [str(hit.get("id") or "")], "external", 3, str(hit.get("id") or ""))
    for c in (model.get("calls") or [])[:4]:
        caller, callee = str(c.get("caller") or ""), str(c.get("callee") or "")
        if caller and callee:
            _add(
                rows,
                seen,
                _row(
                    "mechanism",
                    f"`{caller}` calls `{callee}`",
                    [],
                    stance="derived",
                    degree=1,
                    src=caller,
                    tgt=callee,
                    rel="calls",
                ),
            )
    return rows[:6]


def _composition(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seqs = _seq_facts(pages)
    if seqs:
        names = [s["gene"] or s["acc"] or s["id"] for s in seqs]
        _add(
            rows,
            seen,
            _row(
                "composition",
                f"panel ⊃ {len(seqs)} sequence record(s): " + ", ".join(names),
                [s["id"] for s in seqs[:3]],
                stance="derived",
                degree=1,
                rel="part_of",
            ),
        )
    csvs = _csv_records(pages)
    by_path: dict[str, int] = {}
    for rec in csvs:
        by_path[rec["path"]] = by_path.get(rec["path"], 0) + 1
    for path, n in list(by_path.items())[:4]:
        _add(
            rows,
            seen,
            _row(
                "composition",
                f"table `{path}` ⊃ {n} row(s)",
                [],
                stance="derived",
                degree=1,
                rel="part_of",
            ),
        )
    for table in _md_tables(pages):
        if table["kind"] != "files":
            continue
        cells = table["cells"]
        _add(
            rows,
            seen,
            _row(
                "composition",
                f"`{cells[0]}` — {cells[1] if len(cells) > 1 else 'project file'}",
                [str(table["page"].get("id") or "")],
                rel="part_of",
            ),
        )
    for pkg in ((model.get("salience") or {}).get("packages") or [])[:4]:
        _add(
            rows,
            seen,
            _row(
                "composition",
                f"package `{pkg.get('name')}` ⊃ {pkg.get('size')} file(s)",
                [],
                stance="derived",
                degree=1,
                rel="part_of",
            ),
        )
    files: set[str] = set()
    for page in pages:
        path = str(page.get("path") or "")
        if path:
            files.add(path)
    by_mod: dict[str, set[str]] = {}
    for page in pages:
        by_mod.setdefault(str(page.get("modality") or "other"), set()).add(str(page.get("path") or ""))
    bits = [f"{mod}={len(paths)}" for mod, paths in sorted(by_mod.items(), key=lambda kv: -len(kv[1]))]
    if bits:
        _add(
            rows,
            seen,
            _row(
                "composition",
                f"project ⊃ {len(files)} file(s) (" + ", ".join(bits[:6]) + ")",
                [],
                stance="derived",
                degree=1,
                rel="part_of",
            ),
        )
    return rows[:8]


def _questions(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    peripheral: dict[str, Any] | None,
    enrichment: dict[str, Any] | None,
    entities: list[dict[str, Any]],
    schema: list[dict[str, Any]],
    seen: set[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    names = [r["text"].split("`", 2)[1] for r in entities if r.get("text", "").count("`") >= 2][:6]
    if names:
        _add(
            rows,
            seen,
            _row(
                "answered",
                "answered: " + ", ".join(f"`{n}`" for n in names),
                [],
                stance="derived",
                degree=1,
            ),
        )
    if schema:
        _add(
            rows,
            seen,
            _row(
                "answered",
                "answered: table/column meanings cited in schema or headers",
                [str(x) for x in (schema[0].get("evidence") or [])[:1]],
                stance="derived",
                degree=1,
            ),
        )
    if (model.get("surface") or {}).get("entries"):
        _add(
            rows,
            seen,
            _row(
                "answered",
                "answered: console entry and import blast radius (`## predict`)",
                [],
                stance="derived",
                degree=1,
            ),
        )
    mods = {str(p.get("modality") or "") for p in pages}
    if "sequence" in mods:
        _add(
            rows,
            seen,
            _row(
                "open",
                "insufficient: pathogenicity or identity of these exact bases",
                [r["id"] for r in _seq_facts(pages)[:1]],
                stance="insufficient",
            ),
        )
    if peripheral and _peripheral_texts(peripheral):
        _add(
            rows,
            seen,
            _row(
                "open",
                "insufficient: web page is not a BLAST alignment of this fragment",
                [],
                stance="insufficient",
                degree=3,
            ),
        )
    if any(str(p.get("modality")) in {"data", "archive"} for p in pages) or (enrichment or {}).get("resolved"):
        _add(
            rows,
            seen,
            _row(
                "open",
                "insufficient: cells of opaque formats (parquet / npy / zip)",
                [],
                stance="insufficient",
            ),
        )
    if any(str(p.get("modality")) == "image" for p in pages):
        _add(
            rows,
            seen,
            _row(
                "open",
                "insufficient: object identity and motion on a still",
                [],
                stance="insufficient",
            ),
        )
    if "code" in mods and not (model.get("churn") or []):
        _add(
            rows,
            seen,
            _row(
                "open",
                "insufficient: why a line exists (silent git / no history)",
                [],
                stance="insufficient",
            ),
        )
    return rows[:6]


def build_meaning(
    pages: list[dict[str, Any]] | None = None,
    *,
    model: dict[str, Any] | None = None,
    peripheral: dict[str, Any] | None = None,
    enrichment: dict[str, Any] | None = None,
) -> dict[str, Any]:
    pages = pages or []
    model = model or {}
    seen: set[str] = set()
    overview = _overview(pages, seen)
    layer_seen: set[str] = set()
    semantics = _fasta_semantics(pages, seen) + _semantics_from_text(pages, peripheral, seen)
    entities = _entities(pages, model, peripheral, layer_seen)
    roles = _roles(pages, model, peripheral, layer_seen)
    grain = _grain(pages, model, peripheral, enrichment, layer_seen)
    schema = _schema(pages, model, layer_seen)
    elements = _elements(pages, model, peripheral, seen)
    composition = _composition(pages, model, layer_seen)
    associations = _associations(pages, model, peripheral, seen)
    mechanism = _mechanism(pages, model, peripheral, layer_seen)
    causal = _causal(pages, peripheral, seen)
    limits = _limits(pages, peripheral, enrichment, layer_seen)
    questions = _questions(pages, model, peripheral, enrichment, entities, schema, layer_seen)
    return {
        "overview": overview[:4],
        "entities": entities[:8],
        "semantics": semantics[:8],
        "roles": roles[:6],
        "grain": grain[:6],
        "schema": schema[:8],
        "elements": elements[:8],
        "composition": composition[:8],
        "associations": associations[:8],
        "mechanism": mechanism[:6],
        "causal": causal[:6],
        "limits": limits[:6],
        "questions": questions[:6],
        "stance": "ok" if overview or semantics or entities else "insufficient",
    }
