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


def to_paper(cfg: dict, work: dict, *, filtered: bool = True, pinned: bool = False) -> dict | None:
    disc = cfg["discovery"]
    title = clean(work.get("title"))
    abstract = clean(_abstract(work.get("abstract_inverted_index")))
    if len(title) < 8:
        return None
    field = ((work.get("primary_topic") or {}).get("field") or {}).get("display_name") or ""
    relevance, _ = score(cfg["topics"], title, abstract)
    if filtered:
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
        **({"pinned": True} if pinned else {}),
    }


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


ARXIV_API = "https://export.arxiv.org/api/query"
ATOM = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}


def parse_atom(xml: str) -> list[dict]:
    """arXiv API entries as {arxiv, title, abstract, date, authors, doi, journal_ref}."""
    import xml.etree.ElementTree as ET
    out = []
    for e in ET.fromstring(xml).findall("a:entry", ATOM):
        m = re.search(r"abs/(.+?)(?:v\d+)?$", e.findtext("a:id", "", ATOM))
        if not m:
            continue
        out.append({
            "arxiv": m.group(1),
            "title": clean(e.findtext("a:title", "", ATOM)),
            "abstract": clean(e.findtext("a:summary", "", ATOM)),
            "date": e.findtext("a:published", "", ATOM)[:10],
            "authors": [clean(a.findtext("a:name", "", ATOM)) for a in e.findall("a:author", ATOM)],
            "doi": (e.findtext("x:doi", "", ATOM) or "").lower(),
            "journal_ref": clean(e.findtext("x:journal_ref", "", ATOM)),
        })
    return out


def from_arxiv(cfg: dict, entry: dict) -> dict | None:
    disc = cfg["discovery"]
    text = norm(entry["title"] + " " + entry["abstract"])
    relevance, _ = score(cfg["topics"], entry["title"], entry["abstract"])
    if relevance < float(disc["min_score"]) or hits(disc.get("exclude", ()), text) \
            or (disc.get("require") and not hits(disc["require"], text)):
        return None
    year = int(entry["date"][:4] or 0)
    y0, y1 = cfg["project"]["years"]
    if not y0 <= year <= y1:
        return None
    return {
        "id": "arXiv-" + entry["arxiv"].replace("/", "_"), "title": entry["title"],
        "authors": entry["authors"][:10], "more_authors": len(entry["authors"]) > 10,
        "year": year, "date": entry["date"], "venue": entry["journal_ref"] or "arXiv",
        "venue_type": "journal" if entry["journal_ref"] else "preprint", "doi": entry["doi"],
        "arxiv": entry["arxiv"], "citations": 0, "score": relevance, "license": "", "oa": [],
        "abstract": entry["abstract"][:2000],
    }


OAI = "https://oaipmh.arxiv.org/oai"
LICENCES = (("publicdomain", "cc0"), ("by-nc-nd", "cc-by-nc-nd"), ("by-nc-sa", "cc-by-nc-sa"), ("by-nc", "cc-by-nc"),
            ("by-sa", "cc-by-sa"), ("by-nd", "cc-by-nd"), ("/by/", "cc-by"), ("arxiv.org/licenses", "arxiv"))


def arxiv_licences(ctx, papers: list[dict], log=print) -> None:
    """Fill missing licences of arXiv papers from arXiv's OAI-PMH metadata (cached for a year)."""
    todo = [p for p in papers if p.get("arxiv") and not p.get("license")]
    for p in todo:
        url = OAI + "?" + urllib.parse.urlencode(
            {"verb": "GetRecord", "identifier": "oai:arXiv.org:" + p["arxiv"], "metadataPrefix": "arXiv"})
        r = ctx.http.get(url, "arxiv-oai", max_age_days=365)
        m = re.search(r"<license>([^<]+)</license>", r.text) if r.ok else None
        if m:
            p["license"] = next((name for key, name in LICENCES if key in m.group(1)), "other")
    if todo:
        log("  licences: %d arXiv papers checked" % len(todo))


