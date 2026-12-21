"""Rule-based labels for papers and figures (rules come from gallery.toml)."""
from __future__ import annotations

from .catalogues.common import score
from .text import first_hit, hits, matching, norm


def compared_methods(methods: dict, ntext: str) -> list[str]:
    strong = {mid for mid, m in methods.items() if m.get("compare") and hits(m["patterns"], ntext)}
    weak = {mid for mid, m in methods.items()
            if m.get("compare") and mid not in strong and hits(m.get("weak", ()), ntext)
            and not set(m.get("weak_unless", ())) & strong}
    return [mid for mid in methods if mid in strong | weak]


def figure(cfg: dict, caption: str) -> dict:
    nt = norm(caption)
    kind, kind_pos, tags = "other", None, []
    for pid, plot in cfg["plots"].items():
        pos = first_hit(plot["patterns"], nt)
        if pos is None:
            continue
        tags.append(pid)
        if kind_pos is None or pos < kind_pos:
            kind, kind_pos = pid, pos
    tags += matching(cfg.get("tags", {}), nt)
    compares = compared_methods(cfg["methods"], nt)
    if len(compares) > 1 and "comparison" not in tags:
        tags.append("comparison")
    return {"type": kind, "tags": tags, "compares": compares,
            "quantities": matching(cfg.get("quantities", {}), nt)}


def paper(cfg: dict, title: str, abstract: str) -> dict:
    nt = norm(title + " " + abstract)
    _, topics = score(cfg["topics"], title, abstract)
    return {"topics": topics, "methods": matching(cfg["methods"], nt), "gases": matching(cfg["gases"], nt)}
