"""Colours of a figure: the palette of its series, its colormap and the colour cycle it uses.

Work is done in OKLab, where distances follow perceived differences. Thin antialiased lines
are paler than their colour at their edges, so each hue keeps only its most saturated pixels.
"""
from __future__ import annotations

import numpy as np

# Default colour cycles of plotting tools and common qualitative palettes, in their order (greys left out).
CYCLES = {
    "matplotlib": ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#bcbd22", "#17becf"],
    "MATLAB": ["#0072bd", "#d95319", "#edb120", "#7e2f8e", "#77ac30", "#4dbeee", "#a2142f"],
    "MATLAB classic": ["#0000ff", "#008000", "#ff0000", "#00bfbf", "#bf00bf", "#bfbf00"],
    "Origin": ["#ff0000", "#0000ff", "#ff00ff", "#808000", "#000080", "#800080", "#008080", "#800000"],
    "pure RGB": ["#ff0000", "#00ff00", "#0000ff", "#ff00ff", "#00ffff", "#ffff00"],
    "seaborn": ["#4c72b0", "#dd8452", "#55a868", "#c44e52", "#8172b3", "#937860", "#da8bc3", "#ccb974", "#64b5cd"],
    "ggplot": ["#e24a33", "#348abd", "#988ed5", "#fbc15e", "#8eba42", "#ffb5b8"],
    "Okabe-Ito": ["#e69f00", "#56b4e9", "#009e73", "#f0e442", "#0072b2", "#d55e00", "#cc79a7"],
    "Paul Tol bright": ["#4477aa", "#ee6677", "#228833", "#ccbb44", "#66ccee", "#aa3377"],
    "Mathematica": ["#5e81b5", "#e19c24", "#8fb032", "#eb6235", "#8778b3", "#c56e1a", "#5d9ec7", "#ffbf00", "#a5609d", "#929600"],
    "gnuplot": ["#9400d3", "#009e73", "#56b4e9", "#e69f00", "#f0e442", "#0072b2", "#e51e10"],
    "Set1": ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00", "#ffff33", "#a65628", "#f781bf"],
    "Dark2": ["#1b9e77", "#d95f02", "#7570b3", "#e7298a", "#66a61e", "#e6ab02", "#a6761d"],
}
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


def cycle(pal: list[str]) -> str | None:
    """Plotting tool whose default colour cycle the palette follows, if any."""
    if len(pal) < 2:
        return None
    p = oklab(rgb(pal))
    best, best_hits = None, 0
    for name, ref in CYCLES.items():
        d = np.linalg.norm(p[:, None, :] - oklab(rgb(ref))[None], axis=2).min(1)
        hits = int((d < 0.05).sum())
        if hits >= 2 and hits >= 0.6 * len(pal) and hits > best_hits:
            best, best_hits = name, hits
    return best


def analyse(im, luts: dict[str, np.ndarray]) -> dict:
    """Palette, colormap and colour cycle of a PIL image."""
    from PIL import Image
    im = im.convert("RGB")
    scale = 900 / max(im.size)
    if scale < 1:  # nearest neighbour keeps pure colours, a filter would blend them
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.NEAREST)
    px = np.asarray(im).reshape(-1, 3)
    pal = palette(px)
    return {"palette": pal, "colormap": colormap(px, luts), "cycle": cycle(pal)}
