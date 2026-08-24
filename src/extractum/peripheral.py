"""Grounded peripheral web context. Never proof a project file exists."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
from pathlib import Path
from typing import Any

from extractum.embed import unique_terms
from extractum.paths import store_dir
from extractum.research import FetchFn, _disabled, http_get
from extractum.sequence import _ACC, _GENE, _NOT_GENE, parse_header_tokens

# Format / ontology words are too generic to send to the web on their own.
_GENERIC = {
    "gene", "genome", "protein", "cancer", "tumor", "tumour", "mutation", "variant",
    "fasta", "fastq", "exon", "accession", "cds", "paper", "dataset", "model",
    "test", "src", "lib", "docs", "readme", "data", "file", "project", "research",
    "biology", "sequence", "software", "auth", "login", "class", "function",
    "module", "import", "image", "video", "notebook", "abstract", "doi", "cite",
    "survey", "experiment", "hypothesis", "preprint", "alignment", "transcript",
    "nucleotide", "refseq", "breast", "oncogene", "carcinoma",
}

_BIO_PATH = {"biology", "cancer", "sequence"}
_MAX_ANCHORS = 8
_MAX_WIKI = 8
_MAX_EPMC = 4
_MAX_NCBI = 3


def _norm(term: str) -> str:
    return re.sub(r"\s+", " ", (term or "").strip())


def _term_in_blob(term: str, blob: str) -> bool:
    if not term or not blob:
        return False
    t = term.lower()
    b = blob.lower()
    if _ACC.search(term):
        return t.split(".")[0] in b
    return re.search(rf"\b{re.escape(t)}\b", b) is not None


def extract_anchors(
    pages: list[dict[str, Any]] | None,
    *,
    domain: dict[str, Any] | None = None,
) -> list[dict[str, str]]:
    """Project-specific terms worth asking the web about.

    Gene symbols and RefSeq accessions come from FASTA headers and prose.
    Ontology keywords that are just format words are dropped — searching
    'cancer' or 'fasta' is not grounding.
    """
    found: list[dict[str, str]] = []
    seen: set[str] = set()

    def add(term: str, kind: str, page: str, path: str) -> None:
        key = term.lower()
        if not term or key in seen or key in {g.lower() for g in _NOT_GENE}:
            return
        seen.add(key)
        found.append({"term": term, "kind": kind, "page": page, "path": path})

    for page in pages or []:
        pid = str(page.get("id") or "")
        path = str(page.get("path") or "")
        blob = " ".join(
            str(page.get(k) or "") for k in ("heading", "text")
        )
        if str(page.get("modality") or "") == "sequence":
            acc, gene = parse_header_tokens(blob)
            if acc:
                add(acc, "accession", pid, path)
            if gene:
                add(gene, "gene", pid, path)
        for m in _ACC.finditer(blob):
            add(m.group(1), "accession", pid, path)
        if str(page.get("modality") or "") in {"text", "sequence", "notebook"}:
            for m in _GENE.finditer(blob):
                token = m.group(1)
                if token.upper() in _NOT_GENE:
                    continue
                add(token, "gene", pid, path)

    d = domain or {}
    for raw in list(d.get("matched") or []):
        term = _norm(str(raw))
        if len(term) < 3 or term.lower() in _GENERIC:
            continue
        add(term, "domain", "", "")

    return found[:_MAX_ANCHORS]


def _is_bio(anchors: list[dict[str, str]], domain: dict[str, Any] | None) -> bool:
    if any(a.get("kind") in {"gene", "accession"} for a in anchors):
        return True
    path = {str(p).lower() for p in (domain or {}).get("type_path") or []}
    return bool(path & _BIO_PATH)


def _parse_wikipedia(body: str, term: str) -> dict[str, Any] | None:
    data = json.loads(body)
    if data.get("type") in {"disambiguation", "https://mediawiki.org/wiki/HyperSwitch/errors/not_found"}:
        return None
    title = str(data.get("title") or "").strip()
    extract = str(data.get("extract") or "").strip()
    urls = data.get("content_urls") or {}
    desktop = urls.get("desktop") if isinstance(urls, dict) else {}
    url = str((desktop or {}).get("page") or "")
    if not title or not extract or not url:
        return None
    return {
        "id": f"web:wikipedia:{title.replace(' ', '_')}",
        "title": title,
        "url": url,
        "year": "",
        "venue": "Wikipedia",
        "snippet": extract[:400],
        "source": "wikipedia",
        "confidence": 0.55,
        "stance": "external",
        "degree": 3,
        "keywords": unique_terms([title, extract], cap=12),
    }


def _parse_europepmc(body: str) -> list[dict[str, Any]]:
    data = json.loads(body)
    out: list[dict[str, Any]] = []
    for row in ((data.get("resultList") or {}).get("result")) or []:
        title = re.sub(r"<[^>]+>", "", str(row.get("title") or "")).strip()
        if not title:
            continue
        doi = str(row.get("doi") or "")
        pmid = str(row.get("pmid") or row.get("id") or "")
        url = f"https://doi.org/{doi}" if doi else (f"https://europepmc.org/article/MED/{pmid}" if pmid else "")
        if not url:
            continue
        snippet = str(row.get("abstractText") or title)[:400]
        out.append(
            {
                "id": f"web:europepmc:{pmid or doi or title[:20]}",
                "title": title,
                "url": url,
                "year": str(row.get("pubYear") or ""),
                "venue": str(row.get("journalTitle") or "Europe PMC"),
                "snippet": snippet,
                "source": "europepmc",
                "confidence": 0.7,
                "stance": "external",
                "degree": 3,
                "keywords": unique_terms([title, snippet], cap=12),
            }
        )
    return out


def _parse_esearch(body: str) -> str:
    data = json.loads(body)
    ids = ((data.get("esearchresult") or {}).get("idlist")) or []
    return str(ids[0]) if ids else ""


def _parse_esummary(body: str, accession: str) -> dict[str, Any] | None:
    data = json.loads(body)
    result = data.get("result") or {}
    uids = result.get("uids") or []
    row = result.get(str(uids[0])) if uids else None
    if not isinstance(row, dict):
        return None
    title = str(row.get("title") or "").strip()
    acc = str(row.get("accessionversion") or accession)
    if not title:
        return None
    url = f"https://www.ncbi.nlm.nih.gov/nuccore/{acc}"
    snippet = f"{acc} {title} length={row.get('slen') or '?'} {row.get('organism') or ''}".strip()
    return {
        "id": f"web:ncbi:{acc}",
        "title": f"{acc} {title}",
        "url": url,
        "year": str(row.get("updatedate") or "")[:4],
        "venue": "NCBI nuccore",
        "snippet": snippet[:400],
        "source": "ncbi",
        "confidence": 0.8,
        "stance": "external",
        "degree": 3,
        "keywords": unique_terms([acc, title, snippet], cap=12),
    }


def _safe_get(fetch: FetchFn, url: str) -> str | None:
    try:
        return fetch(url)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, json.JSONDecodeError, KeyError, ValueError):
        return None


def _fetch_hits(
    anchors: list[dict[str, str]],
    *,
    fetch: FetchFn,
    bio: bool,
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    wiki_n = 0
    epmc_n = 0
    ncbi_n = 0
    for anchor in anchors:
        term = anchor["term"]
        if wiki_n < _MAX_WIKI and anchor.get("kind") != "accession":
            q = urllib.parse.quote(term, safe="")
            body = _safe_get(fetch, f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}")
            if body:
                rec = None
                try:
                    rec = _parse_wikipedia(body, term)
                except (json.JSONDecodeError, TypeError, ValueError):
                    rec = None
                if rec:
                    hits.append(rec)
                    wiki_n += 1
        if bio and anchor.get("kind") == "gene" and epmc_n < _MAX_EPMC:
            q = urllib.parse.quote(f'TITLE:"{term}"')
            body = _safe_get(
                fetch,
                f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&pageSize=3&sort=CITED%20desc",
            )
            if body:
                try:
                    got = _parse_europepmc(body)
                except (json.JSONDecodeError, TypeError, ValueError):
                    got = []
                hits.extend(got)
                epmc_n += 1
        if bio and anchor.get("kind") == "accession" and ncbi_n < _MAX_NCBI:
            q = urllib.parse.quote(term)
            search = _safe_get(
                fetch,
                f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=nuccore&term={q}&retmode=json",
            )
            uid = ""
            if search:
                try:
                    uid = _parse_esearch(search)
                except (json.JSONDecodeError, TypeError, ValueError):
                    uid = ""
            if uid:
                summary = _safe_get(
                    fetch,
                    f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=nuccore&id={uid}&retmode=json",
                )
                if summary:
                    try:
                        rec = _parse_esummary(summary, term)
                    except (json.JSONDecodeError, TypeError, ValueError):
                        rec = None
                    if rec:
                        hits.append(rec)
                        ncbi_n += 1
    return hits


def _as_hit(row: dict[str, Any]) -> dict[str, Any]:
    url = str(row.get("url") or "")
    return {
        "id": str(row.get("id") or ""),
        "title": str(row.get("title") or ""),
        "url": url,
        "year": str(row.get("year") or ""),
        "venue": str(row.get("venue") or ""),
        "snippet": str(row.get("snippet") or "")[:400],
        "source": str(row.get("source") or "web"),
        "confidence": float(row.get("confidence") or 0),
        "stance": "external",
        "degree": 3,
        "keywords": list(row.get("keywords") or [])[:12],
    }


def ground_hits(
    hits: list[dict[str, Any]],
    anchors: list[dict[str, str]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Keep hits that share a project term. No shared term → drop."""
    validations: list[dict[str, Any]] = []
    peripheral: list[dict[str, Any]] = []
    seen_val: set[tuple[str, str]] = set()
    seen_per: set[str] = set()
    for raw in hits:
        hit = _as_hit(raw)
        if not hit["url"] or not hit["id"]:
            continue
        blob = f"{hit['title']} {hit['snippet']}"
        matched = [a for a in anchors if _term_in_blob(a["term"], blob)]
        if not matched:
            continue
        page_hits = [a for a in matched if a.get("page")]
        if page_hits:
            for a in page_hits[:2]:
                key = (hit["id"], a["page"], a["term"])
                if key in seen_val:
                    continue
                seen_val.add(key)
                validations.append(
                    {
                        **hit,
                        "term": a["term"],
                        "page": a["page"],
                        "path": a["path"],
                        "role": "validates",
                        "note": "external page mentions the same term as this project file; not sequence identity",
                    }
                )
        else:
            if hit["id"] in seen_per:
                continue
            seen_per.add(hit["id"])
            peripheral.append(
                {
                    **hit,
                    "term": matched[0]["term"],
                    "page": "",
                    "path": "",
                    "role": "peripheral",
                    "note": "shares a project term; not evidence a project file exists",
                }
            )
    return validations[:12], peripheral[:8]


