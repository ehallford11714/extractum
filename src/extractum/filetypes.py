"""Identify and read any file, including the ones that carry no prose.

A directory scan is only complete if the formats it cannot read are still
accounted for. An unreadable file is not a missing file: its type, size, and
structure are all observable, and saying so is more useful than indexing its
name as though the name were content.

Extension is a claim by whoever named the file. Content is not. Where the two
disagree, this module reports both.
"""

from __future__ import annotations

import json
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from extractum.paths import looks_binary, modality_of
from extractum.sequence import looks_fasta

_SAMPLE = 8192

# (offset, signature, format, modality)
_MAGIC: tuple[tuple[int, bytes, str, str], ...] = (
    (0, b"\x89PNG\r\n\x1a\n", "png", "image"),
    (0, b"\xff\xd8\xff", "jpeg", "image"),
    (0, b"GIF87a", "gif", "image"),
    (0, b"GIF89a", "gif", "image"),
    (0, b"BM", "bmp", "image"),
    (0, b"%PDF", "pdf", "pdf"),
    (0, b"\x1f\x8b", "gzip", "archive"),
    (0, b"PK\x03\x04", "zip", "archive"),
    (0, b"7z\xbc\xaf\x27\x1c", "7z", "archive"),
    (0, b"Rar!", "rar", "archive"),
    (0, b"\xfd7zXZ", "xz", "archive"),
    (0, b"BZh", "bzip2", "archive"),
    (0, b"SQLite format 3\x00", "sqlite", "data"),
    (0, b"\x93NUMPY", "npy", "data"),
    (0, b"\x89HDF\r\n\x1a\n", "hdf5", "data"),
    (0, b"PAR1", "parquet", "data"),
    (0, b"ARROW1", "arrow", "data"),
    (0, b"\x7fELF", "elf", "binary"),
    (0, b"MZ", "pe", "binary"),
    (0, b"\xca\xfe\xba\xbe", "java-class", "binary"),
    (0, b"\xcf\xfa\xed\xfe", "mach-o", "binary"),
    (0, b"\xce\xfa\xed\xfe", "mach-o", "binary"),
    (0, b"\x00asm", "wasm", "binary"),
    (0, b"ID3", "mp3", "audio"),
    (0, b"OggS", "ogg", "audio"),
    (0, b"fLaC", "flac", "audio"),
    (0, b"wOFF", "woff", "font"),
    (0, b"wOF2", "woff2", "font"),
    (0, b"OTTO", "otf", "font"),
    (0, b"\x00\x01\x00\x00\x00", "ttf", "font"),
    (0, b"ORC", "orc", "data"),
    (0, b"Obj\x01", "avro", "data"),
    (4, b"ftyp", "mp4", "video"),
    (257, b"ustar", "tar", "archive"),
)

# A zip is a container; what it holds decides what it is.
_ZIP_MEMBERS: tuple[tuple[str, str, str], ...] = (
    ("word/document.xml", "docx", "office"),
    ("ppt/presentation.xml", "pptx", "office"),
    ("xl/workbook.xml", "xlsx", "office"),
    ("content.xml", "opendocument", "office"),
    ("AndroidManifest.xml", "apk", "binary"),
)


@dataclass
class FileType:
    modality: str
    fmt: str
    source: str  # "magic" | "extension" | "empty"
    binary: bool
    size: int
    mismatch: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "modality": self.modality,
            "format": self.fmt,
            "typed_by": self.source,
            "binary": self.binary,
            "size": self.size,
            "extension_mismatch": self.mismatch,
        }


def sniff(path: Path) -> FileType:
    """Type a file by its bytes first, falling back to its name."""
    try:
        size = path.stat().st_size
    except OSError:
        size = 0
    head = b""
    tail = b""
    try:
        with path.open("rb") as fh:
            head = fh.read(_SAMPLE)
            if size > 257:
                fh.seek(257)
                tail = fh.read(8)
    except OSError:
        pass

    by_ext = modality_of(path)
    if size == 0:
        return FileType(by_ext, "empty", "empty", False, 0)

    for offset, sig, fmt, modality in _MAGIC:
        probe = head if offset == 0 else (tail if offset == 257 else head[offset : offset + len(sig)])
        if offset == 0 and head.startswith(sig):
            pass
        elif offset == 257 and tail.startswith(sig):
            pass
        elif offset not in (0, 257) and probe == sig:
            pass
        else:
            continue
        if fmt == "zip":
            fmt, modality = _zip_flavor(path)
        return FileType(
            modality,
            fmt,
            "magic",
            looks_binary(head),
            size,
            mismatch=_mismatch(by_ext, modality),
        )

    if looks_fasta(head):
        return FileType(
            "sequence",
            "fasta",
            "magic",
            False,
            size,
            mismatch=_mismatch(by_ext, "sequence"),
        )

    binary = looks_binary(head)
    if binary and by_ext in {"text", "code"}:
        # The name says text but the bytes disagree; trust the bytes.
        return FileType("binary", "unknown-binary", "magic", True, size, mismatch=True)
    return FileType(by_ext, path.suffix.lower().lstrip(".") or "no-extension", "extension", binary, size)


