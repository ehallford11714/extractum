"""Write the complete context graph as absorbable markdown (the agent net)."""

from __future__ import annotations

from collections import defaultdict
from html import escape as _esc
from pathlib import Path
from typing import Any

from extractum.paths import store_dir

DEFAULT_MD = "context.md"
NET_MD = "context_net.md"
SPLIT_AFTER = 400


def _neighbors(graph: dict[str, Any]) -> dict[str, list[tuple[str, str]]]:
    out: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for e in graph.get("edges") or []:
        out[str(e.get("source"))].append((str(e.get("rel")), str(e.get("target"))))
    return out


def render_context_md(
    graph: dict[str, Any],
    *,
    domain: dict[str, Any] | None = None,
    root: Path | str | None = None,
    budget: int | None = None,
) -> str:
    nodes = list(graph.get("nodes") or [])
    edges = list(graph.get("edges") or [])
    neigh = _neighbors(graph)
    d = domain or {}
    label = d.get("label") or "unknown"
    tpath = "/".join(d.get("type_path") or []) or label
    stance = d.get("stance") or ""
    title = Path(root).name if root else (graph.get("source") or "extractum")
    lines = [
        f"# Extractum context graph — {title}",
        "",
        f"**Domain:** `{tpath}`" + (f"  stance=`{stance}`" if stance else ""),
        f"**Net:** {graph.get('node_count', len(nodes))} nodes · {graph.get('edge_count', len(edges))} edges · backend `{graph.get('backend') or 'extractum'}`",
        "",
        "## How to use",
        "",
        "Load this file as the complete context graph net. Cite node `id` values as evidence. "
        "Do not invent why a line exists; silent git records and unlabeled images are `insufficient`. "
        "Literature nodes bolster search vocabulary — they are not proof a project file exists. "
        "Falsifier: not in index / insufficient.",
        "",
        "## Families",
        "",
    ]
    fams = graph.get("families") or {}
    kinds = graph.get("kinds") or {}
    lines.append("- families: " + ", ".join(f"`{k}`={v}" for k, v in fams.items()) or "(none)")
    lines.append("- kinds: " + ", ".join(f"`{k}`={v}" for k, v in kinds.items()) or "(none)")
    lines.append("")

    mermaid_ok = len(nodes) <= 48 and len(edges) <= 80
    if mermaid_ok:
        lines += ["## Mermaid spine", "", "```mermaid", "graph LR"]
        for e in edges[:80]:
            a = str(e.get("source") or "").replace('"', "'")
            b = str(e.get("target") or "").replace('"', "'")
            rel = str(e.get("rel") or "rel")
            lines.append(f'  "{_esc(a)}" -->|{rel}| "{_esc(b)}"')
        lines += ["```", ""]
    else:
        lines += [
            "## Mermaid spine",
            "",
            "_Graph is large; mermaid omitted so the net is not truncated. Full adjacency is below._",
            "",
        ]

    lines += ["## Net", ""]
    body: list[str] = []
    for n in nodes:
        nid = str(n.get("id") or "")
        kind = n.get("kind") or ""
        lab = str(n.get("label") or nid).replace("\n", " ")
        src = n.get("source") or ""
        st = n.get("stance") or ""
        conf = n.get("confidence")
        extra = []
        if src:
            extra.append(f"source=`{src}`")
        if st:
            extra.append(f"stance=`{st}`")
        if conf is not None:
            extra.append(f"confidence={conf}")
        meta = " ".join(extra)
        body.append(f"### `{nid}`")
        body.append("")
        body.append(f"- kind: `{kind}` · family: `{n.get('family') or ''}` · label: {lab}")
        if meta:
            body.append(f"- {meta}")
        text = str(n.get("text") or "").strip()
        if text and text != lab:
            clip = text.replace("\n", " ")[:280]
            body.append(f"- text: {clip}")
        nbs = neigh.get(nid) or []
        if nbs:
            body.append("- neighbors:")
            for rel, tgt in nbs:
                body.append(f"  - `{rel}` → `{tgt}`")
        else:
            body.append("- neighbors: _(none)_")
        body.append("")

    truncated = False
    if budget is not None:
        packed = "\n".join(lines + body)
        if len(packed) > budget:
            truncated = True
            keep = []
            acc = "\n".join(lines)
            for para in body:
                if len(acc) + len(para) + 80 > budget:
                    break
                keep.append(para)
                acc += "\n" + para
            body = keep
            body += ["", f"_truncated=true — remaining net in `{NET_MD}` / `graph.json`._", ""]

    lines.extend(body)
    if truncated:
        lines.append("truncated: true")
    return "\n".join(lines).rstrip() + "\n"


def write_context_md(
    graph: dict[str, Any],
    root: Path,
    *,
    domain: dict[str, Any] | None = None,
    out: Path | None = None,
    budget: int | None = None,
) -> dict[str, str]:
    dest_dir = store_dir(root)
    main = Path(out) if out else dest_dir / DEFAULT_MD
    main.parent.mkdir(parents=True, exist_ok=True)
    text = render_context_md(graph, domain=domain, root=root, budget=budget)
    paths = {"context_md": str(main)}
    if budget is not None and "truncated=true" in text:
        full = render_context_md(graph, domain=domain, root=root, budget=None)
        net = dest_dir / NET_MD
        net.write_text(full, encoding="utf-8")
        paths["context_net_md"] = str(net)
        text = text.rstrip() + f"\n\nAlso load `{NET_MD}` for the uncapped net.\n"
    main.write_text(text, encoding="utf-8")
    return paths
