"""PageIndex — page/heading/chunk index over documents and long files."""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from extractum.embed import score_text
from extractum.filetypes import archive_listing, describe, notebook_text, office_text, sniff
from extractum.paths import (
    OPAQUE_MODALITIES,
    modality_of,
    read_text,
    scan_tree,
    store_dir,
)
from extractum.sequence import describe_record, parse_fasta

_HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
_CODE_HEAD = re.compile(r"^\s*(def|class|function|export|pub|fn|interface|type)\s+")


@dataclass
class Page:
    id: str
    path: str
    page: int
    start: int
    end: int
    text: str
    modality: str
    heading: str = ""
    source: str = "pageindex"
    stance: str = ""
    confidence: float | None = None
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "path": self.path,
            "page": self.page,
            "start": self.start,
            "end": self.end,
            "offsets": {"start": self.start, "end": self.end},
            "modality": self.modality,
            "heading": self.heading,
            "text": self.text[:4000],
            "chars": len(self.text),
            "source": self.source,
            "stance": self.stance,
            "confidence": self.confidence,
            "reason": self.reason,
        }


def _page_id(path: str, page: int, start: int, end: int) -> str:
    if start or end:
        return f"{path}#L{start}-{end}"
    return f"{path}#p{page}"


def _flush_pages(pages: list[Page], path: str, modality: str, chunks: list[tuple[int, int, str, str]]) -> None:
    for i, (start, end, heading, text) in enumerate(chunks, 1):
        pid = _page_id(path, i, start, end)
        pages.append(
            Page(
                id=pid,
                path=path,
                page=i,
                start=start,
                end=end,
                text=text.strip(),
                modality=modality,
                heading=heading,
            )
        )


def split_text_pages(text: str, path: str, modality: str, *, max_chars: int = 1200) -> list[Page]:
    lines = text.splitlines()
    chunks: list[tuple[int, int, str, str]] = []
    buf: list[str] = []
    heading = Path(path).name
    start = 1
    use_md = modality == "text" and path.lower().endswith((".md", ".rst", ".org"))

    def flush(end: int) -> None:
        nonlocal buf, start, heading
        body = "\n".join(buf).strip()
        if body:
            chunks.append((start, end, heading, body[: max_chars * 3]))
        buf = []

    for i, line in enumerate(lines, 1):
        is_head = False
        if use_md:
            m = _HEADING.match(line)
            if m:
                is_head = True
                if buf:
                    flush(i - 1)
                heading = m.group(2).strip()
                start = i
                buf = [line]
        elif modality == "code" and _CODE_HEAD.match(line) and buf:
            flush(i - 1)
            heading = line.strip()[:80]
            start = i
            buf = [line]
            is_head = True
        if not is_head:
            buf.append(line)
        if sum(len(x) + 1 for x in buf) >= max_chars:
            flush(i)
            start = i + 1
            heading = heading or Path(path).name
    if buf:
        flush(len(lines) or 1)
    pages: list[Page] = []
    _flush_pages(pages, path, modality, chunks)
    return pages


def _sidecar_text(asset: Path) -> str:
    bits: list[str] = [asset.name]
    stem = asset.with_suffix("")
    for ext in (".txt", ".md", ".caption", ".alt"):
        side = Path(str(stem) + ext)
        if side.is_file():
            body = read_text(side, limit=8000)
            if body:
                bits.append(body)
    return "\n".join(bits)


