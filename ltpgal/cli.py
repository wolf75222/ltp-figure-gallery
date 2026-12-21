"""ltpgal: build a searchable gallery of figures from low-temperature plasma papers."""
from __future__ import annotations

import argparse
import functools
import http.server
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from . import config, store
from .net import Http


@dataclass
class Context:
    paths: config.Paths
    cfg: dict
    http: Http
    library: dict


def context() -> Context:
    root = config.find_root()
    cfg = config.load(root)
    paths = config.Paths(root)
    http = Http(paths.cache, cfg.get("http", {}).get("interval", {}), config.auth_headers(cfg))
    return Context(paths, cfg, http, store.read(paths.library, {"pdfs": {}})["pdfs"])


def log(*parts) -> None:
    print(*parts, file=sys.stderr, flush=True)


def step(name: str) -> None:
    log("\n" + name)


# --------------------------------------------------------------------------- commands

def cmd_discover(ctx, a):
    from . import discover
    step("discover")
    papers = discover.run(ctx, refresh=a.refresh, max_papers=a.max, log=log)
    log("  %d papers, %d on arXiv, %d with an open-access PDF" % (
        len(papers), sum(bool(p["arxiv"]) for p in papers), sum(bool(p["oa"]) for p in papers)))


def cmd_harvest(ctx, a):
    from . import harvest
    step("harvest")
    harvest.run(ctx, limit=a.limit, retry=a.retry, reparse=a.reparse, only=a.only.split(",") if a.only else None,
                workers=a.workers, log=log)


def cmd_media(ctx, a):
    from . import media
    step("media")
    if a.colours:
        media.recolour(ctx, workers=a.workers, log=log)
    elif a.trim:
        media.retrim(ctx, workers=a.workers, log=log)
    else:
        media.run(ctx, limit=a.limit, force=a.force, public=a.public, workers=a.workers, log=log)


def cmd_embed(ctx, a):
    from . import embed
    step("embed")
    embed.run(ctx, public=a.public, log=log)


def cmd_graph(ctx, a):
    from . import graph
    step("graph")
    graph.run(ctx, log=log)


def cmd_build(ctx, a):
    from . import build
    step("build")
    build.run(ctx, public=a.public, log=log)


def cmd_update(ctx, a):
    a.refresh = a.retry = a.reparse = a.force = False
    a.only, a.max, a.limit = "", 0, 0
    for cmd in (cmd_discover, cmd_harvest, cmd_media, cmd_embed, cmd_graph, cmd_build):
        try:
            cmd(ctx, a)
        except SystemExit as err:  # optional steps (embeddings without the ml extra) are skipped
            log("  skipped: %s" % err)


def cmd_import(ctx, a):
    from .catalogues import openalex
    from .sources import library
    step("import")
    pdfs = library.index(ctx, [Path(d) for d in a.folders], log=log)
    if a.add:
        papers = store.load_papers(ctx.paths.papers)
        known = {p["doi"] for p in papers} | {"10.48550/arxiv." + p["arxiv"].lower() for p in papers if p["arxiv"]}
        new = openalex.fetch_dois(ctx, [d for d in pdfs if d not in known])
        store.write(ctx.paths.papers, {**store.read(ctx.paths.papers, {}), "papers": papers + new})
        log("  %d papers added from the library" % len(new))


def cmd_search(ctx, a):
    from . import search
    return search.run(ctx, a.query, kind=a.type, topic=a.topic, method=a.method, compare=a.compare,
                      limit=a.limit, as_json=a.json, as_prompt=a.prompt)


def cmd_prompt(ctx, a):
    from . import search
    return search.prompt(ctx, a.ids, a.template)


