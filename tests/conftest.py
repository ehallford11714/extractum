from __future__ import annotations

from pathlib import Path

import pytest

PNG_1X1 = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000a49444154789c63000100000500010d0a2db40000000049454e44ae426082"
)


@pytest.fixture
def mini_project(tmp_path: Path) -> Path:
    (tmp_path / "README.md").write_text(
        "# Auth research notes\n\nThis knowledge-base documents OAuth login flows for the ML nlp toolkit.\n",
        encoding="utf-8",
    )
    (tmp_path / "notes.txt").write_text("Session tokens and authentication handbook.\n", encoding="utf-8")
    src = tmp_path / "src"
    src.mkdir()
    (src / "auth.py").write_text("def login():\n    return 'oauth'\n", encoding="utf-8")
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "logo.png").write_bytes(PNG_1X1)
    (assets / "logo.txt").write_text("Company mark used on the login page.\n", encoding="utf-8")
    return tmp_path
