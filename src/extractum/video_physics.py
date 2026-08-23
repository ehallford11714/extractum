"""Native clip physics: shots, camera egomotion, object tracks, contacts, prediction.

Runs when altervision is not installed. OpenCV drives optical flow and object
grouping when present; a NumPy grid-motion fallback runs otherwise. Anything the
pixels did not show — identity, real-world scale, gravity magnitude — stays
`insufficient` rather than being invented.
"""

from __future__ import annotations

import math
from typing import Any

SCHEMA = "extractum.visual.v1"
GROUND_Y = 0.72
FALSIFIER = "not observed / insufficient"

_REST_SPEED = 0.012
_NEAR_DIST = 0.18
# Real footage is mostly background; below roughly a third agreeing, the
# static-world consensus is not trustworthy enough to call camera motion.
_MIN_INLIER_RATIO = 0.35


def _np() -> Any | None:
    try:
        import numpy as np  # type: ignore

        return np
    except Exception:
        return None


def _cv2() -> Any | None:
    try:
        import cv2  # type: ignore

        return cv2
    except Exception:
        return None


def _gray(frame: Any) -> Any:
    cv2 = _cv2()
    if frame.ndim == 2:
        return frame
    if cv2 is not None:
        return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    np = _np()
    return frame.mean(axis=2).astype(np.uint8) if np is not None else frame


