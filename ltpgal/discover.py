"""Find relevant papers in the catalogues (ltpgal.catalogues), merge the versions of each paper and keep
the best ones for the profile."""
from __future__ import annotations

from . import store
from .catalogues import arxiv, hal, ntrs, openalex, zenodo
from .catalogues.common import relevant
from .text import norm

VENUE_RANK = {"journal": 0, "conference": 1, "thesis": 2, "report": 2, "other": 2, "preprint": 3}


def _keys(p: dict) -> list[tuple[str, str]]:
    keys = [("title", norm(p["title"]))]
    if p.get("arxiv"):
        keys.append(("arxiv", p["arxiv"].lower()))
    if p.get("doi"):
        keys.append(("doi", p["doi"]))
    return keys


def _combine(q: dict, p: dict) -> None:
    """Fold p into q: the journal record wins over the preprint, links and counts are unioned."""
    if VENUE_RANK[p["venue_type"]] < VENUE_RANK[q["venue_type"]]:
        for k in ("id", "title", "authors", "more_authors", "year", "date", "venue", "venue_type"):
            q[k] = p[k]
    for k in ("arxiv", "doi", "license", "abstract"):
        q[k] = q.get(k) or p.get(k) or ""
    q["citations"] = max(q["citations"], p["citations"])
    q["score"] = max(q["score"], p["score"])
    q["oa"] = q["oa"] + [o for o in p["oa"] if o["url"] not in {x["url"] for x in q["oa"]}]
    if p.get("pinned"):
        q["pinned"] = True


def _merge(papers: list[dict]) -> list[dict]:
    """One record per paper, matching journal and preprint versions by title, arXiv id or DOI."""
    out, index = [], {}
    for p in papers:
        q = next((index[k] for k in _keys(p) if k in index), None)
        if q is None:
            out.append(p)
            q = p
        else:
            _combine(q, p)
        for k in _keys(p) + _keys(q):
            index[k] = q
    return out


def select(papers: list[dict], limit: int, max_theses: int) -> list[dict]:
    """Papers readable for free (arXiv, open access) first, then by score; theses and reports,
    long documents, are capped to the most relevant."""
    papers = sorted(papers, key=lambda p: (not (p.get("arxiv") or p.get("oa")), -p["score"], -p["citations"]))
    kept, long_docs = [], 0
    for p in papers:
        if p["venue_type"] in ("thesis", "report"):
            long_docs += 1
            if long_docs > max_theses:
                continue
        kept.append(p)
    return kept[:limit]


def _still_relevant(cfg: dict, p: dict) -> bool:
    """Re-check a stored paper against the current profile (keywords and filters may have changed)."""
    s = relevant(cfg, p["title"], p.get("abstract", ""))
    if s is None:
        return False
    p["score"] = s
    return True


def _complete_arxiv_only(ctx, papers: list[dict]) -> None:
    """Records found only on arXiv: citations, licence and open-access copies from OpenAlex."""
    bare = [p for p in papers if p["id"].startswith("arXiv-")]
    dois = ["10.48550/arxiv." + p["arxiv"] for p in bare] + [p["doi"] for p in bare]
    known = {k: q for q in openalex.fetch_dois(ctx, dois, pinned=False) for k in _keys(q)}
    for p in bare:
        q = next((known[k] for k in _keys(p) if k in known), None)
        if q:
            score = p["score"]
            _combine(p, q)
            p["id"], p["score"] = q["id"], max(score, q["score"])


def run(ctx, *, refresh: bool = False, max_papers: int = 0, log=print) -> list[dict]:
    cfg, disc = ctx.cfg, ctx.cfg["discovery"]
    keywords = [kw for t in cfg["topics"].values() for kw in t.get("keywords", ())]
    found, seen = openalex.search(ctx, keywords, refresh=refresh, log=log)
    for catalogue in (arxiv, hal, zenodo, ntrs):
        found += catalogue.search(ctx, keywords, refresh=refresh, log=log)
    earlier = [p for p in store.load_papers(ctx.paths.papers) if not p.get("pinned") and _still_relevant(cfg, p)]
    papers = _merge(found + earlier)
    _complete_arxiv_only(ctx, papers)
    papers = select(_merge(papers), max_papers or int(disc["max_papers"]), int(disc.get("max_theses", 150)))

    previous = [p for p in store.load_papers(ctx.paths.papers) if p.get("pinned")]
    papers = _merge(openalex.fetch_dois(ctx, disc.get("include_dois", [])) + previous + papers)
    arxiv.licences(ctx, papers, log=log)
    papers.sort(key=lambda p: (not p.get("pinned"), -p["score"], -p["citations"]))
    store.write(ctx.paths.papers, {"updated": store.now(), "seen": seen, "papers": papers})
    return papers
