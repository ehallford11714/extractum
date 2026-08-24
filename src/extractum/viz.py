"""Offline-capable interactive context-graph visualization (SVG pan/zoom)."""

from __future__ import annotations

import json
from html import escape as _e
from pathlib import Path
from typing import Any

from extractum.paths import store_dir

KIND_COL = {
    "policy": 0,
    "authority": 0,
    "path": 1,
    "file": 1,
    "text": 2,
    "image": 2,
    "video": 2,
    "audio": 2,
    "notebook": 2,
    "document": 2,
    "archive": 2,
    "dataset": 2,
    "model": 2,
    "asset": 2,
    "binary": 2,
    "page": 3,
    "morpheme": 4,
    "domain": 5,
    "type": 5,
    "query": 5,
    "symbol": 4,
    "module": 1,
    "package": 1,
    "entry": 5,
    "cycle": 7,
    "lit": 6,
    "commit": 7,
    "world": 8,
    "shot": 9,
    "window": 9,
    "cut": 9,
    "camera": 10,
    "space": 10,
    "lighting": 10,
    "structure": 10,
    "object": 11,
    "subject": 11,
    "body": 11,
    "support": 11,
    "vector": 12,
    "velocity": 12,
    "motion": 12,
    "feature": 12,
    "interaction": 13,
    "contact": 13,
    "permanence": 13,
    "physics": 14,
    "prediction": 14,
    "surface": 14,
}

KIND_COLOR = {
    "file": "#7aa2f7",
    "path": "#9ece6a",
    "page": "#e0af68",
    "image": "#bb9af7",
    "text": "#7dcfff",
    "morpheme": "#f7768e",
    "domain": "#73daca",
    "type": "#2ac3de",
    "lit": "#ff9e64",
    "commit": "#c0caf5",
    "policy": "#565f89",
    "authority": "#565f89",
    "query": "#cfc9c2",
    "symbol": "#f7768e",
    "module": "#7aa2f7",
    "package": "#9ece6a",
    "entry": "#73daca",
    "cycle": "#ff007c",
    "video": "#bb9af7",
    "audio": "#9d7cd8",
    "notebook": "#e0af68",
    "document": "#7dcfff",
    "archive": "#8c6f4a",
    "dataset": "#41a6b5",
    "model": "#ff9e64",
    "asset": "#565f89",
    "binary": "#6c7086",
    "world": "#73daca",
    "shot": "#41a6b5",
    "window": "#41a6b5",
    "cut": "#914c54",
    "camera": "#ff9e64",
    "space": "#9ece6a",
    "lighting": "#e0af68",
    "structure": "#8c6f4a",
    "object": "#f7768e",
    "subject": "#f7768e",
    "body": "#db4b4b",
    "support": "#9ece6a",
    "vector": "#7dcfff",
    "velocity": "#7dcfff",
    "motion": "#7dcfff",
    "feature": "#394b70",
    "interaction": "#ff007c",
    "contact": "#e0af68",
    "permanence": "#565f89",
    "physics": "#2ac3de",
    "prediction": "#c678dd",
    "surface": "#c678dd",
}


def _layout(nodes: list[dict[str, Any]]) -> dict[str, tuple[float, float]]:
    cols: dict[int, list[dict[str, Any]]] = {}
    for n in nodes:
        c = KIND_COL.get(str(n.get("kind") or ""), 3)
        cols.setdefault(c, []).append(n)
    pos: dict[str, tuple[float, float]] = {}
    for ci, group in cols.items():
        for ri, n in enumerate(group):
            pos[str(n["id"])] = (80.0 + ci * 210.0, 48.0 + ri * 34.0)
    return pos


