"""Local thumbnails (WebP), full-size crops for PDF figures, and colour analysis."""
from __future__ import annotations

import io
from concurrent.futures import ThreadPoolExecutor
from . import colours, store, trim

GAP = 8
VERSION = 3          # bump to regenerate every thumbnail


def _is_svg(url: str) -> bool:
    return url.lower().split("?")[0].endswith(".svg")


def _open(data: bytes):
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    im.load()
    return im


def _rgb(im):
    from PIL import Image
    if im.mode in ("RGBA", "LA", "P", "PA"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    return im.convert("RGB")


def _hstack(panels: list):
    from PIL import Image
    if len(panels) == 1:
        return panels[0]
    h = min(600, min(p.height for p in panels))
    panels = [p.resize((max(1, round(p.width * h / p.height)), h)) for p in panels]
    out = Image.new("RGB", (sum(p.width for p in panels) + GAP * (len(panels) - 1), h), "white")
    x = 0
    for p in panels:
        out.paste(p, (x, 0))
        x += p.width + GAP
    return out


def _fit(im, width: int):
    im = im.copy()
    im.thumbnail((width, int(width * 1.25)))
    return im


# --------------------------------------------------------------------------- colour analysis

# --------------------------------------------------------------------------- per paper

def _pdf_bytes(ctx, url: str) -> bytes | None:
    if url.startswith("library:"):
        from .sources.library import resolve
        p = resolve(ctx, url)
        return p.read_bytes() if p else None
    r = ctx.http.cached(url, "pdf") or ctx.http.get(url, "pdf")
    return r.body if r.is_pdf else None


def _arxiv_crops(ctx, arxiv_id: str):
    """(pymupdf document, {printed figure number: (page, bbox)}) from the arXiv PDF, or (None, {})."""
    import pymupdf
    from .sources.pdf import extract
    data = _pdf_bytes(ctx, "https://arxiv.org/pdf/" + arxiv_id)
    if not data:
        return None, {}
    return pymupdf.open(stream=data, filetype="pdf"), {f["num"]: (f["page"], f["bbox"]) for f in extract(data)}


def _crop(doc, page: int, bbox, dpi: int):
    import pymupdf
    from PIL import Image
    pix = doc[page].get_pixmap(clip=pymupdf.Rect(bbox), dpi=dpi, alpha=False)
    return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")


def _render_paper(ctx, figs: list[dict], luts: dict, arxiv_id: str = "") -> None:
    mcfg = ctx.cfg.get("media", {})
    fetch_remote = bool(mcfg.get("remote_images", False))
    use_pdf = bool(mcfg.get("arxiv_pdf", True)) and arxiv_id
    crops = None  # arXiv PDF figures, loaded on first need
    thumb_w, full_w = int(mcfg.get("thumb_width", 560)), int(mcfg.get("full_width", 1800))
    dpi, quality = int(mcfg.get("pdf_dpi", 200)), int(mcfg.get("quality", 80))
    out = ctx.paths.media
    out.mkdir(parents=True, exist_ok=True)
    doc = None
    try:
        for f in figs:
            full = None
            try:
                if "images" in f:
                    # SVG: browsers render arXiv SVGs faithfully, local rasterisers do not (CSS styles).
                    # Rasters: used from the cache, downloaded only if [media].remote_images is on.
                    panels = []
                    for url in f["images"][:2]:
                        if _is_svg(url):
                            break
                        r = ctx.http.get(url, "img") if fetch_remote else ctx.http.cached(url, "img")
                        if r is not None and r.ok:
                            panels.append(_rgb(_open(r.body)))
                    if not panels and use_pdf:
                        if crops is None:
                            crop_doc, crops = _arxiv_crops(ctx, arxiv_id)
                            doc = doc or crop_doc
                        hit = crops.get(f.get("printed", f["num"]))
                        if hit and doc is not None:
                            panels = [_crop(doc, hit[0], hit[1], dpi)]
                    if not panels:
                        f["media"] = {"remote": True, "v": VERSION}
                        continue
                    im = _hstack(panels)
                else:
                    if doc is None:
                        import pymupdf
                        data = _pdf_bytes(ctx, f["pdf"])
                        if data is None:
                            f["media"] = {"error": "pdf"}
                            continue
                        doc = pymupdf.open(stream=data, filetype="pdf")
                    im = _crop(doc, f["page"], f["bbox"], dpi)
                im, ok = trim.clean(im)
                if not ok:
                    f["media"] = {"error": "empty", "v": VERSION}
                    continue
                full = _fit(im, full_w)
            except Exception as err:
                f["media"] = {"error": type(err).__name__}
                continue
            thumb = _fit(im, thumb_w)
            thumb.save(out / (f["id"] + ".webp"), "WEBP", quality=quality, method=4)
            if full is not None:
                full.save(out / (f["id"] + ".full.webp"), "WEBP", quality=quality, method=4)
            f["media"] = {"thumb": "media/%s.webp" % f["id"], "full": "media/%s.full.webp" % f["id"] if full else None,
                          "w": thumb.width, "h": thumb.height, "v": VERSION, "trimmed": True, **colours.analyse(im, luts)}
    finally:
        if doc is not None:
            doc.close()


def _needs(ctx, f: dict, force: bool) -> bool:
    m = f.get("media")
    if force or not m or m.get("v") != VERSION:
        return True
    if m.get("remote"):
        return bool(ctx.cfg.get("media", {}).get("remote_images"))
    return "thumb" in m and not (ctx.paths.site / m["thumb"]).exists()


def retrim(ctx, *, workers: int = 4, log=print) -> None:
    """Clean the edges of the saved images (frame lines, page rules, white margins) without rendering again."""
    from PIL import Image
    db = store.load_figures(ctx.paths.figures)
    luts = colours.colormap_luts(ctx.cfg.get("colormaps", {}))
    mcfg = ctx.cfg.get("media", {})
    thumb_w, quality = int(mcfg.get("thumb_width", 560)), int(mcfg.get("quality", 80))
    todo = [f for f in db["figures"] if (f.get("media") or {}).get("full") and not f["media"].get("trimmed")]
    changed = dropped = 0

    def work(f: dict) -> None:
        nonlocal changed, dropped
        m = f["media"]
        path = ctx.paths.site / m["full"]
        if not path.exists():
            return
        with Image.open(path) as src:
            im = src.convert("RGB")
        out, ok = trim.clean(im)
        if not ok:
            f["media"] = {"error": "empty", "v": VERSION}
            dropped += 1
            return
        if out.size != im.size:
            out.save(path, "WEBP", quality=quality, method=4)
            thumb = _fit(out, thumb_w)
            thumb.save(ctx.paths.site / m["thumb"], "WEBP", quality=quality, method=4)
            m.update({"w": thumb.width, "h": thumb.height, **colours.analyse(out, luts)})
            changed += 1
        m["trimmed"] = True

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(work, todo))
    store.write(ctx.paths.figures, db)
    log("  %d of %d images cleaned at their edges, %d empty crops dropped" % (changed, len(todo), dropped))


