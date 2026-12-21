"""Colours of a figure: the colours of its series, its colormap and the known palette they come from.

Work is done in OKLab, where distances follow perceived differences. Thin antialiased lines
are paler than their colour at their edges, so each hue keeps only its most saturated pixels.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

# Qualitative palettes of plotting tools and colour schemes (palettes.json), tried in this order:
# on a tie, the palette listed first wins (pure primaries are "pure RGB" rather than "bgrcmyk").
PALETTES = json.loads((Path(__file__).with_name("palettes.json")).read_text(encoding="utf-8"))
ORDER = ["tab10", "matlab", "rgb", "bgrcmyk", "seaborn-deep", "ggplot", "okabe-ito", "tol-bright", "Set1", "Dark2",
         "tableau10", "plotly", "excel", "origin", "gnuplot", "mathematica", "r-base"]
ORDER += [k for k in PALETTES if k not in ORDER]
_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])


def oklab(rgb) -> np.ndarray:
    """sRGB values in 0..255, shape (..., 3), to OKLab."""
    c = np.asarray(rgb, dtype=float) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.cbrt(lin @ _M1.T) @ _M2.T


def rgb(hexes: list[str]) -> np.ndarray:
    return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in hexes], dtype=float).reshape(-1, 3)


def hexes(colours) -> list[str]:
    return ["#%02x%02x%02x" % tuple(int(round(x)) for x in np.clip(c, 0, 255)) for c in colours]


def palette(px: np.ndarray, count: int = 6) -> list[str]:
    """Distinct colours of the series, most used first; white, black and greys are left out."""
    px = np.asarray(px, dtype=float).reshape(-1, 3)
    lab = oklab(px)
    chroma = np.hypot(lab[:, 1], lab[:, 2])
    keep = (chroma > 0.045) & (lab[:, 0] < 0.985)
    if keep.sum() < 20:
        return []
    px, lab, chroma = px[keep], lab[keep], chroma[keep]
    # per hue, drop the pale antialiased edges: keep pixels close to the hue's own saturation
    hue = (np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360 // 8).astype(int)
    top = np.zeros(46)
    for k in np.unique(hue):
        top[k] = np.percentile(chroma[hue == k], 90)
    core = chroma >= 0.5 * top[hue]
    px, lab, chroma = px[core], lab[core], chroma[core]
    # greedy clustering of 0.025-wide OKLab bins, largest bins first
    bins, inverse, counts = np.unique(np.round(lab / 0.025).astype(int), axis=0, return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    centres: list[np.ndarray] = []
    weight: list[int] = []
    owner = np.empty(len(bins), dtype=int)
    for b in np.argsort(-counts, kind="stable"):
        point = bins[b] * 0.025
        if centres:
            d = np.linalg.norm(np.array(centres) - point, axis=1)
            j = int(d.argmin())
            if d[j] < 0.07:
                owner[b] = j
                weight[j] += counts[b]
                continue
        owner[b] = len(centres)
        centres.append(point)
        weight.append(int(counts[b]))
    cluster = owner[inverse]
    floor = max(12, 0.004 * len(px))
    chosen: list[np.ndarray] = []
    chosen_lab: list[np.ndarray] = []
    chosen_weight: list[int] = []
    for j in np.argsort(-np.array(weight), kind="stable"):
        if weight[j] < floor:
            break
        member = cluster == j
        c = chroma[member]
        pure = member.copy()
        pure[member] = c >= np.percentile(c, 70)  # the colour itself, not its blends with the background
        colour, colour_lab = px[pure].mean(0), lab[pure].mean(0)
        if any(np.linalg.norm(colour_lab - q) < 0.08 for q in chosen_lab):
            continue
        if any(_blend_of(colour, p) and weight[j] < w for p, w in zip(chosen, chosen_weight)):
            continue  # a paler or darker edge of a colour already found
        chosen.append(colour)
        chosen_lab.append(colour_lab)
        chosen_weight.append(weight[j])
        if len(chosen) == count:
            break
    return hexes(chosen)


def _blend_of(colour: np.ndarray, parent: np.ndarray) -> bool:
    """True when colour lies between parent and white, or parent and black (antialiasing, overlaps)."""
    for base in (np.full(3, 255.0), np.zeros(3)):
        axis = parent - base
        a = float((colour - base) @ axis / max(axis @ axis, 1e-9))
        if 0.12 < a < 0.95 and np.linalg.norm(base + a * axis - colour) < 20:
            return True
    return False


def colormap_luts(maps: dict[str, list[str]], n: int = 64) -> dict[str, np.ndarray]:
    out = {}
    for name, anchors in maps.items():
        a = rgb(anchors)
        t = np.linspace(0, len(a) - 1, n)
        i = np.minimum(t.astype(int), len(a) - 2)
        u = (t - i)[:, None]
        out[name] = oklab(a[i] * (1 - u) + a[i + 1] * u)
    return out


def colormap(px: np.ndarray, luts: dict[str, np.ndarray]) -> str | None:
    """Colormap that a large, colourful part of the image follows along most of its range."""
    px = np.asarray(px, dtype=float).reshape(-1, 3)
    spread = px.max(1) - px.min(1)
    colourful = px[(spread > 25) & (px.min(1) < 230)]
    if not luts or len(colourful) < 0.1 * len(px):
        return None
    sample = oklab(colourful[:: max(1, len(colourful) // 3000)])[:, None, :]
    best, best_score = None, 0.0
    for name, lut in luts.items():
        d = np.linalg.norm(sample - lut[None], axis=2)
        j = d.argmin(1)
        ok = d[np.arange(len(j)), j] < 0.06
        frac, cover = ok.mean(), len(set((j[ok] // 4).tolist())) / 16
        if frac >= 0.6 and cover >= 0.6 and frac * cover > best_score:
            best, best_score = name, frac * cover
    return best


_PALETTE_LAB: dict[str, np.ndarray] = {}
DIVERGING_OR_CYCLIC = {"seismic", "bwr", "RdBu", "RdYlBu", "RdYlGn", "coolwarm", "Spectral", "PiYG", "PRGn", "BrBG",
                       "PuOr", "RdGy", "hsv", "twilight", "gist_rainbow", "nipy_spectral"}


def palette_name(pal: list[str], luts: dict[str, np.ndarray] | None = None, has_colormap: bool = False) -> str | None:
    """Known palette the series colours come from, or the colormap they were sampled from.

    A qualitative palette matches when at least two of its colours, and most of the figure's colours,
    are found in it. Otherwise colours spread along one colormap ("viridis (sampled)") are recognised,
    as in parameter sweeps where each curve takes its colour from a colormap.
    """
    if len(pal) < 2:
        return None
    if not _PALETTE_LAB:
        _PALETTE_LAB.update({k: oklab(rgb(PALETTES[k]["colors"])) for k in ORDER})
    p = oklab(rgb(pal))
    best, best_score = None, None
    for key in ORDER:
        ref = _PALETTE_LAB[key]
        d = np.linalg.norm(p[:, None, :] - ref[None], axis=2)
        near = d.min(1) < 0.05
        distinct = len(set(d.argmin(1)[near].tolist()))
        big = len(ref) > 10  # tab20, Paired...: they contain smaller palettes, ask for more evidence
        if distinct < (4 if big else 2) or near.sum() < 0.6 * len(pal):
            continue
        # colours found (an exact colour counts 1, a near one 1/2), a little less in large palettes,
        # then the closer match
        exact = d.min(1)[near] < 0.015
        found = float(exact.sum() + 0.5 * (~exact).sum())
        score = (round(found - 0.1 * max(0, len(ref) - 10), 3), -round(float(d.min(1)[near].mean()), 3))
        if best_score is None or score > best_score:
            best, best_score = key, score
    if best:
        return PALETTES[best]["label"]
    if has_colormap or not luts or len(pal) < 4:
        return None
    sampled, s_best = None, None
    for name, lut in luts.items():
        if name in DIVERGING_OR_CYCLIC:  # red and blue curves would look sampled from them
            continue
        d = np.linalg.norm(p[:, None, :] - lut[None], axis=2)
        j = d.argmin(1)
        ok = d[np.arange(len(j)), j] < 0.045
        if ok.mean() < 0.8:
            continue
        span = (j[ok].max() - j[ok].min()) / (len(lut) - 1)
        if span >= 0.5 and (s_best is None or (ok.mean(), span) > s_best):
            sampled, s_best = name, (ok.mean(), span)
    return "%s (sampled)" % sampled if sampled else None


def analyse(im, luts: dict[str, np.ndarray]) -> dict:
    """Series colours and colormap of a PIL image (the palette's name is given at build time)."""
    from PIL import Image
    im = im.convert("RGB")
    scale = 900 / max(im.size)
    if scale < 1:  # nearest neighbour keeps pure colours, a filter would blend them
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.NEAREST)
    px = np.asarray(im).reshape(-1, 3)
    return {"palette": palette(px), "colormap": colormap(px, luts)}
