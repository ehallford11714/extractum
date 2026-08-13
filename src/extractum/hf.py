"""Hugging Face helpers (optional extra). Fail closed if skipped or missing."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from extractum.device import assess_hardware, skip_hf
from extractum.providers import load_models_config


def hf_token() -> str | None:
    return os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")


def hf_cache_dir(root: Path | None = None) -> Path:
    env = os.environ.get("EXTRACTUM_HF_CACHE") or os.environ.get("HF_HOME")
    if env:
        return Path(env)
    if root:
        return Path(root) / ".extractum" / "hf_cache"
    return Path.home() / ".extractum" / "hf_cache"


def hf_available() -> dict[str, Any]:
    if skip_hf():
        return {"ok": False, "reason": "EXTRACTUM_SKIP_HF or CODEEVOLVE_SKIP_HF set"}
    try:
        import torch  # noqa: F401
        from transformers import AutoConfig  # noqa: F401
    except Exception as exc:
        return {"ok": False, "reason": f"missing extra extractum[hf]: {exc}"}
    return {"ok": True, "reason": "transformers/torch importable"}


def pick_models(root: Path | None = None) -> dict[str, str]:
    cfg = load_models_config(root)
    hw = assess_hardware()
    models = cfg.get("models") if isinstance(cfg.get("models"), dict) else {}
    vision = (
        os.environ.get("EXTRACTUM_VISION_MODEL")
        or models.get("vision")
        or ("Salesforce/blip-image-captioning-base" if (hw.vram_gb or 0) < 8 else "Salesforce/blip-image-captioning-large")
    )
    embed = os.environ.get("EXTRACTUM_EMBED_MODEL") or models.get("embed") or "sentence-transformers/all-MiniLM-L6-v2"
    slm = os.environ.get("EXTRACTUM_HF_MODEL") or models.get("slm") or hw.recommended_model
    return {"slm": slm, "embed": embed, "vision": vision, "cache": str(hf_cache_dir(root))}
