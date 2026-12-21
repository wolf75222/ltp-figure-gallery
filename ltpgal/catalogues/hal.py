"""HAL, the French open archive: theses deposited with their full text."""
from __future__ import annotations

import urllib.parse

from ..text import clean
from .common import licence_from_url, per_keyword, relevant

API = "https://api.archives-ouvertes.fr/search/"
FIELDS = "halId_s,title_s,en_title_s,authFullName_s,producedDateY_i,en_abstract_s,fileMain_s,licence_s,doiId_s,uri_s"


def _first(v):
    return (v[0] if isinstance(v, list) and v else v) or ""


def from_hal(cfg: dict, doc: dict) -> dict | None:
    """A HAL thesis with its full text, scored on its English title and abstract."""
    title = clean(_first(doc.get("en_title_s")) or _first(doc.get("title_s")))
    abstract = clean(_first(doc.get("en_abstract_s")))
    if len(title) < 8 or not doc.get("fileMain_s"):
        return None
    relevance = relevant(cfg, title, abstract)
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


def search(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> list[dict]:
    hcfg = ctx.cfg["discovery"].get("hal", {})
    if not hcfg.get("enabled"):
        return []
    y0, y1 = ctx.cfg["project"]["years"]
    kinds = " OR ".join(hcfg.get("doc_types", ["THESE"]))

    def url(kw):
        return API + "?" + urllib.parse.urlencode({
            "q": '"%s"' % kw, "fq": ["docType_s:(%s)" % kinds, "submitType_s:file", "producedDateY_i:[%d TO %d]" % (y0, y1)],
            "fl": FIELDS, "rows": str(hcfg.get("results_per_keyword", 30)), "wt": "json"}, doseq=True)

    return per_keyword(ctx, keywords, "HAL", url, lambda r: r.json().get("response", {}).get("docs", []), from_hal,
                       refresh=refresh, log=log)