def _resize(frame: Any, width: int = 320) -> Any:
    h, w = frame.shape[:2]
    if w <= width:
        return frame
    cv2 = _cv2()
    if cv2 is not None:
        scale = width / w
        return cv2.resize(frame, (int(w * scale), max(1, int(h * scale))))
    step = max(1, w // width)
    return frame[::step, ::step]


def _heading(dx: float, dy: float) -> float:
    return round(math.degrees(math.atan2(dy, dx)), 2)


def _meaning(dx: float, dy: float, speed: float, *, kind: str) -> str:
    if speed < _REST_SPEED:
        return f"{kind}.rest"
    ax, ay = abs(dx), abs(dy)
    if kind == "camera":
        if ax >= ay * 1.3:
            return "camera.pan_right" if dx > 0 else "camera.pan_left"
        if ay >= ax * 1.3:
            return "camera.tilt_down" if dy > 0 else "camera.tilt_up"
        return "camera.dolly"
    if ay >= ax * 1.2:
        return f"{kind}.fall" if dy > 0 else f"{kind}.rise"
    if ax >= ay:
        return f"{kind}.translate_right" if dx > 0 else f"{kind}.translate_left"
    return f"{kind}.drift"


def detect_cuts(grays: list[Any]) -> list[int]:
    """Shot boundaries from histogram decorrelation."""
    np = _np()
    if np is None or len(grays) < 2:
        return []
    cuts: list[int] = []
    prev = np.histogram(grays[0], bins=32, range=(0, 256))[0].astype(float)
    prev /= max(1.0, float(prev.sum()))
    for t, g in enumerate(grays[1:], start=1):
        cur = np.histogram(g, bins=32, range=(0, 256))[0].astype(float)
        cur /= max(1.0, float(cur.sum()))
        a = prev - prev.mean()
        b = cur - cur.mean()
        denom = float(math.sqrt(float((a**2).sum()) * float((b**2).sum())) or 1.0)
        corr = float((a * b).sum()) / denom
        if corr < 0.55:
            cuts.append(t)
        prev = cur
    return cuts


def _lighting_timeline(grays: list[Any], *, stride: int = 4) -> list[dict[str, Any]]:
    np = _np()
    if np is None:
        return []
    out: list[dict[str, Any]] = []
    for t in range(0, len(grays), max(1, stride)):
        out.append({"t": t, "mean": round(float(np.mean(grays[t])), 2)})
    for a, b in zip(out, out[1:]):
        b["delta"] = round(b["mean"] - a["mean"], 2)
    if out:
        out[0]["delta"] = 0.0
    return out


def _lk_flow(grays: list[Any]) -> tuple[dict[int, list[tuple[int, float, float]]], list[tuple[float, float]]]:
    """Pyramidal Lucas-Kanade tracks plus per-frame median flow."""
    cv2 = _cv2()
    np = _np()
    if cv2 is None or np is None:
        return {}, []
    lk = {
        "winSize": (21, 21),
        "maxLevel": 3,
        "criteria": (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 20, 0.03),
    }
    histories: dict[int, list[tuple[int, float, float]]] = {}
    flows: list[tuple[float, float]] = []
    prev = grays[0]
    pts = cv2.goodFeaturesToTrack(prev, maxCorners=160, qualityLevel=0.01, minDistance=7)
    next_id = 0
    ids: list[int] = []
    if pts is not None:
        for x, y in pts.reshape(-1, 2):
            histories[next_id] = [(0, float(x), float(y))]
            ids.append(next_id)
            next_id += 1
    for t, gray in enumerate(grays[1:], start=1):
        if pts is None or not ids:
            pts = cv2.goodFeaturesToTrack(gray, maxCorners=160, qualityLevel=0.01, minDistance=7)
            ids = []
            if pts is not None:
                for x, y in pts.reshape(-1, 2):
                    histories[next_id] = [(t, float(x), float(y))]
                    ids.append(next_id)
                    next_id += 1
            prev = gray
            flows.append((0.0, 0.0))
            continue
        nxt, ok, _err = cv2.calcOpticalFlowPyrLK(prev, gray, pts, None, **lk)
        if nxt is None or ok is None:
            prev = gray
            flows.append((0.0, 0.0))
            continue
        kept_pts: list[list[list[float]]] = []
        kept_ids: list[int] = []
        dxs: list[float] = []
        dys: list[float] = []
        for tid, p1, flag in zip(ids, nxt.reshape(-1, 2), ok.reshape(-1)):
            if int(flag) != 1:
                continue
            x, y = float(p1[0]), float(p1[1])
            last = histories[tid][-1]
            dxs.append(x - last[1])
            dys.append(y - last[2])
            histories[tid].append((t, x, y))
            kept_pts.append([[x, y]])
            kept_ids.append(tid)
        flows.append((float(np.median(dxs)), float(np.median(dys))) if dxs else (0.0, 0.0))
        pts = np.array(kept_pts, dtype=np.float32) if kept_pts else None
        ids = kept_ids
        prev = gray
        if len(ids) < 40:
            fresh = cv2.goodFeaturesToTrack(gray, maxCorners=80, qualityLevel=0.01, minDistance=9)
            if fresh is not None:
                extra = [p for p in fresh.reshape(-1, 2)]
                add_pts = list(kept_pts)
                for x, y in extra:
                    histories[next_id] = [(t, float(x), float(y))]
                    ids.append(next_id)
                    add_pts.append([[float(x), float(y)]])
                    next_id += 1
                pts = np.array(add_pts, dtype=np.float32)
    return histories, flows


def _grid_motion(grays: list[Any], *, cells: int = 12) -> dict[int, list[tuple[int, float, float]]]:
    """NumPy-only fallback: hot motion cells linked frame-to-frame into blob tracks."""
    np = _np()
    if np is None or len(grays) < 2:
        return {}
    h, w = grays[0].shape[:2]
    ch, cw = max(1, h // cells), max(1, w // cells)
    tracks: dict[int, list[tuple[int, float, float]]] = {}
    open_tracks: dict[int, tuple[float, float]] = {}
    next_id = 0
    for t in range(1, len(grays)):
        diff = np.abs(grays[t].astype(float) - grays[t - 1].astype(float))
        thresh = max(8.0, float(np.mean(diff)) + 2.0 * float(np.std(diff)))
        hot: list[tuple[float, float]] = []
        for r in range(cells):
            for c in range(cells):
                patch = diff[r * ch : (r + 1) * ch, c * cw : (c + 1) * cw]
                if patch.size and float(np.mean(patch)) > thresh:
                    hot.append(((c + 0.5) * cw, (r + 0.5) * ch))
        blobs = _merge_points(hot, radius=max(cw, ch) * 1.6)
        used: set[int] = set()
        for bx, by in blobs:
            best, bestd = None, 1e9
            for tid, (px, py) in open_tracks.items():
                if tid in used:
                    continue
                d = math.hypot(bx - px, by - py)
                if d < bestd:
                    best, bestd = tid, d
            if best is not None and bestd < max(cw, ch) * 2.5:
                tracks[best].append((t, bx, by))
                open_tracks[best] = (bx, by)
                used.add(best)
            else:
                tracks[next_id] = [(t, bx, by)]
                open_tracks[next_id] = (bx, by)
                used.add(next_id)
                next_id += 1
        for tid in list(open_tracks):
            if tid not in used and tracks[tid][-1][0] < t - 3:
                open_tracks.pop(tid, None)
    return tracks


def _merge_points(points: list[tuple[float, float]], *, radius: float) -> list[tuple[float, float]]:
    clusters: list[list[tuple[float, float]]] = []
    for p in points:
        for c in clusters:
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) <= radius for q in c):
                c.append(p)
                break
        else:
            clusters.append([p])
    return [
        (sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c))
        for c in clusters
    ]


