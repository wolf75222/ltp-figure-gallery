"""Static site: web/ assets + site/data/gallery.json (+ .js for file://) + llms.txt."""
from __future__ import annotations

import json
import shutil
from collections import Counter

from . import agents, classify, colours, embed, feeds, graph, params, store
from .text import mend_ligatures, tidy_spacing, vocabulary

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
            "quantities": pick(cfg.get("quantities", {})), "colormaps": dict(sorted(cfg.get("colormaps", {}).items())),
            "cycles": {v["label"]: v["colors"] for v in colours.PALETTES.values()},
            "params": {k: {"label": v[0], "unit": v[1]} for k, v in params.NAMES.items()}}


def gallery(ctx, public: bool = False) -> dict:
    cfg = ctx.cfg
    papers = {p["id"]: p for p in store.load_papers(ctx.paths.papers)}
    db = store.load_figures(ctx.paths.figures)
    cur = store.read(ctx.paths.curation, {})
    cur_fig, cur_paper = cur.get("figures", {}), cur.get("papers", {})

    figures, used = [], set()
    luts = colours.colormap_luts(cfg.get("colormaps", {}))
    vocab = vocabulary([f["caption"] for f in db["figures"]] + [p.get("abstract", "") for p in papers.values()])
    for f in db["figures"]:
        if f.get("source") != "arxiv-html":  # text extracted from a PDF
            f = {**f, "caption": tidy_spacing(mend_ligatures(f["caption"], vocab))}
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
        if media.get("palette"):
            name = colours.palette_name(media["palette"], luts, bool(media.get("colormap")))
            if name:
                rec["cycle"] = name
        if f.get("images"):
            rec["images"] = f["images"]
        rec["added"] = (db["papers"].get(p["id"], {}).get("at") or "")[:10]
        found = params.extract(f["caption"])
        if found:
            rec["params"] = found
        rec.update({k: v for k, v in cur_fig.get(f["id"], {}).items() if k in ("type", "note", "pick")})
        figures.append(rec)
        used.add(p["id"])

    out_papers = {}
    for pid in used:
        p = papers[pid]
        out_papers[pid] = {k: p[k] for k in ("title", "authors", "year", "venue", "venue_type", "doi", "arxiv",
                                              "citations", "score", "license")}
        out_papers[pid]["more_authors"] = p.get("more_authors", False)
        if p.get("abstract"):
            out_papers[pid]["abstract"] = p["abstract"]
        out_papers[pid].update(classify.paper(cfg, p["title"], p.get("abstract", "")))
        found = params.merge(params.extract(p["title"] + ". " + p.get("abstract", "")),
                             *(f.get("params", {}) for f in figures if f["paper"] == pid))
        if found:
            out_papers[pid]["params"] = found

    return {
        "meta": {"title": cfg["project"]["title"], "description": cfg["project"]["description"],
                 "url": cfg["project"].get("url", ""), "built": store.now(), "figures": len(figures),
                 "papers": len(out_papers), "papers_total": len(papers), "public": public,
                 "prompts": cfg.get("prompts", {}),
                 "synonyms": {k.lower(): [v.lower() for v in vs] for k, vs in cfg.get("synonyms", {}).items()}},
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
        "- paper: title, authors, year, venue, doi, arxiv, citations, abstract, topics, methods, gases, license",
        "- anchor links to the figure in the source (arXiv HTML anchor or PDF page)",
        "- agent.md: how a coding agent should use this gallery when it makes a figure",
        "- data/types.json and data/types/<type>.json: compact figure records by figure type",
        "- data/styles.json: colormaps and colour cycles most used in the field, per figure type",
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


def add_vectors(ctx, data: dict, log=print) -> None:
    """Nearest neighbours per figure (image: "sim", text: "rel") and int8 vectors for in-browser search."""
    path = ctx.paths.data / "embeddings.npz"
    if not path.exists():
        return
    import numpy as np
    e = embed.load(path)
    index = {fid: i for i, fid in enumerate(e["ids"])}
    figs = data["figures"]
    rows = [index.get(f["id"]) for f in figs]
    groups = [f["paper"] for f in figs]
    meta = {}
    for kind in ("text", "image"):
        v = np.full((len(figs), embed.DIMS[kind]), np.nan, np.float16)
        for i, j in enumerate(rows):
            if j is not None:
                v[i] = e[kind][j]
        have = int((~np.isnan(v[:, 0])).sum())
        if not have:
            continue
        key = "sim" if kind == "image" else "rel"
        for f, nb in zip(figs, embed.neighbours(v, groups)):
            if nb:
                f[key] = nb
        (ctx.paths.site / "data" / (kind + ".i8")).write_bytes(embed.quantise(v))
        meta[kind] = {"file": "data/%s.i8" % kind, "dim": embed.DIMS[kind], "model": embed.BROWSER_MODELS[kind],
                      "count": have}
    data["meta"]["vectors"] = meta
    log("  vectors: " + ", ".join("%s %d" % (k, m["count"]) for k, m in meta.items()))


MIN_COMPONENT = 8
NEAR, NEAR_MIN = 2, 0.6   # a paper outside the citation groups joins its 2 closest papers by topic (cosine)


def paper_vectors(ctx, data: dict) -> dict:
    """Unit text vector per paper: the mean of the vectors of its figures (caption and title)."""
    path = ctx.paths.data / "embeddings.npz"
    if not path.exists():
        return {}
    import numpy as np
    e = embed.load(path)
    index = {fid: i for i, fid in enumerate(e["ids"])}
    rows: dict[str, list[int]] = {}
    for f in data["figures"]:
        j = index.get(f["id"])
        if j is not None and not np.isnan(e["text"][j][0]):
            rows.setdefault(f["paper"], []).append(j)
    out = {}
    for pid, js in rows.items():
        v = e["text"][js].astype(np.float32).mean(0)
        n = float(np.linalg.norm(v))
        if n:
            out[pid] = v / n
    return out


def _components(nodes: list[str], links: dict[str, list[str]], least: int) -> list[str]:
    pos = {pid: i for i, pid in enumerate(nodes)}
    comp = graph.components(len(nodes), [(pos[a], pos[b]) for a in nodes for b in links.get(a, []) if b in pos])
    size = Counter(comp)
    return [pid for pid, c in zip(nodes, comp) if size[c] >= least]


def add_graph(ctx, data: dict, log=print) -> None:
    """Citations inside the gallery, a layout of the connected papers and their communities. Papers in no
    citation group are placed by topic: linked to their closest papers ("near")."""
    cites = store.read(ctx.paths.data / "citations.json", {}).get("cites", {})
    papers = data["papers"]
    for pid, p in papers.items():
        p["cites"] = [c for c in cites.get(pid, []) if c in papers and c != pid]
    cited = sorted({pid for pid, p in papers.items() if p["cites"]} | {c for p in papers.values() for c in p["cites"]})
    # small islands of papers would crowd the picture: keep the connected groups of 8 or more
    core = set(_components(cited, {pid: papers[pid]["cites"] for pid in cited}, MIN_COMPONENT))
    vec = paper_vectors(ctx, data)
    pool = sorted(vec)
    if pool:
        import numpy as np
        M = np.stack([vec[pid] for pid in pool])
        at = {pid: i for i, pid in enumerate(pool)}
        for pid in pool:
            if pid in core:
                continue
            s = M @ vec[pid]
            s[at[pid]] = -1
            best = [pool[j] for j in np.argsort(-s)[:NEAR] if s[j] >= NEAR_MIN]
            if best:
                papers[pid]["near"] = best
    links = {pid: papers[pid]["cites"] + papers[pid].get("near", []) for pid in papers}
    nodes = sorted(core | {pid for pid in papers if papers[pid].get("near")}
                   | {q for pid in papers for q in papers[pid].get("near", [])})
    linked = _components(nodes, links, MIN_COMPONENT)
    if not linked:
        return
    keep = set(linked)
    for pid in papers:  # links to papers left out are not drawn
        if papers[pid].get("near"):
            papers[pid]["near"] = [q for q in papers[pid]["near"] if q in keep] if pid in keep else []
            if not papers[pid]["near"]:
                del papers[pid]["near"]
    pos = {pid: i for i, pid in enumerate(linked)}
    edges = [(pos[a], pos[b]) for a in linked for b in links[a] if b in pos]
    groups = graph.communities(len(linked), edges)
    xy = graph.layout(len(linked), edges, groups)
    for pid, (x, y), g in zip(linked, xy, groups):
        papers[pid]["xy"] = [round(float(x), 4), round(float(y), 4)]
        if g >= 0:
            papers[pid]["cl"] = g
    labels = data["taxonomy"]["topics"]
    overall = Counter(t for pid in linked for t in papers[pid]["topics"])
    clusters = []
    for g in sorted(set(groups) - {-1}):
        members = [pid for pid, gg in zip(linked, groups) if gg == g]
        if len(members) < 3:
            continue
        # most distinctive topic (lift over the whole graph), named after its most cited paper
        here = Counter(t for pid in members for t in papers[pid]["topics"])
        lift = {t: here[t] / len(members) / (overall[t] / len(linked)) for t in here if here[t] >= 2}
        topic = max(lift, key=lambda t: (lift[t], here[t])) if lift else here.most_common(1)[0][0]
        hub = max(members, key=lambda pid: papers[pid]["citations"])
        name = (papers[hub]["authors"] or ["?"])[0].split()[-1]
        clusters.append({"id": g, "n": len(members), "topic": labels[topic]["label"],
                         "hub": "%s %s" % (name, papers[hub]["year"]),
                         "label": "%s · around %s %s" % (labels[topic]["label"], name, papers[hub]["year"])})
    data["meta"]["clusters"] = sorted(clusters, key=lambda c: -c["n"])
    log("  graph: %d papers (%d by citations, %d by topic), %d links, %d communities"
        % (len(linked), len(core & keep), len(keep - core), len(edges), len(clusters)))


def run(ctx, *, public: bool = False, log=print) -> dict:
    site = ctx.paths.site
    site.mkdir(parents=True, exist_ok=True)
    for old in [*site.glob("*.js"), *site.glob("*.css")]:  # files of an older layout, now in js/ and css/
        old.unlink()
    shutil.copytree(ctx.paths.web, site, dirs_exist_ok=True)
    data = gallery(ctx, public)
    (site / "data").mkdir(parents=True, exist_ok=True)
    add_vectors(ctx, data, log)
    add_graph(ctx, data, log)
    base = ctx.cfg["project"].get("url", "") if public else ""
    data["meta"]["feeds"] = feeds.write(site, data, base)
    url = (ctx.cfg["project"].get("url") or "").rstrip("/")
    agents.write(site, data, base.rstrip("/") + "/" if base else "", url + "/" if url else "")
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
