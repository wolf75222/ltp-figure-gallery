"""Figures and captions from a PDF's layout (PyMuPDF).

A caption is a text block starting with "Fig. N" / "Figure N". The figure is the vector
graphics and images between the caption and the nearest body text above it (or below it
when the caption comes first). Works for one- and two-column layouts.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from statistics import median

# "Figure 3", "Fig. 12:", and in theses and reports "Figure 3.2", "Figure A.1"
CAPTION = re.compile(r"^\s*(?:fig(?:ure)?|FIG(?:URE)?)\.?\s*((?:\d{1,2}|[A-Z])[.\-–]\d{1,3}|\d{1,3})\s*([.:|]|[-–—]\s)?", re.I)


def number(printed: str) -> tuple[int, str]:
    """Sortable number and label of a printed figure number: '3.2' -> (302, 'Figure 3.2')."""
    parts = re.split(r"[.\-–]", printed)
    if len(parts) == 1:
        return int(parts[0]), "Figure " + parts[0]
    chapter = int(parts[0]) if parts[0].isdigit() else 60 + ord(parts[0].upper()) - ord("A")
    return chapter * 1000 + int(parts[1]), "Figure %s.%s" % (parts[0], parts[1])
MAX_PAGES = 80


@dataclass
class Block:
    rect: object
    text: str
    lines: int
    size: float
    bold: bool

    @property
    def per_line(self) -> float:
        return len(self.text) / max(self.lines, 1)


def _blocks(page, pymupdf) -> list[Block]:
    out = []
    for b in page.get_text("dict")["blocks"]:
        if b.get("type") != 0:
            continue
        spans = [s for line in b["lines"] for s in line["spans"] if s["text"].strip()]
        if not spans:
            continue
        lines = [t for t in (" ".join(s["text"] for s in line["spans"]).strip() for line in b["lines"]) if t]
        out.append(Block(pymupdf.Rect(b["bbox"]), _join(lines), len(lines),
                         median(s["size"] for s in spans), bool(spans[0]["flags"] & 16)))
    return out


def _join(lines: list[str]) -> str:
    """Join lines, undo end-of-line hyphenation and ligatures (ﬁ -> fi)."""
    text = ""
    for line in lines:
        if text.endswith("-") and line[:1].islower():
            text = text[:-1] + line
        else:
            text = (text + " " + line) if text else line
    if text.count("þ") >= 3:  # some fonts map the space glyph to "þ"
        text = text.replace("þ", " ")
    return " ".join(unicodedata.normalize("NFKC", text).split())


def _graphics(page, pymupdf) -> list:
    """Bounding boxes of vector paths and images, without page-wide backgrounds and header/footer art."""
    W, H = page.rect.width, page.rect.height
    limit = 0.5 * W * H
    rects = []
    for kind, bbox in page.get_bboxlog():
        if kind.endswith("text"):
            continue
        r = pymupdf.Rect(bbox) & page.rect
        if r.is_empty and r.width <= 0 and r.height <= 0:
            continue
        if r.width * r.height > limit or r.y1 < 0.09 * H or r.y0 > 0.94 * H:
            continue
        rects.append(r)
    return rects


def _overlap(a, b) -> float:
    x = max(0.0, min(a.x1, b.x1) - max(a.x0, b.x0))
    y = max(0.0, min(a.y1, b.y1) - max(a.y0, b.y0))
    return x * y


def _h_overlap(r, x0, x1) -> float:
    return max(0.0, min(r.x1, x1) - max(r.x0, x0)) / max(r.width, 1e-6)


def page_figures(page, pymupdf, seen: set[int]) -> list[dict]:
    W = page.rect.width
    blocks = _blocks(page, pymupdf)
    if not blocks:
        return []
    graphics = _graphics(page, pymupdf)
    long_blocks = [b for b in blocks if b.per_line >= 40]
    body_size = median(b.size for b in long_blocks) if long_blocks else median(b.size for b in blocks)

    def is_caption(b: Block) -> int | None:
        m = CAPTION.match(b.text)
        if not m or len(b.text) < 12:
            return None
        return number(m.group(1)) if (m.group(2) or b.bold or b.size < body_size - 0.4) else None

    H = page.rect.height

    def is_body(b: Block) -> bool:
        """Running text: paragraphs, running heads and footers, last lines of paragraphs."""
        if b.rect.y1 < 0.09 * H or b.rect.y0 > 0.935 * H:
            return True
        if (b.rect.y1 < 0.12 * H or b.rect.y0 > 0.9 * H) and b.rect.width > 0.4 * W and b.lines <= 2:
            return True  # running head or footer
        sentence_end = abs(b.size - body_size) < 0.3 and len(b.text) > 15 and b.text.endswith(".")
        if not sentence_end and (b.per_line < 40 or (b.lines < 2 and len(b.text) < 80)):
            return False
        area = b.rect.width * b.rect.height
        return not any(_overlap(g, b.rect) > 0.15 * area for g in graphics if g.width * g.height > 0)

    captions = [(b, n) for b in blocks if (n := is_caption(b)) is not None]
    walls = [b for b in blocks if is_body(b)] + [b for b, _ in captions]
    two_columns = sum(b.rect.width < 0.55 * W for b in walls) > len(walls) / 2
    left = min(b.rect.x0 for b in blocks)
    right = max(b.rect.x1 for b in blocks)
    mid = W / 2

    out = []
    for cap, (num, label) in sorted(captions, key=lambda c: c[0].rect.y0):
        if num in seen:
            continue
        r = cap.rect
        if not two_columns or (r.x0 < mid - 0.05 * W and r.x1 > mid + 0.05 * W):
            x0, x1 = left, right
        elif r.x1 <= mid + 0.05 * W:
            x0, x1 = left, mid
        else:
            x0, x1 = mid, right

        def bounds(x0, x1):
            col = [b for b in walls if b is not cap and _h_overlap(b.rect, x0, x1) > 0.3]
            return (max([b.rect.y1 for b in col if b.rect.y1 <= r.y0 + 2] + [page.rect.y0]),
                    min([b.rect.y0 for b in col if b.rect.y0 >= r.y1 - 2] + [page.rect.y1]))

        top, bottom = bounds(x0, x1)
        if (x0, x1) != (left, right):
            # a full-width figure above a one-column caption: nothing but graphics beside it
            ox0, ox1 = (mid, right) if x0 == left else (left, mid)
            beside = [b for b in walls if b is not cap and _h_overlap(b.rect, ox0, ox1) > 0.3
                      and b.rect.y1 > top + 2 and b.rect.y0 < r.y0 + 3
                      and not (abs(b.rect.y0 - r.y0) < 3 and abs(b.size - cap.size) < 0.6
                               and not CAPTION.match(b.text))]
            if not beside:
                x0, x1 = left, right
                top, bottom = bounds(x0, x1)
        box = None
        for y0, y1 in ((top, r.y0), (r.y1, bottom)):
            region = pymupdf.Rect(x0 - 4, y0, x1 + 4, y1)
            parts = [g for g in graphics if region.contains((g.tl + g.br) / 2)]
            if not parts:
                continue
            box = pymupdf.Rect(parts[0])
            for g in parts[1:]:
                box |= g
            grown = box + (-18, -18, 18, 18)
            for b in blocks:
                if b is not cap and b not in walls and region.contains((b.rect.tl + b.rect.br) / 2) \
                        and b.rect.intersects(grown):
                    box |= b.rect
            box = (box + (-3, -3, 3, 3)) & pymupdf.Rect(region.x0, region.y0 + 1, region.x1, region.y1 - 1)
            break
        if box is None or box.width < 40 or box.height < 30:
            continue
        seen.add(num)
        out.append({"num": num, "label": label, "caption": _caption_text(cap, blocks),
                    "page": page.number, "bbox": [round(v, 1) for v in box]})
    return out


def _caption_text(cap: Block, blocks: list[Block]) -> str:
    """Caption block, its continuation below, and its second half when set in two columns."""
    side = [b for b in blocks if b is not cap and abs(b.rect.y0 - cap.rect.y0) < 3
            and abs(b.size - cap.size) < 0.6 and b.rect.x0 > cap.rect.x1 and not CAPTION.match(b.text)]
    parts, last = [cap.text], cap
    for b in sorted(blocks, key=lambda b: b.rect.y0):
        if b in side:
            continue
        if b.rect.y0 <= last.rect.y0 or CAPTION.match(b.text):
            continue
        gap = b.rect.y0 - last.rect.y1
        if gap > 1.6 * cap.size or abs(b.size - cap.size) > 0.6 or abs(b.rect.x0 - cap.rect.x0) > 15:
            continue
        parts.append(b.text)
        last = b
        if len(parts) > 6:
            break
    for s in side[:1]:
        parts.append(s.text)
        parts += [b.text for b in sorted(blocks, key=lambda b: b.rect.y0)
                  if b is not s and abs(b.rect.x0 - s.rect.x0) < 15 and 0 < b.rect.y0 - s.rect.y1 < 1.6 * s.size
                  and abs(b.size - s.size) < 0.6][:4]
    text = " ".join(parts)
    m = CAPTION.match(text)
    return text[m.end():].strip(" .:|-–—") if m else text


def extract(data: bytes) -> list[dict]:
    """Figures found in a PDF, as {num, label, caption, page, bbox}."""
    import pymupdf
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception:
        return []
    seen: set[int] = set()
    figures = []
    with doc:
        for page in doc.pages(0, min(doc.page_count, MAX_PAGES)):
            try:
                figures += page_figures(page, pymupdf, seen)
            except Exception:
                continue
    return sorted(figures, key=lambda f: f["num"])
