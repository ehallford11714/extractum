from __future__ import annotations

import pytest

from extractum.pipeline import analyze_project
from extractum.video_physics import analyze_clip, detect_cuts, predict_object
from extractum.visual_intel import (
    extract_visual_context,
    merge_visual_into_graph,
    persist_visual_world,
    visual_morphemes_from_world,
)

np = pytest.importorskip("numpy")


def _frame(w: int = 160, h: int = 120, bg: int = 40):
    return np.full((h, w, 3), bg, dtype=np.uint8)


def _moving_square(n: int = 16, *, dx: float = 6.0, dy: float = 0.0, start=(20, 30)):
    frames = []
    for t in range(n):
        f = _frame()
        x = int(start[0] + dx * t)
        y = int(start[1] + dy * t)
        f[max(0, y) : y + 22, max(0, x) : x + 22] = 230
        f[70:74, :] = 120
        frames.append(f)
    return frames


def _scene(w: int = 240, h: int = 180):
    """Static, non-repetitive background: a regular grid gives sliding LK matches."""
    rng = np.random.default_rng(7)
    bg = rng.integers(40, 90, size=(h, w, 3), dtype=np.uint8)
    for _ in range(60):
        bx = int(rng.integers(0, w - 10))
        by = int(rng.integers(0, h - 10))
        size = int(rng.integers(4, 9))
        bg[by : by + size, bx : bx + size] = int(rng.integers(130, 200))
    bg[150:, :] = 110
    return bg


def _marker(size: int = 24):
    rng = np.random.default_rng(3)
    patch = rng.integers(150, 245, size=(size, size, 3), dtype=np.uint8)
    patch[::6, :] = 30
    patch[:, ::6] = 30
    return patch


def _falling_clip(n: int = 36, *, stride: int = 2):
    """Static camera, one textured marker accelerating downward onto the floor.

    Acceleration is kept low enough that inter-frame displacement stays inside
    what optical flow can follow, which is the regime real footage occupies.
    """
    bg = _scene()
    marker = _marker()
    frames = []
    for t in range(n):
        f = bg.copy()
        y = min(int(10 + 0.09 * t * t), 126)
        f[y : y + 24, 60:84] = marker
        frames.append(f)
    return frames[::stride] if stride > 1 else frames


def test_clip_yields_objects_camera_and_prediction():
    obs = analyze_clip(_moving_square(), fps=8.0)
    assert obs["frames"] == 16
    assert obs["shots"]
    assert obs["windows"]
    assert obs["camera"]["meaning"].startswith("camera.")
    assert obs["physics"]["gravity"] == [0.0, 1.0]
    assert obs["physics"]["scale"].startswith("insufficient")
    for pred in obs["predictions"]:
        assert pred["mode"] in {"rest", "linear", "ballistic", "dead_reckon"}
        assert pred["gravity_stance"] in {"ok", "insufficient"}


def test_cuts_detected_on_scene_change():
    a = [_frame(bg=20) for _ in range(5)]
    b = [_frame(bg=230) for _ in range(5)]
    grays = [f[:, :, 0] for f in a + b]
    assert 5 in detect_cuts(grays)


def test_prediction_respects_ground_and_rest():
    resting = {
        "id": "object:0",
        "supported": True,
        "trajectory": [{"t": 0, "uv": [0.5, 0.5], "bbox": [0.4, 0.4, 0.6, 0.6]}],
        "kinematics": {"vx": 0.0, "vy": 0.0, "speed": 0.0, "ay": 0.0},
        "permanence": {"state": "tracked"},
    }
    out = predict_object(resting, fps=8.0, horizon=4)
    assert out["mode"] == "rest"
    assert all(s["uv"] == [0.5, 0.5] for s in out["states"])

    falling = {
        "id": "object:1",
        "supported": False,
        "trajectory": [{"t": 0, "uv": [0.5, 0.2], "bbox": [0.4, 0.1, 0.6, 0.3]}],
        "kinematics": {"vx": 0.0, "vy": 0.4, "speed": 0.4, "ay": 0.3},
        "permanence": {"state": "tracked"},
    }
    fall = predict_object(falling, fps=8.0, horizon=24)
    assert fall["mode"] == "ballistic"
    assert fall["gravity_measured"] is True
    assert any(e["kind"] == "ground_contact" for e in fall["events"])
    # Contact is judged at the foot of the bbox, so the centroid stops one
    # half-height above the ground plane and never sinks through it.
    foot_offset = 0.3 - 0.2
    assert all(s["uv"][1] + foot_offset <= 0.7201 for s in fall["states"])
    assert fall["states"][-1]["mode"] == "resting"


def test_photo_world_is_static_and_honest(tmp_path):
    cv2 = pytest.importorskip("cv2")
    path = tmp_path / "still.png"
    cv2.imwrite(str(path), _frame(bg=90))
    world = extract_visual_context(path, rel="still.png")
    assert world["modality"] == "photo"
    assert world["falsifier"] == "not observed / insufficient"
    graph = world["graph"]
    assert graph["node_count"] > 0
    ids = {n["id"] for n in graph["nodes"]}
    assert "visual:still.png:world" in ids
    assert "policy:visual-scale-insufficient" in ids
    for n in graph["nodes"]:
        if n["kind"] in {"object", "subject"}:
            assert n["stance"] == "insufficient"
    pack = world["context_map"]["pack_md"]
    assert "# extractum visual scaffold" in pack
    assert "## scene" in pack
    assert "## surroundings" in pack
    assert "## predict" in pack
    written = persist_visual_world(tmp_path, world)
    dest = tmp_path / ".extractum" / "visual" / "still.png"
    assert dest.joinpath("context_map.md").is_file()
    assert dest.joinpath("context.md").is_file()
    assert "context_md" in written


