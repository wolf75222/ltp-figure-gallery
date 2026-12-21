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


def components(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Connected component of each node, numbered by decreasing size."""
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        parent[find(a)] = find(b)
    roots = [find(i) for i in range(n)]
    size = Counter(roots)
    order = {r: k for k, (r, _) in enumerate(sorted(size.items(), key=lambda kv: (-kv[1], kv[0])))}
    return [order[r] for r in roots]


def layout(n: int, edges: list[tuple[int, int]], groups: list[int] | None = None, seed: int = 7) -> np.ndarray:
    """Positions in [0, 1]^2 (each axis), deterministic.

    With groups, each community is laid out on its own, then placed as an island next to the
    communities it cites most, so that communities never overlap.
    """
    if n == 0:
        return np.zeros((0, 2))
    if groups is None or len(set(groups)) < 2:
        return _normalise(_force_layout(n, edges, seed))
    g = list(groups)
    labels = sorted(set(g))
    members = {c: [i for i in range(n) if g[i] == c] for c in labels}
    local, radius = {}, {}
    for c, idx in members.items():
        at = {i: k for k, i in enumerate(idx)}
        sub = [(at[a], at[b]) for a, b in edges if a in at and b in at]
        p = _force_layout(len(idx), sub, seed) if len(idx) > 1 else np.zeros((1, 2))
        p -= p.mean(0)
        r = np.percentile(np.linalg.norm(p, axis=1), 90) if len(idx) > 1 else 1.0
        local[c] = p / max(r, 1e-9)
        radius[c] = np.sqrt(len(idx))
    links = Counter()
    for a, b in edges:
        if g[a] != g[b]:
            links[tuple(sorted((labels.index(g[a]), labels.index(g[b]))))] += 1
    centres = _place_islands(np.array([radius[c] for c in labels]), links, seed)
    pos = np.zeros((n, 2))
    for k, c in enumerate(labels):
        pos[members[c]] = centres[k] + local[c] * radius[c]
    return _normalise(pos)


def _normalise(pos: np.ndarray) -> np.ndarray:
    pos = pos - pos.min(0)
    return pos / np.maximum(pos.max(0), 1e-9)


def _force_layout(n: int, edges: list[tuple[int, int]], seed: int, iterations: int = 600) -> np.ndarray:
    """ForceAtlas2-style: LinLog attraction, degree-weighted repulsion, gravity."""
    rng = np.random.default_rng(seed)
    pos = rng.standard_normal((n, 2)) * 10
    e = np.array(edges, dtype=int).reshape(-1, 2)
    deg = np.bincount(e.ravel(), minlength=n).astype(float) + 1
    mass = deg[:, None] * deg[None, :]
    np.fill_diagonal(mass, 0)
    t = 1.0
    for _ in range(iterations):
        delta = pos[:, None, :] - pos[None, :, :]
        force = (delta * (mass / np.maximum((delta ** 2).sum(2), 1e-2))[:, :, None]).sum(1)
        if len(e):
            d = pos[e[:, 0]] - pos[e[:, 1]]
            dl = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
            f = d / dl[:, None] * (4 * np.log1p(dl) / deg[e[:, 0]])[:, None]
            np.add.at(force, e[:, 0], -f)
            np.add.at(force, e[:, 1], f)
        r = np.maximum(np.linalg.norm(pos, axis=1), 1e-9)
        force -= pos / r[:, None] * deg[:, None]
        mag = np.maximum(np.linalg.norm(force, axis=1), 1e-9)
        cap = 0.1 * t * np.sqrt((pos ** 2).sum(1).mean())
        pos += force / mag[:, None] * np.minimum(mag, cap)[:, None]
        t = max(t * 0.995, 0.02)
    return pos


def _place_islands(radius: np.ndarray, links: Counter, seed: int, iterations: int = 500) -> np.ndarray:
    """Centres for discs of the given radii: linked discs attract, no two discs overlap."""
    m = len(radius)
    rng = np.random.default_rng(seed)
    angle = np.linspace(0, 2 * np.pi, m, endpoint=False)
    pos = np.c_[np.cos(angle), np.sin(angle)] * radius.sum() / 2 + rng.standard_normal((m, 2)) * 0.1
    gap = 1.25  # space between islands, in units of radius
    for it in range(iterations):
        force = -pos * 0.02  # gravity
        for (a, b), w in links.items():
            d = pos[b] - pos[a]
            f = d * 0.01 * np.log1p(w)
            force[a] += f
            force[b] -= f
        pos += force
        for _ in range(4):  # resolve overlaps
            delta = pos[:, None, :] - pos[None, :, :]
            dist = np.maximum(np.linalg.norm(delta, axis=2), 1e-9)
            need = (radius[:, None] + radius[None, :]) * gap
            push = np.where(np.eye(m, dtype=bool), 0, np.maximum(need - dist, 0) / 2)
            pos += (delta / dist[:, :, None] * push[:, :, None]).sum(1)
    return pos


def communities(n: int, edges: list[tuple[int, int]], resolution: float = 1.0) -> list[int]:
    """Louvain modularity communities (deterministic); isolated nodes get -1."""
    adj: list[dict[int, float]] = [{} for _ in range(n)]
    for a, b in edges:
        if a != b:
            adj[a][b] = adj[a].get(b, 0) + 1
            adj[b][a] = adj[b].get(a, 0) + 1
    node_of = list(range(n))
    cur = adj
    while True:
        k = [sum(d.values()) for d in cur]
        m2 = sum(k)
        if not m2:
            break
        comm = list(range(len(cur)))
        tot = k[:]
        improved, moved = False, True
        while moved:
            moved = False
            for i in range(len(cur)):
                ci = comm[i]
                links: dict[int, float] = {}
                for j, wij in cur[i].items():
                    if j != i:
                        links[comm[j]] = links.get(comm[j], 0) + wij
                tot[ci] -= k[i]
                best, gain = ci, links.get(ci, 0) - resolution * tot[ci] * k[i] / m2
                for c in sorted(links):
                    gc = links[c] - resolution * tot[c] * k[i] / m2
                    if gc > gain + 1e-9:
                        best, gain = c, gc
                tot[best] += k[i]
                if best != ci:
                    comm[i], moved, improved = best, True, True
        if not improved:
            break
        ids: dict[int, int] = {}
        comm = [ids.setdefault(c, len(ids)) for c in comm]
        node_of = [comm[x] for x in node_of]
        merged: list[dict[int, float]] = [{} for _ in ids]
        for i, d in enumerate(cur):
            for j, wij in d.items():
                merged[comm[i]][comm[j]] = merged[comm[i]].get(comm[j], 0) + wij
        cur = merged
    out: dict[int, int] = {}
    return [-1 if not adj[i] else out.setdefault(node_of[i], len(out)) for i in range(n)]
