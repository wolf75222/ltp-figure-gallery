"""Atom feeds of newly added figures: all, per topic and per figure type."""
from __future__ import annotations

from html import escape
from pathlib import Path

LIMIT = 40


def _entry(base: str, fig: dict, paper: dict, tx: dict) -> str:
    link = "%s#fig=%s" % (base, fig["id"])
    kind = tx["plots"].get(fig["type"], {}).get("label", fig["type"])
    img = fig.get("thumb") and base + fig["thumb"] or (fig.get("images") or [""])[0]
    summary = ('<p><img src="%s" alt="" style="max-width:100%%"/></p><p>%s</p><p><a href="%s">%s</a> (%s)</p>'
               % (escape(img), escape(fig["caption"][:600]), escape(fig.get("anchor") or link),
                  escape(paper["title"]), paper.get("year", "")))
    return ("<entry><id>tag:ltp-figures,%s:%s</id><title>%s</title><link href=\"%s\"/><updated>%sT00:00:00Z</updated>"
            "<author><name>%s</name></author><summary type=\"html\">%s</summary></entry>"
            % (fig.get("added", "2026-01-01")[:4], escape(fig["id"]),
               escape("%s · %s · %s" % (fig["label"], kind, paper["title"])), escape(link),
               fig.get("added", "2026-01-01"), escape(", ".join(paper["authors"][:3])), escape(summary)))


def _feed(base: str, title: str, path: str, figs: list[dict], papers: dict, tx: dict) -> str:
    figs = sorted(figs, key=lambda f: (f.get("added", ""), f["id"]), reverse=True)[:LIMIT]
    updated = (figs[0].get("added") if figs else "2026-01-01") + "T00:00:00Z"
    return ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
            "<id>%s%s</id><title>%s</title><link href=\"%s\"/><link rel=\"self\" href=\"%s%s\"/><updated>%s</updated>%s</feed>\n"
            % (escape(base), path, escape(title), escape(base), escape(base), path, updated,
               "".join(_entry(base, f, papers[f["paper"]], tx) for f in figs)))


def write(site: Path, data: dict, base: str) -> dict[str, str]:
    """Write site/feeds/*.xml; returns {feed key: relative path} for the page."""
    base = base.rstrip("/") + "/" if base else ""
    tx, papers, figs, name = data["taxonomy"], data["papers"], data["figures"], data["meta"]["title"]
    folder = site / "feeds"
    folder.mkdir(parents=True, exist_ok=True)
    feeds = {"all": ("feeds/all.xml", name + ": new figures", figs)}
    for tid, t in tx["topics"].items():
        feeds["topic:" + tid] = ("feeds/topic-%s.xml" % tid, "%s: %s" % (name, t["label"]),
                                 [f for f in figs if tid in papers[f["paper"]]["topics"]])
    for pid, p in tx["plots"].items():
        feeds["type:" + pid] = ("feeds/type-%s.xml" % pid, "%s: %s" % (name, p["label"]),
                                [f for f in figs if f["type"] == pid])
    out = {}
    for key, (path, title, items) in feeds.items():
        if items:
            (site / path).write_text(_feed(base, title, path, items, papers, tx), encoding="utf-8")
            out[key] = path
    return out
