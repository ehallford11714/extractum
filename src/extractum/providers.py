"""Cloud + local provider catalog (mirrors CodeEvolve names; no secrets)."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from extractum.device import HardwareProfile, assess_hardware, skip_hf


@dataclass
class ProviderPreset:
    name: str
    kind: str
    label: str
    default_base_url: str | None
    default_model: str
    env_keys: list[str] = field(default_factory=list)
    env_base_url: str | None = None
    env_model: str | None = None
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "kind": self.kind,
            "label": self.label,
            "default_base_url": self.default_base_url,
            "default_model": self.default_model,
            "env_keys": list(self.env_keys),
            "notes": self.notes,
        }


PROVIDERS: dict[str, ProviderPreset] = {
    "auto": ProviderPreset("auto", "auto", "Auto (local SLM if device allows, else first cloud key)", None, "", notes="Offline heuristic if neither"),
    "heuristic": ProviderPreset("heuristic", "heuristic", "Heuristic (no LLM)", None, "heuristic"),
    "slm": ProviderPreset("slm", "local_slm", "Local SLM (Qwen2.5-0.5B default)", None, "Qwen/Qwen2.5-0.5B-Instruct", env_model="EXTRACTUM_HF_MODEL"),
    "hf-qwen": ProviderPreset("hf-qwen", "local_hf", "Local HF Qwen sized by GPU/RAM", None, "Qwen/Qwen2.5-1.5B-Instruct", env_model="EXTRACTUM_HF_MODEL"),
    "openai": ProviderPreset("openai", "openai_compatible", "OpenAI", "https://api.openai.com/v1", "gpt-4o-mini", env_keys=["OPENAI_API_KEY", "EXTRACTUM_LLM_API_KEY", "CODEEVOLVE_LLM_API_KEY"]),
    "anthropic": ProviderPreset("anthropic", "anthropic", "Anthropic Claude", "https://api.anthropic.com/v1", "claude-sonnet-4-20250514", env_keys=["ANTHROPIC_API_KEY"]),
    "grok": ProviderPreset("grok", "openai_compatible", "xAI Grok", "https://api.x.ai/v1", "grok-3-mini", env_keys=["XAI_API_KEY", "GROK_API_KEY"]),
    "kimi": ProviderPreset("kimi", "openai_compatible", "Moonshot Kimi", "https://api.moonshot.ai/v1", "moonshot-v1-128k", env_keys=["MOONSHOT_API_KEY", "KIMI_API_KEY"]),
    "kimik3": ProviderPreset("kimik3", "openai_compatible", "Kimi K3", "https://api.moonshot.ai/v1", "kimi-k2-0905-preview", env_keys=["MOONSHOT_API_KEY", "KIMI_API_KEY"]),
    "openrouter": ProviderPreset("openrouter", "openai_compatible", "OpenRouter", "https://openrouter.ai/api/v1", "openai/gpt-4o-mini", env_keys=["OPENROUTER_API_KEY"]),
    "custom": ProviderPreset("custom", "openai_compatible", "Custom OpenAI-compatible", None, "gpt-4o-mini", env_keys=["EXTRACTUM_LLM_API_KEY", "OPENAI_API_KEY"], env_base_url="EXTRACTUM_LLM_BASE_URL", notes="Requires --base-url"),
    "openai_compatible": ProviderPreset("openai_compatible", "openai_compatible", "Generic OpenAI-compatible", "https://api.openai.com/v1", "gpt-4o-mini", env_keys=["EXTRACTUM_LLM_API_KEY", "OPENAI_API_KEY"]),
}

ALIASES = {
    "gpt": "openai",
    "claude": "anthropic",
    "xai": "grok",
    "moonshot": "kimi",
    "kimi-k3": "kimik3",
    "k3": "kimik3",
    "qwen": "hf-qwen",
    "hf": "hf-qwen",
    "local": "slm",
    "none": "heuristic",
}


@dataclass
class Endpoint:
    provider: str
    kind: str
    model: str
    base_url: str | None = None
    api_key: str | None = None
    source: str = "default"
    extras: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "kind": self.kind,
            "model": self.model,
            "base_url": self.base_url,
            "api_key_set": bool(self.api_key),
            "source": self.source,
            "extras": dict(self.extras),
        }

    @property
    def configured(self) -> bool:
        if self.kind in {"heuristic", "local_slm", "local_hf"}:
            return True
        if self.kind == "anthropic":
            return bool(self.api_key)
        if self.kind == "openai_compatible":
            return bool(self.api_key and self.base_url)
        return False


def _first_env(names: list[str]) -> str | None:
    for n in names:
        v = os.environ.get(n)
        if v:
            return v
    return None


def load_models_config(repo: Path | str | None = None) -> dict[str, Any]:
    candidates: list[Path] = []
    if repo:
        candidates.append(Path(repo) / ".extractum" / "models.json")
    candidates.append(Path.cwd() / ".extractum" / "models.json")
    candidates.append(Path.home() / ".extractum" / "models.json")
    for path in candidates:
        if path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    data["_config_path"] = str(path)
                    return data
            except (OSError, json.JSONDecodeError):
                continue
    return {}


def list_provider_presets() -> list[dict[str, Any]]:
    return [p.to_dict() for p in PROVIDERS.values()]


def normalize_provider(name: str | None) -> str:
    raw = (name or "auto").lower().strip()
    raw = ALIASES.get(raw, raw)
    if raw in PROVIDERS:
        return raw
    return "custom"


def resolve_endpoint(
    provider: str | None = "auto",
    *,
    model: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    repo: Path | str | None = None,
    prefer_local: bool | None = None,
    hardware: HardwareProfile | None = None,
) -> Endpoint:
    cfg = load_models_config(repo)
    prov = normalize_provider(provider or cfg.get("provider") or os.environ.get("EXTRACTUM_AGENT_PROVIDER") or "auto")
    file_ep = cfg.get("endpoints") if isinstance(cfg.get("endpoints"), dict) else {}
    file_for = file_ep.get(prov) if isinstance(file_ep, dict) else {}
    if not isinstance(file_for, dict):
        file_for = {}
    hw = hardware or assess_hardware()
    if prov == "auto":
        return _resolve_auto(model=model, base_url=base_url, api_key=api_key, cfg=cfg, prefer_local=prefer_local, hw=hw)

    preset = PROVIDERS.get(prov) or PROVIDERS["custom"]
    resolved_model = model or file_for.get("model") or cfg.get("model") or (os.environ.get(preset.env_model) if preset.env_model else None) or os.environ.get("EXTRACTUM_LLM_MODEL") or preset.default_model
    resolved_base = base_url or file_for.get("base_url") or cfg.get("base_url") or (os.environ.get(preset.env_base_url) if preset.env_base_url else None) or os.environ.get("EXTRACTUM_LLM_BASE_URL") or preset.default_base_url
    resolved_key = api_key or file_for.get("api_key") or cfg.get("api_key") or _first_env(preset.env_keys)
    if preset.kind == "local_hf" and not model:
        resolved_model = os.environ.get("EXTRACTUM_HF_MODEL") or hw.recommended_model
    return Endpoint(
        provider=preset.name,
        kind=preset.kind,
        model=str(resolved_model),
        base_url=str(resolved_base).rstrip("/") if resolved_base else None,
        api_key=resolved_key,
        source="cli" if (model or base_url or api_key) else "env",
        extras={"hardware": hw.to_dict()},
    )


def _configured_clouds(cfg: dict[str, Any]) -> list[Endpoint]:
    order = list(cfg.get("provider_order") or ["openai", "anthropic", "grok", "kimik3", "kimi", "openrouter"])
    out: list[Endpoint] = []
    for name in order:
        if name in {"auto", "heuristic", "slm", "hf-qwen"}:
            continue
        ep = resolve_endpoint(name)
        if ep.configured and ep.kind in {"openai_compatible", "anthropic"}:
            out.append(ep)
    return out


def _resolve_auto(
    *,
    model: str | None,
    base_url: str | None,
    api_key: str | None,
    cfg: dict[str, Any],
    prefer_local: bool | None,
    hw: HardwareProfile,
) -> Endpoint:
    prefer = prefer_local if prefer_local is not None else (
        os.environ.get("EXTRACTUM_AGENT_PREFER_LOCAL", "").lower() in {"1", "true", "yes"} or bool(cfg.get("prefer_local"))
    )
    if base_url and (api_key or _first_env(["EXTRACTUM_LLM_API_KEY", "OPENAI_API_KEY"])):
        return Endpoint("custom", "openai_compatible", model or "gpt-4o-mini", base_url.rstrip("/"), api_key or _first_env(["EXTRACTUM_LLM_API_KEY", "OPENAI_API_KEY"]), source="auto", extras={"reason": "explicit base_url"})
    clouds = _configured_clouds(cfg)
    strong_gpu = bool(hw.cuda_available and (hw.vram_gb or 0) >= 8.0)
    modest_gpu = bool(hw.cuda_available and (hw.vram_gb or 0) >= 2.0)
    if (prefer or hw.slm_ok) and not skip_hf():
        if strong_gpu:
            ep = resolve_endpoint("hf-qwen", model=model, hardware=hw)
            ep.source = "auto"
            ep.extras = {"reason": "GPU VRAM allows larger local Qwen", "hardware": hw.to_dict()}
            return ep
        if modest_gpu or (hw.slm_ok and hw.ram_gb >= 8.0 and not clouds) or prefer:
            ep = resolve_endpoint("slm", model=model, hardware=hw)
            ep.source = "auto"
            ep.extras = {"reason": "Local SLM (device headroom)", "hardware": hw.to_dict()}
            if prefer or not clouds:
                return ep
    if clouds:
        chosen = clouds[0]
        if model:
            chosen.model = model
        chosen.source = "auto"
        chosen.extras = {"reason": f"cloud credential for {chosen.provider}", "hardware": hw.to_dict()}
        return chosen
    if hw.slm_ok and not skip_hf():
        ep = resolve_endpoint("slm", model=model, hardware=hw)
        ep.source = "auto"
        ep.extras = {"reason": "fallback local SLM", "hardware": hw.to_dict()}
        return ep
    return Endpoint("heuristic", "heuristic", "heuristic", source="auto", extras={"reason": "no local headroom and no API keys", "hardware": hw.to_dict()})


def _openai_chat(base_url: str, api_key: str, model: str, system: str, user: str) -> str:
    payload = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "max_tokens": 800}
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310
        data = json.loads(resp.read().decode("utf-8"))
    return str(data["choices"][0]["message"]["content"])


def optional_complete(endpoint: Endpoint, system: str, user: str) -> str | None:
    """Best-effort LLM call. Returns None if heuristic / unconfigured / error."""
    if endpoint.kind in {"heuristic"} or not endpoint.configured:
        return None
    if endpoint.kind in {"local_slm", "local_hf"}:
        return None  # building index/graph/map must not require local generate
    try:
        if endpoint.kind == "anthropic" and endpoint.api_key:
            payload = {"model": endpoint.model, "max_tokens": 800, "system": system, "messages": [{"role": "user", "content": user}]}
            req = urllib.request.Request(
                "https://api.anthropic.com/v1/messages",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "x-api-key": endpoint.api_key, "anthropic-version": "2023-06-01"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310
                data = json.loads(resp.read().decode("utf-8"))
            blocks = data.get("content") or []
            return "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict))
        if endpoint.kind == "openai_compatible" and endpoint.api_key and endpoint.base_url:
            return _openai_chat(endpoint.base_url, endpoint.api_key, endpoint.model, system, user)
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, json.JSONDecodeError, TimeoutError, OSError):
        return None
    return None
