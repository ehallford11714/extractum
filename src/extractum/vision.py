"""Image / vision captions for graph evidence. Mockable; never invent from filename."""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from extractum.device import skip_hf
from extractum.hf import hf_available, hf_cache_dir, hf_token, pick_models
from extractum.providers import resolve_endpoint

CaptionFn = Callable[[Path], dict[str, Any] | None]


@dataclass
class ImageCaption:
    path: str
    caption: str
    labels: list[str]
    source: str
    confidence: float | None
    stance: str
    model: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "caption": self.caption,
            "labels": list(self.labels),
            "source": self.source,
            "confidence": self.confidence,
            "stance": self.stance,
            "model": self.model,
        }


def _insufficient(rel: str, reason: str) -> ImageCaption:
    return ImageCaption(
        path=rel,
        caption="",
        labels=[],
        source="none",
        confidence=0.0,
        stance="insufficient",
        model=reason,
    )


def _hf_caption(path: Path, model_id: str, cache: Path) -> ImageCaption | None:
    status = hf_available()
    if not status.get("ok"):
        return None
    token = hf_token()
    try:
        os.environ.setdefault("HF_HOME", str(cache))
        from PIL import Image  # type: ignore
        from transformers import pipeline  # type: ignore

        kw: dict[str, Any] = {"model": model_id}
        if token:
            kw["token"] = token
        pipe = pipeline("image-to-text", **kw)
        img = Image.open(path).convert("RGB")
        out = pipe(img)
        text = ""
        if isinstance(out, list) and out:
            text = str(out[0].get("generated_text") or out[0].get("caption") or "")
        elif isinstance(out, dict):
            text = str(out.get("generated_text") or "")
        if not text.strip():
            return None
        return ImageCaption(
            path=path.name,
            caption=text.strip(),
            labels=[t for t in text.lower().replace(",", " ").split() if len(t) > 3][:8],
            source=f"hf:{model_id}",
            confidence=0.55,
            stance="ok",
            model=model_id,
        )
    except Exception:
        return None


def _cloud_vision(path: Path, rel: str) -> ImageCaption | None:
    ep = resolve_endpoint("auto")
    if ep.kind not in {"openai_compatible", "anthropic"} or not ep.api_key:
        return None
    try:
        raw = path.read_bytes()
    except OSError:
        return None
    b64 = base64.standard_b64encode(raw).decode("ascii")
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    prompt = "Caption this image in one sentence. List 3-6 object labels. Do not guess unseen text."
    try:
        if ep.kind == "openai_compatible" and ep.base_url:
            payload = {
                "model": ep.model,
                "max_tokens": 200,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                        ],
                    }
                ],
            }
            req = urllib.request.Request(
                f"{ep.base_url.rstrip('/')}/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {ep.api_key}"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310
                data = json.loads(resp.read().decode("utf-8"))
            text = str(data["choices"][0]["message"]["content"])
            src = f"{ep.provider}:vision"
        else:
            return None
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, json.JSONDecodeError, TimeoutError, OSError):
        return None
    if not text.strip():
        return None
    return ImageCaption(
        path=rel,
        caption=text.strip()[:500],
        labels=[],
        source=src,
        confidence=0.5,
        stance="ok",
        model=ep.model,
    )


def caption_image(
    path: Path,
    *,
    rel: str | None = None,
    root: Path | None = None,
    captioner: CaptionFn | None = None,
) -> ImageCaption:
    """Produce caption evidence. Filename is never treated as image content."""
    rel = rel or path.name
    if captioner is not None:
        got = captioner(path)
        if got:
            return ImageCaption(
                path=rel,
                caption=str(got.get("caption") or ""),
                labels=list(got.get("labels") or []),
                source=str(got.get("source") or "mock"),
                confidence=got.get("confidence"),
                stance=str(got.get("stance") or "ok"),
                model=str(got.get("model") or "mock"),
            )
        return _insufficient(rel, "captioner returned none")
    if skip_hf():
        cloud = _cloud_vision(path, rel)
        return cloud or _insufficient(rel, "SKIP_HF and no cloud vision")
    models = pick_models(root)
    cache = hf_cache_dir(root)
    cache.mkdir(parents=True, exist_ok=True)
    hf = _hf_caption(path, models["vision"], cache)
    if hf:
        hf.path = rel
        return hf
    cloud = _cloud_vision(path, rel)
    return cloud or _insufficient(rel, "no vision model ran")