def _kinematics(traj: list[tuple[int, float, float]], w: int, h: int, fps: float) -> dict[str, Any]:
    """Normalized velocity, acceleration, curvature, energy from a trajectory."""
    if len(traj) < 2:
        return {
            "vx": 0.0,
            "vy": 0.0,
            "speed": 0.0,
            "heading_deg": 0.0,
            "ax": 0.0,
            "ay": 0.0,
            "accel": 0.0,
            "curvature": 0.0,
            "energy": 0.0,
            "persistence": 0.0,
            "stance": "insufficient",
        }
    span = max(1, traj[-1][0] - traj[0][0])
    vx = (traj[-1][1] - traj[0][1]) / w * fps / span
    vy = (traj[-1][2] - traj[0][2]) / h * fps / span
    inst: list[tuple[float, float]] = []
    for (t0, x0, y0), (t1, x1, y1) in zip(traj, traj[1:]):
        dt = max(1, t1 - t0)
        inst.append(((x1 - x0) / w * fps / dt, (y1 - y0) / h * fps / dt))
    if len(inst) >= 2:
        ax = inst[-1][0] - inst[0][0]
        ay = inst[-1][1] - inst[0][1]
        turns = 0.0
        for a, b in zip(inst, inst[1:]):
            turns += abs(_heading(b[0], b[1]) - _heading(a[0], a[1]))
        curvature = turns / max(1, len(inst) - 1)
    else:
        ax = ay = curvature = 0.0
    speed = math.hypot(vx, vy)
    energy = sum(a * a + b * b for a, b in inst) / max(1, len(inst))
    return {
        "vx": round(vx, 4),
        "vy": round(vy, 4),
        "speed": round(speed, 4),
        "heading_deg": _heading(vx, vy),
        "ax": round(ax, 4),
        "ay": round(ay, 4),
        "accel": round(math.hypot(ax, ay), 4),
        "curvature": round(curvature, 3),
        "energy": round(energy, 5),
        "persistence": round(len(traj) / max(1, span + 1), 3),
        "stance": "ok",
    }


def _hog_people(gray: Any) -> list[tuple[float, float, float, float]]:
    cv2 = _cv2()
    if cv2 is None:
        return []
    try:
        hog = cv2.HOGDescriptor()
        hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        rects, _w = hog.detectMultiScale(gray, winStride=(8, 8), padding=(8, 8), scale=1.06)
        h, w = gray.shape[:2]
        return [
            (float(x) / w, float(y) / h, float(x + rw) / w, float(y + rh) / h)
            for x, y, rw, rh in rects
        ]
    except Exception:
        return []


def _overlap(a: list[float], b: tuple[float, float, float, float]) -> float:
    x0 = max(a[0], b[0])
    y0 = max(a[1], b[1])
    x1 = min(a[2], b[2])
    y1 = min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    inter = (x1 - x0) * (y1 - y0)
    area_a = max(1e-6, (a[2] - a[0]) * (a[3] - a[1]))
    return inter / area_a


def _consensus_velocity(feats: list[dict[str, Any]], *, bin_size: float = 0.02) -> tuple[float, float]:
    """Densest velocity mode across tracks — the apparent motion of the static world.

    A plain median drifts toward the subject when many background points slide
    along edges (the aperture problem), so the densest bin is used instead.
    """
    if not feats:
        return 0.0, 0.0
    bins: dict[tuple[int, int], list[dict[str, Any]]] = {}
    for f in feats:
        key = (
            int(math.floor(f["kin"]["vx"] / bin_size)),
            int(math.floor(f["kin"]["vy"] / bin_size)),
        )
        bins.setdefault(key, []).append(f)
    # Ties go to the slower mode: a static world is the more conservative claim.
    best = max(
        bins.values(),
        key=lambda group: (
            len(group),
            -math.hypot(
                sum(g["kin"]["vx"] for g in group) / len(group),
                sum(g["kin"]["vy"] for g in group) / len(group),
            ),
        ),
    )
    return (
        sum(f["kin"]["vx"] for f in best) / len(best),
        sum(f["kin"]["vy"] for f in best) / len(best),
    )


