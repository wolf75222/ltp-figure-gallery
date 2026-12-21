"""Clean the edges of figures cropped from PDFs: page rules and frame lines that the crop caught, and
crops that hold nothing but a line."""
from __future__ import annotations

import numpy as np

INK = 200          # grey level under which a pixel counts as ink
LINE = 0.6         # a line runs along at least this share of the content
MARGIN = 0.012     # white margin kept around the content, as a share of the larger side


def _ink(im) -> np.ndarray:
    return np.asarray(im.convert("L"), dtype=np.uint8) < INK


def _edge(ink: np.ndarray, rev: bool) -> tuple[int, bool, bool]:
    """Outermost band of rows (ink.shape = rows x cols, rows from the edge inwards when rev is False):
    (rows of the line, is it a line, is it detached from the rest by blank rows, share of the edge it covers)."""
    rows = ink[::-1] if rev else ink
    n = len(rows)
    share = rows.mean(1)
    thick = max(2, n // 150)
    i = 0
    while i < n and share[i] == 0:
        i += 1
    j = i
    while j < n and j - i <= thick and share[j] >= LINE:
        j += 1
    if j == i or j - i > thick:
        return 0, False, False, 0.0
    k = j
    while k < n and share[k] < 0.02:
        k += 1
    if k - j < 2:      # the band must stand apart from the content (thin crossing lines allowed)
        return 0, False, False, 0.0
    detached = not rows[j:j + 3].any() if j + 3 <= n else False
    return j, True, detached, float(share[i:j].max())


def clean(im, info: dict | None = None):
    """(cleaned image, True) or (im, False) when the crop holds no figure (nothing, or a lone line)."""
    ink = _ink(im)
    if not ink.any():
        return im, False
    ys, xs = np.where(ink.any(1))[0], np.where(ink.any(0))[0]
    t, b, l, r = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    box = ink[t:b, l:r]
    edges = {"top": _edge(box, False), "bottom": _edge(box, True),
             "left": _edge(box.T, False), "right": _edge(box.T, True)}
    lines = [k for k, e in edges.items() if e[1]]
    # a frame (lines on three sides or more), a rule standing apart, or a line along the whole side: the axes
    # of a plot stop short of its tick labels, so they never cover a whole side of the figure
    drop = [k for k in lines if len(lines) >= 3 or edges[k][2] or edges[k][3] >= 0.985]
    if info is not None:
        info["drop"] = drop
    if drop:
        t2 = t + (edges["top"][0] if "top" in drop else 0)
        b2 = b - (edges["bottom"][0] if "bottom" in drop else 0)
        l2 = l + (edges["left"][0] if "left" in drop else 0)
        r2 = r - (edges["right"][0] if "right" in drop else 0)
        inner = ink[t2:b2, l2:r2]
        if not inner.any():
            return im, False
        ys, xs = np.where(inner.any(1))[0], np.where(inner.any(0))[0]
        t, b, l, r = t2 + ys[0], t2 + ys[-1] + 1, l2 + xs[0], l2 + xs[-1] + 1
    h, w = b - t, r - l
    if min(h, w) < max(12, 0.02 * max(ink.shape)) or ink[t:b, l:r].mean() < 0.002:
        return im, False                                        # a line or a speck, no figure
    m = int(MARGIN * max(h, w)) + 2
    box = (max(0, l - m), max(0, t - m), min(ink.shape[1], r + m), min(ink.shape[0], b + m))
    if not drop and box == (0, 0, ink.shape[1], ink.shape[0]):
        return im, True
    return im.crop(box), True
