"""Find relevant papers on OpenAlex from the profile's keywords."""
from __future__ import annotations

import re
import urllib.parse

from . import store
from .text import clean, hits, norm, rule

API = "https://api.openalex.org/works"
SELECT = ("id,doi,title,publication_year,publication_date,type,cited_by_count,primary_location,"
          "locations,best_oa_location,primary_topic,authorships,abstract_inverted_index")
ARXIV_URL = re.compile(r"arxiv\.org/(?:abs|pdf|html)/([a-z\-]+(?:\.[a-z]{2})?/\d{7}|\d{4}\.\d{4,5})", re.I)
ARXIV_DOI = re.compile(r"^10\.48550/arxiv\.(.+)$", re.I)
VENUE_RANK = {"journal": 0, "conference": 1, "other": 2, "preprint": 3}
VERSION_RANK = {"publishedVersion": 0, "acceptedVersion": 1, "submittedVersion": 2}


def score(topics: dict, title: str, abstract: str) -> tuple[float, list[str]]:
    """Weighted keyword score; a title hit counts 1.5x, each topic is capped at 3x its weight."""
    nt, na = norm(title), norm(abstract)
    total, found_topics = 0.0, []
    for tid, t in topics.items():
        w, s = float(t["weight"]), 0.0
        for term in (*t.get("keywords", ()), *t.get("variants", ())):
            if rule(term).search(nt):
                s += 1.5 * w
            elif rule(term).search(na):
                s += w
        if s:
            found_topics.append(tid)
            total += min(s, 3 * w)
    return round(total, 2), found_topics


def _abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pos = {i: word for word, idxs in inv.items() for i in idxs}
    return " ".join(pos[i] for i in sorted(pos))


def _arxiv_id(work: dict) -> str:
    m = ARXIV_DOI.match((work.get("doi") or "").replace("https://doi.org/", ""))
    if m:
        return m.group(1)
    for loc in work.get("locations") or []:
        for url in (loc.get("landing_page_url"), loc.get("pdf_url")):
            m = ARXIV_URL.search(url or "")
            if m:
                return m.group(1)
    return ""


def _open_access(work: dict) -> tuple[list[dict], str]:
    """Open-access PDF locations (arXiv excluded) and the best known licence."""
    pdfs, seen = [], set()
    for loc in work.get("locations") or []:
        url = loc.get("pdf_url") or ""
        if not url or "arxiv.org" in url or url in seen:
            continue
        seen.add(url)
        pdfs.append({"url": url, "host": urllib.parse.urlsplit(url).hostname or "",
                     "version": loc.get("version") or "", "license": loc.get("license") or ""})
    pdfs.sort(key=lambda p: VERSION_RANK.get(p["version"], 3))
    best = (work.get("best_oa_location") or {}).get("license") or ""
    licence = best or next((loc.get("license") for loc in work.get("locations") or [] if loc.get("license")), "")
    return pdfs, licence or ""


def to_paper(cfg: dict, work: dict, force: bool = False) -> dict | None:
    disc = cfg["discovery"]
    title = clean(work.get("title"))
    abstract = clean(_abstract(work.get("abstract_inverted_index")))
    if len(title) < 8:
        return None
    field = ((work.get("primary_topic") or {}).get("field") or {}).get("display_name") or ""
    relevance, _ = score(cfg["topics"], title, abstract)
    if not force:
        text = norm(title + " " + abstract)
        if hits(disc.get("exclude", ()), text) or (disc.get("require") and not hits(disc["require"], text)):
            return None
        if field and field not in disc["fields"]:
            return None
        if relevance < float(disc["min_score"]):
            return None
    source = (work.get("primary_location") or {}).get("source") or {}
    venue, stype = source.get("display_name") or "", source.get("type") or ""
    doi = (work.get("doi") or "").replace("https://doi.org/", "").lower()
    arxiv = _arxiv_id(work)
    if venue.lower() == "arxiv" or work.get("type") == "preprint":
        venue_type = "preprint"
    else:
        venue_type = stype if stype in ("journal", "conference") else "other"
    pdfs, licence = _open_access(work)
    authors = work.get("authorships") or []
    return {
        "id": work["id"].rsplit("/", 1)[-1],
        "title": title,
        "authors": [(a.get("author") or {}).get("display_name", "") for a in authors[:10]],
        "more_authors": len(authors) > 10,
        "year": work.get("publication_year"),
        "date": work.get("publication_date") or "",
        "venue": venue,
        "venue_type": venue_type,
        "doi": "" if ARXIV_DOI.match(doi) else doi,
        "arxiv": arxiv,
        "citations": int(work.get("cited_by_count") or 0),
        "score": relevance,
        "license": licence,
        "oa": pdfs,
        "abstract": abstract[:2000],
        **({"pinned": True} if force else {}),
    }


