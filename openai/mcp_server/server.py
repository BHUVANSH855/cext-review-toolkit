from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from mcp.server import MCPServer


REPO_ROOT = Path(__file__).resolve().parents[2]

SCRIPTS_DIR = (
    REPO_ROOT
    / "plugins"
    / "cext-review-toolkit"
    / "scripts"
)

sys.path.insert(0, str(SCRIPTS_DIR))

import review_engine  # noqa: E402


mcp = MCPServer("cext-review-toolkit")


def _validate_target(target: str) -> str:
    """Validate and normalize a review target."""
    if not isinstance(target, str) or not target.strip():
        raise ValueError("target must be a non-empty path")

    path = Path(target).expanduser().resolve()

    if not path.exists():
        raise ValueError(f"target does not exist: {path}")

    if not path.is_dir() and not path.is_file():
        raise ValueError(f"target is not a file or directory: {path}")

    return str(path)


@mcp.tool()
def cext_health(target: str) -> dict[str, Any]:
    """Run a basic CPython C-extension health review.

    The target is analyzed with the existing cext-review-toolkit
    review engine and structured findings are returned.
    """
    normalized_target = _validate_target(target)

    return review_engine.review(
        normalized_target,
        scanners=["refcounts"],
    )


if __name__ == "__main__":
    mcp.run()