def _cluster_tracks(
    histories: dict[int, list[tuple[int, float, float]]],
    w: int,
    h: int,
    fps: float,
    *,
    min_len: int = 4,
    max_objects: int = 12,
) -> tuple[list[list[dict[str, Any]]], tuple[float, float], float]:
    """Group tracks by coherent motion against the static-world consensus.

    Velocities stay in raw image space. Integrating per-frame flow into a
    stabilized frame accumulates drift, which turns static background corners
    into phantom movers; the median of per-track velocities does not drift.
    """
    feats: list[dict[str, Any]] = []
    for tid, hist in histories.items():
        if len(hist) < min_len:
            continue
        kin = _kinematics(hist, w, h, fps)
        mid = hist[len(hist) // 2]
        feats.append(
            {
                "tid": tid,
                "hist": hist,
                "kin": kin,
                "anchor": (mid[1] / w, mid[2] / h),
                "pos": {t: (x / w, y / h) for t, x, y in hist},
            }
        )
    if not feats:
        return [], (0.0, 0.0), 0.0

    bg_vx, bg_vy = _consensus_velocity(feats)
    for f in feats:
        f["rel_v"] = (f["kin"]["vx"] - bg_vx, f["kin"]["vy"] - bg_vy)
        f["rel_speed"] = math.hypot(*f["rel_v"])
    inliers = sum(1 for f in feats if f["rel_speed"] < _REST_SPEED * 2)
    inlier_ratio = inliers / len(feats)

    feats.sort(key=lambda f: -len(f["hist"]))
    clusters = _stitch(_agglomerate(feats), fps)
    clusters.sort(key=lambda c: -sum(len(f["hist"]) for f in c))
    return clusters[: max(1, max_objects) * 4], (bg_vx, bg_vy), round(inlier_ratio, 3)


def _cluster_positions(cluster: list[dict[str, Any]]) -> dict[int, tuple[float, float]]:
    acc: dict[int, list[tuple[float, float]]] = {}
    for f in cluster:
        for t, uv in f["pos"].items():
            acc.setdefault(t, []).append(uv)
    return {
        t: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v))
        for t, v in acc.items()
    }


def _cluster_velocity(cluster: list[dict[str, Any]], *, key: str = "rel_v") -> tuple[float, float]:
    n = len(cluster)
    if key == "rel_v":
        return (
            sum(f["rel_v"][0] for f in cluster) / n,
            sum(f["rel_v"][1] for f in cluster) / n,
        )
    return (
        sum(f["kin"]["vx"] for f in cluster) / n,
        sum(f["kin"]["vy"] for f in cluster) / n,
    )


def _stitch(
    clusters: list[list[dict[str, Any]]],
    fps: float,
    *,
    max_gap: int = 4,
    max_miss: float = 0.14,
    max_vdiff: float = 0.14,
) -> list[list[dict[str, Any]]]:
    """Rejoin clusters separated by a tracking dropout.

    Fast subjects outrun optical flow, so one object arrives as several short
    tracks. A cluster that reappears where the previous one was heading is the
    same object continuing: permanence reacquires it rather than spawning a new
    entity.
    """
    working = [list(c) for c in clusters]
    for _ in range(3):
        spans = []
        for c in working:
            pos = _cluster_positions(c)
            times = sorted(pos)
            spans.append((times[0], times[-1], pos[times[0]], pos[times[-1]], _cluster_velocity(c, key="kin"), pos))
        order = sorted(range(len(working)), key=lambda i: spans[i][0])
        absorbed: set[int] = set()
        changed = False
        for ai in order:
            if ai in absorbed:
                continue
            for bi in order:
                if bi == ai or bi in absorbed or ai in absorbed:
                    continue
                a_first, a_last, _a_start, a_end, a_vel, _ap = spans[ai]
                b_first, _b_last, b_start, _b_end, b_vel, _bp = spans[bi]
                gap = b_first - a_last
                if not 0 < gap <= max_gap:
                    continue
                dt = gap / max(1e-6, fps)
                predicted = (a_end[0] + a_vel[0] * dt, a_end[1] + a_vel[1] * dt)
                if math.dist(predicted, b_start) >= max_miss:
                    continue
                if math.hypot(a_vel[0] - b_vel[0], a_vel[1] - b_vel[1]) >= max_vdiff:
                    continue
                working[ai].extend(working[bi])
                absorbed.add(bi)
                changed = True
        working = [c for i, c in enumerate(working) if i not in absorbed]
        if not changed:
            break
    return working


def _shared_distance(
    a: dict[int, tuple[float, float]],
    b: dict[int, tuple[float, float]],
    *,
    min_shared: int = 2,
) -> tuple[float, float] | None:
    """Mean and spread of separation over frames both clusters were visible in.

    Midpoint distance fails for fast movers, whose track midpoints spread along
    the path; only positions at the same instant say whether two tracks sit on
    the same thing. Points on one rigid body hold their separation even while
    the body accelerates, so a small spread — not a similar average velocity —
    is what identifies them.
    """
    shared = a.keys() & b.keys()
    if len(shared) < min_shared:
        return None
    dists = [math.dist(a[t], b[t]) for t in shared]
    return sum(dists) / len(dists), max(dists) - min(dists)