def _pdf_pages(path: Path, rel: str) -> list[Page]:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception:
        return [
            Page(
                id=f"{rel}#p0",
                path=rel,
                page=0,
                start=0,
                end=0,
                text=path.name,
                modality="pdf",
                heading="pdf-unparsed",
            )
        ]
    try:
        reader = PdfReader(str(path))
    except Exception:
        return [
            Page(
                id=f"{rel}#p0",
                path=rel,
                page=0,
                start=0,
                end=0,
                text=path.name,
                modality="pdf",
                heading="pdf-unparsed",
            )
        ]
    pages: list[Page] = []
    for i, page in enumerate(reader.pages[:80], 1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        pages.append(
            Page(
                id=f"{rel}#p{i}",
                path=rel,
                page=i,
                start=0,
                end=0,
                text=(text or path.name).strip()[:8000],
                modality="pdf",
                heading=f"page {i}",
            )
        )
    return pages or [
        Page(id=f"{rel}#p0", path=rel, page=0, start=0, end=0, text=path.name, modality="pdf")
    ]


def index_file(root: Path, path: Path) -> list[Page]:
    rel = path.relative_to(root).as_posix()
    mod = modality_of(path)
    if mod == "image":
        text = _sidecar_text(path)
        stance_note = text if text.strip() != path.name else ""
        body = text if stance_note else f"{path.name}\n[insufficient: no caption]"
        return [
            Page(
                id=f"{rel}#p1",
                path=rel,
                page=1,
                start=0,
                end=0,
                text=body,
                modality="image",
                heading=path.stem,
                stance="ok" if stance_note else "insufficient",
                reason="" if stance_note else "no caption was written beside this image",
            )
        ]
    if mod == "video":
        side = _sidecar_text(path)
        has_side = side.strip() != path.name
        body = side if has_side else f"{path.name}\n[insufficient: clip not yet observed]"
        return [
            Page(
                id=f"{rel}#p1",
                path=rel,
                page=1,
                start=0,
                end=0,
                text=body,
                modality="video",
                heading=path.stem,
                stance="ok" if has_side else "insufficient",
                reason="" if has_side else "the clip was not observed",
            )
        ]
    if mod == "pdf":
        return _pdf_pages(path, rel)

    ft = sniff(path)
    if ft.fmt == "empty":
        return [
            Page(
                id=f"{rel}#p1",
                path=rel,
                page=1,
                start=0,
                end=0,
                text=f"{path.name}\n[insufficient: file is empty]",
                modality=ft.modality,
                heading=path.stem,
                source="filetype",
                stance="insufficient",
                reason="the file is empty",
            )
        ]

    if ft.modality == "sequence" or ft.fmt == "fasta":
        body = read_text(path)
        if body is None:
            return [_opaque_page(path, rel, ft)]
        return _fasta_pages(rel, body)

    if ft.modality == "notebook":
        body = notebook_text(path)
        if body:
            return split_text_pages(body, rel, "notebook")

    if ft.modality == "office":
        body = office_text(path, ft.fmt)
        if body:
            pages = split_text_pages(body, rel, "office")
            for page in pages:
                page.source = f"container:{ft.fmt}"
            return pages
        return [_opaque_page(path, rel, ft)]

    if ft.modality == "archive":
        members = archive_listing(path)
        return [_opaque_page(path, rel, ft, members=members)]

    if ft.binary or ft.modality in OPAQUE_MODALITIES:
        return [_opaque_page(path, rel, ft)]

    body = read_text(path)
    if body is None:
        return [_opaque_page(path, rel, ft)]
    return split_text_pages(body, rel, ft.modality if ft.modality != "other" else mod)


def _fasta_pages(rel: str, body: str) -> list[Page]:
    """One page per FASTA record. Bases are measured; function is not."""
    records = parse_fasta(body)
    if not records:
        return [
            Page(
                id=f"{rel}#p1",
                path=rel,
                page=1,
                start=0,
                end=0,
                text=f"{rel}\n[insufficient: no FASTA records parsed]",
                modality="sequence",
                heading=Path(rel).name,
                source="sequence:fasta",
                stance="insufficient",
                reason="no FASTA records parsed",
            )
        ]
    pages: list[Page] = []
    for i, rec in enumerate(records, 1):
        heading = " ".join(p for p in (rec.gene, rec.accession) if p) or rec.header[:80]
        pages.append(
            Page(
                id=f"{rel}#L{rec.start}-{rec.end}",
                path=rel,
                page=i,
                start=rec.start,
                end=rec.end,
                text=describe_record(rec),
                modality="sequence",
                heading=heading,
                source="sequence:fasta",
                stance="ok",
                reason="header is a label; bases were measured, function was not",
            )
        )
    return pages


def _opaque_page(path: Path, rel: str, ft: Any, *, members: list[str] | None = None) -> Page:
    """A file whose bytes were typed and measured but whose contents were not read.

    Indexing the filename as though it were content is the failure this
    avoids: the page states the format, size, and structure that really were
    observed, and marks the reading itself insufficient.
    """
    return Page(
        id=f"{rel}#p1",
        path=rel,
        page=1,
        start=0,
        end=0,
        text=describe(path, ft, members=members),
        modality=ft.modality,
        heading=path.name,
        source=f"filetype:{ft.source}",
        stance="insufficient",
        reason=f"{ft.fmt} carries no text to read",
    )


def build_pageindex(
    root: Path,
    *,
    max_files: int = 20000,
    persist: bool = True,
) -> dict[str, Any]:
    scan = scan_tree(root, max_files=max_files)
    pages: list[Page] = []
    modalities: Counter[str] = Counter()
    formats: Counter[str] = Counter()
    unreadable: list[str] = list(scan.unreadable)
    for path in scan.files:
        try:
            produced = index_file(root, path)
        except Exception:
            # One unreadable file must not blank the rest of the scan.
            unreadable.append(path.relative_to(root).as_posix())
            continue
        pages.extend(produced)
        for page in produced[:1]:
            modalities[page.modality] += 1
        formats[Path(path).suffix.lower() or "(none)"] += 1
    payload = {
        "root": str(root),
        "page_count": len(pages),
        "file_count": len(scan.files),
        "truncated": scan.truncated,
        "total_seen": scan.total_seen,
        "unreadable": unreadable[:20],
        "modalities": dict(modalities.most_common()),
        "extensions": dict(formats.most_common(40)),
        "pages": [p.to_dict() for p in pages],
    }
    if persist:
        dest = store_dir(root) / "pageindex"
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def load_pageindex(root: Path) -> dict[str, Any]:
    p = store_dir(root) / "pageindex" / "index.json"
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return build_pageindex(root)


def search_pages(
    index: dict[str, Any] | Path,
    query: str,
    *,
    extra_terms: list[str] | None = None,
    top_k: int = 20,
) -> list[dict[str, Any]]:
    if isinstance(index, Path):
        index = load_pageindex(index)
    q = " ".join([query] + list(extra_terms or []))
    hits: list[dict[str, Any]] = []
    for page in index.get("pages") or []:
        blob = " ".join(
            str(page.get(k) or "") for k in ("id", "path", "heading", "text", "modality")
        )
        s = score_text(q, blob)
        if s <= 0:
            continue
        hits.append(
            {
                "id": page.get("id"),
                "path": page.get("path"),
                "page": page.get("page"),
                "heading": page.get("heading"),
                "modality": page.get("modality"),
                "score": round(s, 4),
                "text": str(page.get("text") or "")[:500],
            }
        )
    hits.sort(key=lambda h: -h["score"])
    return hits[:top_k]
