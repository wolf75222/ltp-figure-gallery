"""NASA's Technical Reports Server: public reports, conference papers and theses. US government works
are in the public domain."""
from __future__ import annotations

import urllib.parse

from ..text import clean
from .common import in_years, per_keyword, relevant

API = "https://ntrs.nasa.gov/api/citations/search"
TYPES = {"CONFERENCE_PAPER": "conference", "TECHNICAL_MEMORANDUM": "report", "TECHNICAL_PUBLICATION": "report",
         "CONTRACTOR_REPORT": "report", "THESIS_DISSERTATION": "thesis", "JOURNAL_ARTICLE": "other"}


def from_ntrs(cfg: dict, rec: dict) -> dict | None:
    kind = TYPES.get(rec.get("stiType") or "")
    pdf = next((d for d in rec.get("downloads") or [] if d.get("mimetype") == "application/pdf"), None)
    title, abstract = clean(rec.get("title")), clean(rec.get("abstract"))
    if not kind or not pdf or rec.get("distribution") != "PUBLIC" or len(title) < 8:
        return None
    relevance = relevant(cfg, title, abstract)
    date = ((rec.get("publications") or [{}])[0].get("publicationDate") or rec.get("submittedDate") or "")[:10]
    year = int(date[:4] or 0)
    if relevance is None or not in_years(cfg, year):
        return None
    rights = (rec.get("copyright") or {}).get("determinationType") or ""
    licence = "public-domain" if rights == "GOV_PUBLIC_USE_PERMITTED" else ""
    links = pdf.get("links") or {}
    url = "https://ntrs.nasa.gov" + (links.get("pdf") or links.get("original") or "")
    authors = [((a.get("meta") or {}).get("author") or {}).get("name", "") for a in rec.get("authorAffiliations") or []]
    return {
        "id": "NTRS-%s" % rec["id"], "title": title, "authors": authors[:10], "more_authors": len(authors) > 10,
        "year": year, "date": date, "venue": "NASA NTRS", "venue_type": kind, "doi": "", "arxiv": "", "citations": 0,
        "score": relevance, "license": licence, "abstract": abstract[:2000],
        "oa": [{"url": url, "host": "ntrs.nasa.gov", "version": "publishedVersion", "license": licence}],
    }


def search(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> list[dict]:
    ncfg = ctx.cfg["discovery"].get("ntrs", {})
    if not ncfg.get("enabled"):
        return []

    def url(kw):
        return API + "?" + urllib.parse.urlencode({"q": '"%s"' % kw, "page.size": str(ncfg.get("results_per_keyword", 25))})

    return per_keyword(ctx, keywords, "NTRS", url, lambda r: r.json().get("results", []), from_ntrs,
                       refresh=refresh, log=log)
