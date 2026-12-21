#!/usr/bin/env python3
"""Classify changed paths for the bounded trunk CI lanes.

The repository-wide guards always run. This script only decides whether the
Python pipeline checks and frontend checks are relevant to a push. Manual
dispatches and workflow changes use ``--all`` so CI changes validate every lane.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

PIPELINE_PREFIXES = ("data-pipeline/", "scripts/", "tests/")
PIPELINE_FILES = {"pyproject.toml", "requirements-ci.txt", "requirements-dev.txt"}

FRONTEND_PREFIXES = ("data/derived/", "frontend/", "models/")
FRONTEND_FILES = {"CHANGELOG.md", "VERSION"}

WORKFLOW_PREFIX = ".github/workflows/"


def normalize(path: str) -> str:
    return path.strip().replace("\\", "/").removeprefix("./")


def classify(paths: list[str], *, force_all: bool = False) -> dict[str, bool]:
    normalized = {normalize(path) for path in paths if normalize(path)}
    workflow = any(path.startswith(WORKFLOW_PREFIX) for path in normalized)
    run_all = force_all or workflow

    pipeline = run_all or any(
        path in PIPELINE_FILES or path.startswith(PIPELINE_PREFIXES) for path in normalized
    )
    frontend = run_all or any(
        path in FRONTEND_FILES or path.startswith(FRONTEND_PREFIXES) for path in normalized
    )
    return {"pipeline": pipeline, "frontend": frontend}


def write_github_output(path: Path, result: dict[str, bool]) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        for key, value in result.items():
            stream.write(f"{key}={str(value).lower()}\n")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--all", action="store_true", dest="force_all")
    parser.add_argument("--stdin0", action="store_true", help="Read NUL-delimited paths from stdin")
    parser.add_argument("--github-output", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    paths = list(args.paths)
    if args.stdin0:
        paths.extend(sys.stdin.buffer.read().decode("utf-8").split("\0"))

    result = classify(paths, force_all=args.force_all)
    output = args.github_output or (Path(value) if (value := os.getenv("GITHUB_OUTPUT")) else None)
    if output:
        write_github_output(output, result)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
