"""Visual intelligence: morphemes, surroundings, object physics, and context maps.

Handles stills and video. When altervision is installed its optical-flow physics
net is used; otherwise the native engine in `video_physics` runs. Identity, scale,
and unobserved motion stay `insufficient` — nothing is invented from a filename.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

from extractum.paths import IMAGE_EXT, VIDEO_EXT, safe_visual_key, store_dir
from extractum.video_physics import FALSIFIER, GROUND_Y, SCHEMA, analyze_clip

VISUAL_POLICIES = (
    ("policy:visual-insufficient-if-unobserved", "Do not invent identity, pose, objects, or causes the pixels did not show."),
    ("policy:visual-tracks-are-not-identities", "Flow clusters are objects, not named characters. Identity stays insufficient."),
    ("policy:visual-no-new-objects", "Do not add subjects or props absent from the net."),
    ("policy:visual-no-teleport", "An object's path must stay continuous inside a shot. No jump cuts."),
    ("policy:visual-inertia", "Velocity changes need an observed cause."),
    ("policy:visual-object-permanence", "A lost track dead-reckons; it does not spawn a new object."),
    ("policy:visual-gravity-prior", "Gravity direction is a prior; its magnitude is insufficient without scale."),
    ("policy:visual-scale-insufficient", "Units are image-normalized. Real-world distance and speed are insufficient."),
    ("policy:visual-falsifier-required", "Claims need evidence ids; else falsifier: not observed / insufficient."),
)


def _safe_key(rel: str) -> str:
    return safe_visual_key(rel)


def _try_altervision() -> Any | None:
    try:
        from altervision.physics import extract_physics  # type: ignore

        return extract_physics
    except Exception:
        return None


def _cv2() -> Any | None:
    try:
        import cv2  # type: ignore

        return cv2
    except Exception:
        return None


def _np() -> Any | None:
    try:
        import numpy as np  # type: ignore

        return np
    except Exception:
        return None


def _load_bgr(path: Path) -> Any | None:
    cv2 = _cv2()
    if cv2 is not None:
        img = cv2.imread(str(path))
        if img is not None:
            return img
    np = _np()
    if np is None:
        return None
    try:
        from PIL import Image  # type: ignore

        arr = np.array(Image.open(path).convert("RGB"))
        return arr[:, :, ::-1].copy()
    except Exception:
        return None


def probe_video(path: Path) -> dict[str, Any]:
    """Container metadata without decoding the whole clip."""
    cv2 = _cv2()
    if cv2 is None:
        return {"readable": False, "reason": "opencv not installed"}
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        cap.release()
        return {"readable": False, "reason": "decoder could not open file"}
    info = {
        "readable": True,
        "fps": round(float(cap.get(cv2.CAP_PROP_FPS) or 0.0), 3),
        "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0),
        "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0),
        "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0),
    }
    cap.release()
    fps = info["fps"] or 24.0
    info["duration_s"] = round(info["frame_count"] / fps, 3) if info["frame_count"] else None
    return info


def load_frames(
    path: Path,
    *,
    max_frames: int = 64,
    target_fps: float = 8.0,
) -> tuple[list[Any], float, dict[str, Any]]:
    """Decode an image (1 frame) or a uniformly sampled window of a clip."""
    ext = path.suffix.lower()
    if ext in IMAGE_EXT:
        frame = _load_bgr(path)
        return ([frame] if frame is not None else []), 1.0, {"modality": "photo"}
    if ext not in VIDEO_EXT:
        return [], 24.0, {"modality": "unknown"}
    cv2 = _cv2()
    if cv2 is None:
        return [], 24.0, {"modality": "video", "readable": False, "reason": "opencv not installed"}
    probe = probe_video(path)
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        cap.release()
        return [], 24.0, {"modality": "video", "readable": False, "reason": "decoder could not open file"}
    src_fps = float(probe.get("fps") or 0.0) or 24.0
    stride = max(1, int(round(src_fps / max(1e-6, target_fps))))
    total = int(probe.get("frame_count") or 0)
    if total and total / stride > max_frames:
        stride = max(stride, int(math.ceil(total / max_frames)))
    frames: list[Any] = []
    idx = 0
    while len(frames) < max_frames:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % stride == 0:
            frames.append(frame)
        idx += 1
    cap.release()
    eff_fps = src_fps / stride if stride else src_fps
    meta = dict(probe)
    meta.update({"modality": "video", "stride": stride, "sampled_fps": round(eff_fps, 3), "sampled_frames": len(frames)})
    return frames, eff_fps, meta


def surroundings_map(frame: Any) -> dict[str, Any]:
    """Nine-region spatial map plus lighting and salient anchors for one frame."""
    cv2 = _cv2()
    np = _np()
    if cv2 is None or np is None:
        return {"regions": [], "lighting": {}, "salient": [], "stance": "insufficient"}
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if frame.ndim == 3 else frame
    h, w = gray.shape[:2]
    edges = cv2.Canny(gray, 50, 150)
    labels = [
        "top-left", "top", "top-right",
        "left", "center", "right",
        "bottom-left", "bottom", "bottom-right",
    ]
    regions: list[dict[str, Any]] = []
    for row in range(3):
        for col in range(3):
            y0, y1 = int(h * row / 3), int(h * (row + 1) / 3)
            x0, x1 = int(w * col / 3), int(w * (col + 1) / 3)
            patch = gray[y0:y1, x0:x1]
            epatch = edges[y0:y1, x0:x1]
            if patch.size == 0:
                continue
            regions.append(
                {
                    "id": f"region:{row}-{col}",
                    "label": labels[row * 3 + col],
                    "bbox": [round(x0 / w, 4), round(y0 / h, 4), round(x1 / w, 4), round(y1 / h, 4)],
                    "brightness": round(float(np.mean(patch)), 2),
                    "edge_density": round(float(np.mean(epatch > 0)), 4),
                    "ground": (y1 / h) >= GROUND_Y,
                }
            )
    pts = cv2.goodFeaturesToTrack(gray, maxCorners=24, qualityLevel=0.04, minDistance=12)
    salient: list[dict[str, Any]] = []
    if pts is not None:
        for i, (x, y) in enumerate(pts.reshape(-1, 2)[:12]):
            salient.append({"id": f"salient:{i}", "uv": [round(float(x) / w, 4), round(float(y) / h, 4)]})
    return {
        "regions": regions,
        "lighting": {"mean": round(float(np.mean(gray)), 2), "stable": True},
        "salient": salient,
        "aspect": round(w / max(1, h), 3),
        "ground_y": GROUND_Y,
        "stance": "ok",
    }


def _new_graph() -> Any:
    from extractum.graph import Graph

    return Graph(source="extractum-visual")


def _add_visual_policies(g: Any) -> None:
    g.add_node("authority:extractum-visual", "authority", family="knowledge", label="extractum-visual", source="extractum")
    for pid, text in VISUAL_POLICIES:
        g.add_node(pid, "policy", family="knowledge", label=pid.split(":", 1)[-1], text=text, source="extractum")
        g.add_edge(pid, "authority:extractum-visual", "constrained_by")


def _build_clip_graph(
    rel: str,
    obs: dict[str, Any],
    surroundings: dict[str, Any],
    *,
    modality: str,
) -> dict[str, Any]:
    """Turn a native observation into the complete visual net for one asset."""
    key = _safe_key(rel)
    p = f"visual:{key}"
    g = _new_graph()
    _add_visual_policies(g)

    world_id = f"{p}:world"
    g.add_node(
        world_id,
        "world",
        family="taxon",
        label=f"{modality}:{rel}",
        source="pixels",
        stance="ok",
        meta={
            "path": rel,
            "modality": modality,
            "frames": obs.get("frames"),
            "fps": obs.get("fps"),
            "duration_s": obs.get("duration_s"),
            "size": obs.get("size"),
            "backend": obs.get("backend"),
        },
    )
    g.add_node(
        f"{p}:world:space",
        "space",
        family="context",
        label="space",
        source="pixels",
        stance="ok",
        meta={"aspect": obs.get("aspect") or surroundings.get("aspect"), "ground_y": GROUND_Y, "units": "image-normalized"},
    )
    light = obs.get("lighting") or []
    g.add_node(
        f"{p}:world:lighting",
        "lighting",
        family="context",
        label="lighting",
        source="pixels",
        stance="ok" if light or surroundings.get("lighting") else "insufficient",
        meta={"timeline": light[:16], "still": surroundings.get("lighting") or {}},
    )
    phys = obs.get("physics") or {}
    g.add_node(
        f"{p}:physics:gravity",
        "physics",
        family="knowledge",
        label="gravity",
        source="prior",
        stance=str(phys.get("gravity_stance") or "prior"),
        meta={"xy": phys.get("gravity") or [0.0, 1.0], "magnitude": "insufficient"},
    )
    g.add_node(
        f"{p}:physics:ground",
        "support",
        family="taxon",
        label="ground-plane",
        source="prior",
        stance="insufficient",
        meta={"ground_y": GROUND_Y, "region": [0.0, GROUND_Y, 1.0, 1.0]},
    )
    g.add_edge(world_id, f"{p}:world:space", "contains")
    g.add_edge(world_id, f"{p}:world:lighting", "contains")
    g.add_edge(f"{p}:physics:gravity", f"{p}:physics:ground", "constrains")
    g.add_edge("policy:visual-gravity-prior", f"{p}:physics:gravity", "governs")
    g.add_edge("policy:visual-scale-insufficient", f"{p}:world:space", "governs")

    for reg in surroundings.get("regions") or []:
        rid = f"{p}:{reg['id']}"
        g.add_node(rid, "space", family="context", label=str(reg.get("label")), source="pixels", stance="ok", meta=reg)
        g.add_edge(world_id, rid, "surrounds")
        if reg.get("ground"):
            g.add_edge(rid, f"{p}:physics:ground", "lies_on")
    for sal in surroundings.get("salient") or []:
        sid = f"{p}:{sal['id']}"
        g.add_node(sid, "feature", family="flow", label=sal["id"], source="pixels", stance="insufficient", meta=sal)
        g.add_edge(sid, world_id, "anchors")

    cam = obs.get("camera") or {}
    cam_id = f"{p}:e:camera"
    g.add_node(
        cam_id,
        "camera",
        family="taxon",
        label=str(cam.get("meaning") or "camera.rest"),
        source="flow",
        stance=str(cam.get("stance") or "insufficient"),
        meta=cam,
    )
    g.add_node(
        f"{p}:v:camera",
        "vector",
        family="flow",
        label=str(cam.get("meaning") or "camera.rest"),
        source="flow",
        stance=str(cam.get("stance") or "insufficient"),
        meta={"vx": cam.get("vx"), "vy": cam.get("vy"), "speed": cam.get("speed"), "frame": "world"},
    )
    g.add_node(
        f"{p}:velocity:camera",
        "velocity",
        family="flow",
        label="camera-velocity",
        source="flow",
        meta={k: cam.get(k) for k in ("vx", "vy", "speed", "heading_deg", "stability")},
    )
    g.add_node(
        f"{p}:prediction:camera",
        "prediction",
        family="flow",
        label=str((cam.get("prediction") or {}).get("mode") or "rest"),
        source="predict",
        stance=str((cam.get("prediction") or {}).get("stance") or "insufficient"),
        meta=cam.get("prediction") or {},
    )
    g.add_edge(cam_id, world_id, "observes")
    g.add_edge(cam_id, f"{p}:v:camera", "has_vector")
    g.add_edge(f"{p}:v:camera", f"{p}:velocity:camera", "has_velocity")
    g.add_edge(cam_id, f"{p}:prediction:camera", "predicts")
    if float(cam.get("speed") or 0.0) > 0.01:
        g.add_node(f"{p}:motion:parallax", "motion", family="flow", label="parallax", source="flow", stance="ok")
        g.add_edge(cam_id, f"{p}:motion:parallax", "produces")

    for shot in obs.get("shots") or []:
        sid = f"{p}:{shot['id']}"
        g.add_node(sid, "shot", family="taxon", label=f"shot {shot['index']}", source="hist", stance="ok", meta=shot)
        g.add_edge(world_id, sid, "contains")
    shot_ids = [f"{p}:{s['id']}" for s in obs.get("shots") or []]
    for a, b in zip(shot_ids, shot_ids[1:]):
        g.add_edge(a, b, "precedes")
        g.add_node(f"{p}:cut:{b.rsplit(':', 1)[-1]}", "cut", family="context", label="cut", source="hist", stance="ok")
        g.add_edge(a, f"{p}:cut:{b.rsplit(':', 1)[-1]}", "ends_with")

    win_ids: list[str] = []
    for win in obs.get("windows") or []:
        wid = f"{p}:{win['id']}"
        win_ids.append(wid)
        g.add_node(wid, "window", family="context", label=win["id"], source="slice", stance="ok", meta=win)
        g.add_edge(world_id, wid, "contains")
        shot_node = f"{p}:{win.get('shot')}"
        if shot_node in g.nodes:
            g.add_edge(wid, shot_node, "in_shot")
    for a, b in zip(win_ids, win_ids[1:]):
        g.add_edge(a, b, "next_window")

    for obj in obs.get("objects") or []:
        oid = f"{p}:{obj['id']}"
        vid = f"{p}:v:{obj['id']}"
        g.add_node(
            oid,
            "subject" if obj.get("model") == "human" else "object",
            family="taxon",
            label=str(obj.get("label") or obj["id"]),
            source="flow",
            stance=str(obj.get("stance") or "insufficient"),
            confidence=obj.get("confidence"),
            meta={
                k: obj.get(k)
                for k in (
                    "model", "kind", "bbox", "bbox_first", "area", "aspect",
                    "first_frame", "last_frame", "track_count", "identity",
                    "supported", "independent", "residual",
                )
            },
        )
        g.add_edge(world_id, oid, "contains")
        g.add_edge("policy:visual-tracks-are-not-identities", oid, "governs")
        g.add_node(
            vid,
            "vector",
            family="flow",
            label=str(obj.get("meaning") or ""),
            source="flow",
            stance="ok",
            meta={"meaning": obj.get("meaning"), "frame": "static_world", **(obj.get("relative") or {})},
        )
        g.add_node(
            f"{p}:velocity:{obj['id']}",
            "velocity",
            family="flow",
            label=f"{obj['id']}-velocity",
            source="flow",
            meta=obj.get("kinematics") or {},
        )
        g.add_edge(oid, vid, "displaces")
        g.add_edge(vid, f"{p}:velocity:{obj['id']}", "has_velocity")
        g.add_edge(vid, cam_id, "independent_of" if obj.get("independent") else "attached_to")
        if obj.get("supported"):
            g.add_edge(oid, f"{p}:physics:ground", "supported_by")
            g.add_edge(f"{p}:physics:ground", oid, "supports")
        perm = obj.get("permanence") or {}
        pid = f"{p}:permanence:{obj['id']}"
        g.add_node(pid, "permanence", family="context", label=str(perm.get("state") or "tracked"), source="predict", stance="ok", meta=perm)
        g.add_edge(pid, oid, "updates")
        g.add_edge("policy:visual-object-permanence", pid, "governs")
        for win in obs.get("windows") or []:
            if obj["id"] in (win.get("objects") or []):
                g.add_edge(f"{p}:{win['id']}", oid, "observes")

    for pred in obs.get("predictions") or []:
        prid = f"{p}:{pred['id']}"
        g.add_node(
            prid,
            "prediction",
            family="flow",
            label=str(pred.get("mode") or "unknown"),
            source="predict",
            stance=str(pred.get("stance") or "insufficient"),
            meta={
                "mode": pred.get("mode"),
                "horizon": pred.get("horizon"),
                "gravity_measured": pred.get("gravity_measured"),
                "gravity_stance": pred.get("gravity_stance"),
                "states": (pred.get("states") or [])[:8],
                "events": pred.get("events") or [],
            },
        )
        target = f"{p}:{pred.get('object')}"
        if target in g.nodes:
            g.add_edge(target, prid, "predicts")
            g.add_edge(f"{p}:velocity:{pred.get('object')}", prid, "extrapolates_to")
        for ev in pred.get("events") or []:
            eid = f"{p}:event:{pred.get('object')}:{ev.get('kind')}"
            g.add_node(eid, "prediction", family="flow", label=str(ev.get("kind")), source="predict", stance="insufficient", meta=ev)
            g.add_edge(prid, eid, "implies")
            if ev.get("kind") == "ground_contact":
                g.add_edge(eid, f"{p}:physics:ground", "contacts")

    for con in obs.get("contacts") or []:
        cid = f"{p}:{con['id']}"
        g.add_node(cid, "contact", family="context", label="ground-contact", source="pixels", stance=str(con.get("stance") or "insufficient"), meta=con)
        obj_node = f"{p}:{con.get('object')}"
        if obj_node in g.nodes:
            g.add_edge(obj_node, cid, "has_contact")
        g.add_edge(cid, f"{p}:physics:ground", "on")

    for inter in obs.get("interactions") or []:
        iid = f"{p}:{inter['id']}"
        g.add_node(iid, "interaction", family="flow", label=str(inter.get("rel")), source="flow", stance="ok", meta=inter)
        a = f"{p}:{inter.get('a')}"
        b = f"{p}:{inter.get('b')}"
        if a in g.nodes and b in g.nodes:
            g.add_edge(a, iid, "participates_in")
            g.add_edge(b, iid, "participates_in")
            g.add_edge(a, b, str(inter.get("rel") or "near"))

    for st in obs.get("structures") or []:
        sid = f"{p}:{st['id']}"
        g.add_node(sid, "structure", family="taxon", label="structure", source="contour", stance="insufficient", meta=st)
        g.add_edge(world_id, sid, "surrounds")
        if st.get("on_ground"):
            g.add_edge(sid, f"{p}:physics:ground", "rests_on")

    graph = g.to_dict()
    graph["schema"] = SCHEMA
    graph["backend"] = f"extractum-visual/{obs.get('backend') or 'none'}"
    graph["honesty"] = {
        "identity": "insufficient",
        "scale": "insufficient — image-normalized units",
        "gravity_magnitude": "insufficient",
        "falsifier": FALSIFIER,
    }
    return graph


def _insufficient_visual_map(rel: str, modality: str, reason: str, *, budget: int = 4000) -> dict[str, Any]:
    pack = "\n".join(
        [
            f"# extractum visual scaffold — {rel}",
            f"modality: {modality}  stance: insufficient",
            f"reason: {reason}",
            "",
            "## scene",
            f"- insufficient: {reason}",
            "",
            f"Falsifier: {FALSIFIER}.",
            "This map is the scaffold for the asset. Complete net: `context.md` beside it.",
        ]
    )
    return {
        "schema": SCHEMA,
        "path": rel,
        "modality": modality,
        "stance": "insufficient",
        "reason": reason,
        "budget": budget,
        "chars": len(pack),
        "falsifier": FALSIFIER,
        "pack_md": pack,
        "spine": {"modality": modality, "frames": 0, "objects": 0},
        "objects": [],
        "predictions": [],
        "surroundings": {},
    }


def _clip_context_map(
    rel: str,
    obs: dict[str, Any],
    surroundings: dict[str, Any],
    graph: dict[str, Any],
    *,
    modality: str,
    budget: int = 4000,
    caption: str = "",
    caption_source: str = "",
) -> dict[str, Any]:
    """Scaffold for one image or clip — scene, surroundings, predicted motion.

    A still has no motion evidence; the map is still the scene. A clip adds
    shots, objects, and where those objects land in frame.
    """
    key = _safe_key(rel)
    p = f"visual:{key}"
    dest = f".extractum/visual/{key}"
    cam = obs.get("camera") or {}
    objects = obs.get("objects") or []
    preds = {pr.get("object"): pr for pr in obs.get("predictions") or []}
    is_photo = modality == "photo" or int(obs.get("frames") or 0) <= 1
    evidence: list[str] = [f"{p}:world", f"{p}:e:camera"]
    claims: list[dict[str, Any]] = [
        {
            "claim": f"Camera motion reads as {cam.get('meaning')}",
            "evidence": [f"{p}:e:camera", f"{p}:v:camera"],
            "falsifier": FALSIFIER,
        },
        {
            "claim": (
                f"Still frame — no motion evidence"
                if is_photo
                else f"Clip holds {len(obs.get('shots') or [])} shot(s) across {obs.get('frames')} sampled frames"
            ),
            "evidence": [f"{p}:world"],
            "falsifier": FALSIFIER,
        },
    ]
    object_rows: list[dict[str, Any]] = []
    for obj in objects:
        oid = f"{p}:{obj.get('id') or obj.get('object') or 'object'}"
        evidence.append(oid)
        pred = preds.get(obj.get("id")) or obj.get("prediction") or {}
        object_rows.append(
            {
                "id": oid,
                "model": obj.get("model"),
                "identity": "insufficient",
                "bbox": obj.get("bbox"),
                "frames": [obj.get("first_frame"), obj.get("last_frame")],
                "motion": obj.get("meaning"),
                "kinematics": {
                    k: (obj.get("kinematics") or {}).get(k)
                    for k in ("vx", "vy", "speed", "heading_deg", "accel", "curvature")
                },
                "relative": {
                    k: (obj.get("relative") or {}).get(k)
                    for k in ("vx", "vy", "speed", "heading_deg")
                },
                "independent_of_camera": obj.get("independent"),
                "supported": obj.get("supported"),
                "permanence": (obj.get("permanence") or {}).get("state") if isinstance(obj.get("permanence"), dict) else obj.get("permanence"),
                "prediction": {
                    "mode": pred.get("mode"),
                    "horizon": pred.get("horizon"),
                    "events": [e.get("kind") if isinstance(e, dict) else e for e in pred.get("events") or []],
                    "stance": pred.get("stance"),
                },
                "evidence": [oid, f"{p}:v:{obj.get('id')}", f"{p}:prediction:{obj.get('id')}"],
            }
        )
        claims.append(
            {
                "claim": f"{oid} moves as {obj.get('meaning')}; identity unobserved",
                "evidence": [oid, f"{p}:v:{obj.get('id')}"],
                "falsifier": FALSIFIER,
            }
        )
    for inter in (obs.get("interactions") or [])[:8]:
        claims.append(
            {
                "claim": f"{inter.get('a')} {inter.get('rel')} {inter.get('b')}",
                "evidence": [f"{p}:{inter.get('id')}"],
                "falsifier": FALSIFIER,
            }
        )

    lighting = surroundings.get("lighting") or {}
    if isinstance(obs.get("lighting"), dict):
        lighting = {**lighting, **obs["lighting"]}
    pack = [
        f"# extractum visual scaffold — {rel}",
        f"modality: {modality}  backend: {obs.get('backend')}  frames: {obs.get('frames')}  "
        f"fps: {obs.get('fps')}  duration: {obs.get('duration_s')}s  size: {obs.get('size') or surroundings.get('aspect')}",
        f"camera: {cam.get('meaning')} speed={cam.get('speed')} stance={cam.get('stance')}",
        f"objects: {len(objects)}  movers: {len(obs.get('movers') or [])}  structures: {len(obs.get('structures') or [])}",
        "",
        "This map is the scaffold for the asset. Motion labels are camera-relative; "
        "predictions are image-space (where a thing lands in frame). No metres.",
        "",
        "## scene",
        f"- space aspect={surroundings.get('aspect') or obs.get('aspect')} ground_y={GROUND_Y} units=image-normalized",
        f"- lighting mean={lighting.get('mean')} stable={lighting.get('stable', lighting.get('mean') is not None)}",
    ]
    if caption:
        pack.append(f"- caption source=`{caption_source or 'attributed'}` — {caption[:160]}")
    elif is_photo:
        pack.append("- caption: insufficient until a vision model, sidecar, or project reference describes it")
    if is_photo:
        pack.append("- motion: insufficient — a single frame carries no track")

    pack += ["", "## surroundings"]
    regs = surroundings.get("regions") or []
    if not regs:
        pack.append("- insufficient: no spatial grid (decoder or OpenCV missing)")
    for reg in regs[:9]:
        pack.append(
            f"- `{p}:{reg.get('id')}` {reg.get('label')} "
            f"brightness={reg.get('brightness')} edges={reg.get('edge_density')}"
            f"{' ground' if reg.get('ground') else ''}"
        )
    for sal in (surroundings.get("salient") or [])[:6]:
        pack.append(f"- `{p}:{sal.get('id')}` salient uv={sal.get('uv')} stance=insufficient (a corner, not a thing)")

    pack += ["", "## objects"]
    if not object_rows:
        pack.append(
            "- insufficient: no coherent motion clusters observed"
            + (" — stills have no tracks" if is_photo else "")
        )
    for row in object_rows[:10]:
        k, r = row["kinematics"], row["relative"]
        pack.append(
            f"- `{row['id']}` {row['model']} motion={row['motion']} "
            f"speed_image={k.get('speed')} speed_rel_camera={r.get('speed')} "
            f"heading={r.get('heading_deg')} supported={row['supported']}"
        )

    pack += ["", "## predict (where it lands in frame)"]
    pred_rows = obs.get("predictions") or []
    if is_photo and not pred_rows:
        pack.append("- insufficient: a still has no rollout — camera and objects stay at rest")
    elif not pred_rows:
        pack.append("- insufficient: no predicted trajectories")
    for pr in pred_rows[:8]:
        events = [e.get("kind") if isinstance(e, dict) else e for e in pr.get("events") or []]
        pack.append(
            f"- `{pr.get('object')}` mode={pr.get('mode')} events={events} stance={pr.get('stance')}"
        )
        for e in (pr.get("events") or [])[:3]:
            if isinstance(e, dict):
                pack.append(f"  - {e.get('kind')} t={e.get('t')} uv={e.get('uv')}")

    pack += ["", "## camera"]
    pack.append(
        f"- `{p}:e:camera` {cam.get('meaning')} speed={cam.get('speed')} "
        f"stability={cam.get('stability')} stance={cam.get('stance')}"
    )
    if is_photo or str(cam.get("stance") or "") == "insufficient":
        pack.append(
            f"- reason: {cam.get('reason') or ('a single frame carries no motion evidence' if is_photo else 'background agreement too low')}"
        )

    pack += ["", "## shots"]
    if is_photo:
        pack.append(f"- `{p}:shot:0` still · 1 frame")
    elif not obs.get("shots"):
        pack.append("- insufficient: no shot boundaries observed")
    for shot in (obs.get("shots") or [])[:8]:
        pack.append(
            f"- `{p}:shot:{shot.get('index', shot.get('id', 0))}` "
            f"frames={shot.get('start')}-{shot.get('end')} windows={shot.get('windows')}"
        )

    pack += ["", "## structures"]
    structs = obs.get("structures") or []
    if not structs:
        pack.append("- insufficient: no static geometry clustered")
    for st in structs[:6]:
        pack.append(f"- `{p}:{st.get('id')}` {st.get('kind') or 'structure'} bbox={st.get('bbox')}")

    pack += ["", "## interactions"]
    if not obs.get("interactions"):
        pack.append("- insufficient: no shared-frame relations observed")
    for inter in (obs.get("interactions") or [])[:8]:
        pack.append(f"- `{p}:{inter.get('id')}` {inter.get('a')} {inter.get('rel')} {inter.get('b')} d_min={inter.get('d_min')}")

    pack += ["", "## physics"]
    pack.append(f"- gravity={(obs.get('physics') or {}).get('gravity')} stance=prior magnitude=insufficient")
    pack.append(f"- ground_y={GROUND_Y} stance=insufficient  scale=insufficient (image-normalized)")
    pack += ["", "## claims"]
    for c in claims[:12]:
        pack.append(f"- {c['claim']}  evidence={','.join(str(x) for x in (c['evidence'] or [])[:3])}  falsifier={c['falsifier']}")
    pack += [
        "",
        f"Falsifier: {FALSIFIER}.",
        f"Complete net: `{dest}/context.md`. This scaffold: `{dest}/context_map.md`.",
    ]
    pack_md = "\n".join(pack)
    if len(pack_md) > budget:
        pack_md = pack_md[: budget - 40] + "\n…[truncated to budget]\n"

    return {
        "schema": SCHEMA,
        "path": rel,
        "modality": modality,
        "budget": budget,
        "chars": len(pack_md),
        "spine": {
            "modality": modality,
            "frames": obs.get("frames"),
            "fps": obs.get("fps"),
            "duration_s": obs.get("duration_s"),
            "shots": len(obs.get("shots") or []),
            "windows": len(obs.get("windows") or []),
            "objects": len(objects),
            "nodes": graph.get("node_count"),
            "edges": graph.get("edge_count"),
        },
        "world": {
            "size": obs.get("size"),
            "aspect": obs.get("aspect") or surroundings.get("aspect"),
            "camera": cam,
            "lighting": lighting,
            "space": {"ground_y": GROUND_Y, "regions": len(surroundings.get("regions") or [])},
        },
        "shots": obs.get("shots") or [],
        "windows": obs.get("windows") or [],
        "objects": object_rows,
        "structures": obs.get("structures") or [],
        "interactions": obs.get("interactions") or [],
        "contacts": obs.get("contacts") or [],
        "predictions": obs.get("predictions") or [],
        "surroundings": surroundings,
        "physics": obs.get("physics") or {},
        "claims": claims,
        "evidence": list(dict.fromkeys(evidence))[:80],
        "falsifier": FALSIFIER,
        "complete_net": f"{dest}/context.md",
        "map": f"{dest}/context_map.md",
        "pack_md": pack_md,
    }


def _prefix_altervision(rel: str, world: dict[str, Any]) -> dict[str, Any]:
    """Namespace altervision node ids so multiple assets can share one project net."""
    key = _safe_key(rel)
    graph = world.get("graph") or {}
    keep_global = {"authority", "policy"}

    def new_id(old: str, kind: str) -> str:
        if kind in keep_global or old.startswith("policy:") or old.startswith("authority:"):
            return old
        return f"visual:{key}:{old}"

    id_map: dict[str, str] = {}
    nodes = []
    for n in graph.get("nodes") or []:
        old = str(n.get("id") or "")
        nid = new_id(old, str(n.get("kind") or ""))
        id_map[old] = nid
        nn = dict(n)
        nn["id"] = nid
        meta = dict(nn.get("meta") or {})
        meta["path"] = rel
        nn["meta"] = meta
        nodes.append(nn)
    edges = [
        {
            "source": id_map.get(str(e.get("source")), str(e.get("source"))),
            "target": id_map.get(str(e.get("target")), str(e.get("target"))),
            "rel": e.get("rel"),
            "weight": e.get("weight", 1.0),
        }
        for e in graph.get("edges") or []
    ]
    out = dict(graph)
    out["nodes"] = nodes
    out["edges"] = edges
    out["node_count"] = len(nodes)
    out["edge_count"] = len(edges)
    return out


def extract_visual_context(
    path: Path,
    *,
    rel: str | None = None,
    max_frames: int = 64,
    target_fps: float = 8.0,
    horizon: int = 8,
    budget: int = 4000,
) -> dict[str, Any]:
    """Complete visual context net + predictive physics for one image or clip."""
    path = Path(path)
    rel = rel or path.name
    frames, fps, meta = load_frames(path, max_frames=max_frames, target_fps=target_fps)
    modality = str(meta.get("modality") or "unknown")
    if not frames:
        reason = str(meta.get("reason") or "no decodable frames")
        return {
            "schema": SCHEMA,
            "path": rel,
            "modality": modality,
            "stance": "insufficient",
            "reason": reason,
            "graph": {"nodes": [], "edges": [], "node_count": 0, "edge_count": 0, "kinds": {}, "families": {}},
            "context_map": _insufficient_visual_map(rel, modality, reason, budget=budget),
            "backend": "none",
            "falsifier": FALSIFIER,
        }

    is_photo = modality == "photo" or len(frames) == 1
    key_frame = frames[len(frames) // 2]
    surroundings = surroundings_map(key_frame)

    alter = _try_altervision()
    if alter is not None and not is_photo:
        world = alter(frames, fps)
        world["path"] = rel
        world["modality"] = "video"
        world["backend"] = "altervision"
        world["surroundings"] = surroundings
        world["graph"] = _prefix_altervision(rel, world)
        obs = world.get("observation") or {
            "camera": (world.get("context_map") or {}).get("world", {}).get("camera") or {},
            "objects": world.get("objects") or [],
            "predictions": world.get("predictions") or [],
            "interactions": world.get("interactions") or [],
            "shots": world.get("shots") or [],
            "windows": world.get("windows") or [],
            "frames": world.get("frames"),
            "fps": world.get("fps"),
            "duration_s": world.get("duration_s"),
            "backend": "altervision",
        }
        world["observation"] = obs
        world["context_map"] = _clip_context_map(
            rel, obs, surroundings, world.get("graph") or {}, modality="video", budget=budget
        )
        world["probe"] = meta
        return world

    obs = analyze_clip(
        frames if not is_photo else [key_frame],
        fps if not is_photo else 1.0,
        horizon=horizon,
    )
    modality = "photo" if is_photo else "video"
    graph = _build_clip_graph(rel, obs, surroundings, modality=modality)
    cmap = _clip_context_map(rel, obs, surroundings, graph, modality=modality, budget=budget)
    domain = {
        "type_path": ["visual", modality],
        "label": f"visual/{modality}",
        "stance": "ok",
        "confidence": 0.55 if obs.get("objects") else 0.4,
        "evidence": [f"visual:{_safe_key(rel)}:world"],
    }
    return {
        "schema": SCHEMA,
        "path": rel,
        "modality": modality,
        "frames": obs.get("frames"),
        "fps": obs.get("fps"),
        "duration_s": obs.get("duration_s"),
        "size": obs.get("size"),
        "probe": meta,
        "backend": obs.get("backend"),
        "observation": obs,
        "surroundings": surroundings,
        "graph": graph,
        "context_map": cmap,
        "domain": domain,
        "objects": obs.get("objects") or [],
        "predictions": obs.get("predictions") or [],
        "interactions": obs.get("interactions") or [],
        "shots": obs.get("shots") or [],
        "windows": obs.get("windows") or [],
        "stance": obs.get("stance") or "insufficient",
        "falsifier": FALSIFIER,
    }


def visual_morphemes_from_world(world: dict[str, Any]) -> list[dict[str, Any]]:
    """Visual morphemes: shot, camera, motion, object, region, prediction, interaction."""
    rel = str(world.get("path") or "")
    src = f"{rel}#visual" if rel else "visual"
    out: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    def add(kind: str, stem: str, weight: float = 1.0, *, rule: str = "visual.measure") -> None:
        stem = re.sub(r"[^a-z0-9_]+", "_", str(stem).strip().lower()).strip("_")
        if not stem or len(stem) < 2 or (kind, stem) in seen:
            return
        seen.add((kind, stem))
        out.append(
            {
                "id": f"morpheme:visual.{kind}:{stem}",
                "surface": stem,
                "stem": stem,
                "kind": f"visual.{kind}",
                "weight": weight,
                "sources": [src],
                "rules": [rule],
            }
        )

    cmap = world.get("context_map") or {}
    obs = world.get("observation") or {}
    modality = str(world.get("modality") or "")
    add("modality", modality, 2.2, rule="visual.decode")

    cam = (obs.get("camera") or (cmap.get("world") or {}).get("camera") or {})
    meaning = str(cam.get("meaning") or "")
    if meaning:
        add("camera", meaning, 1.9)
        for part in meaning.split("."):
            add("camera", part, 1.2)

    for shot in obs.get("shots") or cmap.get("shots") or []:
        add("shot", str(shot.get("continuity") or "continuous"), 1.1)
    if obs.get("cuts"):
        add("shot", "cut", 1.4)

    for obj in obs.get("objects") or []:
        add("object", str(obj.get("model") or "rigid"), 1.6)
        add("motion", str(obj.get("meaning") or ""), 1.5)
        if obj.get("supported"):
            # Support is measured against an assumed ground plane, so the
            # morpheme inherits the prior rather than the measurement.
            add("contact", "ground_supported", 1.2, rule="visual.prior")
        if obj.get("independent"):
            add("motion", "independent_of_camera", 1.2)
        state = (obj.get("permanence") or {}).get("state")
        if state:
            add("permanence", str(state), 1.1)

    for pred in obs.get("predictions") or []:
        add("prediction", str(pred.get("mode") or ""), 1.4)
        for ev in pred.get("events") or []:
            rule = "visual.prior" if ev.get("kind") == "ground_contact" else "visual.measure"
            add("event", str(ev.get("kind") or ""), 1.3, rule=rule)

    for inter in obs.get("interactions") or []:
        add("interaction", str(inter.get("rel") or ""), 1.3)

    for reg in (world.get("surroundings") or {}).get("regions") or []:
        add("region", str(reg.get("label") or ""), 0.9)

    # altervision-backed worlds expose their own vocabulary through graph labels
    for n in (world.get("graph") or {}).get("nodes") or []:
        kind = str(n.get("kind") or "")
        if kind in {"subject", "vector", "surface", "body", "premotor"}:
            add(kind, str(n.get("label") or ""), 1.3)

    return out[:80]


def merge_visual_into_graph(
    graph_payload: dict[str, Any],
    *,
    rel: str,
    world: dict[str, Any],
    file_node_id: str,
) -> None:
    """Merge one visual net into the project graph, anchored on its file node."""
    vg = world.get("graph") or {}
    nodes = list(graph_payload.get("nodes") or [])
    edges = list(graph_payload.get("edges") or [])
    have = {str(n["id"]) for n in nodes}
    ekeys = {(str(e["source"]), str(e["target"]), str(e["rel"])) for e in edges}

    def link(src: str, tgt: str, rel_name: str) -> None:
        if src in have and tgt in have and (src, tgt, rel_name) not in ekeys:
            edges.append({"source": src, "target": tgt, "rel": rel_name, "weight": 1.0})
            ekeys.add((src, tgt, rel_name))

    for n in vg.get("nodes") or []:
        nid = str(n.get("id") or "")
        if nid and nid not in have:
            nodes.append(n)
            have.add(nid)
    for e in vg.get("edges") or []:
        key = (str(e.get("source")), str(e.get("target")), str(e.get("rel")))
        if key not in ekeys and key[0] in have and key[1] in have:
            edges.append(dict(e))
            ekeys.add(key)

    key = _safe_key(rel)
    anchor = f"visual:{key}:world"
    if anchor not in have:
        anchor = next(
            (str(n["id"]) for n in vg.get("nodes") or [] if str(n.get("kind")) in {"world", "shot"}),
            "",
        )
    if anchor:
        link(file_node_id, anchor, "depicts")
        link(file_node_id, anchor, "visual_context")
        link(anchor, file_node_id, "evidenced_by")

    cam = f"visual:{key}:e:camera"
    link(file_node_id, cam, "filmed_by")
    for n in vg.get("nodes") or []:
        if str(n.get("kind")) in {"object", "subject"}:
            link(file_node_id, str(n["id"]), "shows")

    kinds: dict[str, int] = {}
    fams: dict[str, int] = {}
    for n in nodes:
        kinds[str(n.get("kind"))] = kinds.get(str(n.get("kind")), 0) + 1
        fams[str(n.get("family"))] = fams.get(str(n.get("family")), 0) + 1
    graph_payload["nodes"] = nodes
    graph_payload["edges"] = edges
    graph_payload["node_count"] = len(nodes)
    graph_payload["edge_count"] = len(edges)
    graph_payload["kinds"] = kinds
    graph_payload["families"] = fams
    graph_payload.setdefault("visual_worlds", []).append(
        {
            "path": rel,
            "backend": world.get("backend"),
            "modality": world.get("modality"),
            "objects": len(world.get("objects") or []),
            "anchor": anchor,
        }
    )


def link_visual_worlds(graph_payload: dict[str, Any], worlds: list[dict[str, Any]]) -> None:
    """Cross-asset edges: shared motion vocabulary and same-modality siblings."""
    edges = list(graph_payload.get("edges") or [])
    have = {str(n["id"]) for n in graph_payload.get("nodes") or []}
    ekeys = {(str(e["source"]), str(e["target"]), str(e["rel"])) for e in edges}

    def link(src: str, tgt: str, rel_name: str) -> None:
        if src in have and tgt in have and (src, tgt, rel_name) not in ekeys:
            edges.append({"source": src, "target": tgt, "rel": rel_name, "weight": 0.5})
            ekeys.add((src, tgt, rel_name))

    anchors = [(w, f"visual:{_safe_key(str(w.get('path') or ''))}:world") for w in worlds]
    for i, (wa, aa) in enumerate(anchors):
        for wb, ab in anchors[i + 1 :]:
            if wa.get("modality") == wb.get("modality"):
                link(aa, ab, "same_modality")
            cam_a = str(((wa.get("observation") or {}).get("camera") or {}).get("meaning") or "")
            cam_b = str(((wb.get("observation") or {}).get("camera") or {}).get("meaning") or "")
            if cam_a and cam_a == cam_b:
                link(aa, ab, "same_camera_motion")
    graph_payload["edges"] = edges
    graph_payload["edge_count"] = len(edges)


def apply_page_caption(world: dict[str, Any], page: dict[str, Any] | None) -> dict[str, Any]:
    """Rebuild the visual scaffold once a real caption exists.

    Vision, sidecar, and project-reference captions count. The physics
    summary written onto the page is not a caption.
    """
    if not page or not page.get("text"):
        return world
    src = str(page.get("source") or "")
    if src.startswith("visual:") or src in {"", "pageindex", "fs", "filetype"}:
        return world
    if not (
        src.startswith("reference:")
        or src.startswith("sidecar")
        or src.startswith("hf:")
        or src.startswith("mock:")
        or src.startswith("vision")
    ):
        return world
    caption = str(page.get("text") or "").split("\n", 1)[0].strip()
    if not caption or caption.startswith("[insufficient"):
        return world
    obs = world.get("observation")
    if not obs:
        return world
    world["context_map"] = _clip_context_map(
        str(world.get("path") or ""),
        obs,
        world.get("surroundings") or {},
        world.get("graph") or {},
        modality=str(world.get("modality") or "photo"),
        caption=caption[:200],
        caption_source=src,
    )
    return world


def persist_visual_world(root: Path, world: dict[str, Any]) -> dict[str, str]:
    rel = str(world.get("path") or "unknown")
    dest = store_dir(root) / "visual" / _safe_key(rel)
    dest.mkdir(parents=True, exist_ok=True)
    physics = dest / "physics.json"
    cmap_json = dest / "context_map.json"
    cmap_md = dest / "context_map.md"
    physics.write_text(json.dumps(world, indent=2, default=str), encoding="utf-8")
    cmap = world.get("context_map") or {}
    cmap_json.write_text(json.dumps(cmap, indent=2, default=str), encoding="utf-8")
    pack = str(cmap.get("pack_md") or "")
    if not pack:
        stub = _insufficient_visual_map(rel, str(world.get("modality") or "unknown"), str(world.get("reason") or "no visual scaffold"))
        pack = stub["pack_md"]
        cmap = stub
        world["context_map"] = stub
    cmap_md.write_text(pack, encoding="utf-8")
    net_path = dest / "context.md"
    try:
        from extractum.markdown import render_context_md

        net = render_context_md(
            world.get("graph") or {},
            domain=world.get("domain") or {"label": f"visual/{world.get('modality')}", "type_path": ["visual"]},
            root=rel,
        )
        net_path.write_text(net, encoding="utf-8")
    except Exception:
        net_path.write_text(pack, encoding="utf-8")
    return {
        "physics": str(physics),
        "context_map": str(cmap_json),
        "context_map_md": str(cmap_md),
        "context_md": str(net_path),
    }


def analyze_visual_assets(
    root: Path,
    *,
    max_assets: int = 24,
    max_frames: int = 64,
    target_fps: float = 8.0,
    persist: bool = True,
    include_video: bool = True,
) -> list[dict[str, Any]]:
    """Run visual intelligence across every image and clip in the project."""
    from extractum.paths import walk_files

    worlds: list[dict[str, Any]] = []
    for path in walk_files(root):
        ext = path.suffix.lower()
        is_img = ext in IMAGE_EXT
        is_vid = ext in VIDEO_EXT
        if not (is_img or (include_video and is_vid)):
            continue
        if len(worlds) >= max_assets:
            break
        rel = path.relative_to(root).as_posix()
        world = extract_visual_context(path, rel=rel, max_frames=max_frames, target_fps=target_fps)
        if persist:
            persist_visual_world(root, world)
        worlds.append(world)
    return worlds


# Back-compat alias for the image-only entry point.
analyze_images_visual = analyze_visual_assets


__all__ = [
    "SCHEMA",
    "FALSIFIER",
    "VISUAL_POLICIES",
    "analyze_visual_assets",
    "analyze_images_visual",
    "apply_page_caption",
    "extract_visual_context",
    "link_visual_worlds",
    "load_frames",
    "merge_visual_into_graph",
    "persist_visual_world",
    "probe_video",
    "surroundings_map",
    "visual_morphemes_from_world",
]
