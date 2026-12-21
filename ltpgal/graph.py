"""Citations between gallery papers, their layout and their communities.

References come from OpenAlex (referenced_works) and, for papers it does not answer, from
Crossref deposits. Only links between papers of the gallery are kept.
"""
from __future__ import annotations

import urllib.parse
from collections import Counter

import numpy as np

from . import store

OPENALEX = "https://api.openalex.org/works"
CROSSREF = "https://api.crossref.org/works/"


def run(ctx, log=print) -> dict[str, list[str]]:
    papers = store.load_papers(ctx.paths.papers)
    by_w = {p["id"]: p["id"] for p in papers if p["id"].startswith("W")}
    by_doi = {p["doi"]: p["id"] for p in papers if p.get("doi")}
    cites: dict[str, list[str]] = {}

    ws = list(by_w)
    for i in range(0, len(ws), 50):
        url = OPENALEX + "?" + urllib.parse.urlencode(
            {"filter": "openalex:" + "|".join(ws[i:i + 50]), "select": "id,referenced_works", "per-page": "50"})
        r = ctx.http.get(url, "openalex-refs", max_age_days=30)
        if not r.ok:
            continue
        for w in r.json()["results"]:
            refs = [x.rsplit("/", 1)[-1] for x in w.get("referenced_works") or []]
            cites[w["id"].rsplit("/", 1)[-1]] = sorted({by_w[x] for x in refs if x in by_w})

    missing = [p for p in papers if p["id"] not in cites and p.get("doi")]
    for p in missing:
        r = ctx.http.get(CROSSREF + urllib.parse.quote(p["doi"]), "crossref", max_age_days=90)
        if r.ok:
            refs = [(x.get("DOI") or "").lower() for x in r.json()["message"].get("reference", [])]
            cites[p["id"]] = sorted({by_doi[d] for d in refs if d in by_doi and by_doi[d] != p["id"]})

    store.write(ctx.paths.data / "citations.json", {"updated": store.now(), "cites": cites})
    links = sum(len(v) for v in cites.values())
    log("  references for %d of %d papers, %d links inside the gallery" % (len(cites), len(papers), links))
    return cites


def layout(n: int, edges: list[tuple[int, int]], iterations: int = 400, seed: int = 7) -> np.ndarray:
    """Fruchterman-Reingold layout scaled to [0, 1]^2 (deterministic)."""
    if n == 0:
        return np.zeros((0, 2))
    rng = np.random.default_rng(seed)
    pos = rng.random((n, 2))
    k = 1.0 / np.sqrt(n)
    e = np.array(edges, dtype=int).reshape(-1, 2)
    t = 0.1
    for _ in range(iterations):
        delta = pos[:, None, :] - pos[None, :, :]
        dist = np.maximum(np.linalg.norm(delta, axis=2), 1e-3)
        disp = (delta * (k * k / dist ** 2)[:, :, None]).sum(1)
        if len(e):
            d = pos[e[:, 0]] - pos[e[:, 1]]
            dl = np.maximum(np.linalg.norm(d, axis=1), 1e-3)
            f = d * (dl / k)[:, None]
            np.add.at(disp, e[:, 0], -f)
            np.add.at(disp, e[:, 1], f)
        disp += (0.5 - pos) * 0.05 * n * k  # gentle gravity keeps components together
        length = np.maximum(np.linalg.norm(disp, axis=1), 1e-9)
        pos += disp / length[:, None] * np.minimum(length, t)[:, None]
        t *= 0.99
    pos -= pos.min(0)
    return pos / max(pos.max(), 1e-9)


def communities(n: int, edges: list[tuple[int, int]], rounds: int = 20) -> list[int]:
    """Label propagation on the undirected graph (deterministic); isolated nodes get -1."""
    nb: list[list[int]] = [[] for _ in range(n)]
    for a, b in edges:
        nb[a].append(b)
        nb[b].append(a)
    label = list(range(n))
    for _ in range(rounds):
        changed = False
        for i in range(n):
            if not nb[i]:
                continue
            best = max(Counter(label[j] for j in nb[i]).items(), key=lambda kv: (kv[1], -kv[0]))[0]
            if best != label[i]:
                label[i], changed = best, True
        if not changed:
            break
    ids = {}
    return [-1 if not nb[i] else ids.setdefault(label[i], len(ids)) for i in range(n)]