def test_video_world_graph_and_morphemes(tmp_path):
    cv2 = pytest.importorskip("cv2")
    path = tmp_path / "clip.mp4"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 8.0, (160, 120))
    if not writer.isOpened():
        pytest.skip("no mp4 encoder available")
    for f in _moving_square(24):
        writer.write(f)
    writer.release()

    world = extract_visual_context(path, rel="clip.mp4", max_frames=24, target_fps=8.0)
    assert world["modality"] == "video"
    graph = world["graph"]
    kinds = set(graph["kinds"])
    assert {"world", "camera", "shot", "window"} <= kinds
    rels = {e["rel"] for e in graph["edges"]}
    assert "next_window" in rels
    assert "predicts" in rels

    cmap = world["context_map"]
    assert cmap["chars"] <= cmap["budget"]
    assert cmap["falsifier"] == "not observed / insufficient"
    assert "# extractum visual scaffold" in cmap["pack_md"]
    assert "## scene" in cmap["pack_md"]
    assert "## predict" in cmap["pack_md"]

    morphs = visual_morphemes_from_world(world)
    kinds = {m["kind"] for m in morphs}
    assert any(k.startswith("visual.") for k in kinds)
    assert any(m["kind"] == "visual.camera" for m in morphs)


def test_static_camera_and_falling_object_are_read_correctly():
    pytest.importorskip("cv2")
    obs = analyze_clip(_falling_clip(), fps=6.0)

    cam = obs["camera"]
    assert cam["meaning"] == "camera.rest"
    assert cam["stance"] == "ok"
    assert cam["speed"] < 0.02

    assert obs["objects"], "a moving marker should separate from the static world"
    assert len(obs["objects"]) <= 3, "one marker should not fragment into many objects"
    lead = obs["objects"][0]
    assert lead["meaning"] == "object.fall"
    assert 60 <= lead["relative"]["heading_deg"] <= 120, "fall should read as downward"
    assert lead["independent"] is True

    events = {e["kind"] for p in obs["predictions"] for e in p["events"]}
    assert "ground_contact" in events


def test_low_agreement_downgrades_camera_and_objects():
    pytest.importorskip("cv2")
    # A near-featureless scene gives no background majority to measure against.
    obs = analyze_clip([_frame(bg=40) for _ in range(8)], fps=8.0)
    assert obs["camera"]["stance"] == "insufficient"
    assert obs["stance"] == "insufficient"
    for obj in obs["objects"]:
        assert obj["separation"] == "insufficient"
        assert obj["confidence"] <= 0.2


def test_merge_anchors_visual_net_to_file_node(tmp_path):
    cv2 = pytest.importorskip("cv2")
    path = tmp_path / "still.png"
    cv2.imwrite(str(path), _frame(bg=120))
    world = extract_visual_context(path, rel="still.png")
    payload = {
        "nodes": [{"id": "file:still.png", "kind": "image", "family": "context", "label": "still.png"}],
        "edges": [],
        "node_count": 1,
        "edge_count": 0,
    }
    merge_visual_into_graph(payload, rel="still.png", world=world, file_node_id="file:still.png")
    assert payload["node_count"] > 1
    rels = {(e["source"], e["rel"]) for e in payload["edges"]}
    assert ("file:still.png", "depicts") in rels
    assert payload["visual_worlds"][0]["path"] == "still.png"


def test_video_flows_into_project_graph_and_map(tmp_path, monkeypatch):
    cv2 = pytest.importorskip("cv2")
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    (tmp_path / "README.md").write_text("# Motion study\n\nA falling marker.\n", encoding="utf-8")
    assets = tmp_path / "assets"
    assets.mkdir()

    path = assets / "drop.mp4"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 12.0, (240, 180))
    if not writer.isOpened():
        pytest.skip("no mp4 encoder available")
    for f in _falling_clip(stride=1):
        writer.write(f)
    writer.release()

    result = analyze_project(tmp_path, research=False, use_codeevolve=False, budget=6000)

    assets_seen = result["visual"]["assets"]
    assert [a["modality"] for a in assets_seen] == ["video"]

    graph = result["graph"]
    assert "video" in graph["kinds"]
    assert {"world", "camera", "shot", "window"} <= set(graph["kinds"])
    rels = {(e["source"], e["rel"]) for e in graph["edges"]}
    assert ("file:assets/drop.mp4", "depicts") in rels

    cmap = result["map"]
    assert cmap["visual"] and cmap["visual"][0]["path"] == "assets/drop.mp4"
    assert "## visual (physics + objects)" in cmap["pack_md"]

    per_asset = tmp_path / ".extractum" / "visual" / "assets_drop.mp4"
    assert (per_asset / "physics.json").is_file()
    assert (per_asset / "context_map.md").is_file()
    assert (per_asset / "context.md").is_file()
    asset_map = (per_asset / "context_map.md").read_text(encoding="utf-8")
    assert "# extractum visual scaffold" in asset_map
    assert "## scene" in asset_map
    assert "## surroundings" in asset_map
    assert "## predict" in asset_map
    assert cmap["visual"][0].get("map") == ".extractum/visual/assets_drop.mp4/context_map.md"

    # The clip is indexed by what the pixels showed, not by its filename.
    page = next(n for n in graph["nodes"] if n["id"] == "page:assets/drop.mp4#p1")
    assert "camera" in page["text"]
    assert page["source"].startswith("visual:")
