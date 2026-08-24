"""Open a local path or clone GitHub (owner/name or URL) into a cache."""

from __future__ import annotations

import hashlib
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

_GH_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
    re.I,
)
_GH_SSH_RE = re.compile(r"^git@github\.com:([^/]+)/([^/]+?)(?:\.git)?$", re.I)


@dataclass
class ProjectRef:
    root: Path
    display: str
    origin: str  # local | github
    owner_repo: tuple[str, str] | None = None

    def to_dict(self) -> dict:
        return {
            "root": str(self.root),
            "display": self.display,
            "origin": self.origin,
            "owner_repo": "/".join(self.owner_repo) if self.owner_repo else None,
        }


def parse_github(spec: str) -> tuple[str, str] | None:
    s = spec.strip().rstrip("/")
    m = _GH_RE.match(s) or _GH_SSH_RE.match(s)
    if m:
        owner, repo = m.group(1), m.group(2)
        if repo.endswith(".git"):
            repo = repo[:-4]
        return owner, repo
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", s) and "\\" not in s:
        a, b = s.split("/", 1)
        return a, b
    return None


def _cache_root() -> Path:
    root = Path.home() / ".extractum" / "repos"
    root.mkdir(parents=True, exist_ok=True)
    return root


def clone_or_update(owner: str, repo: str, *, depth: int = 80) -> Path:
    key = hashlib.sha1(f"{owner}/{repo}".encode()).hexdigest()[:12]
    dest = _cache_root() / f"{owner}__{repo}__{key}"
    url = f"https://github.com/{owner}/{repo}.git"
    if (dest / ".git").is_dir():
        subprocess.run(
            ["git", "-C", str(dest), "fetch", "--depth", str(depth), "origin"],
            capture_output=True,
            text=True,
            check=False,
        )
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["git", "clone", f"--depth={depth}", url, str(dest)],
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git clone failed for {url}")
    return dest


def resolve_project(spec: str | Path, *, depth: int = 80) -> ProjectRef:
    raw = str(spec).strip()
    p = Path(raw).expanduser()
    if p.exists():
        root = p.resolve()
        return ProjectRef(root=root, display=str(root), origin="local")
    gh = parse_github(raw)
    if gh is not None:
        path = clone_or_update(gh[0], gh[1], depth=depth)
        return ProjectRef(
            root=path,
            display=f"https://github.com/{gh[0]}/{gh[1]}",
            origin="github",
            owner_repo=gh,
        )
    raise FileNotFoundError(f"Not a local path or GitHub spec: {spec}")


def git_log(root: Path, *, max_commits: int = 80) -> list[dict]:
    """Return commit rows from git. Empty if not a repo. Does not invent intent."""
    if not (Path(root) / ".git").exists():
        return []
    fmt = "%H%x09%P%x09%an%x09%aI%x09%s"
    proc = subprocess.run(
        ["git", "-C", str(root), "log", f"--max-count={max_commits}", f"--format={fmt}"],
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        return []
    rows: list[dict] = []
    for line in proc.stdout.splitlines():
        parts = line.split("\t", 4)
        if len(parts) < 5:
            continue
        sha, parents, author, when, subject = parts
        rows.append(
            {
                "id": sha,
                "parents": [p for p in parents.split() if p],
                "author": author,
                "when": when,
                "subject": subject,
                "stance": "insufficient",
            }
        )
    return rows


def git_file_churn(root: Path, *, max_commits: int = 80) -> list[dict]:
    """Files that appear in the last N commits, with a count. No intent."""
    if not (Path(root) / ".git").exists():
        return []
    proc = subprocess.run(
        ["git", "-C", str(root), "log", f"--max-count={max_commits}", "--name-only", "--pretty=format:"],
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        return []
    counts: dict[str, int] = {}
    for line in proc.stdout.splitlines():
        rel = line.strip().replace("\\", "/")
        if not rel or rel.startswith(".git/") or "/.git/" in rel:
            continue
        counts[rel] = counts.get(rel, 0) + 1
    return [
        {"path": path, "commits": n, "stance": "ok", "rule": "git.churn"}
        for path, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:24]
    ]
