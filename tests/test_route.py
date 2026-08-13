from extractum.route import list_providers
from extractum.vision import caption_image


def test_providers_list_includes_cloud():
    payload = list_providers()
    names = {p["name"] for p in payload["providers"]}
    for n in ("auto", "openai", "anthropic", "grok", "kimi", "kimik3", "openrouter", "custom", "slm"):
        assert n in names


def test_skip_hf_image_insufficient(mini_project, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    cap = caption_image(mini_project / "assets" / "logo.png", rel="assets/logo.png", root=mini_project)
    assert cap.stance == "insufficient"
    assert cap.caption == ""


def test_mock_vision_caption(mini_project):
    cap = caption_image(
        mini_project / "assets" / "logo.png",
        rel="assets/logo.png",
        captioner=lambda p: {"caption": "red geometric mark", "source": "hf:mock", "confidence": 0.7, "stance": "ok"},
    )
    assert cap.stance == "ok"
    assert "mark" in cap.caption
    assert cap.source.startswith("hf:") or cap.source == "hf:mock"