def cmd_status(ctx, a):
    papers = store.load_papers(ctx.paths.papers)
    db = store.load_figures(ctx.paths.figures)
    st = db["papers"]
    with_figs = [p for p in papers if st.get(p["id"], {}).get("n")]
    by_source = Counter(st[p["id"]]["source"] for p in with_figs)
    reasons = Counter()
    for p in papers:
        s = st.get(p["id"])
        if s is None:
            reasons["not processed yet"] += 1
        elif not s.get("n"):
            reasons[", ".join(s["tried"]) or "closed access, no arXiv"] += 1
    rows = [("papers", len(papers)), ("with figures", len(with_figs))]
    rows += [("  " + k, v) for k, v in by_source.most_common()]
    rows += [("figures", sum(st[p["id"]]["n"] for p in with_figs)), ("without figures", len(papers) - len(with_figs))]
    rows += [("  " + k, v) for k, v in reasons.most_common(8)]
    width = max(len(r[0]) for r in rows)
    for k, v in rows:
        print("%-*s  %5d" % (width, k, v))


def cmd_serve(ctx, a):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ctx.paths.site))
    with http.server.ThreadingHTTPServer(("127.0.0.1", a.port), handler) as srv:
        log("Serving %s on http://127.0.0.1:%d" % (ctx.paths.site, a.port))
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass


# --------------------------------------------------------------------------- parser

def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="ltpgal", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True, metavar="command")

    def add(name, fn, help_):
        p = sub.add_parser(name, help=help_, description=help_)
        p.set_defaults(fn=fn)
        return p

    p = add("discover", cmd_discover, "find relevant papers on OpenAlex")
    p.add_argument("--refresh", action="store_true", help="ignore cached search results")
    p.add_argument("--max", type=int, default=0, help="keep at most N papers")
    p = add("harvest", cmd_harvest, "collect figures and captions")
    p.add_argument("--limit", type=int, default=0, help="process at most N papers")
    p.add_argument("--retry", action="store_true", help="process papers again, even those already done")
    p.add_argument("--reparse", action="store_true", help="re-extract figures from cached pages and PDFs")
    p.add_argument("--only", default="", help="comma-separated sources, e.g. open-access,tdm")
    p.add_argument("--workers", type=int, default=6)
    p = add("media", cmd_media, "make thumbnails and analyse colours")
    p.add_argument("--limit", type=int, default=0, help="process at most N papers")
    p.add_argument("--force", action="store_true", help="redo existing thumbnails")
    p.add_argument("--public", action="store_true", help="only papers under an open licence")
    p.add_argument("--colours", action="store_true", help="only analyse colours again, from the saved images")
    p.add_argument("--trim", action="store_true", help="only clean the edges of the saved images (frame lines, margins)")
    p.add_argument("--workers", type=int, default=4)
    p = add("embed", cmd_embed, "compute text and image vectors (needs: uv sync --extra ml)")
    p.add_argument("--public", action="store_true", help="only papers under an open licence")
    add("graph", cmd_graph, "fetch citations between gallery papers")
    p = add("build", cmd_build, "write the static site to site/")
    p.add_argument("--public", action="store_true", help="only papers under an open licence")
    p = add("update", cmd_update, "discover, harvest, media, embed, graph and build")
    p.add_argument("--public", action="store_true")
    p.add_argument("--workers", type=int, default=6)
    p = add("import", cmd_import, "index PDFs you own (e.g. Zotero storage) by DOI")
    p.add_argument("folders", nargs="+")
    p.add_argument("--add", action="store_true", help="also add their papers to the gallery")
    p = add("search", cmd_search, "search figures from the command line")
    p.add_argument("query", nargs="*")
    p.add_argument("--type", default="", help="figure type, e.g. vdf, profiles")
    p.add_argument("--topic", default="")
    p.add_argument("--method", default="")
    p.add_argument("--compare", action="store_true", help="figures comparing methods only")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.add_argument("--prompt", action="store_true", help="print an AI prompt for the results")
    p = add("prompt", cmd_prompt, "print the AI prompt for figures (several ids: comparison prompt)")
    p.add_argument("ids", nargs="+", help="figure ids, as shown by search")
    p.add_argument("--template", default="", help="prompt template from gallery.toml, e.g. recreate")
    add("status", cmd_status, "coverage summary")
    p = add("serve", cmd_serve, "serve site/ on localhost")
    p.add_argument("--port", type=int, default=8000)
    return ap


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    return args.fn(context(), args) or 0
