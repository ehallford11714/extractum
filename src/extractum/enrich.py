"""Second pass: revisit insufficient records once the whole project is known.

The first pass reads each file alone, so an unlabeled image has nothing to go
on and is honestly marked insufficient. But by the time every page is indexed,
the project itself may already describe that asset — alt text, a link caption,
a sentence naming the file. That is real evidence written by an author, and it
was simply not visible while the file was being read in isolation.

So this pass resolves what the wider index can now support, and for whatever
stays unresolved it records *why*. A gap with a stated reason is useful; a gap
that is silently filled is not.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from extractum.provenance import ATTRIBUTED, DEGREE_LABEL, INSUFFICIENT, describe

_MD_IMAGE = re.compile(r"!\[([^\]]{0,300})\]\(\s*<?([^)>\s]+)")
_MD_LINK = re.compile(r"(?<!!)\[([^\]]{1,300})\]\(\s*<?([^)>\s]+)")
_HTML_IMG = re.compile(r"<img\b[^>]*>", re.I)
_HTML_ATTR = re.compile(r"\b(alt|src)\s*=\s*[\"']([^\"']*)[\"']", re.I)
_SENTENCE = re.compile(r"[^.!?\n]{0,300}[.!?]")

_TEXTUAL = {"text", "code", "pdf", "markdown", "notebook"}


def _norm_target(target: str) -> str:
    """Strip the decoration around a link target so paths compare equal."""
    t = str(target or "").strip().strip("<>\"'")
    t = t.split("#", 1)[0].split("?", 1)[0]
    t = t.replace("\\", "/").lstrip("./").lstrip("/")
    return t.lower()


def _matches(target: str, rel: str) -> bool:
    t = _norm_target(target)
    r = rel.lower()
    if not t:
        return False
    return t == r or r.endswith("/" + t) or t.endswith("/" + r) or Path(t).name == Path(r).name


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def collect_references(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every place the project's prose points at a file.

    Kept as a flat list rather than a path-keyed map because a target only
    resolves against a specific asset, and matching is fuzzier than equality.
    """
    refs: list[dict[str, Any]] = []
    for page in pages:
        mod = str(page.get("modality") or "")
        if mod not in _TEXTUAL:
            continue
        src = str(page.get("id") or page.get("path") or "")
        text = str(page.get("text") or "")
        if not text:
            continue
        for alt, target in _MD_IMAGE.findall(text):
            refs.append({"target": target, "text": _clean(alt), "form": "alt", "source": src})
        for label, target in _MD_LINK.findall(text):
            refs.append({"target": target, "text": _clean(label), "form": "link", "source": src})
        for tag in _HTML_IMG.findall(text):
            attrs = {k.lower(): v for k, v in _HTML_ATTR.findall(tag)}
            if attrs.get("src"):
                refs.append(
                    {
                        "target": attrs["src"],
                        "text": _clean(attrs.get("alt", "")),
                        "form": "alt",
                        "source": src,
                    }
                )
        refs.append({"target": "", "text": text, "form": "prose", "source": src})
    return refs


def _prose_mention(text: str, rel: str) -> str:
    """The sentence that names this file, if the project has one."""
    name = Path(rel).name
    if name.lower() not in text.lower():
        return ""
    for sentence in _SENTENCE.findall(text):
        if name.lower() in sentence.lower():
            cleaned = _clean(sentence)
            if len(cleaned) > len(name) + 12:
                return cleaned
    return ""


# Alt text was written to describe the asset; a link label names it; a passing
# sentence merely mentions it. Prefer the one written for the job.
_FORM_RANK = {"alt": 0, "link": 1, "prose": 2}


def describe_asset(rel: str, refs: list[dict[str, Any]]) -> dict[str, Any] | None:
    found: list[dict[str, Any]] = []
    for ref in refs:
        if ref["form"] == "prose":
            sentence = _prose_mention(str(ref["text"]), rel)
            if sentence:
                found.append({**ref, "text": sentence})
            continue
        if _matches(str(ref["target"]), rel) and ref["text"]:
            found.append(ref)
    if not found:
        return None
    found.sort(key=lambda r: (_FORM_RANK[r["form"]], -len(r["text"])))
    return found[0]


