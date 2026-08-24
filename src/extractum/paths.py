"""Shared path helpers, skip lists, and modality detection."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".tox",
    "dist",
    "build",
    "out",
    ".mypy_cache",
    ".pytest_cache",
    ".extractum",
    ".codeevolve",
    ".eggs",
    ".idea",
    ".vs",
}

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".ico", ".tif", ".tiff"}
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".mpg", ".mpeg", ".wmv"}
AUDIO_EXT = {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac", ".wma", ".aiff", ".opus"}
PDF_EXT = {".pdf"}
NOTEBOOK_EXT = {".ipynb"}
OFFICE_EXT = {".docx", ".pptx", ".xlsx", ".odt", ".odp", ".ods", ".doc", ".ppt", ".xls", ".rtf"}
ARCHIVE_EXT = {
    ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".jar", ".whl", ".war",
}
DATA_EXT = {
    ".parquet", ".arrow", ".feather", ".avro", ".orc", ".npy", ".npz", ".h5", ".hdf5",
    ".pkl", ".pickle", ".db", ".sqlite", ".sqlite3", ".mat", ".sav", ".dta",
}
SEQUENCE_EXT = {".fa", ".fasta", ".fna", ".faa", ".ffn", ".frn", ".fas"}
FONT_EXT = {".ttf", ".otf", ".woff", ".woff2", ".eot"}
BINARY_EXT = {
    ".exe", ".dll", ".so", ".dylib", ".bin", ".o", ".a", ".lib", ".obj", ".class",
    ".pyc", ".pyd", ".wasm", ".node", ".msi", ".dmg", ".iso", ".img", ".pdb",
}
MODEL_EXT = {".onnx", ".pt", ".pth", ".safetensors", ".gguf", ".ggml", ".tflite", ".pb", ".caffemodel"}
CODE_EXT = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".rb",
    ".php",
    ".cs",
    ".cpp",
    ".c",
    ".h",
    ".hpp",
    ".swift",
    ".scala",
    ".sql",
    ".proto",
    ".sh",
    ".ps1",
}
TEXT_EXT = {
    ".md",
    ".txt",
    ".rst",
    ".csv",
    ".tsv",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
    ".xml",
    ".html",
    ".css",
    ".tex",
    ".bib",
    ".org",
    ".adoc",
    ".caption",
    ".alt",
}
SIDECAR_EXT = {".txt", ".md", ".caption", ".alt"}

# Files that carry no prose of their own. Naming them here keeps the reader
# from mistaking "we could not read it" for "it was not worth reading".
OPAQUE_MODALITIES = {"archive", "data", "font", "binary", "model", "audio", "office", "other"}

_EXT_MODALITY: list[tuple[frozenset[str], str]] = [
    (frozenset(IMAGE_EXT), "image"),
    (frozenset(VIDEO_EXT), "video"),
    (frozenset(AUDIO_EXT), "audio"),
    (frozenset(PDF_EXT), "pdf"),
    (frozenset(NOTEBOOK_EXT), "notebook"),
    (frozenset(OFFICE_EXT), "office"),
    (frozenset(ARCHIVE_EXT), "archive"),
    (frozenset(DATA_EXT), "data"),
    (frozenset(SEQUENCE_EXT), "sequence"),
    (frozenset(FONT_EXT), "font"),
    (frozenset(MODEL_EXT), "model"),
    (frozenset(BINARY_EXT), "binary"),
]

_NAMED_TEXT = {
    "makefile", "dockerfile", "license", "licence", "readme", "changelog", "authors",
    "notice", "copying", "contributing", "codeowners", "procfile", "gemfile", "rakefile",
    "vagrantfile", "jenkinsfile", "brewfile", "pipfile", "justfile", "cmakelists.txt",
}


def safe_visual_key(rel: str) -> str:
    """Stable folder name for one image or clip under `.extractum/visual/`."""
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", rel)[:80]


def store_dir(root: Path) -> Path:
    d = Path(root) / ".extractum"
    d.mkdir(parents=True, exist_ok=True)
    return d


def skipped_rel(rel: str) -> bool:
    parts = Path(rel).parts
    return any(p in SKIP_DIRS for p in parts)


def modality_of(path: Path) -> str:
    ext = path.suffix.lower()
    for exts, modality in _EXT_MODALITY:
        if ext in exts:
            return modality
    if ext in CODE_EXT:
        return "code"
    if ext in TEXT_EXT:
        return "text"
    name = path.name.lower()
    if name in _NAMED_TEXT or name.startswith("."):
        # Dotfiles are configuration, which is text worth indexing.
        return "text"
    return "other"


@dataclass
class Scan:
    """A walk of the tree, including what it could not reach.

    A partial scan that does not say it is partial reads exactly like a
    complete one, so the truncation flag travels with the files.
    """

    files: list[Path] = field(default_factory=list)
    truncated: bool = False
    total_seen: int = 0
    skipped_dirs: int = 0
    unreadable: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "file_count": len(self.files),
            "total_seen": self.total_seen,
            "truncated": self.truncated,
            "skipped_dirs": self.skipped_dirs,
            "unreadable": self.unreadable[:20],
        }


def scan_tree(root: Path, *, max_files: int = 20000) -> Scan:
    """Walk every file under root, reporting rather than hiding the limit."""
    root = Path(root)
    scan = Scan()
    seen_skipped: set[str] = set()
    for p in sorted(root.rglob("*")):
        try:
            if not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
        except (OSError, ValueError):
            scan.unreadable.append(str(p))
            continue
        if skipped_rel(rel):
            parts = Path(rel).parts
            for part in parts[:-1]:
                if part in SKIP_DIRS:
                    seen_skipped.add(part)
                    break
            continue
        scan.total_seen += 1
        if len(scan.files) >= max_files:
            scan.truncated = True
            continue
        scan.files.append(p)
    scan.skipped_dirs = len(seen_skipped)
    return scan


def walk_files(root: Path, *, max_files: int = 20000) -> list[Path]:
    return scan_tree(root, max_files=max_files).files


_PRINTABLE = frozenset(bytes(range(32, 127)) + b"\n\r\t\f\b")


def looks_binary(data: bytes) -> bool:
    """A NUL byte, or enough unprintable bytes that decoding is guesswork."""
    if not data:
        return False
    if b"\x00" in data:
        return True
    return sum(b not in _PRINTABLE for b in data) / len(data) > 0.30


def read_text(path: Path, *, limit: int = 200_000) -> str | None:
    try:
        data = path.read_bytes()[:limit]
    except OSError:
        return None
    if looks_binary(data[:8192]):
        return None
    return data.decode("utf-8", errors="replace")
