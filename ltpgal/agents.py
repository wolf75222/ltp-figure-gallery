"""Files for coding agents: the gallery's figures by type, the field's colour conventions, and how to use them.

An agent asked to make a figure reads agent.md, looks at how the field draws that kind of figure
(data/types/<type>.json), checks the colour conventions (data/styles.json), then fits what it
learnt to the user's own style.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from statistics import median

from .text import tex_to_text


def records(data: dict, base: str) -> dict[str, list[dict]]:
    """Compact records of the figures, by figure type, with absolute links when base is set."""
    papers, out = data["papers"], {}
    for f in data["figures"]:
        p = papers[f["paper"]]
        local = f.get("full") or f.get("thumb")
        rec = {
            "id": f["id"], "label": f["label"], "caption": tex_to_text(f["caption"])[:400],
            "image": base + local if local else (f.get("images") or [""])[0],
            "source": f.get("anchor") or ("https://doi.org/" + p["doi"] if p.get("doi") else ""),
            "paper": {"title": p["title"], "authors": p["authors"][:3], "year": p.get("year"), "venue": p.get("venue") or "arXiv"},
            "topics": p.get("topics", []), "methods": p.get("methods", []), "quantities": f.get("quantities", []),
            "colors": f.get("palette", []), "colormap": f.get("colormap"), "cycle": f.get("cycle"),
            "license": p.get("license", ""),
        }
        out.setdefault(f["type"], []).append({k: v for k, v in rec.items() if v not in (None, "", [])})
    return out


def styles(figures: list[dict]) -> dict:
    """How often each colormap and colour cycle is used, overall and per figure type."""
    def summary(figs: list[dict]) -> dict:
        maps = Counter(f["colormap"] for f in figs if f.get("colormap"))
        cycles = Counter(f["cycle"] for f in figs if f.get("cycle"))
        share = lambda c: [[k, round(v / sum(c.values()), 3)] for k, v in c.most_common(6)]
        colours = [len(f["palette"]) for f in figs if f.get("palette")]
        return {"figures": len(figs), "with_colormap": round(sum(maps.values()) / max(len(figs), 1), 3),
                "colormaps": share(maps), "cycles": share(cycles),
                "colours_per_figure": median(colours) if colours else 0}
    by_type: dict[str, list[dict]] = {}
    for f in figures:
        by_type.setdefault(f["type"], []).append(f)
    return {"all": summary(figures), **{t: summary(fs) for t, fs in sorted(by_type.items(), key=lambda kv: -len(kv[1]))}}


def guide(data: dict, types: list[dict], base: str) -> str:
    m = data["meta"]
    kinds = ", ".join("%s (%s)" % (t["type"], t["label"]) for t in types[:12])
    where = "at %s" % base if base else "next to this file (same folder as index.html)"
    return "\n".join([
        "# %s: references for scientific figures" % m["title"],
        "",
        "Read this before you make or restyle a scientific figure. It points to %d figures from %d papers of the field,"
        % (m["figures"], m["papers"]),
        "sorted by kind, and to the colour conventions they follow. Files are %s." % where,
        "",
        "1. House style first. Look for the project's own figures and style files (*.mplstyle, matplotlibrc, rcParams",
        "   in notebooks or scripts): fonts, sizes, colours, line widths. Keep them; what you borrow below must fit them.",
        "2. Kind of figure. Pick its type in data/types.json: " + kinds + ".",
        "3. References. Download data/types/<type>.json (curl, then jq or Python) and keep 5 to 10 records whose",
        "   caption, quantities or methods match what you plot. Fields: id, label, caption, image, source, paper,",
        "   topics, methods, quantities, colors, colormap, cycle, license.",
        "4. Look. Open their image URLs. Note layout (panels, shared axes, insets), scales (log axes), legends,",
        "   line styles, markers, annotations and units.",
        "5. Conventions. Read data/styles.json: per type, the colormaps and colour cycles most used in the field, with",
        "   their shares. Use them where the house style says nothing: a perceptual sequential colormap for",
        "   magnitudes, a diverging one centred on zero for signed fields, a colour-blind-safe cycle for lines.",
        "6. Make it. Plot the user's data in the house style. Borrow conventions and layout ideas only, never data,",
        "   images or captions.",
        "7. Report. In one line, list the references that shaped the figure (their source links).",
        "",
        "Browse the gallery: %s. Data for scripts: data/gallery.json, described in llms.txt." % (base or "index.html"),
        "",
    ])


def write(site: Path, data: dict, base: str) -> None:
    """site/agent.md, site/data/types.json, site/data/types/<type>.json and site/data/styles.json."""
    folder = site / "data" / "types"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.json"):
        old.unlink()
    plots, types = data["taxonomy"]["plots"], []
    for kind, recs in sorted(records(data, base).items(), key=lambda kv: -len(kv[1])):
        (folder / ("%s.json" % kind)).write_text(json.dumps(recs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        types.append({"type": kind, "label": plots.get(kind, {}).get("label", kind), "figures": len(recs),
                      "file": "data/types/%s.json" % kind})
    (site / "data" / "types.json").write_text(json.dumps(types, ensure_ascii=False, indent=1), encoding="utf-8")
    (site / "data" / "styles.json").write_text(json.dumps(styles(data["figures"]), ensure_ascii=False, indent=1), encoding="utf-8")
    (site / "agent.md").write_text(guide(data, types, base), encoding="utf-8")
