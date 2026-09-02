from __future__ import annotations

import importlib.util
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SERVER_PATH = REPO_ROOT / "openai" / "mcp_server" / "server.py"


def load_server():
    spec = importlib.util.spec_from_file_location(
        "cext_mcp_server",
        SERVER_PATH,
    )

    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load {SERVER_PATH}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


server = load_server()


def test_cext_health_rejects_missing_target() -> None:
    missing = REPO_ROOT / "does-not-exist"

    try:
        server.cext_health(str(missing))
    except ValueError as exc:
        assert "does not exist" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_cext_health_rejects_empty_target() -> None:
    try:
        server.cext_health("")
    except ValueError as exc:
        assert "non-empty path" in str(exc)
    else:
        raise AssertionError("Expected ValueError")