def _visual_reason(world: dict[str, Any]) -> str:
    """Say what stopped the visual pass, in terms that suggest a remedy."""
    obs = world.get("observation") or {}
    backend = str(world.get("backend") or obs.get("backend") or "")
    if backend in {"", "none"}:
        return str(world.get("reason") or "") or (
            "no frames were decoded — install extractum[video] or check the file"
        )
    frames = int(obs.get("frames") or world.get("frames") or 0)
    if frames <= 1:
        return "a single frame carries no motion evidence, so camera and objects cannot be read"
    cam = obs.get("camera") or {}
    ratio = cam.get("inlier_ratio")
    tracks = int(cam.get("tracks") or 0)
    if tracks < 8:
        return f"only {tracks} track(s) survived; the scene has too little texture to follow"
    if ratio is not None and float(ratio) < 0.35:
        return (
            f"background agreement was {ratio}, too low to separate camera motion "
            "from subject motion"
        )
    if not obs.get("objects"):
        return "no motion cluster held together well enough to call an object"
    return "some parts of the reading are supported, but not all of it"


def second_pass(
    pages: list[dict[str, Any]],
    *,
    visual_worlds: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Resolve what the whole-project view now supports; explain what it does not."""
    refs = collect_references(pages)
    resolved: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []

    for page in pages:
        if str(page.get("stance") or "ok") != INSUFFICIENT:
            continue
        rel = str(page.get("path") or "")
        hit = describe_asset(rel, [r for r in refs if r["source"] != page.get("id")])
        if hit:
            prov = describe(
                ["caption.reference"],
                [hit["source"]],
                subject=f"`{rel}`",
            )
            page["text"] = hit["text"]
            page["heading"] = hit["text"][:80]
            page["source"] = f"reference:{hit['source']}"
            page["stance"] = "ok"
            page["confidence"] = 0.5
            page["provenance"] = prov.to_dict()
            page["enrichment"] = {
                "pass": 2,
                "resolved": True,
                "rule": "caption.reference",
                "form": hit["form"],
                "via": hit["source"],
                "degree": ATTRIBUTED,
                "label": DEGREE_LABEL[ATTRIBUTED],
            }
            resolved.append({"path": rel, "via": hit["source"], "form": hit["form"]})
            continue

        reason = _first_pass_reason(page)
        page["enrichment"] = {"pass": 2, "resolved": False, "reason": reason}
        page["provenance"] = describe(
            [], [], stance=INSUFFICIENT, subject=f"`{rel}`"
        ).to_dict()
        unresolved.append({"path": rel, "reason": reason})

    for world in visual_worlds or []:
        if str(world.get("stance") or "ok") != INSUFFICIENT:
            continue
        reason = _visual_reason(world)
        world["reason"] = reason
        world["enrichment"] = {"pass": 2, "resolved": False, "reason": reason}
        unresolved.append({"path": world.get("path"), "reason": reason})

    return {
        "resolved": resolved,
        "unresolved": unresolved,
        "resolved_count": len(resolved),
        "unresolved_count": len(unresolved),
        "references_seen": sum(1 for r in refs if r["form"] != "prose"),
    }


def _first_pass_reason(page: dict[str, Any]) -> str:
    """Why this stayed insufficient, in the first pass's own words where it has them.

    The indexer knows exactly what it hit — an empty file, a format with no
    text, a missing caption — so restating that beats a generic apology.
    """
    nothing_describes = "and nothing in the project describes it"
    recorded = str(page.get("reason") or "").strip()
    if recorded:
        if recorded == "the file is empty":
            return recorded
        return f"{recorded} {nothing_describes}"
    mod = str(page.get("modality") or "")
    if mod == "image":
        return f"no vision model ran {nothing_describes}"
    if mod == "video":
        return f"the clip was not resolvable {nothing_describes}"
    if not str(page.get("text") or "").strip():
        return "the file is empty"
    return "no source in the index supports a reading of this page"
