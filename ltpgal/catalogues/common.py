"""What the catalogues share: the keyword score, the profile's filters and licence names."""
from __future__ import annotations

import re

from ..text import hits, norm, rule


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


def relevant(cfg: dict, title: str, abstract: str) -> float | None:
    """Score of a record, or None when it is off topic (excluded or required terms) or below the threshold."""
    disc = cfg["discovery"]
    text = norm(title + " " + abstract)
    relevance, _ = score(cfg["topics"], title, abstract)
    if relevance < float(disc["min_score"]) or hits(disc.get("exclude", ()), text) \
            or (disc.get("require") and not hits(disc["require"], text)):
        return None
    return relevance


def in_years(cfg: dict, year: int) -> bool:
    y0, y1 = cfg["project"]["years"]
    return y0 <= year <= y1


def licence_from_url(url: str) -> str:
    """'https://creativecommons.org/licenses/by-nc/4.0/' -> 'cc-by-nc'; other licences -> ''."""
    m = re.search(r"creativecommons.org/(licenses|publicdomain)/([a-z-]+)", url or "", re.I)
    if not m:
        return ""
    return "public-domain" if m.group(1).lower() == "publicdomain" else "cc-" + m.group(2).lower()


def per_keyword(ctx, keywords: list[str], label: str, url, records, convert, *, refresh: bool, log) -> list[dict]:
    """One request per keyword: url(kw) is fetched (cached under label), records(response) lists the
    raw records and convert(cfg, record) turns each into a paper or None."""
    papers = []
    for i, kw in enumerate(keywords, 1):
        r = ctx.http.get(url(kw), label.lower(), max_age_days=ctx.cfg["discovery"]["cache_days"], refresh=refresh)
        recs = records(r) if r.ok else []
        kept = [p for p in (convert(ctx.cfg, x) for x in recs) if p]
        papers += kept
        log("  %2d/%d  %-42s %3d/%d" % (i, len(keywords), label + " " + kw, len(kept), len(recs)))
    return papers
