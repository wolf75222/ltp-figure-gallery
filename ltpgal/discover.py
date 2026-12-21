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
VENUE_RANK = {"journal": 0, "conference": 1, "thesis": 2, "report": 2, "other": 2, "preprint": 3}
HAL_API = "https://api.archives-ouvertes.fr/search/"
HAL_FIELDS = ("halId_s,title_s,en_title_s,authFullName_s,producedDateY_i,en_abstract_s,fileMain_s,licence_s,"
              "doiId_s,uri_s")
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


def _relevant(cfg: dict, title: str, abstract: str) -> float | None:
    """Relevance score of a record, or None when it is off topic or below the threshold."""
    disc = cfg["discovery"]
    text = norm(title + " " + abstract)
    relevance, _ = score(cfg["topics"], title, abstract)
    if relevance < float(disc["min_score"]) or hits(disc.get("exclude", ()), text)             or (disc.get("require") and not hits(disc["require"], text)):
        return None
    return relevance


def licence_from_url(url: str) -> str:
    """'https://creativecommons.org/licenses/by-nc/4.0/' -> 'cc-by-nc'; other licences -> ''."""
    m = re.search(r"creativecommons.org/(licenses|publicdomain)/([a-z-]+)", url or "", re.I)
    if not m:
        return ""
    return "public-domain" if m.group(1).lower() == "publicdomain" else "cc-" + m.group(2).lower()


def from_hal(cfg: dict, doc: dict) -> dict | None:
    """A HAL thesis with its full text, scored on its English title and abstract."""
    first = lambda v: (v[0] if isinstance(v, list) and v else v) or ""
    title = clean(first(doc.get("en_title_s")) or first(doc.get("title_s")))
    abstract = clean(first(doc.get("en_abstract_s")))
    if len(title) < 8 or not doc.get("fileMain_s"):
        return None
    relevance = _relevant(cfg, title, abstract)
    if relevance is None:
        return None
    authors = doc.get("authFullName_s") or []
    year = int(doc.get("producedDateY_i") or 0)
    url = doc["fileMain_s"]
    licence = licence_from_url(doc.get("licence_s", ""))
    return {
        "id": "HAL-" + doc["halId_s"], "title": title, "authors": authors[:10], "more_authors": len(authors) > 10,
        "year": year, "date": str(year), "venue": "PhD thesis", "venue_type": "thesis",
        "doi": (doc.get("doiId_s") or "").lower(), "arxiv": "", "citations": 0, "score": relevance,
        "license": licence, "abstract": abstract[:2000],
        "oa": [{"url": url, "host": urllib.parse.urlsplit(url).hostname or "", "version": "publishedVersion",
                "license": licence}],
    }


