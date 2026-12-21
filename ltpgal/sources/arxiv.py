"""arXiv: HTML rendering (LaTeXML, with ar5iv as fallback) and plain PDF."""
from __future__ import annotations

import re
import urllib.parse
from html.parser import HTMLParser

from . import Found
from .pdf import extract

HTML_BASES = ("https://arxiv.org/html/", "https://ar5iv.labs.arxiv.org/html/")
TOP_LEVEL = re.compile(r"(?:^|\.)F\d+$")


class FigureParser(HTMLParser):
    """Top-level <figure class="ltx_figure"> elements: images and caption (math kept as TeX)."""

    VOID = {"img", "br", "hr", "meta", "link", "input", "source", "wbr", "col", "area", "base", "embed", "param", "track"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.figures: list[dict] = []
        self.cur: dict | None = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if self.cur is None:
            if tag == "figure" and "ltx_figure" in classes and TOP_LEVEL.search(a.get("id") or ""):
                self.cur = {"html_id": a["id"], "images": []}
                self.depth, self.cap, self.label = 0, [], []
                self.in_cap = self.in_math = self.in_tag = None
            return
        src = a.get("src") if tag in ("img", "embed") else a.get("data") if tag == "object" else None
        if src:
            self.cur["images"].append(src)
        if tag in self.VOID:
            return
        self.depth += 1
        if tag == "figcaption" and self.depth == 1 and self.in_cap is None and not self.cap:
            self.in_cap = self.depth
        elif self.in_cap is not None and self.in_math is None:
            if tag == "math":
                self.in_math = self.depth
                if a.get("alttext"):
                    self.cap.append(" $%s$ " % a["alttext"])
            elif "ltx_tag" in classes and self.in_tag is None:
                self.in_tag = self.depth

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.cur is None or tag in self.VOID:
            return
        if self.depth == 0:
            if tag == "figure":
                self._close()
            return
        for name in ("in_math", "in_tag", "in_cap"):
            if getattr(self, name) == self.depth:
                setattr(self, name, None)
        self.depth -= 1

    def handle_data(self, data):
        if self.cur is not None and self.in_cap is not None and self.in_math is None:
            self.cap.append(data)
            if self.in_tag is not None:
                self.label.append(data)

    def _close(self) -> None:
        caption = " ".join("".join(self.cap).split())
        label = " ".join("".join(self.label).split()).rstrip(":. ")
        if label and caption.startswith(label):
            caption = caption[len(label):].lstrip(" :.")
        self.cur.update(label=label, caption=caption)
        self.figures.append(self.cur)
        self.cur = None


def parse(html: str, page_url: str) -> list[dict]:
    parser = FigureParser()
    parser.feed(html)
    parser.close()
    base = re.search(r'<base\s[^>]*href="([^"]+)"', html[:20000])
    base_url = urllib.parse.urljoin(page_url, base.group(1)) if base else page_url
    out = []
    for i, f in enumerate(parser.figures, 1):
        m = re.search(r"(\d+)", f["label"])
        out.append({
            "num": i,
            "label": f["label"] or "Figure %d" % i,
            "caption": f["caption"],
            "images": [urllib.parse.urljoin(base_url, s) for s in f["images"]][:12],
            "anchor": page_url + "#" + f["html_id"],
            **({"printed": int(m.group(1))} if m else {}),
        })
    return out


def html(ctx, paper: dict) -> Found:
    if not paper.get("arxiv"):
        return Found("arxiv-html", "skip")
    for base in HTML_BASES:
        r = ctx.http.get(base + paper["arxiv"], "html")
        if r.ok and "ltx_figure" in r.text:
            figures = parse(r.text, r.url)
            if figures:
                return Found("arxiv-html", "ok", figures, r.url)
    return Found("arxiv-html", "none")


def pdf(ctx, paper: dict) -> Found:
    if not paper.get("arxiv"):
        return Found("arxiv-pdf", "skip")
    url = "https://arxiv.org/pdf/" + paper["arxiv"]
    r = ctx.http.get(url, "pdf")
    if not r.is_pdf:
        return Found("arxiv-pdf", "not-pdf" if r.ok else "none", url=url)
    figures = extract(r.body)
    for f in figures:
        f.update(pdf=url, anchor="%s#page=%d" % (url, f["page"] + 1))
    return Found("arxiv-pdf", "ok" if figures else "no-figures", figures, url)
