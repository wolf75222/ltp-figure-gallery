"""Collect figures for each paper by trying the configured sources in order."""
from __future__ import annotations

import re
import threading
from concurrent.futures import ThreadPoolExecutor

from . import store
from .sources import Found, registry


def _records(paper: dict, found: Found) -> list[dict]:
    out, used = [], set()
    for f in found.figures:
        key = "f%d" % f["num"]
        while key in used:
            key += "b"
        used.add(key)
        rec = {"id": "%s-%s" % (paper["id"], key), "paper": paper["id"], "num": f["num"], "label": f["label"],
               "caption": f["caption"][:2000], "source": found.source, "anchor": f.get("anchor", "")}
        if "images" in f:
            rec["images"] = f["images"]
            if "printed" in f:
                rec["printed"] = f["printed"]
        else:
            rec.update(pdf=f["pdf"], page=f["page"], bbox=f["bbox"])
        out.append(rec)
    return out


def _attempt(sources: dict, order: list[str], ctx, paper: dict) -> tuple[Found | None, list[str]]:
    tried = []
    for name in order:
        try:
            found = sources[name](ctx, paper)
        except Exception as err:  # one broken PDF must not stop the run
            found = Found(name, "error", url=re.sub(r"\s+", " ", str(err))[:120])
        if found.status != "skip":
            tried.append("%s:%s" % (name, found.status))
        if found.figures:
            return found, tried
    return None, tried


def run(ctx, *, limit: int = 0, retry: bool = False, reparse: bool = False, only: list[str] | None = None,
        workers: int = 6, log=print) -> dict:
    """Process new papers; retry: all papers; reparse: re-extract papers that have figures, from cache."""
    papers = store.load_papers(ctx.paths.papers)
    db = store.load_figures(ctx.paths.figures)
    sources = registry()
    order = [s for s in ctx.cfg["sources"]["order"] if not only or s in only]
    status, figures = db["papers"], db["figures"]
    if reparse:
        todo = [p for p in papers if status.get(p["id"], {}).get("n")]
    else:
        todo = [p for p in papers if retry or p["id"] not in status
                or (not status[p["id"]].get("n") and status[p["id"]].get("order") != order)]
    if limit:
        todo = todo[:limit]
    log("  %d papers to process with: %s" % (len(todo), ", ".join(order)))

    lock = threading.Lock()
    done = 0

    def work(paper: dict) -> None:
        nonlocal done, figures
        found, tried = _attempt(sources, [status[paper["id"]]["source"]] if reparse else order, ctx, paper)
        if reparse and not found:
            return
        with lock:
            old = {f["id"]: f for f in figures if f["paper"] == paper["id"]}
            figures = [f for f in figures if f["paper"] != paper["id"]]
            if found:
                for rec in _records(paper, found):
                    prev = old.get(rec["id"])
                    if prev and prev.get("media") and prev.get("bbox") == rec.get("bbox")                             and prev.get("images") == rec.get("images"):
                        rec["media"] = prev["media"]
                    figures.append(rec)
            status[paper["id"]] = {"source": found.source if found else "", "n": len(found.figures) if found else 0,
                                   "tried": tried, "order": status.get(paper["id"], {}).get("order", order) if reparse else order,
                                   "at": store.now()}
            done += 1
            log("  %4d/%d  %-14s %3d  %s" % (done, len(todo), found.source if found else "-",
                                            len(found.figures) if found else 0, paper["title"][:70]))
            if done % 20 == 0:
                store.write(ctx.paths.figures, {"papers": status, "figures": figures})

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(work, todo))
    store.write(ctx.paths.figures, {"papers": status, "figures": figures})
    return {"papers": status, "figures": figures}
