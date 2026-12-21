"""Publisher text-and-data-mining links registered at Crossref.

Only links marked "text-mining" are used. They return a PDF when the request comes from a
network with a subscription, or with the publisher's token (see [sources.tokens]).
Pages that answer with HTML or a bot check are skipped, never worked around.
"""
from __future__ import annotations

import os
import urllib.parse

from . import Found
from .pdf import extract

CROSSREF = "https://api.crossref.org/works/"


def headers(cfg: dict) -> dict[str, dict[str, str]]:
    """Per-host auth headers for the tokens present in the environment."""
    out = {}
    for host, t in cfg.get("sources", {}).get("tokens", {}).items():
        value = os.environ.get(t["env"], "")
        if value:
            out[host] = {t["header"]: value}
    return out


def links(ctx, doi: str) -> list[str]:
    r = ctx.http.get(CROSSREF + urllib.parse.quote(doi), "crossref", max_age_days=90)
    if not r.ok:
        return []
    urls = []
    for link in r.json()["message"].get("link", []):
        if link.get("intended-application") != "text-mining":
            continue
        url, ctype = link["URL"], link.get("content-type", "")
        host = urllib.parse.urlsplit(url).hostname or ""
        if host == "api.elsevier.com":
            url = url.split("?")[0] + "?httpAccept=application/pdf"
        elif ctype not in ("application/pdf", "unspecified"):
            continue
        if url not in urls:
            urls.append(url)
    return urls


def find(ctx, paper: dict) -> Found:
    if not paper.get("doi"):
        return Found("tdm", "skip")
    tokens = ctx.cfg.get("sources", {}).get("tokens", {})
    status = "none"
    for url in links(ctx, paper["doi"]):
        host = urllib.parse.urlsplit(url).hostname or ""
        if host in tokens and not os.environ.get(tokens[host]["env"]):
            status = "no-token"
            continue
        r = ctx.http.get(url, "pdf")
        if not r.is_pdf:
            status = "blocked" if r.status in (401, 403, 429) or (r.ok and "html" in r.ctype) else status
            continue
        figures = extract(r.body)
        for f in figures:
            f.update(pdf=url, anchor="https://doi.org/" + paper["doi"])
        return Found("tdm", "ok" if figures else "no-figures", figures, url)
    return Found("tdm", status)
