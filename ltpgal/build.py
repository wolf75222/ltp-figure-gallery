"""Static site: web/ assets + site/data/gallery.json (+ .js for file://) + llms.txt."""
from __future__ import annotations

import json
import shutil

from . import classify, store

OPEN_LICENSES = ("cc", "public-domain", "pd")
FIGURE_KEYS = ("id", "paper", "num", "label", "caption", "source", "anchor")


def is_open(paper: dict) -> bool:
    return (paper.get("license") or "").lower().startswith(OPEN_LICENSES)


def _taxonomy(cfg: dict) -> dict:
    pick = lambda groups: {k: {f: v[f] for f in ("label", "short") if f in v} for k, v in groups.items()}
    plots = pick(cfg["plots"])
    plots["other"] = {"label": "Other"}
    return {"plots": plots, "topics": pick(cfg["topics"]), "methods": pick(cfg["methods"]),
            "gases": pick(cfg["gases"]), "tags": pick(cfg.get("tags", {})),
            "quantities": pick(cfg.get("quantities", {})), "colormaps": sorted(cfg.get("colormaps", {}))}


def gallery(ctx, public: bool = False) -> dict:
    cfg = ctx.cfg
    papers = {p["id"]: p for p in store.load_papers(ctx.paths.papers)}
    db = store.load_figures(ctx.paths.figures)
    cur = store.read(ctx.paths.curation, {})
    cur_fig, cur_paper = cur.get("figures", {}), cur.get("papers", {})

    figures, used = [], set()
    for f in db["figures"]:
        p = papers.get(f["paper"])
        if p is None or cur_paper.get(p["id"], {}).get("hidden") or cur_fig.get(f["id"], {}).get("hidden"):
            continue
        if public and not is_open(p):
            continue
        media = dict(f.get("media") or {})
        if media.get("thumb") and not (ctx.paths.site / media["thumb"]).exists():
            media.pop("thumb"), media.pop("full", None)  # file missing: run "ltpgal media"
        if not media.get("thumb") and not f.get("images"):
            continue  # nothing to show yet
        rec = {k: f[k] for k in FIGURE_KEYS if k in f}
        rec.update(classify.figure(cfg, f["caption"]))
        rec.update({k: media[k] for k in ("thumb", "full", "w", "h", "palette", "colormap") if media.get(k)})
        if f.get("images"):
            rec["images"] = f["images"]
        rec.update({k: v for k, v in cur_fig.get(f["id"], {}).items() if k in ("type", "note", "pick")})
        figures.append(rec)
        used.add(p["id"])

    out_papers = {}
    for pid in used:
        p = papers[pid]
        out_papers[pid] = {k: p[k] for k in ("title", "authors", "year", "venue", "venue_type", "doi", "arxiv",
                                              "citations", "score", "license")}
        out_papers[pid]["more_authors"] = p.get("more_authors", False)
        out_papers[pid].update(classify.paper(cfg, p["title"], p.get("abstract", "")))

    return {
        "meta": {"title": cfg["project"]["title"], "description": cfg["project"]["description"],
                 "url": cfg["project"].get("url", ""), "built": store.now(), "figures": len(figures),
                 "papers": len(out_papers), "papers_total": len(papers), "public": public,
                 "prompts": cfg.get("prompts", {})},
        "taxonomy": _taxonomy(cfg),
        "papers": out_papers,
        "figures": figures,
    }


def llms_txt(cfg: dict, data: dict) -> str:
    base = (cfg["project"].get("url") or "").rstrip("/")
    tx, m = data["taxonomy"], data["meta"]
    enum = lambda key: ", ".join(sorted(tx[key]))
    return "\n".join([
        "# " + m["title"],
        "",
        "> %s. %d figures from %d papers. Built %s." % (m["description"], m["figures"], m["papers"], m["built"]),
        "",
        "## Data",
        "",
        "- %s/data/gallery.json: {meta, taxonomy, papers: {id: paper}, figures: [figure]}" % (base or "."),
        "- figure: id, paper, label, caption (TeX kept), type, tags, compares, quantities, thumb, full, images, anchor",
        "- paper: title, authors, year, venue, doi, arxiv, citations, topics, methods, gases, license",
        "- anchor links to the figure in the source (arXiv HTML anchor or PDF page)",
        "",
        "## Values",
        "",
        "- type: " + enum("plots"),
        "- topics: " + enum("topics"),
        "- methods / compares: " + enum("methods"),
        "- quantities: " + enum("quantities"),
        "- gases: " + enum("gases"),
        "- colormap: " + ", ".join(tx["colormaps"]),
        "",
        "## Examples",
        "",
        "- Moment model vs PIC distribution functions: type == vdf and both pic and moments in compares.",
        "- Sheath profiles: type == profiles and sheath in papers[paper].topics.",
        "",
        "Figures belong to their authors and publishers; cite the paper (doi or arxiv).",
        "",
    ])


def run(ctx, *, public: bool = False, log=print) -> dict:
    site = ctx.paths.site
    site.mkdir(parents=True, exist_ok=True)
    for item in ctx.paths.web.iterdir():
        if item.is_file():
            shutil.copy2(item, site / item.name)
    data = gallery(ctx, public)
    store.write(site / "data" / "gallery.json", data, compact=True)
    (site / "data" / "gallery.js").write_text(
        "window.GALLERY=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    (site / "llms.txt").write_text(llms_txt(ctx.cfg, data), encoding="utf-8")

    keep = {data_f[k].split("/")[-1] for data_f in data["figures"] for k in ("thumb", "full") if data_f.get(k)}
    removed = 0
    if ctx.paths.media.exists():
        for f in ctx.paths.media.iterdir():
            if f.name not in keep:
                f.unlink()
                removed += 1
    log("  %d figures, %d papers -> %s%s" % (len(data["figures"]), len(data["papers"]), site,
                                           " (public: open licences only)" if public else ""))
    if removed:
        log("  removed %d unused media files" % removed)
    return data