def _agglomerate(
    feats: list[dict[str, Any]],
    *,
    max_spatial: float = 0.16,
    max_spread: float = 0.08,
    passes: int = 4,
) -> list[list[dict[str, Any]]]:
    """Merge tracks into objects by comparing against running cluster centroids.

    Comparing against a fixed seed track leaves one object split across several
    clusters, so centroids are recomputed and the merge is repeated.
    """
    clusters: list[list[dict[str, Any]]] = [[f] for f in feats]
    for _ in range(max(1, passes)):
        merged: list[list[dict[str, Any]]] = []
        positions: list[dict[int, tuple[float, float]]] = []
        velocities: list[tuple[float, float]] = []
        changed = False
        for c in clusters:
            c_pos = _cluster_positions(c)
            c_vel = _cluster_velocity(c)
            for i, (pos, _vel) in enumerate(zip(positions, velocities)):
                shared = _shared_distance(c_pos, pos)
                if shared is None:
                    continue
                mean_d, spread = shared
                if mean_d >= max_spatial or spread >= max_spread:
                    continue
                merged[i].extend(c)
                positions[i] = _cluster_positions(merged[i])
                velocities[i] = _cluster_velocity(merged[i])
                changed = True
                break
            else:
                merged.append(list(c))
                positions.append(c_pos)
                velocities.append(c_vel)
        clusters = merged
        if not changed:
            break
    return clusters


def _object_from_cluster(
    idx: int,
    cluster: list[dict[str, Any]],
    w: int,
    h: int,
    fps: float,
    frames: int,
    people: list[tuple[float, float, float, float]],
    consensus: tuple[float, float] = (0.0, 0.0),
) -> dict[str, Any]:
    by_t: dict[int, list[tuple[float, float]]] = {}
    for f in cluster:
        for t, x, y in f["hist"]:
            by_t.setdefault(t, []).append((x, y))
    times = sorted(by_t)
    trajectory: list[dict[str, Any]] = []
    centroid_hist: list[tuple[int, float, float]] = []
    for t in times:
        pts = by_t[t]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        pad_x = max(6.0, (max(xs) - min(xs)) * 0.15)
        pad_y = max(6.0, (max(ys) - min(ys)) * 0.15)
        bbox = [
            round(max(0.0, (min(xs) - pad_x)) / w, 4),
            round(max(0.0, (min(ys) - pad_y)) / h, 4),
            round(min(float(w), (max(xs) + pad_x)) / w, 4),
            round(min(float(h), (max(ys) + pad_y)) / h, 4),
        ]
        centroid_hist.append((t, cx, cy))
        trajectory.append({"t": t, "uv": [round(cx / w, 4), round(cy / h, 4)], "bbox": bbox})

    kin = _kinematics(centroid_hist, w, h, fps)
    rel_vx = kin["vx"] - consensus[0]
    rel_vy = kin["vy"] - consensus[1]
    rel_speed = math.hypot(rel_vx, rel_vy)
    relative = {
        **kin,
        "vx": round(rel_vx, 4),
        "vy": round(rel_vy, 4),
        "speed": round(rel_speed, 4),
        "heading_deg": _heading(rel_vx, rel_vy),
        "frame": "static_world",
    }
    meaning = _meaning(rel_vx, rel_vy, rel_speed, kind="object")

    bbox_last = trajectory[-1]["bbox"] if trajectory else [0.0, 0.0, 0.0, 0.0]
    bbox_first = trajectory[0]["bbox"] if trajectory else bbox_last
    model = "rigid"
    confidence = 0.3
    stance = "insufficient"
    for person in people:
        if _overlap(bbox_last, person) > 0.25 or _overlap(bbox_first, person) > 0.25:
            model = "human"
            confidence = 0.45
            break
    supported = bbox_last[3] >= GROUND_Y - 0.04
    aspect = (bbox_last[2] - bbox_last[0]) / max(1e-6, bbox_last[3] - bbox_last[1])
    last_t = times[-1] if times else 0
    lost = last_t < frames - 2
    return {
        "id": f"object:{idx}",
        "index": idx,
        "model": model,
        "kind": "subject" if model == "human" else "object",
        "label": meaning,
        "identity": "insufficient",
        "identity_stance": "insufficient",
        "stance": stance,
        "confidence": confidence,
        "track_count": len(cluster),
        "first_frame": times[0] if times else 0,
        "last_frame": last_t,
        "bbox": bbox_last,
        "bbox_first": bbox_first,
        "aspect": round(aspect, 3),
        "area": round(max(0.0, (bbox_last[2] - bbox_last[0]) * (bbox_last[3] - bbox_last[1])), 5),
        "trajectory": trajectory[:64],
        "kinematics": kin,
        "relative": relative,
        "meaning": meaning,
        "independent": rel_speed >= _REST_SPEED * 2,
        "rel_speed": round(rel_speed, 4),
        "supported": bool(supported),
        "support_stance": "ok" if supported else "insufficient",
        "permanence": {
            "state": "lost" if lost else "tracked",
            "last_seen": last_t,
            "policy": "lost track dead-reckons; it does not spawn a new object",
        },
    }


