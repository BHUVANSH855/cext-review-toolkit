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

MCP_SERVER_DIR = Path(__file__).resolve().parent

for path in (REPO_ROOT, SCRIPTS_DIR, MCP_SERVER_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import review_engine  # noqa: E402

from scanner_catalog import list_scanner_info  # noqa: E402
from scanner_registry import (  # noqa: E402
    available_scanners,
    run_scanners,
)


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
    """Run a basic CPython C-extension health review."""
    normalized_target = _validate_target(target)

    return review_engine.review(
        normalized_target,
        scanners=["refcounts"],
    )


@mcp.tool()
def list_scanners() -> list[str]:
    """List scanners available to the review toolkit."""
    return available_scanners()


@mcp.tool()
def scanner_catalog() -> list[dict[str, object]]:
    """Describe scanners and their capabilities."""
    return list_scanner_info()


@mcp.tool()
def review_extension(
    target: str,
    scanners: list[str] | None = None,
    min_python: str | None = None,
) -> dict[str, Any]:
    """Discover a C extension project and run selected review scanners."""
    normalized_target = _validate_target(target)

    discovery = review_engine.discover_extension(normalized_target)

    results = run_scanners(
        normalized_target,
        scanners,
        min_python=min_python,
    )

    return {
        "toolkit": "cext-review-toolkit",
        "target": normalized_target,
        "discovery": discovery,
        "scanners": results,
    }


if __name__ == "__main__":
    mcp.run()