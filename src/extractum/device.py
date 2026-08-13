"""Hardware probe → local SLM / HF Qwen tier (CodeEvolve-style ladder)."""

from __future__ import annotations

import os
import platform
from dataclasses import dataclass, field
from typing import Any

QWEN_LADDER: list[tuple[str, float, float]] = [
    ("Qwen/Qwen2.5-0.5B-Instruct", 4.0, 2.0),
    ("Qwen/Qwen2.5-1.5B-Instruct", 8.0, 4.0),
    ("Qwen/Qwen2.5-3B-Instruct", 12.0, 8.0),
    ("Qwen/Qwen2.5-7B-Instruct", 24.0, 16.0),
]


@dataclass
class HardwareProfile:
    ram_gb: float
    vram_gb: float | None
    cuda_available: bool
    cpu_count: int
    platform: str
    recommended_model: str
    recommended_vision: str
    slm_ok: bool
    vision_ok: bool
    notes: list[str] = field(default_factory=list)
    disk_free_gb: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "ram_gb": self.ram_gb,
            "vram_gb": self.vram_gb,
            "cuda_available": self.cuda_available,
            "cpu_count": self.cpu_count,
            "platform": self.platform,
            "recommended_model": self.recommended_model,
            "recommended_vision": self.recommended_vision,
            "slm_ok": self.slm_ok,
            "vision_ok": self.vision_ok,
            "notes": list(self.notes),
            "disk_free_gb": self.disk_free_gb,
        }


def _truthy(name: str) -> bool:
    return os.environ.get(name, "").lower() in {"1", "true", "yes"}


def _ram_gb() -> float:
    env = os.environ.get("EXTRACTUM_RAM_GB") or os.environ.get("CODEEVOLVE_RAM_GB")
    if env:
        try:
            return float(env)
        except ValueError:
            pass
    try:
        import psutil  # type: ignore

        return float(psutil.virtual_memory().total) / (1024**3)
    except Exception:
        return 8.0


def _vram() -> tuple[bool, float | None]:
    try:
        import torch  # type: ignore

        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            return True, float(props.total_memory) / (1024**3)
    except Exception:
        pass
    return False, None


def _disk_free() -> float | None:
    try:
        import shutil

        target = os.path.expanduser("~")
        return float(shutil.disk_usage(target).free) / (1024**3)
    except Exception:
        return None


def skip_hf() -> bool:
    return _truthy("EXTRACTUM_SKIP_HF") or _truthy("CODEEVOLVE_SKIP_HF")


def assess_hardware() -> HardwareProfile:
    ram = _ram_gb()
    cuda, vram = _vram()
    disk = _disk_free()
    notes: list[str] = []
    recommended = QWEN_LADDER[0][0]
    if cuda and vram is not None:
        for mid, need_ram, need_vram in QWEN_LADDER:
            if ram >= need_ram and vram >= need_vram:
                recommended = mid
        notes.append(f"CUDA VRAM ≈ {vram:.1f} GB")
    else:
        for mid, need_ram in (("Qwen/Qwen2.5-0.5B-Instruct", 4.0), ("Qwen/Qwen2.5-1.5B-Instruct", 10.0)):
            if ram >= need_ram:
                recommended = mid
        notes.append("No CUDA — cap local SLM at ≤1.5B")
    override = os.environ.get("EXTRACTUM_HF_MODEL") or os.environ.get("CODEEVOLVE_HF_MODEL")
    if override:
        recommended = override
        notes.append(f"HF model override={override}")
    local_ok = (not skip_hf()) and ram >= 4.0 and (disk is None or disk >= 2.0)
    vision = "Salesforce/blip-image-captioning-base"
    if cuda and (vram or 0) >= 8.0:
        vision = "Salesforce/blip-image-captioning-large"
    v_over = os.environ.get("EXTRACTUM_VISION_MODEL")
    if v_over:
        vision = v_over
        notes.append(f"vision override={v_over}")
    if skip_hf():
        notes.append("SKIP_HF set — local transformers path disabled")
    return HardwareProfile(
        ram_gb=round(ram, 2),
        vram_gb=round(vram, 2) if vram is not None else None,
        cuda_available=cuda,
        cpu_count=os.cpu_count() or 1,
        platform=platform.platform(),
        recommended_model=recommended,
        recommended_vision=vision,
        slm_ok=local_ok,
        vision_ok=local_ok,
        notes=notes,
        disk_free_gb=round(disk, 2) if disk is not None else None,
    )
