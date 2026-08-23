"""Shared path helpers, skip lists, and modality detection."""

from __future__ import annotations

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
PDF_EXT = {".pdf"}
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
}
SIDECAR_EXT = {".txt", ".md", ".caption", ".alt"}


def store_dir(root: Path) -> Path:
    d = Path(root) / ".extractum"
    d.mkdir(parents=True, exist_ok=True)
    return d


def skipped_rel(rel: str) -> bool:
    parts = Path(rel).parts
    return any(p in SKIP_DIRS for p in parts)


def modality_of(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in IMAGE_EXT:
        return "image"
    if ext in VIDEO_EXT:
        return "video"
    if ext in PDF_EXT:
        return "pdf"
    if ext in CODE_EXT:
        return "code"
    if ext in TEXT_EXT:
        return "text"
    name = path.name.lower()
    if name in {"makefile", "dockerfile", "license", "readme"}:
        return "text"
    return "other"


def walk_files(root: Path, *, max_files: int = 4000) -> list[Path]:
    root = Path(root)
    out: list[Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        try:
            rel = p.relative_to(root).as_posix()
        except ValueError:
            continue
        if skipped_rel(rel):
            continue
        out.append(p)
        if len(out) >= max_files:
            break
    return out


def read_text(path: Path, *, limit: int = 200_000) -> str | None:
    try:
        data = path.read_bytes()[:limit]
    except OSError:
        return None
    if b"\x00" in data[:4096]:
        return None
    return data.decode("utf-8", errors="replace")