def _mismatch(by_ext: str, by_magic: str) -> bool:
    if by_ext == by_magic:
        return False
    # An archive-backed office file and a plain zip are the same bytes; that is
    # a container fact, not a lie about the file.
    return not {by_ext, by_magic} <= {"archive", "office", "binary", "other"}


def _zip_flavor(path: Path) -> tuple[str, str]:
    try:
        with zipfile.ZipFile(path) as zf:
            names = set(zf.namelist()[:400])
    except Exception:
        return "zip", "archive"
    for member, fmt, modality in _ZIP_MEMBERS:
        if member in names:
            return fmt, modality
    return "zip", "archive"


def archive_listing(path: Path, *, limit: int = 60) -> list[str]:
    """Member names only — the structure is observable without extracting."""
    try:
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as zf:
                return [i.filename for i in zf.infolist()[:limit] if not i.is_dir()]
    except Exception:
        return []
    try:
        import tarfile

        if tarfile.is_tarfile(path):
            with tarfile.open(path) as tf:
                out = []
                for member in tf:
                    if member.isfile():
                        out.append(member.name)
                    if len(out) >= limit:
                        break
                return out
    except Exception:
        return []
    return []


def notebook_text(path: Path, *, max_cells: int = 200) -> str:
    """Markdown and code cells, which is where a notebook keeps its meaning."""
    try:
        payload = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""
    cells = payload.get("cells")
    if not isinstance(cells, list):
        return ""
    parts: list[str] = []
    for cell in cells[:max_cells]:
        if not isinstance(cell, dict):
            continue
        source = cell.get("source")
        body = "".join(source) if isinstance(source, list) else str(source or "")
        body = body.strip()
        if not body:
            continue
        kind = str(cell.get("cell_type") or "")
        parts.append(body if kind == "markdown" else f"```\n{body}\n```")
    return "\n\n".join(parts)


_XML_TEXT = re.compile(rb"<(?:w:t|a:t|t)(?:\s[^>]*)?>(.*?)</(?:w:t|a:t|t)>", re.S)
_XML_TAG = re.compile(rb"<[^>]+>")

_OFFICE_PARTS = {
    "docx": ("word/document.xml",),
    "pptx": None,  # every slide
    "xlsx": ("xl/sharedStrings.xml",),
    "opendocument": ("content.xml",),
}


def office_text(path: Path, fmt: str, *, limit: int = 40000) -> str:
    """Pull the runs of text out of an OOXML/ODF container.

    These formats are zipped XML, so the words are readable without adding a
    dependency; anything that fails simply yields nothing rather than a guess.
    """
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            if fmt == "pptx":
                targets = [n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
                targets.sort()
            else:
                wanted = _OFFICE_PARTS.get(fmt) or ()
                targets = [n for n in wanted if n in names]
            chunks: list[str] = []
            for name in targets[:80]:
                raw = zf.read(name)
                found = [m.group(1) for m in _XML_TEXT.finditer(raw)]
                if not found and fmt == "opendocument":
                    found = [_XML_TAG.sub(b" ", raw)]
                for piece in found:
                    text = _XML_TAG.sub(b"", piece).decode("utf-8", errors="replace").strip()
                    if text:
                        chunks.append(text)
                if sum(len(c) for c in chunks) > limit:
                    break
    except Exception:
        return ""
    return " ".join(chunks)[:limit]


def _human(size: int) -> str:
    step = 1024.0
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < step or unit == "GB":
            return f"{value:.0f}{unit}" if unit == "B" else f"{value:.1f}{unit}"
        value /= step
    return f"{value:.1f}GB"


def describe(path: Path, ft: FileType, *, members: list[str] | None = None) -> str:
    """State what is observable about a file that carries no prose.

    This is deliberately not a caption. It records format, size, and structure,
    which were measured, and says plainly that the contents were not read.
    """
    bits = [f"{ft.fmt} {ft.modality}", _human(ft.size)]
    if ft.mismatch:
        bits.append(f"extension says {path.suffix.lower() or 'none'}, bytes say {ft.fmt}")
    if members:
        bits.append(f"{len(members)} member(s): " + ", ".join(members[:12]))
    head = " · ".join(bits)
    return f"{path.name}\n{head}\n[insufficient: {ft.fmt} carries no text to read]"
