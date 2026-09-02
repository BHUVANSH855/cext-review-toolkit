from __future__ import annotations

import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from openai.mcp_server import server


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


def test_list_scanners_returns_registered_scanners() -> None:
    assert server.list_scanners() == [
        "error_paths",
        "format_strings",
        "gil_usage",
        "module_state",
        "null_checks",
        "pyerr_clear",
        "refcounts",
        "resource_lifecycle",
        "type_slots",
        "version_compat",
    ]


def test_review_extension_rejects_unknown_scanner() -> None:
    fixture = (
        REPO_ROOT
        / "tests"
        / "fixtures"
        / "simple_extension"
    )

    try:
        server.review_extension(
            str(fixture),
            ["does_not_exist"],
        )
    except ValueError as exc:
        assert "Unknown scanner(s): does_not_exist" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_scanner_catalog_contains_core_scanners() -> None:
    catalog = server.scanner_catalog()

    names = {item["name"] for item in catalog}

    assert names == {
        "error_paths",
        "format_strings",
        "gil_usage",
        "module_state",
        "null_checks",
        "pyerr_clear",
        "refcounts",
        "resource_lifecycle",
        "type_slots",
        "version_compat",
    }

    version_compat = next(
        item
        for item in catalog
        if item["name"] == "version_compat"
    )

    assert version_compat["requires_options"] == ["min_python"]