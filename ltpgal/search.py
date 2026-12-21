"""Command-line search over the built gallery."""
from __future__ import annotations

import json

from .text import norm


def load(ctx) -> dict | None:
    path = ctx.paths.site / "data" / "gallery.json"
    if not path.exists():
        print("No gallery yet: run 'ltpgal build'.")
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def prompt(ctx, ids: list[str], template: str = "") -> int:
    from .prompt import make
    data = load(ctx)
    if data is None:
        return 1
    by_id = {f["id"]: f for f in data["figures"]}
    missing = [i for i in ids if i not in by_id]
    if missing:
        print("Unknown figure id: " + ", ".join(missing))
        return 1
    print(make(data, [by_id[i] for i in ids], template))
    return 0


def run(ctx, query: list[str], *, kind: str = "", topic: str = "", method: str = "", compare: bool = False,
        limit: int = 10, as_json: bool = False, as_prompt: bool = False) -> int:
    data = load(ctx)
    if data is None:
        return 1
    papers, terms = data["papers"], norm(" ".join(query)).split()
    hits = []
    for f in data["figures"]:
        p = papers[f["paper"]]
        if (kind and f["type"] != kind) or (topic and topic not in p["topics"]) \
                or (method and method not in p["methods"] + f["compares"]) \
                or (compare and "comparison" not in f["tags"]):
            continue
        cap, title = norm(f["caption"]), norm(p["title"])
        hay = " ".join([cap, title, *f["tags"], *f["quantities"], *p["topics"], *p["methods"]])
        if all(t in hay for t in terms):
            hits.append((sum(3 for t in terms if t in cap) + sum(t in title for t in terms) + p["score"] / 10, f, p))
    hits.sort(key=lambda h: -h[0])
    hits = hits[:limit]
    if as_prompt and hits:
        from .prompt import make
        print(make(data, [f for _, f, _ in hits]))
        return 0
    if as_json:
        print(json.dumps([dict(f, paper=p) for _, f, p in hits], ensure_ascii=False, indent=1))
        return 0
    for _, f, p in hits:
        authors = p["authors"][0].split()[-1] + (" et al." if len(p["authors"]) > 1 else "") if p["authors"] else ""
        print("%s  [%s]  %s, %s %s  (%s)" % (f["label"], f["type"], authors, p["venue"] or "arXiv", p["year"], f["id"]))
        print("  " + p["title"])
        print("  " + (f["caption"][:220] + ("..." if len(f["caption"]) > 220 else "")))
        print("  " + (f.get("anchor") or ""))
        print()
    print("%d result(s)" % len(hits))
    return 0