def search_arxiv(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> list[dict]:
    """Preprints from the arXiv API (one request per keyword, 3 s apart as arXiv asks)."""
    acfg = ctx.cfg["discovery"].get("arxiv", {})
    if not acfg.get("enabled", True):
        return []
    cats = " OR ".join("cat:" + c for c in acfg.get("categories", ["physics.plasm-ph"]))
    papers = []
    def query(q: str) -> list[dict]:
        url = ARXIV_API + "?" + urllib.parse.urlencode(
            {"search_query": q, "sortBy": "relevance", "max_results": str(acfg.get("results_per_keyword", 100))})
        r = ctx.http.get(url, "arxiv-api", max_age_days=ctx.cfg["discovery"]["cache_days"], refresh=refresh)
        return parse_atom(r.text) if r.ok else []

    for i, kw in enumerate(keywords, 1):
        entries = query('all:"%s" AND (%s)' % (kw, cats))
        if not entries and " " in kw:  # exact phrase too strict: all words instead
            entries = query(" AND ".join("all:" + w for w in re.findall(r"[A-Za-z0-9]+", kw)) + " AND (%s)" % cats)
        kept = [p for p in (from_arxiv(ctx.cfg, e) for e in entries) if p]
        papers += kept
        log("  %2d/%d  arXiv %-36s %3d/%d" % (i, len(keywords), kw, len(kept), len(entries)))
    return papers


def _still_relevant(cfg: dict, p: dict) -> bool:
    """Re-check a stored paper against the current profile (keywords and filters may have changed)."""
    disc = cfg["discovery"]
    text = norm(p["title"] + " " + p.get("abstract", ""))
    p["score"], _ = score(cfg["topics"], p["title"], p.get("abstract", ""))
    return p["score"] >= float(disc["min_score"]) and not hits(disc.get("exclude", ()), text) \
        and not (disc.get("require") and not hits(disc["require"], text))


def run(ctx, *, refresh: bool = False, max_papers: int = 0, log=print) -> list[dict]:
    cfg, disc = ctx.cfg, ctx.cfg["discovery"]
    y0, y1 = cfg["project"]["years"]
    flt = "publication_year:%d-%d,type:%s" % (y0, y1, "|".join(disc["work_types"]))
    keywords = [kw for t in cfg["topics"].values() for kw in t.get("keywords", ())]
    works: dict[str, dict] = {}
    failed = 0
    # one pass by relevance, and with open_access_pass a second one restricted to open-access works,
    # which are the only ones whose figures can be read without a subscription
    passes = [flt] + ([flt + ",open_access.is_oa:true"] if disc.get("open_access_pass") else [])
    searches = [(kw, f) for f in passes for kw in keywords]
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

    found = [p for p in (to_paper(cfg, w) for w in works.values()) if p]
    preprints = search_arxiv(ctx, keywords, refresh=refresh, log=log)
    earlier = [p for p in store.load_papers(ctx.paths.papers) if not p.get("pinned") and _still_relevant(cfg, p)]
    papers = _merge(found + preprints + earlier)

    # arXiv-only records: complete them from OpenAlex (citations, licence, open-access copies)
    bare = [p for p in papers if p["id"].startswith("arXiv-")]
    known = {k: q for q in fetch_dois(ctx, ["10.48550/arxiv." + p["arxiv"] for p in bare] + [p["doi"] for p in bare],
                                       pinned=False) for k in _keys(q)}
    for p in bare:
        q = next((known[k] for k in _keys(p) if k in known), None)
        if q:
            score_ = p["score"]
            _combine(p, q)
            p["id"], p["score"] = q["id"], max(score_, q["score"])
    papers = _merge(papers)
    # papers whose figures can be read legally for free (arXiv, open access) come first
    papers.sort(key=lambda p: (not (p.get("arxiv") or p.get("oa")), -p["score"], -p["citations"]))
    papers = papers[: max_papers or int(disc["max_papers"])]

    previous = {p["id"]: p for p in store.load_papers(ctx.paths.papers) if p.get("pinned")}
    pinned = fetch_dois(ctx, disc.get("include_dois", [])) + list(previous.values())
    papers = _merge(pinned + papers)
    arxiv_licences(ctx, papers, log=log)
    papers.sort(key=lambda p: (not p.get("pinned"), -p["score"], -p["citations"]))
    store.write(ctx.paths.papers, {"updated": store.now(), "seen": len(works), "papers": papers})
    return papers
