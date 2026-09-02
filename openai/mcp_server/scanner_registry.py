from __future__ import annotations

import sys
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]

SCRIPTS_DIR = (
    REPO_ROOT
    / "plugins"
    / "cext-review-toolkit"
    / "scripts"
)

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import review_engine  # noqa: E402


def available_scanners() -> list[str]:
    """Return scanners currently registered with the review engine."""
    return sorted(review_engine.SCANNERS)


def run_scanners(
    target: str,
    scanners: list[str] | None = None,
    *,
    min_python: str | None = None,
) -> dict[str, dict[str, Any]]:
    """Run the selected scanners for a target."""
    selected = scanners or available_scanners()

    unknown = sorted(set(selected) - set(available_scanners()))
    if unknown:
        raise ValueError(
            f"Unknown scanner(s): {', '.join(unknown)}"
        )

    return {
        name: review_engine.run_scanner(
            name,
            target,
            min_python=min_python,
        )
        for name in selected
    }