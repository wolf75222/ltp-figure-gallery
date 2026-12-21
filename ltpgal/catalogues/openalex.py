"""OpenAlex: journals, conference papers, preprints, theses and reports, with open-access locations."""
from __future__ import annotations

import re
import urllib.parse

from ..text import clean
from .common import relevant, score

API = "https://api.openalex.org/works"
SELECT = ("id,doi,title,publication_year,publication_date,type,cited_by_count,primary_location,"
          "locations,best_oa_location,primary_topic,authorships,abstract_inverted_index")
ARXIV_URL = re.compile(r"arxiv\.org/(?:abs|pdf|html)/([a-z\-]+(?:\.[a-z]{2})?/\d{7}|\d{4}\.\d{4,5})", re.I)
ARXIV_DOI = re.compile(r"^10\.48550/arxiv\.(.+)$", re.I)
VERSION_RANK = {"publishedVersion": 0, "acceptedVersion": 1, "submittedVersion": 2}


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


def to_paper(cfg: dict, work: dict, *, filtered: bool = True, pinned: bool = False) -> dict | None:
    title = clean(work.get("title"))
    abstract = clean(_abstract(work.get("abstract_inverted_index")))
    if len(title) < 8:
        return None
    field = ((work.get("primary_topic") or {}).get("field") or {}).get("display_name") or ""
    relevance, _ = score(cfg["topics"], title, abstract)
    if filtered and ((field and field not in cfg["discovery"]["fields"]) or relevant(cfg, title, abstract) is None):
        return None
    source = (work.get("primary_location") or {}).get("source") or {}
    venue, stype = source.get("display_name") or "", source.get("type") or ""
    doi = (work.get("doi") or "").replace("https://doi.org/", "").lower()
    if venue.lower() == "arxiv" or work.get("type") == "preprint":
        venue_type = "preprint"
    elif work.get("type") in ("dissertation", "report"):
        venue_type = "thesis" if work["type"] == "dissertation" else "report"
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
        "arxiv": _arxiv_id(work),
        "citations": int(work.get("cited_by_count") or 0),
        "score": relevance,
        "license": licence,
        "oa": pdfs,
        "abstract": abstract[:2000],
        **({"pinned": True} if pinned else {}),
    }


def fetch_dois(ctx, dois: list[str], *, pinned: bool = True) -> list[dict]:
    """OpenAlex records for DOIs, unfiltered (pinned ones stay whatever their score)."""
    out = []
    dois = sorted({d.lower() for d in dois if d})
    for i in range(0, len(dois), 50):
        chunk = dois[i:i + 50]
        url = API + "?" + urllib.parse.urlencode({"filter": "doi:" + "|".join(chunk), "per-page": "50", "select": SELECT})
        r = ctx.http.get(url, "openalex", max_age_days=30)
        if r.ok:
            out += [p for p in (to_paper(ctx.cfg, w, filtered=False, pinned=pinned) for w in r.json()["results"]) if p]
    return out


def search(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> tuple[list[dict], int]:
    """Papers for each keyword, by relevance; with open_access_pass, a second pass restricted to
    open-access works, the only ones whose figures can be read without a subscription.
    Returns the papers and the number of distinct works seen."""
    cfg, disc = ctx.cfg, ctx.cfg["discovery"]
    y0, y1 = cfg["project"]["years"]
    flt = "publication_year:%d-%d,type:%s" % (y0, y1, "|".join(disc["work_types"]))
    passes = [flt] + ([flt + ",open_access.is_oa:true"] if disc.get("open_access_pass") else [])
    searches = [(kw, f) for f in passes for kw in keywords]
    works: dict[str, dict] = {}
    failed = 0
    for i, (kw, f) in enumerate(searches, 1):
        params = {"search": '"%s"' % kw, "filter": f, "per-page": str(disc["results_per_keyword"]), "select": SELECT}
        r = ctx.http.get(API + "?" + urllib.parse.urlencode(params), "openalex",
                         max_age_days=disc["cache_days"], refresh=refresh)
        if not r.ok:
            failed += 1
            log("  %3d/%d  %-42s HTTP %s" % (i, len(searches), kw, r.status))
            continue
        results = r.json().get("results", [])
        for w in results:
            works.setdefault(w["id"], w)
        log("  %3d/%d  %-42s %3d" % (i, len(searches), kw, len(results)))
    if failed:
        log("  OpenAlex: %d searches failed (daily quota?). Set OPENALEX_API_KEY or rerun later;"
            " papers found earlier are kept." % failed)
    return [p for p in (to_paper(cfg, w) for w in works.values()) if p], len(works)
