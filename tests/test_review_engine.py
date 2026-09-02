from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest


SCRIPTS_DIR = (
    Path(__file__).resolve().parent.parent
    / "plugins"
    / "cext-review-toolkit"
    / "scripts"
)

sys.path.insert(0, str(SCRIPTS_DIR))

import review_engine  # noqa: E402


def test_review_engine_has_refcount_scanner():
    assert "refcounts" in review_engine.SCANNERS
    assert review_engine.SCANNERS["refcounts"].name == "scan_refcounts.py"


def test_review_engine_rejects_unknown_scanner():
    with pytest.raises(ValueError, match="Unknown scanner"):
        review_engine.run_scanner("does-not-exist", ".")


def test_review_engine_output_is_json_serializable(monkeypatch):
    discovery = {
        "project_root": "/tmp/project",
        "extensions": [],
    }

    scanner = {
        "findings": [],
        "summary": {
            "total_findings": 0,
        },
    }

    monkeypatch.setattr(
        review_engine,
        "discover_extension",
        lambda target: discovery,
    )
    monkeypatch.setattr(
        review_engine,
        "run_scanner",
        lambda name, target, **kwargs: scanner,
    )

    result = review_engine.review(".")

    assert result["toolkit"] == "cext-review-toolkit"
    assert result["discovery"] == discovery
    assert result["scanners"]["refcounts"] == scanner

    json.dumps(result)