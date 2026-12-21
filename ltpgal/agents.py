"""Files for coding agents: the gallery's figures by type, the field's colour conventions, and how to use them.

An agent asked to make a figure reads agent.md, looks at how the field draws that kind of figure
(data/types/<type>.json), checks the colour conventions (data/styles.json), then fits what it
learnt to the user's own style.
"""
from __future__ import annotations

import json
import re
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


def guide(data: dict, types: list[dict], url: str) -> str:
    m = data["meta"]
    kinds = ", ".join("%s (%s)" % (t["type"], t["label"]) for t in types[:12])
    tool = "python3 /tmp/figsearch.py"
    return "\n".join([
        "# %s: references for scientific figures" % m["title"],
        "",
        "Read this before you make or restyle a scientific figure. It gives you a search over %d figures from %d papers"
        % (m["figures"], m["papers"]),
        "of the field, with their images, sources and colours, and the colour conventions they follow.",
        "",
        "Get the search tool once (Python 3, no dependency; it downloads the gallery and caches it a day):",
        "",
        "    curl -s -o /tmp/figsearch.py %sfigsearch.py" % url,
        "",
        "1. House style first. Look for the project's own figures and style files (*.mplstyle, matplotlibrc, rcParams",
        "   in notebooks or scripts): fonts, sizes, colours, line widths. Keep them; what you borrow below must fit them.",
        "2. Search. Describe what you plot with the field's words, and filter by figure type:",
        "       %s \"ion velocity distribution sheath\" --type vdf --top 8" % tool,
        "       %s \"electron density profile\" --method pic --years 2015-2026" % tool,
        "   Types: " + kinds + ". Run --types for topics and methods. Acronyms expand (IVDF, EEDF, PIC, HyQMOM...).",
        "3. Look. Open 5 to 10 of the image URLs. Note layout (panels, shared axes, insets), scales (log axes),",
        "   legends, line styles, markers, annotations and units. --like ID finds figures close to a good one.",
        "4. Conventions. Ask which colours the field uses for this kind of figure:",
        "       %s --conventions --type map-2d" % tool,
        "   It gives the colormaps, named palettes (tab10, MATLAB lines, seaborn deep, Okabe-Ito...) and colours most",
        "   used. Follow them where the house style says nothing: a perceptual sequential colormap for magnitudes,",
        "   a diverging one centred on zero for signed fields, a colour-blind-safe palette for lines.",
        "5. Make it. Plot the user's data in the house style. Borrow conventions and layout ideas only, never data,",
        "   images or captions.",
        "6. Report. In one line, list the references that shaped the figure (their source links).",
        "",
        "Without Python: data/types.json lists the types, data/types/<type>.json holds compact records of each type,",
        "data/styles.json the conventions per type. Browse the gallery: %s" % url,
        "",
    ])


def write(site: Path, data: dict, base: str, url: str = "") -> None:
    """site/agent.md, site/figsearch.py, site/data/types.json, site/data/types/<type>.json and site/data/styles.json.

    base prefixes the links of the records ("" for a private build); url is the public site the
    instructions and the search tool point to."""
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
    url = url or base
    (site / "agent.md").write_text(guide(data, types, url), encoding="utf-8")
    tool = Path(__file__).with_name("figsearch.py").read_text(encoding="utf-8")
    if url:
        tool = re.sub(r'^SITE = ".*?"', 'SITE = "%s"' % url, tool, count=1, flags=re.M)
    (site / "figsearch.py").write_text(tool, encoding="utf-8")
