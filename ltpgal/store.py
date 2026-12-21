"""JSON files under data/: papers, figures, curation, local library."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write(path: Path, payload, *, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) if compact \
        else json.dumps(payload, ensure_ascii=False, indent=1)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text + "\n", encoding="utf-8")
    os.replace(tmp, path)


def load_papers(path: Path) -> list[dict]:
    return read(path, {"papers": []})["papers"]


def load_figures(path: Path) -> dict:
    """{"papers": {paper_id: harvest status}, "figures": [figure, ...]}"""
    return read(path, {"papers": {}, "figures": []})