def recolour(ctx, *, workers: int = 4, log=print) -> None:
    """Analyse colours again from the saved images, without fetching or rendering anything."""
    from PIL import Image
    db = store.load_figures(ctx.paths.figures)
    luts = colours.colormap_luts(ctx.cfg.get("colormaps", {}))
    todo = [f for f in db["figures"] if (f.get("media") or {}).get("thumb")]

    def work(f: dict) -> None:
        m = f["media"]
        path = ctx.paths.site / (m.get("full") or m["thumb"])
        if path.exists():
            with Image.open(path) as im:
                m.update(colours.analyse(im, luts))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(work, todo))
    store.write(ctx.paths.figures, db)
    log("  colours of %d figures" % len(todo))


def run(ctx, *, limit: int = 0, force: bool = False, public: bool = False, workers: int = 4, log=print) -> None:
    """Thumbnails for the figures of current papers (only openly licensed papers when public)."""
    from .build import is_open
    db = store.load_figures(ctx.paths.figures)
    arxiv = {p["id"]: p.get("arxiv", "") for p in store.load_papers(ctx.paths.papers) if not public or is_open(p)}
    current = set(arxiv)
    luts = colours.colormap_luts(ctx.cfg.get("colormaps", {}))
    groups: dict[str, list[dict]] = {}
    for f in db["figures"]:
        if f["paper"] in current and _needs(ctx, f, force):
            groups.setdefault(f["paper"], []).append(f)
    papers = list(groups)[: limit or None]
    log("  %d figures from %d papers" % (sum(len(groups[p]) for p in papers), len(papers)))
    done = 0

    def work(pid: str) -> None:
        nonlocal done
        _render_paper(ctx, groups[pid], luts, arxiv.get(pid, ""))
        done += 1
        if done % 10 == 0 or done == len(papers):
            log("  %d/%d papers" % (done, len(papers)))
            store.write(ctx.paths.figures, db)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(work, papers))
    store.write(ctx.paths.figures, db)
