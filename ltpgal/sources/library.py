"""PDFs you already have (Zotero storage, a downloads folder...), indexed by DOI.

"ltpgal import <dir>" records {doi: path} in data/library.json; the PDFs stay where they are.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .. import store
from . import Found
from .pdf import extract

DOI = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>{}\[\]⟨⟩]+)", re.I)
ARXIV = re.compile(r"arXiv:\s*(\d{4}\.\d{4,5})", re.I)


def doi_of(path: Path) -> str:
    """DOI from the PDF metadata or its first two pages ("" if none)."""
    import pymupdf
    try:
        with pymupdf.open(path) as doc:
            text = " ".join(str(v) for v in (doc.metadata or {}).values())
            text += " " + " ".join(doc[i].get_text() for i in range(min(2, doc.page_count)))
    except Exception:
        return ""
    m = DOI.search(text)
    if m:
        return m.group(1).rstrip(".,;)").lower()
    m = ARXIV.search(text)
    return "10.48550/arxiv." + m.group(1) if m else ""


def index(ctx, folders: list[Path], log=print) -> dict[str, str]:
    lib = store.read(ctx.paths.library, {"pdfs": {}})
    known = {v["path"] for v in lib["pdfs"].values()}
    added = 0
    for folder in folders:
        for path in sorted(Path(folder).expanduser().rglob("*.pdf")):
            if str(path) in known or path.stat().st_size > 150_000_000:
                continue
            doi = doi_of(path)
            if doi:
                lib["pdfs"][doi] = {"path": str(path), "sha1": hashlib.sha1(path.read_bytes()).hexdigest()[:12]}
                added += 1
    store.write(ctx.paths.library, lib)
    log("  %d PDFs indexed (%d new)" % (len(lib["pdfs"]), added))
    return lib["pdfs"]


def lookup(ctx, paper: dict) -> tuple[str, Path] | None:
    keys = [paper.get("doi")] + (["10.48550/arxiv." + paper["arxiv"].lower()] if paper.get("arxiv") else [])
    for k in keys:
        entry = ctx.library.get(k or "")
        if entry and Path(entry["path"]).exists():
            return k, Path(entry["path"])
    return None


def resolve(ctx, ref: str) -> Path | None:
    """Path for a "library:<doi>" reference (paths stay out of data/figures.json)."""
    entry = ctx.library.get(ref.removeprefix("library:"))
    return Path(entry["path"]) if entry and Path(entry["path"]).exists() else None


def find(ctx, paper: dict) -> Found:
    hit = lookup(ctx, paper)
    if hit is None:
        return Found("library", "skip")
    key, path = hit
    figures = extract(path.read_bytes())
    for f in figures:
        f.update(pdf="library:" + key, anchor="https://doi.org/" + paper["doi"] if paper.get("doi") else "")
    return Found("library", "ok" if figures else "no-figures", figures, "library:" + key)