def search_hal(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> list[dict]:
    """Theses deposited with their full text on HAL, the French open archive (one request per keyword)."""
    hcfg = ctx.cfg["discovery"].get("hal", {})
    if not hcfg.get("enabled"):
        return []
    y0, y1 = ctx.cfg["project"]["years"]
    kinds = " OR ".join(hcfg.get("doc_types", ["THESE"]))
    papers = []
    for i, kw in enumerate(keywords, 1):
        params = {"q": '"%s"' % kw, "fq": ["docType_s:(%s)" % kinds, "submitType_s:file", "producedDateY_i:[%d TO %d]" % (y0, y1)],
                  "fl": HAL_FIELDS, "rows": str(hcfg.get("results_per_keyword", 30)), "wt": "json"}
        r = ctx.http.get(HAL_API + "?" + urllib.parse.urlencode(params, doseq=True), "hal",
                         max_age_days=ctx.cfg["discovery"]["cache_days"], refresh=refresh)
        docs = r.json().get("response", {}).get("docs", []) if r.ok else []
        kept = [p for p in (from_hal(ctx.cfg, d) for d in docs) if p]
        papers += kept
        log("  %2d/%d  HAL %-38s %3d/%d" % (i, len(keywords), kw, len(kept), len(docs)))
    return papers


ZENODO_API = "https://zenodo.org/api/records"
ZENODO_TYPES = {"article": "other", "preprint": "preprint", "conferencepaper": "conference", "dissertation": "thesis",
                "report": "report", "workingpaper": "report", "technicalnote": "report", "poster": "conference"}


def licence_from_id(lid: str) -> str:
    """Zenodo licence ids: 'cc-by-4.0' -> 'cc-by', 'cc0-1.0' -> 'public-domain', others -> ''."""
    lid = (lid or "").lower()
    if lid.startswith("cc0") or lid.startswith("cc-pd"):
        return "public-domain"
    m = re.match(r"(cc-by(?:-nc)?(?:-sa|-nd)?)", lid)
    return m.group(1) if m else ""


def from_zenodo(cfg: dict, rec: dict) -> dict | None:
    """A Zenodo record with an open PDF (preprint, thesis, report, conference paper or poster)."""
    m = rec.get("metadata") or {}
    kind = ZENODO_TYPES.get(((m.get("resource_type") or {}).get("subtype")) or "")
    pdf = next((f for f in rec.get("files") or [] if (f.get("key") or "").lower().endswith(".pdf")), None)
    title, abstract = clean(m.get("title")), clean(m.get("description"))
    if not kind or not pdf or len(title) < 8 or (m.get("access_right") or "open") != "open":
        return None
    relevance = _relevant(cfg, title, abstract)
    year = int((m.get("publication_date") or "0")[:4] or 0)
    y0, y1 = cfg["project"]["years"]
    if relevance is None or not y0 <= year <= y1:
        return None
    url = (pdf.get("links") or {}).get("self") or ""
    licence = licence_from_id((m.get("license") or {}).get("id", ""))
    authors = [c.get("name", "") for c in m.get("creators") or []]
    return {
        "id": "Zenodo-%s" % rec["id"], "title": title, "authors": authors[:10], "more_authors": len(authors) > 10,
        "year": year, "date": m.get("publication_date") or "", "venue": "Zenodo", "venue_type": kind,
        "doi": next((x.get("identifier", "").lower() for x in m.get("related_identifiers") or []
                     if x.get("relation") == "isVersionOf" and x.get("scheme") == "doi"), ""),
        "arxiv": "", "citations": 0, "score": relevance, "license": licence, "abstract": abstract[:2000],
        "oa": [{"url": url, "host": "zenodo.org", "version": "publishedVersion", "license": licence}],
    }


def search_zenodo(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> list[dict]:
    """Open records on Zenodo, CERN's open repository (one request per keyword)."""
    zcfg = ctx.cfg["discovery"].get("zenodo", {})
    if not zcfg.get("enabled"):
        return []
    papers = []
    for i, kw in enumerate(keywords, 1):
        params = {"q": '"%s"' % kw, "size": str(zcfg.get("results_per_keyword", 25)), "access_status": "open",
                  "type": "publication", "sort": "bestmatch"}
        r = ctx.http.get(ZENODO_API + "?" + urllib.parse.urlencode(params), "zenodo",
                         max_age_days=ctx.cfg["discovery"]["cache_days"], refresh=refresh)
        recs = r.json().get("hits", {}).get("hits", []) if r.ok else []
        kept = [p for p in (from_zenodo(ctx.cfg, x) for x in recs) if p]
        papers += kept
        log("  %2d/%d  Zenodo %-35s %3d/%d" % (i, len(keywords), kw, len(kept), len(recs)))
    return papers


NTRS_API = "https://ntrs.nasa.gov/api/citations/search"
NTRS_TYPES = {"CONFERENCE_PAPER": "conference", "TECHNICAL_MEMORANDUM": "report", "TECHNICAL_PUBLICATION": "report",
              "CONTRACTOR_REPORT": "report", "THESIS_DISSERTATION": "thesis", "JOURNAL_ARTICLE": "other"}


def from_ntrs(cfg: dict, rec: dict) -> dict | None:
    """A NASA Technical Reports Server record that is public, with its PDF; US government works are public domain."""
    kind = NTRS_TYPES.get(rec.get("stiType") or "")
    pdf = next((d for d in rec.get("downloads") or [] if d.get("mimetype") == "application/pdf"), None)
    title, abstract = clean(rec.get("title")), clean(rec.get("abstract"))
    if not kind or not pdf or rec.get("distribution") != "PUBLIC" or len(title) < 8:
        return None
    relevance = _relevant(cfg, title, abstract)
    date = ((rec.get("publications") or [{}])[0].get("publicationDate") or rec.get("submittedDate") or "")[:10]
    year = int(date[:4] or 0)
    y0, y1 = cfg["project"]["years"]
    if relevance is None or not y0 <= year <= y1:
        return None
    rights = (rec.get("copyright") or {}).get("determinationType") or ""
    licence = "public-domain" if rights == "GOV_PUBLIC_USE_PERMITTED" else ""
    url = "https://ntrs.nasa.gov" + ((pdf.get("links") or {}).get("pdf") or (pdf.get("links") or {}).get("original") or "")
    authors = [((a.get("meta") or {}).get("author") or {}).get("name", "") for a in rec.get("authorAffiliations") or []]
    return {
        "id": "NTRS-%s" % rec["id"], "title": title, "authors": authors[:10], "more_authors": len(authors) > 10,
        "year": year, "date": date, "venue": "NASA NTRS", "venue_type": kind, "doi": "", "arxiv": "", "citations": 0,
        "score": relevance, "license": licence, "abstract": abstract[:2000],
        "oa": [{"url": url, "host": "ntrs.nasa.gov", "version": "publishedVersion", "license": licence}],
    }


def search_ntrs(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> list[dict]:
    """Public records of NASA's Technical Reports Server (one request per keyword)."""
    ncfg = ctx.cfg["discovery"].get("ntrs", {})
    if not ncfg.get("enabled"):
        return []
    papers = []
    for i, kw in enumerate(keywords, 1):
        params = {"q": '"%s"' % kw, "page.size": str(ncfg.get("results_per_keyword", 25))}
        r = ctx.http.get(NTRS_API + "?" + urllib.parse.urlencode(params), "ntrs",
                         max_age_days=ctx.cfg["discovery"]["cache_days"], refresh=refresh)
        recs = r.json().get("results", []) if r.ok else []
        kept = [p for p in (from_ntrs(ctx.cfg, x) for x in recs) if p]
        papers += kept
        log("  %2d/%d  NTRS %-37s %3d/%d" % (i, len(keywords), kw, len(kept), len(recs)))
    return papers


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
    theses = (search_hal(ctx, keywords, refresh=refresh, log=log) + search_zenodo(ctx, keywords, refresh=refresh, log=log)
              + search_ntrs(ctx, keywords, refresh=refresh, log=log))
    earlier = [p for p in store.load_papers(ctx.paths.papers) if not p.get("pinned") and _still_relevant(cfg, p)]
    papers = _merge(found + preprints + theses + earlier)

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
    papers = select(papers, max_papers or int(disc["max_papers"]), int(disc.get("max_theses", 150)))

    previous = {p["id"]: p for p in store.load_papers(ctx.paths.papers) if p.get("pinned")}
    pinned = fetch_dois(ctx, disc.get("include_dois", [])) + list(previous.values())
    papers = _merge(pinned + papers)
    arxiv_licences(ctx, papers, log=log)
    papers.sort(key=lambda p: (not p.get("pinned"), -p["score"], -p["citations"]))
    store.write(ctx.paths.papers, {"updated": store.now(), "seen": len(works), "papers": papers})
    return papers
