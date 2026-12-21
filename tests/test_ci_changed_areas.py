from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("ci_changed_areas", ROOT / "scripts" / "ci_changed_areas.py")
assert SPEC and SPEC.loader
CI_CHANGED_AREAS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CI_CHANGED_AREAS)


def test_docs_only_keeps_expensive_lanes_off() -> None:
    assert CI_CHANGED_AREAS.classify(["README.md", "docs/methods/01_indices.md"]) == {
        "pipeline": False,
        "frontend": False,
    }


def test_pipeline_paths_select_only_python_lane() -> None:
    for path in ("data-pipeline/run.py", "scripts/check_artifacts.py", "tests/test_contract.py"):
        assert CI_CHANGED_AREAS.classify([path]) == {"pipeline": True, "frontend": False}


def test_frontend_and_shipped_assets_select_frontend_lane() -> None:
    for path in ("frontend/src/App.tsx", "data/derived/catalog.json", "models/registry.json", "VERSION"):
        assert CI_CHANGED_AREAS.classify([path]) == {"pipeline": False, "frontend": True}


def test_ci_inputs_select_python_lane() -> None:
    for path in ("requirements-ci.txt", "requirements-dev.txt", "pyproject.toml"):
        assert CI_CHANGED_AREAS.classify([path]) == {"pipeline": True, "frontend": False}


def test_workflow_and_manual_runs_select_every_lane() -> None:
    assert CI_CHANGED_AREAS.classify([".github/workflows/ci.yaml"]) == {
        "pipeline": True,
        "frontend": True,
    }
    assert CI_CHANGED_AREAS.classify([], force_all=True) == {"pipeline": True, "frontend": True}


def test_windows_and_relative_paths_are_normalized() -> None:
    assert CI_CHANGED_AREAS.classify([".\\frontend\\src\\App.tsx"]) == {
        "pipeline": False,
        "frontend": True,
    }