def render_graph_html(graph: dict[str, Any], *, title: str = "extractum") -> str:
    nodes = list(graph.get("nodes") or [])
    edges = list(graph.get("edges") or [])
    pos = _layout(nodes)
    xs = [p[0] for p in pos.values()] or [0.0]
    ys = [p[1] for p in pos.values()] or [0.0]
    width = max(xs) + 180
    height = max(ys) + 80
    lines: list[str] = []
    for e in edges:
        a = pos.get(str(e.get("source")))
        b = pos.get(str(e.get("target")))
        if not a or not b:
            continue
        rel = _e(str(e.get("rel") or ""))
        lines.append(
            f'<line class="edge" data-rel="{rel}" x1="{a[0]:.1f}" y1="{a[1]:.1f}" '
            f'x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#3b4261" stroke-width="1"/>'
        )
    circles: list[str] = []
    for n in nodes:
        nid = str(n.get("id") or "")
        xy = pos.get(nid)
        if not xy:
            continue
        color = KIND_COLOR.get(str(n.get("kind") or ""), "#7aa2f7")
        lab = _e(str(n.get("label") or nid)[:28])
        kind = _e(str(n.get("kind") or ""))
        fam = _e(str(n.get("family") or ""))
        src = _e(str(n.get("source") or ""))
        st = _e(str(n.get("stance") or ""))
        txt = _e(str(n.get("text") or "")[:240])
        circles.append(
            f'<g class="node" data-id="{_e(nid)}" data-kind="{kind}" data-family="{fam}" '
            f'data-source="{src}" data-stance="{st}" data-label="{lab}" data-text="{txt}">'
            f'<circle cx="{xy[0]:.1f}" cy="{xy[1]:.1f}" r="7" fill="{color}" stroke="#1a1b26" stroke-width="1.2"/>'
            f'<text x="{xy[0] + 12:.1f}" y="{xy[1] + 4:.1f}" fill="#c0caf5" font-size="11">{lab}</text></g>'
        )
    payload = json.dumps({"nodes": nodes, "edges": edges}, default=str)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Extractum graph — {_e(title)}</title>
