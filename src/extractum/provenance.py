"""Provenance degrees: how far a statement sits from the thing it describes.

Degree is *distance*, not quality. A low degree means few steps stand between
the asset and the claim, so a reader knows exactly what would have to be wrong
for the claim to be wrong. Corroboration is tracked separately and counts
independent sources, because one source repeated ten times is still one source.

Every morpheme is built by a named rule, and every rule declares what it did,
what it did it to, and — the part that keeps the graph honest — what it does
*not* establish.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

OBSERVED = 0
DERIVED = 1
ATTRIBUTED = 2
EXTERNAL = 3

INSUFFICIENT = "insufficient"

DEGREE_LABEL = {
    OBSERVED: "observed",
    DERIVED: "derived",
    ATTRIBUTED: "attributed",
    EXTERNAL: "external",
}

DEGREE_MEANING = {
    "observed": "read directly off the asset",
    "derived": "computed from an observation by a fixed rule",
    "attributed": "stated about the asset by another source",
    "external": "carried in from outside the project",
    INSUFFICIENT: "nothing observed supports this",
}


@dataclass(frozen=True)
class Rule:
    """One construction that can produce a morpheme."""

    id: str
    degree: int
    construction: str
    basis: str
    caveat: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "degree": self.degree,
            "label": DEGREE_LABEL[self.degree],
            "construction": self.construction,
            "basis": self.basis,
            "caveat": self.caveat,
        }


_RULES: tuple[Rule, ...] = (
    Rule(
        "filename.stem",
        DERIVED,
        "tokenized the file name",
        "the path on disk",
        "a name is a label chosen by an author, not a description of content",
    ),
    Rule(
        "heading.text",
        DERIVED,
        "tokenized a document heading",
        "text read from the file",
    ),
    Rule(
        "ident.definition",
        OBSERVED,
        "read a defined name",
        "the parser's definition node",
        "a definition proves the name exists, not what it is for",
    ),
    Rule(
        "ident.declaration",
        DERIVED,
        "tokenized a declaration line",
        "source text read from the file",
        "a declaration proves the name exists, not what it is for",
    ),
    Rule(
        "import.statement",
        OBSERVED,
        "read an import statement",
        "the file's own syntax",
    ),
    Rule(
        "import.resolved",
        DERIVED,
        "resolved an import to a project file",
        "the statement plus the tree",
        "resolution is a rule, not a runtime guarantee",
    ),
    Rule(
        "import.optional",
        OBSERVED,
        "read an import guarded by ImportError",
        "a try/except around the statement",
    ),
    Rule(
        "import.unresolved",
        DERIVED,
        "recorded an import that did not match a file",
        "the statement plus a failed lookup",
        "absence of a file is not proof the name is third-party at runtime",
    ),
    Rule(
        "symbol.definition",
        OBSERVED,
        "read a definition",
        "the parser's definition node",
    ),
    Rule(
        "call.direct",
        DERIVED,
        "resolved a call to a definition",
        "the call site plus the name table",
        "resolution does not follow computed names or getattr",
    ),
    Rule(
        "call.unresolved",
        DERIVED,
        "saw a call whose target did not resolve",
        "the call site",
    ),
    Rule(
        "entry.console_scripts",
        OBSERVED,
        "read a console script from the manifest",
        "pyproject.toml or package.json",
    ),
    Rule(
        "env.getenv",
        OBSERVED,
        "read an environment key from a call",
        "os.getenv or os.environ",
    ),
    Rule(
        "test.imports_subject",
        DERIVED,
        "linked a test file to a project module it imports",
        "the test's import graph",
        "this is subject coverage, not line coverage",
    ),
    Rule(
        "git.churn",
        OBSERVED,
        "counted a file in recent commits",
        "git log --name-only",
        "a count is not a reason the file changed",
    ),
    Rule(
        "ident.module",
        DERIVED,
        "tokenized the module name",
        "the path on disk",
        "a name is a label chosen by an author, not a description of content",
    ),
    Rule(
        "phrase.capitalized",
        DERIVED,
        "matched a capitalized multi-word phrase",
        "prose read from the file",
        "capitalization suggests a proper noun; it does not confirm one",
    ),
    Rule(
        "label.text",
        DERIVED,
        "tokenized body text",
        "text read from the file",
    ),
    Rule(
        "caption.vision",
        ATTRIBUTED,
        "tokenized a caption produced by a vision model",
        "a model's reading of the pixels",
        "the caption is the model's claim, not a measurement",
    ),
    Rule(
        "caption.sidecar",
        ATTRIBUTED,
        "tokenized a caption written beside the asset",
        "a sidecar file an author wrote",
        "the sidecar may be stale relative to the asset",
    ),
    Rule(
        "caption.reference",
        ATTRIBUTED,
        "tokenized prose elsewhere in the project that points at this asset",
        "a link or alt text an author wrote",
        "the author described the asset; the pixels were not read",
    ),
    Rule(
        "clip.visual",
        DERIVED,
        "tokenized a summary measured from the asset's own pixels",
        "frame-by-frame measurement",
        "measurements are image-normalized and carry no real-world scale",
    ),
    Rule(
        "visual.decode",
        OBSERVED,
        "read the asset's own frames",
        "the file's bytes",
    ),
    Rule(
        "visual.measure",
        DERIVED,
        "named a quantity measured from pixels",
        "frame-by-frame measurement",
        "measurements are image-normalized and carry no real-world scale",
    ),
    Rule(
        "visual.prior",
        EXTERNAL,
        "named an assumption the physics pass starts from",
        "a fixed prior, not this asset",
        "a prior is an assumption; it is never evidence about the asset",
    ),
    Rule(
        "lit.record",
        EXTERNAL,
        "tokenized a literature record",
        "a source outside the project",
        "literature is search context and never evidence a file exists",
    ),
)

RULES: dict[str, Rule] = {r.id: r for r in _RULES}

_UNKNOWN = Rule(
    "unknown",
    ATTRIBUTED,
    "recorded without a declared construction",
    "an unlabeled path",
    "the construction is unknown, so the degree is a ceiling, not a measurement",
)


def rule(rule_id: str) -> Rule:
    return RULES.get(rule_id, _UNKNOWN)


@dataclass
class Provenance:
    """Where a statement came from, and how far that is from the asset."""

    degree: int | None
    label: str
    rules: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    corroboration: int = 0
    stance: str = "ok"
    explanation: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "degree": self.degree,
            "label": self.label,
            "meaning": DEGREE_MEANING.get(self.label, ""),
            "rules": list(self.rules),
            "sources": list(self.sources)[:8],
            "corroboration": self.corroboration,
            "stance": self.stance,
            "explanation": self.explanation,
        }


def _independent(sources: list[str]) -> int:
    """Count distinct files, not distinct pages of the same file."""
    return len({str(s).split("#", 1)[0] for s in sources if s})


def describe(
    rule_ids: list[str],
    sources: list[str],
    *,
    stance: str = "ok",
    subject: str = "",
) -> Provenance:
    """Build provenance from the rules that actually fired.

    Degree is the *closest* contributing rule, since the best available
    evidence is what a reader should judge the claim by; the weaker rules stay
    listed so that judgement can be checked.
    """
    ids = [r for r in dict.fromkeys(rule_ids) if r]
    applied = [rule(r) for r in ids] or [_UNKNOWN]
    corroboration = _independent(sources)

    if stance == INSUFFICIENT or not sources:
        prov = Provenance(
            degree=None,
            label=INSUFFICIENT,
            rules=ids,
            sources=list(sources),
            corroboration=corroboration,
            stance=INSUFFICIENT,
        )
        prov.explanation = _sentence(prov, applied, subject=subject)
        return prov

    best = min(applied, key=lambda r: r.degree)
    prov = Provenance(
        degree=best.degree,
        label=DEGREE_LABEL[best.degree],
        rules=ids,
        sources=list(sources),
        corroboration=corroboration,
        stance=stance,
    )
    prov.explanation = _sentence(prov, applied, subject=subject)
    return prov


def _sentence(prov: Provenance, applied: list[Rule], *, subject: str = "") -> str:
    """A sentence a reader can act on, not a restatement of the fields."""
    head = f"{subject}: " if subject else ""
    if prov.label == INSUFFICIENT:
        why = "no source in the index supports it"
        if prov.sources:
            why = "every source it rests on is itself unresolved"
        return f"{head}insufficient — {why}."

    best = min(applied, key=lambda r: r.degree)
    parts = [
        f"{head}{prov.label} (degree {prov.degree}) — {best.construction} from {best.basis}"
    ]
    if prov.corroboration > 1:
        parts.append(f"corroborated across {prov.corroboration} independent files")
    elif prov.corroboration == 1:
        parts.append("a single source, so nothing corroborates it")

    others = [r for r in applied if r.id != best.id]
    if others:
        parts.append("also reached by " + ", ".join(r.construction for r in others[:2]))

    text = "; ".join(parts) + "."
    caveats = list(dict.fromkeys(r.caveat for r in applied if r.caveat))[:2]
    if caveats:
        text += " " + " ".join(c[0].upper() + c[1:] + "." for c in caveats)
    return text


def annotate_morphemes(
    morphemes: list[dict[str, Any]],
    pages: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Attach a provenance degree and a semantic explanation to each morpheme.

    A morpheme is only as sound as the pages under it, so one whose every
    source is an unresolved page is marked insufficient no matter how often it
    was counted. Frequency is not evidence.
    """
    stances = {
        str(p.get("id") or ""): str(p.get("stance") or "ok") for p in pages or []
    }
    out: list[dict[str, Any]] = []
    for m in morphemes:
        row = dict(m)
        sources = [str(s) for s in row.get("sources") or []]
        rules = list(row.get("rules") or []) or _infer_rules(str(row.get("kind") or ""))
        known = [stances.get(s) for s in sources if s in stances]
        stance = INSUFFICIENT if known and all(s == INSUFFICIENT for s in known) else "ok"
        prov = describe(
            rules,
            sources,
            stance=stance,
            subject=f"`{row.get('stem')}` ({row.get('kind')})",
        )
        row["provenance"] = prov.to_dict()
        row["degree"] = prov.degree
        row["explanation"] = prov.explanation
        row["stance"] = prov.stance
        out.append(row)
    return out


_KIND_RULES = {
    "filename": "filename.stem",
    "heading": "heading.text",
    "ident": "ident.definition",
    "phrase": "phrase.capitalized",
    "label": "label.text",
    "caption": "caption.vision",
    "clip": "clip.visual",
}


def _infer_rules(kind: str) -> list[str]:
    if kind.startswith("visual."):
        return ["visual.prior" if kind.endswith((".gravity", ".prior")) else "visual.measure"]
    return [_KIND_RULES.get(kind, "unknown")]


def degree_histogram(morphemes: list[dict[str, Any]]) -> dict[str, int]:
    """How much of the vocabulary sits at each remove from the assets."""
    hist: dict[str, int] = {}
    for m in morphemes:
        label = str((m.get("provenance") or {}).get("label") or INSUFFICIENT)
        hist[label] = hist.get(label, 0) + 1
    return dict(sorted(hist.items(), key=lambda kv: -kv[1]))