def _scene_objects(frame: Any, *, max_regions: int = 10) -> list[dict[str, Any]]:
    """Static structure candidates from contours — identity always insufficient."""
    cv2 = _cv2()
    np = _np()
    if cv2 is None or np is None:
        return []
    gray = _gray(frame)
    h, w = gray.shape[:2]
    edges = cv2.Canny(gray, 60, 170)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=2)
    try:
        contours, _hier = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    except ValueError:
        return []
    rows: list[dict[str, Any]] = []
    for c in sorted(contours, key=cv2.contourArea, reverse=True)[:max_regions]:
        x, y, cw, ch = cv2.boundingRect(c)
        area = (cw * ch) / float(w * h)
        if area < 0.004:
            continue
        rows.append(
            {
                "id": f"structure:{len(rows)}",
                "bbox": [round(x / w, 4), round(y / h, 4), round((x + cw) / w, 4), round((y + ch) / h, 4)],
                "area": round(area, 5),
                "on_ground": (y + ch) / h >= GROUND_Y - 0.05,
                "identity": "insufficient",
                "stance": "insufficient",
                "source": "contour",
            }
        )
    return rows


def predict_object(
    obj: dict[str, Any],
    *,
    fps: float,
    horizon: int = 8,
    ground_y: float = GROUND_Y,
) -> dict[str, Any]:
    """Forward-integrate observed velocity; gravity only when measured."""
    traj = obj.get("trajectory") or []
    if not traj:
        return {"object": obj["id"], "states": [], "mode": "unknown", "stance": "insufficient"}
    kin = obj.get("kinematics") or {}
    vx = float(kin.get("vx") or 0.0)
    vy = float(kin.get("vy") or 0.0)
    ay = float(kin.get("ay") or 0.0)
    speed = float(kin.get("speed") or 0.0)
    x, y = traj[-1]["uv"]
    t0 = int(traj[-1]["t"])
    dt = 1.0 / max(1e-6, fps)
    supported = bool(obj.get("supported"))
    airborne = not supported
    gravity_measured = airborne and ay > 0.02
    # Contact is judged at the object's foot, not its centroid.
    bbox = traj[-1].get("bbox") or [x, y, x, y]
    foot_offset = max(0.0, float(bbox[3]) - y)
    foot_y = y + foot_offset
    cvx, cvy = vx, vy
    # An object whose foot already sits on the ground plane cannot keep falling:
    # the support constraint zeroes downward velocity before extrapolation.
    landed = foot_y >= ground_y and cvy > 0
    if landed:
        cvy = 0.0
        gravity_measured = False
        speed = abs(cvx)
    if speed < _REST_SPEED:
        mode = "rest"
    elif obj.get("permanence", {}).get("state") == "lost":
        mode = "dead_reckon"
    elif gravity_measured:
        mode = "ballistic"
    else:
        mode = "linear"
    stance = "ok" if mode in {"rest", "linear", "ballistic"} else "insufficient"
    states: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    for step in range(1, max(1, horizon) + 1):
        if mode == "rest":
            nx, ny = x, y
        else:
            if gravity_measured and not landed:
                cvy += ay * dt
            nx = x + cvx * dt
            ny = y + cvy * dt
        n_foot = ny + foot_offset
        if not landed and cvy > 0 and foot_y < ground_y <= n_foot:
            ny = ground_y - foot_offset
            n_foot = ground_y
            cvy = 0.0
            landed = True
            events.append({"kind": "ground_contact", "t": t0 + step, "uv": [round(nx, 4), round(ny, 4)]})
        foot_y = n_foot
        exits = not (-0.05 <= nx <= 1.05 and -0.05 <= ny <= 1.05)
        states.append(
            {
                "t": t0 + step,
                "uv": [round(nx, 4), round(ny, 4)],
                "v": [round(cvx, 4), round(cvy, 4)],
                "mode": "resting" if landed else mode,
                "in_frame": not exits,
            }
        )
        if exits and not any(e["kind"] == "exits_frame" for e in events):
            events.append({"kind": "exits_frame", "t": t0 + step})
        x, y = nx, ny
    return {
        "id": f"prediction:{obj['id']}",
        "object": obj["id"],
        "mode": mode,
        "horizon": len(states),
        "dt": round(dt, 5),
        "gravity_measured": gravity_measured,
        "gravity_stance": "ok" if gravity_measured else "insufficient",
        "states": states,
        "events": events,
        "stance": stance,
        "falsifier": FALSIFIER,
    }


