"""The arXiv API: preprints in the plasma physics categories, and their licences from arXiv's OAI-PMH."""
from __future__ import annotations

import re
import urllib.parse
import xml.etree.ElementTree as ET

from ..text import clean
from .common import in_years, relevant

API = "https://export.arxiv.org/api/query"
ATOM = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
OAI = "https://oaipmh.arxiv.org/oai"
LICENCES = (("publicdomain", "cc0"), ("by-nc-nd", "cc-by-nc-nd"), ("by-nc-sa", "cc-by-nc-sa"), ("by-nc", "cc-by-nc"),
            ("by-sa", "cc-by-sa"), ("by-nd", "cc-by-nd"), ("/by/", "cc-by"), ("arxiv.org/licenses", "arxiv"))


def parse_atom(xml: str) -> list[dict]:
    """arXiv API entries as {arxiv, title, abstract, date, authors, doi, journal_ref}."""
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
    relevance = relevant(cfg, entry["title"], entry["abstract"])
    year = int(entry["date"][:4] or 0)
    if relevance is None or not in_years(cfg, year):
        return None
    return {
        "id": "arXiv-" + entry["arxiv"].replace("/", "_"), "title": entry["title"],
        "authors": entry["authors"][:10], "more_authors": len(entry["authors"]) > 10,
        "year": year, "date": entry["date"], "venue": entry["journal_ref"] or "arXiv",
        "venue_type": "journal" if entry["journal_ref"] else "preprint", "doi": entry["doi"],
        "arxiv": entry["arxiv"], "citations": 0, "score": relevance, "license": "", "oa": [],
        "abstract": entry["abstract"][:2000],
    }


def search(ctx, keywords: list[str], *, refresh: bool = False, log=print) -> list[dict]:
    """Preprints from the arXiv API (one request per keyword, spaced as arXiv asks)."""
    acfg = ctx.cfg["discovery"].get("arxiv", {})
    if not acfg.get("enabled", True):
        return []
    cats = " OR ".join("cat:" + c for c in acfg.get("categories", ["physics.plasm-ph"]))

    def query(q: str) -> list[dict]:
        url = API + "?" + urllib.parse.urlencode(
            {"search_query": q, "sortBy": "relevance", "max_results": str(acfg.get("results_per_keyword", 100))})
        r = ctx.http.get(url, "arxiv-api", max_age_days=ctx.cfg["discovery"]["cache_days"], refresh=refresh)
        return parse_atom(r.text) if r.ok else []

    papers = []
    for i, kw in enumerate(keywords, 1):
        entries = query('all:"%s" AND (%s)' % (kw, cats))
        if not entries and " " in kw:  # exact phrase too strict: all words instead
            entries = query(" AND ".join("all:" + w for w in re.findall(r"[A-Za-z0-9]+", kw)) + " AND (%s)" % cats)
        kept = [p for p in (from_arxiv(ctx.cfg, e) for e in entries) if p]
        papers += kept
        log("  %2d/%d  %-42s %3d/%d" % (i, len(keywords), "arXiv " + kw, len(kept), len(entries)))
    return papers


def licences(ctx, papers: list[dict], log=print) -> None:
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