<style>
:root {{ --bg:#1a1b26; --fg:#c0caf5; --muted:#565f89; --accent:#7aa2f7; }}
html,body {{ margin:0; height:100%; background:var(--bg); color:var(--fg); font:14px/1.4 system-ui,sans-serif; }}
header {{ display:flex; gap:8px; align-items:center; flex-wrap:wrap; padding:8px 12px; border-bottom:1px solid #3b4261; }}
button {{ background:#24283b; color:var(--fg); border:1px solid #3b4261; border-radius:6px; padding:4px 10px; cursor:pointer; }}
button:hover {{ border-color:var(--accent); }}
#stage {{ position:absolute; inset:52px 280px 0 0; overflow:hidden; }}
svg {{ width:100%; height:100%; cursor:grab; }}
svg.drag {{ cursor:grabbing; }}
#panel {{ position:absolute; top:52px; right:0; width:280px; bottom:0; overflow:auto; padding:12px; border-left:1px solid #3b4261; background:#16161e; }}
#panel h2 {{ font-size:13px; margin:0 0 8px; color:var(--accent); }}
.muted {{ color:var(--muted); }}
label.filt {{ margin-right:8px; font-size:12px; }}
</style>
</head>
<body>
<header>
  <strong>extractum</strong>
  <span class="muted">{_e(title)} · {len(nodes)} nodes · {len(edges)} edges</span>
  <button type="button" id="zoomIn" title="Zoom in">+</button>
  <button type="button" id="zoomOut" title="Zoom out">−</button>
  <button type="button" id="fit">Fit</button>
  <button type="button" id="reset">Reset</button>
  <span id="filters"></span>
</header>
<div id="stage">
<svg id="net" viewBox="0 0 {width:.0f} {height:.0f}" data-zoom="1">
{''.join(lines)}
{''.join(circles)}
</svg>
</div>
<aside id="panel">
  <h2>Node</h2>
  <p class="muted">Click a node. Wheel zooms; drag pans. Filters hide kinds.</p>
  <pre id="detail">id / kind / neighbors</pre>
</aside>
<script type="application/json" id="graph-json">{payload}</script>
<script>
(function() {{
  const svg = document.getElementById("net");
  const detail = document.getElementById("detail");
  const data = JSON.parse(document.getElementById("graph-json").textContent);
  const W = {width:.0f}, H = {height:.0f};
  let vb = {{x:0, y:0, w:W, h:H}};
  function apply() {{ svg.setAttribute("viewBox", vb.x+" "+vb.y+" "+vb.w+" "+vb.h); }}
  function zoomAt(cx, cy, factor) {{
    const nw = Math.max(40, Math.min(W*8, vb.w * factor));
    const nh = nw * (H / W);
    const sx = (cx - vb.x) / vb.w, sy = (cy - vb.y) / vb.h;
    vb.w = nw; vb.h = nh;
    vb.x = cx - sx * vb.w; vb.y = cy - sy * vb.h;
    apply();
  }}
  document.getElementById("zoomIn").onclick = () => zoomAt(vb.x+vb.w/2, vb.y+vb.h/2, 0.8);
  document.getElementById("zoomOut").onclick = () => zoomAt(vb.x+vb.w/2, vb.y+vb.h/2, 1.25);
  document.getElementById("fit").onclick = () => {{ vb = {{x:0,y:0,w:W,h:H}}; apply(); }};
  document.getElementById("reset").onclick = () => {{ vb = {{x:0,y:0,w:W,h:H}}; apply(); }};
  svg.addEventListener("wheel", (ev) => {{
    ev.preventDefault();
    const r = svg.getBoundingClientRect();
    const cx = vb.x + (ev.clientX - r.left) / r.width * vb.w;
    const cy = vb.y + (ev.clientY - r.top) / r.height * vb.h;
    zoomAt(cx, cy, ev.deltaY < 0 ? 0.85 : 1.18);
  }}, {{passive:false}});
  let drag = null;
  svg.addEventListener("mousedown", (ev) => {{
    drag = {{x: ev.clientX, y: ev.clientY, vx: vb.x, vy: vb.y}};
    svg.classList.add("drag");
  }});
  window.addEventListener("mousemove", (ev) => {{
    if (!drag) return;
    const r = svg.getBoundingClientRect();
    vb.x = drag.vx - (ev.clientX - drag.x) / r.width * vb.w;
    vb.y = drag.vy - (ev.clientY - drag.y) / r.height * vb.h;
    apply();
  }});
  window.addEventListener("mouseup", () => {{ drag = null; svg.classList.remove("drag"); }});
  svg.addEventListener("click", (ev) => {{
    const g = ev.target.closest(".node");
    if (!g) return;
    const id = g.getAttribute("data-id");
    const nbs = (data.edges||[]).filter(e => e.source===id || e.target===id)
      .map(e => e.rel + " → " + (e.source===id ? e.target : e.source));
    detail.textContent = [
      "id: " + id,
      "kind: " + g.getAttribute("data-kind"),
      "family: " + g.getAttribute("data-family"),
      "label: " + g.getAttribute("data-label"),
      "source: " + g.getAttribute("data-source"),
      "stance: " + (g.getAttribute("data-stance")||""),
      "text: " + (g.getAttribute("data-text")||""),
      "neighbors:",
      ...(nbs.length ? nbs : ["(none)"])
    ].join("\\n");
  }});
  const kinds = [...new Set((data.nodes||[]).map(n => n.kind).filter(Boolean))].sort();
  const box = document.getElementById("filters");
  kinds.forEach(k => {{
    const l = document.createElement("label");
    l.className = "filt";
    l.innerHTML = '<input type="checkbox" checked data-kind="'+k+'"/> '+k;
    box.appendChild(l);
  }});
  box.addEventListener("change", () => {{
    const on = new Set([...box.querySelectorAll("input:checked")].map(i => i.getAttribute("data-kind")));
    svg.querySelectorAll(".node").forEach(n => {{
      n.style.display = on.has(n.getAttribute("data-kind")) ? "" : "none";
    }});
  }});
  apply();
}})();
</script>
</body>
</html>
"""


def write_graph_html(graph: dict[str, Any], root: Path, *, out: Path | None = None, title: str | None = None) -> Path:
    dest = Path(out) if out else store_dir(root) / "graph.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(render_graph_html(graph, title=title or root.name), encoding="utf-8")
    return dest