def _interactions(objects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Pairwise relations grounded in shared frames only."""
    out: list[dict[str, Any]] = []
    for i, a in enumerate(objects):
        pa = {p["t"]: p for p in a.get("trajectory") or []}
        for b in objects[i + 1 :]:
            pb = {p["t"]: p for p in b.get("trajectory") or []}
            shared = sorted(set(pa) & set(pb))
            if len(shared) < 2:
                continue
            d0 = math.dist(pa[shared[0]]["uv"], pb[shared[0]]["uv"])
            d1 = math.dist(pa[shared[-1]]["uv"], pb[shared[-1]]["uv"])
            dmin = min(math.dist(pa[t]["uv"], pb[t]["uv"]) for t in shared)
            overlap = _overlap(pa[shared[-1]]["bbox"], tuple(pb[shared[-1]]["bbox"]))  # type: ignore[arg-type]
            rels: list[str] = []
            if dmin < _NEAR_DIST:
                rels.append("near")
            if d1 < d0 - 0.03:
                rels.append("approaches")
            elif d1 > d0 + 0.03:
                rels.append("separates")
            elif dmin < _NEAR_DIST:
                rels.append("co_moves")
            if overlap > 0.2:
                loser = b if b.get("permanence", {}).get("state") == "lost" else None
                if loser is not None:
                    rels.append("occludes")
            for rel in rels:
                out.append(
                    {
                        "id": f"interaction:{a['id']}:{rel}:{b['id']}",
                        "a": a["id"],
                        "b": b["id"],
                        "rel": rel,
                        "d_start": round(d0, 4),
                        "d_end": round(d1, 4),
                        "d_min": round(dmin, 4),
                        "frames": [shared[0], shared[-1]],
                        "stance": "ok",
                    }
                )
    return out


def _contacts(objects: list[dict[str, Any]], *, ground_y: float = GROUND_Y) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for obj in objects:
        for p in obj.get("trajectory") or []:
            if p["bbox"][3] >= ground_y - 0.02:
                rows.append(
                    {
                        "id": f"contact:{obj['id']}:ground",
                        "object": obj["id"],
                        "surface": "ground",
                        "t": p["t"],
                        "uv": p["uv"],
                        "stance": "insufficient",
                        "note": "ground plane is a prior, not a measurement",
                    }
                )
                break
    return rows


def _shots(cuts: list[int], frames: int, fps: float) -> list[dict[str, Any]]:
    bounds = [0] + [c for c in cuts if 0 < c < frames] + [frames]
    shots: list[dict[str, Any]] = []
    for i, (a, b) in enumerate(zip(bounds, bounds[1:])):
        if b <= a:
            continue
        shots.append(
            {
                "id": f"shot:{i}",
                "index": i,
                "start": a,
                "end": b - 1,
                "frames": b - a,
                "seconds": round((b - a) / max(1e-6, fps), 3),
                "continuity": "continuous",
                "stance": "ok",
            }
        )
    return shots or [
        {
            "id": "shot:0",
            "index": 0,
            "start": 0,
            "end": max(0, frames - 1),
            "frames": frames,
            "seconds": round(frames / max(1e-6, fps), 3),
            "continuity": "continuous",
            "stance": "ok",
        }
    ]


def _windows(
    frames: int,
    fps: float,
    objects: list[dict[str, Any]],
    shots: list[dict[str, Any]],
    *,
    size: int = 8,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for i, start in enumerate(range(0, max(1, frames), max(1, size))):
        end = min(frames - 1, start + size - 1)
        members = [
            o["id"]
            for o in objects
            if not (o["last_frame"] < start or o["first_frame"] > end)
        ]
        shot = next((s["id"] for s in shots if s["start"] <= start <= s["end"]), "shot:0")
        out.append(
            {
                "id": f"window:{start}-{end}",
                "index": i,
                "start": start,
                "end": end,
                "seconds": [round(start / max(1e-6, fps), 3), round(end / max(1e-6, fps), 3)],
                "shot": shot,
                "objects": members,
                "stance": "ok",
            }
        )
    return out


def analyze_clip(
    frames: list[Any],
    fps: float = 24.0,
    *,
    max_objects: int = 12,
    horizon: int = 8,
    window_size: int = 8,
) -> dict[str, Any]:
    """Full observation pass over a clip: shots, camera, objects, contacts, prediction."""
    np = _np()
    fps = float(fps) or 24.0
    n = len(frames)
    if not frames or np is None:
        return {
            "schema": SCHEMA,
            "frames": n,
            "fps": fps,
            "backend": "none",
            "stance": "insufficient",
            "objects": [],
            "shots": [],
            "windows": [],
            "predictions": [],
            "falsifier": FALSIFIER,
        }
    work = [_resize(f) for f in frames]
    grays = [_gray(f) for f in work]
    h, w = grays[0].shape[:2]
    full_h, full_w = frames[0].shape[:2]

    cuts = detect_cuts(grays)
    shots = _shots(cuts, n, fps)
    lighting = _lighting_timeline(grays)

    histories, flows = _lk_flow(grays)
    backend = "extractum-cv2" if histories else "extractum-numpy"
    if not histories:
        histories = _grid_motion(grays)
        flows = [(0.0, 0.0)] * max(0, n - 1)

    people = _hog_people(grays[len(grays) // 2])
    clusters, consensus, inlier_ratio = _cluster_tracks(histories, w, h, fps, max_objects=max_objects)
    candidates = [
        _object_from_cluster(i, c, w, h, fps, n, people, consensus)
        for i, c in enumerate(clusters)
    ]
    candidates = [o for o in candidates if o["trajectory"]]
    # Only compact clusters that move against the static world become objects.
    # Everything else is background, reported as a count rather than as entities.
    movers_only = sorted(
        (o for o in candidates if o["independent"] and o["area"] <= 0.45),
        key=lambda o: -o["rel_speed"],
    )
    objects = movers_only[:max_objects]
    separation_ok = inlier_ratio >= _MIN_INLIER_RATIO
    for i, obj in enumerate(objects):
        obj["index"] = i
        obj["id"] = f"object:{i}"
        # Without a background majority, camera and subject motion cannot be
        # told apart, so the object claim itself is only a candidate.
        obj["separation"] = "ok" if separation_ok else "insufficient"
        if not separation_ok:
            obj["confidence"] = round(min(float(obj["confidence"]), 0.2), 3)
    static_clusters = len(candidates) - len(objects)

    # Whatever the static world appears to do is what the camera did.
    cam_vx, cam_vy = consensus
    cam_speed = math.hypot(cam_vx, cam_vy)
    # Without a sizable group agreeing on a static background, camera motion
    # cannot be separated from subject motion, so the estimate stays insufficient.
    cam_stance = (
        "ok"
        if backend == "extractum-cv2" and inlier_ratio >= _MIN_INLIER_RATIO and len(histories) >= 8
        else "insufficient"
    )
    camera = {
        "id": "camera",
        "meaning": _meaning(cam_vx, cam_vy, cam_speed, kind="camera"),
        "vx": round(cam_vx, 4),
        "vy": round(cam_vy, 4),
        "speed": round(cam_speed, 4),
        "heading_deg": _heading(cam_vx, cam_vy),
        "stability": inlier_ratio,
        "inlier_ratio": inlier_ratio,
        "tracks": len(histories),
        "flow_samples": [[round(a, 3), round(b, 3)] for a, b in flows[: max(1, n // 8 or 1) * 8][:16]],
        "stance": cam_stance,
        "prediction": {
            "vx": round(cam_vx, 4),
            "vy": round(cam_vy, 4),
            "mode": "linear" if cam_speed >= _REST_SPEED else "rest",
            "stance": cam_stance,
        },
    }

    predictions = [predict_object(o, fps=fps, horizon=horizon) for o in objects]
    interactions = _interactions(objects)
    contacts = _contacts(objects)
    structures = _scene_objects(work[len(work) // 2])
    windows = _windows(n, fps, objects, shots, size=window_size)

    movers = list(objects)
    return {
        "schema": SCHEMA,
        "backend": backend,
        "frames": n,
        "fps": round(fps, 3),
        "duration_s": round(n / max(1e-6, fps), 3),
        "size": [int(full_w), int(full_h)],
        "aspect": round(full_w / max(1, full_h), 3),
        "cuts": cuts,
        "shots": shots,
        "windows": windows,
        "camera": camera,
        "objects": objects,
        "movers": [o["id"] for o in movers],
        "static_clusters": static_clusters,
        "structures": structures,
        "people_detected": len(people),
        "interactions": interactions,
        "contacts": contacts,
        "predictions": predictions,
        "lighting": lighting,
        "physics": {
            "gravity": [0.0, 1.0],
            "gravity_stance": "prior",
            "ground_y": GROUND_Y,
            "ground_stance": "insufficient",
            "inertia": True,
            "no_teleport": True,
            "no_new_objects": True,
            "scale": "insufficient — image-normalized units only",
        },
        "stance": "ok" if objects else "insufficient",
        "falsifier": FALSIFIER,
    }


__all__ = [
    "SCHEMA",
    "GROUND_Y",
    "FALSIFIER",
    "analyze_clip",
    "detect_cuts",
    "predict_object",
]
