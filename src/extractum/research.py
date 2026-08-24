"""Deep-research literature pass (OpenAlex / Crossref / arXiv). Fail closed offline."""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from extractum.embed import tokenize, unique_terms
from extractum.paths import store_dir

USER_AGENT = "extractum/0.1 (research; stdlib urllib)"
FetchFn = Callable[[str], str]


@dataclass
class LitRecord:
    id: str
    title: str
    url: str = ""
    year: str = ""
    venue: str = ""
    snippet: str = ""
    source: str = ""
    confidence: float = 0.0
    stance: str = "ok"
    keywords: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "url": self.url,
            "year": self.year,
            "venue": self.venue,
            "snippet": self.snippet[:500],
            "source": self.source,
            "confidence": round(self.confidence, 4),
            "stance": self.stance,
            "keywords": list(self.keywords)[:12],
        }


def _disabled() -> bool:
    return os.environ.get("EXTRACTUM_DISABLE_WEB", "").lower() in {"1", "true", "yes"}


def http_get(url: str, *, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return resp.read().decode("utf-8", errors="replace")


def _cache_path(root: Path, query: str, source: str) -> Path:
    key = hashlib.sha256(f"{source}:{query}".encode()).hexdigest()[:16]
    dest = store_dir(root) / "lit"
    dest.mkdir(parents=True, exist_ok=True)
    return dest / f"{source}_{key}.json"


def _load_cache(path: Path) -> dict[str, Any] | None:
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
    return None


def _parse_openalex(body: str) -> list[LitRecord]:
    data = json.loads(body)
    out: list[LitRecord] = []
    for w in data.get("results") or []:
        title = str(w.get("display_name") or "").strip()
        if not title:
            continue
        oid = str(w.get("id") or title)
        loc = w.get("primary_location") or {}
        url = str((loc.get("landing_page_url") if isinstance(loc, dict) else "") or w.get("id") or "")
        year = str(w.get("publication_year") or "")
        venue = ""
        src = loc.get("source") if isinstance(loc, dict) else None
        if isinstance(src, dict):
            venue = str(src.get("display_name") or "")
        abstract = w.get("abstract_inverted_index")
        snippet = title
        if isinstance(abstract, dict):
            pairs: list[tuple[int, str]] = []
            for word, idxs in abstract.items():
                for i in idxs:
                    pairs.append((int(i), str(word)))
            pairs.sort()
            snippet = " ".join(w for _, w in pairs[:80])
        kws = unique_terms([title, venue, snippet], cap=12)
        out.append(
            LitRecord(
                id=f"lit:openalex:{oid.rsplit('/', 1)[-1]}",
                title=title,
                url=url,
                year=year,
                venue=venue,
                snippet=snippet[:400],
                source="openalex",
                confidence=0.75 if url else 0.4,
                stance="ok" if url else "insufficient",
                keywords=kws,
            )
        )
    return out


def _parse_crossref(body: str) -> list[LitRecord]:
    data = json.loads(body)
    items = ((data.get("message") or {}).get("items")) or []
    out: list[LitRecord] = []
    for w in items:
        title_l = w.get("title") or []
        title = str(title_l[0] if title_l else "").strip()
        if not title:
            continue
        doi = str(w.get("DOI") or "")
        url = str(w.get("URL") or (f"https://doi.org/{doi}" if doi else ""))
        year = ""
        issued = (w.get("issued") or {}).get("date-parts") or []
        if issued and issued[0]:
            year = str(issued[0][0])
        venue_l = w.get("container-title") or []
        venue = str(venue_l[0] if venue_l else "")
        snippet = " ".join(w.get("abstract") and [re.sub("<[^>]+>", "", str(w.get("abstract")))] or [title])
        out.append(
            LitRecord(
                id=f"lit:crossref:{doi or hashlib.sha1(title.encode()).hexdigest()[:10]}",
                title=title,
                url=url,
                year=year,
                venue=venue,
                snippet=snippet[:400],
                source="crossref",
                confidence=0.7 if url else 0.35,
                stance="ok" if url else "insufficient",
                keywords=unique_terms([title, venue], cap=12),
            )
        )
    return out


def _parse_arxiv(body: str) -> list[LitRecord]:
    ns = {"a": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(body)
    out: list[LitRecord] = []
    for entry in root.findall("a:entry", ns):
        title = (entry.findtext("a:title", default="", namespaces=ns) or "").strip()
        if not title:
            continue
        url = (entry.findtext("a:id", default="", namespaces=ns) or "").strip()
        published = (entry.findtext("a:published", default="", namespaces=ns) or "")[:4]
        summary = (entry.findtext("a:summary", default="", namespaces=ns) or "").strip()
        aid = url.rsplit("/", 1)[-1] if url else hashlib.sha1(title.encode()).hexdigest()[:10]
        out.append(
            LitRecord(
                id=f"lit:arxiv:{aid}",
                title=re.sub(r"\s+", " ", title),
                url=url,
                year=published,
                venue="arXiv",
                snippet=re.sub(r"\s+", " ", summary)[:400],
                source="arxiv",
                confidence=0.7 if url else 0.35,
                stance="ok" if url else "insufficient",
                keywords=unique_terms([title, summary], cap=12),
            )
        )
    return out


def _fetch_source(
    source: str,
    query: str,
    *,
    fetch: FetchFn,
    per_page: int,
) -> list[LitRecord]:
    q = urllib.parse.quote(query)
    if source == "openalex":
        url = f"https://api.openalex.org/works?search={q}&per_page={per_page}"
        return _parse_openalex(fetch(url))
    if source == "crossref":
        url = f"https://api.crossref.org/works?query={q}&rows={per_page}"
        return _parse_crossref(fetch(url))
    if source == "arxiv":
        url = f"https://export.arxiv.org/api/query?search_query=all:{q}&start=0&max_results={per_page}"
        return _parse_arxiv(fetch(url))
    return []


def research_domain(
    query: str,
    *,
    root: Path | None = None,
    domain_path: list[str] | None = None,
    fetch: FetchFn | None = None,
    sources: list[str] | None = None,
    per_page: int = 5,
    persist: bool = True,
) -> dict[str, Any]:
    """Fetch scholarly hits for a domain query. Never invents citations."""
    terms = unique_terms([query] + list(domain_path or []), cap=12)
    q = " ".join(terms[:8]) or (query or "").strip()
    if not q:
        return {"query": query, "records": [], "reason": "empty query", "stance": "insufficient"}
    if fetch is None and _disabled():
        return {
            "query": q,
            "records": [],
            "reason": "web disabled (EXTRACTUM_DISABLE_WEB)",
            "stance": "insufficient",
        }

    fetch_fn = fetch or http_get
    srcs = sources or ["openalex", "crossref", "arxiv"]
    records: list[LitRecord] = []
    errors: list[str] = []
    cache_root = root or Path.cwd()
    for source in srcs:
        cache = _cache_path(cache_root, q, source)
        cached = _load_cache(cache)
        if cached and cached.get("records"):
            for row in cached["records"]:
                records.append(
                    LitRecord(
                        id=str(row.get("id") or ""),
                        title=str(row.get("title") or ""),
                        url=str(row.get("url") or ""),
                        year=str(row.get("year") or ""),
                        venue=str(row.get("venue") or ""),
                        snippet=str(row.get("snippet") or ""),
                        source=str(row.get("source") or source),
                        confidence=float(row.get("confidence") or 0),
                        stance=str(row.get("stance") or "ok"),
                        keywords=list(row.get("keywords") or []),
                    )
                )
            continue
        try:
            got = _fetch_source(source, q, fetch=fetch_fn, per_page=per_page)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, json.JSONDecodeError, ET.ParseError, KeyError, ValueError) as exc:
            errors.append(f"{source}: {exc}")
            continue
        if persist:
            cache.write_text(json.dumps({"query": q, "records": [r.to_dict() for r in got]}, indent=2), encoding="utf-8")
        records.extend(got)

    # de-dupe by title
    seen: set[str] = set()
    uniq: list[LitRecord] = []
    for r in records:
        key = r.title.lower().strip()
        if not key or key in seen:
            continue
        seen.add(key)
        uniq.append(r)

    payload = {
        "query": q,
        "domain_path": list(domain_path or []),
        "records": [r.to_dict() for r in uniq[:20]],
        "errors": errors,
        "stance": "ok" if uniq else "insufficient",
        "reason": "" if uniq else ("; ".join(errors) or "no literature fetched"),
        "expand_terms": unique_terms(
            [q] + [r.title for r in uniq[:6]] + [k for r in uniq[:6] for k in r.keywords],
            cap=24,
        ),
    }
    if persist and root is not None:
        (store_dir(root) / "lit" / "latest.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def load_lit(root: Path) -> dict[str, Any] | None:
    p = store_dir(root) / "lit" / "latest.json"
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return None


def expand_search_terms(
    query: str,
    *,
    domain: dict[str, Any] | None = None,
    lit: dict[str, Any] | None = None,
    peripheral: dict[str, Any] | None = None,
) -> list[str]:
    parts = [query]
    if domain:
        parts.extend(domain.get("type_path") or [])
        parts.extend(domain.get("matched") or [])
    if lit:
        parts.extend(lit.get("expand_terms") or [])
        for rec in (lit.get("records") or [])[:6]:
            parts.append(str(rec.get("title") or ""))
            parts.extend(rec.get("keywords") or [])
    if peripheral:
        parts.extend(peripheral.get("expand_terms") or [])
        for rec in (peripheral.get("records") or [])[:6]:
            parts.append(str(rec.get("title") or ""))
            parts.append(str(rec.get("term") or ""))
            parts.extend(rec.get("keywords") or [])
    return unique_terms(parts, cap=32)