def enrich_peripheral(
    pages: list[dict[str, Any]] | None = None,
    *,
    root: Path | None = None,
    domain: dict[str, Any] | None = None,
    lit: dict[str, Any] | None = None,
    fetch: FetchFn | None = None,
    persist: bool = True,
) -> dict[str, Any]:
    """Validate project terms on the public web. Fail closed offline."""
    anchors = extract_anchors(pages, domain=domain)
    d = domain.to_dict() if domain is not None and hasattr(domain, "to_dict") else (domain or {})
    if not anchors:
        payload = {
            "anchors": [],
            "validations": [],
            "peripheral": [],
            "records": [],
            "stance": "insufficient",
            "reason": "no project terms specific enough to ground a web search",
            "expand_terms": [],
        }
        return payload
    if fetch is None and _disabled():
        payload = {
            "anchors": anchors,
            "validations": [],
            "peripheral": [],
            "records": [],
            "stance": "insufficient",
            "reason": "web disabled (EXTRACTUM_DISABLE_WEB)",
            "expand_terms": [a["term"] for a in anchors],
        }
        if persist and root is not None:
            dest = store_dir(root) / "peripheral"
            dest.mkdir(parents=True, exist_ok=True)
            (dest / "latest.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload

    fetch_fn = fetch or http_get
    hits = _fetch_hits(anchors, fetch=fetch_fn, bio=_is_bio(anchors, d))
    for rec in (lit or {}).get("records") or []:
        if rec.get("url") and rec.get("title"):
            hits.append(rec)

    validations, related = ground_hits(hits, anchors)
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in validations + related:
        rid = row.get("id") or ""
        if not rid or rid in seen:
            continue
        seen.add(rid)
        records.append(row)

    payload = {
        "anchors": anchors,
        "validations": validations,
        "peripheral": related,
        "records": records,
        "stance": "external" if records else "insufficient",
        "reason": "" if records else "no grounded web hit shared a project term",
        "expand_terms": unique_terms(
            [a["term"] for a in anchors]
            + [r.get("title") or "" for r in records[:8]]
            + [k for r in records[:6] for k in (r.get("keywords") or [])],
            cap=24,
        ),
        "note": "web hits are peripheral context; they do not prove sequence identity or that a project file exists",
    }
    if persist and root is not None:
        dest = store_dir(root) / "peripheral"
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "latest.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload
