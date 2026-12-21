"""Zenodo, CERN's open repository: preprints, theses, reports and conference papers with an open PDF."""
from __future__ import annotations

import re
import urllib.parse

from ..text import clean
from .common import in_years, per_keyword, relevant

API = "https://zenodo.org/api/records"
TYPES = {"article": "other", "preprint": "preprint", "conferencepaper": "conference", "dissertation": "thesis",
         "report": "report", "workingpaper": "report", "technicalnote": "report", "poster": "conference"}


def licence_from_id(lid: str) -> str:
    """Zenodo licence ids: 'cc-by-4.0' -> 'cc-by', 'cc0-1.0' -> 'public-domain', others -> ''."""
    lid = (lid or "").lower()
    if lid.startswith("cc0") or lid.startswith("cc-pd"):
        return "public-domain"
    m = re.match(r"(cc-by(?:-nc)?(?:-sa|-nd)?)", lid)
    return m.group(1) if m else ""


def from_zenodo(cfg: dict, rec: dict) -> dict | None:
    m = rec.get("metadata") or {}
    kind = TYPES.get(((m.get("resource_type") or {}).get("subtype")) or "")
    pdf = next((f for f in rec.get("files") or [] if (f.get("key") or "").lower().endswith(".pdf")), None)
    title, abstract = clean(m.get("title")), clean(m.get("description"))
    if not kind or not pdf or len(title) < 8 or (m.get("access_right") or "open") != "open":
        return None
    relevance = relevant(cfg, title, abstract)
    year = int((m.get("publication_date") or "0")[:4] or 0)
    if relevance is None or not in_years(cfg, year):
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


def search(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> list[dict]:
    zcfg = ctx.cfg["discovery"].get("zenodo", {})
    if not zcfg.get("enabled"):
        return []

    def url(kw):
        return API + "?" + urllib.parse.urlencode({"q": '"%s"' % kw, "size": str(zcfg.get("results_per_keyword", 25)),
                                                   "access_status": "open", "type": "publication", "sort": "bestmatch"})

    return per_keyword(ctx, keywords, "Zenodo", url, lambda r: r.json().get("hits", {}).get("hits", []), from_zenodo,
                       refresh=refresh, log=log)