def _merge(papers: list[dict]) -> list[dict]:
    """Merge journal and preprint records of the same paper (same normalised title)."""
    by_title: dict[str, dict] = {}
    for p in papers:
        key = norm(p["title"])
        q = by_title.setdefault(key, p)
        if q is p:
            continue
        keep, other = (q, p) if VENUE_RANK[q["venue_type"]] <= VENUE_RANK[p["venue_type"]] else (p, q)
        for k in ("arxiv", "doi", "license"):
            keep[k] = keep[k] or other[k]
        keep["citations"] = max(keep["citations"], other["citations"])
        keep["score"] = max(keep["score"], other["score"])
        keep["oa"] += [o for o in other["oa"] if o["url"] not in {x["url"] for x in keep["oa"]}]
        keep["pinned"] = keep.get("pinned") or other.get("pinned") or None
        by_title[key] = {k: v for k, v in keep.items() if v is not None}
    return list(by_title.values())


def fetch_dois(ctx, dois: list[str]) -> list[dict]:
    """Papers for explicit DOIs (pinned: kept whatever their score)."""
    out = []
    dois = sorted({d.lower() for d in dois if d})
    for i in range(0, len(dois), 50):
        chunk = dois[i:i + 50]
        url = API + "?" + urllib.parse.urlencode({"filter": "doi:" + "|".join(chunk), "per-page": "50", "select": SELECT})
        r = ctx.http.get(url, "openalex", max_age_days=30)
        if r.ok:
            out += [p for p in (to_paper(ctx.cfg, w, force=True) for w in r.json()["results"]) if p]
    return out


def run(ctx, *, refresh: bool = False, max_papers: int = 0, log=print) -> list[dict]:
    cfg, disc = ctx.cfg, ctx.cfg["discovery"]
    y0, y1 = cfg["project"]["years"]
    flt = "publication_year:%d-%d,type:%s" % (y0, y1, "|".join(disc["work_types"]))
    keywords = [kw for t in cfg["topics"].values() for kw in t.get("keywords", ())]
    works: dict[str, dict] = {}
    for i, kw in enumerate(keywords, 1):
        params = {"search": '"%s"' % kw, "filter": flt, "per-page": str(disc["results_per_keyword"]), "select": SELECT}
        r = ctx.http.get(API + "?" + urllib.parse.urlencode(params), "openalex",
                         max_age_days=disc["cache_days"], refresh=refresh)
        results = r.json().get("results", []) if r.ok else []
        for w in results:
            works.setdefault(w["id"], w)
        log("  %2d/%d  %-42s %3d" % (i, len(keywords), kw, len(results)))

    papers = _merge([p for p in (to_paper(cfg, w) for w in works.values()) if p])
    papers.sort(key=lambda p: (-p["score"], -p["citations"]))
    papers = papers[: max_papers or int(disc["max_papers"])]

    previous = {p["id"]: p for p in store.load_papers(ctx.paths.papers) if p.get("pinned")}
    pinned = fetch_dois(ctx, disc.get("include_dois", [])) + list(previous.values())
    papers = _merge(pinned + papers)
    papers.sort(key=lambda p: (not p.get("pinned"), -p["score"], -p["citations"]))
    store.write(ctx.paths.papers, {"updated": store.now(), "seen": len(works), "papers": papers})
    return papers
