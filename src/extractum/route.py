"""Device SLM vs cloud routing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from extractum.device import assess_hardware
from extractum.providers import (
    Endpoint,
    list_provider_presets,
    optional_complete,
    resolve_endpoint,
)


def list_providers(repo: Path | str | None = None) -> dict[str, Any]:
    hw = assess_hardware()
    ep = resolve_endpoint("auto", repo=repo, hardware=hw)
    return {
        "hardware": hw.to_dict(),
        "auto": ep.to_dict(),
        "providers": list_provider_presets(),
        "hint": (
            "auto: local SLM if RAM/GPU allow (EXTRACTUM_SKIP_HF=1 to skip), else first "
            "configured cloud key (OPENAI_API_KEY, ANTHROPIC_API_KEY, XAI_API_KEY, "
            "MOONSHOT_API_KEY, OPENROUTER_API_KEY). Copy examples/models.json to "
            ".extractum/models.json. Azure/Google are not in CodeEvolve's catalog."
        ),
    }


def resolve(provider: str | None = "auto", **kwargs: Any) -> Endpoint:
    return resolve_endpoint(provider, **kwargs)
