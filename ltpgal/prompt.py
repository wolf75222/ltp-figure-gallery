"""AI prompts for figures, filled from the [prompts] templates of gallery.toml (same as the site)."""
from __future__ import annotations

import re

from .build import is_open
from .text import tex_to_text


def authors_short(paper: dict) -> str:
    names = [a.split()[-1] for a in paper.get("authors", []) if a.split()]
    if not names:
        return ""
    if len(names) == 2 and not paper.get("more_authors"):
        return "%s & %s" % tuple(names)
    return names[0] + (" et al." if len(names) > 1 else "")


def image_url(meta: dict, fig: dict, paper: dict) -> str:
    """A URL an assistant can open: arXiv original, the public site's copy, or the source page."""
    if fig.get("images"):
        return fig["images"][0]
    local = fig.get("full") or fig.get("thumb")
    if meta.get("url") and local and is_open(paper):
        return meta["url"].rstrip("/") + "/" + local
    return fig.get("anchor", "")


def values(meta: dict, taxonomy: dict, fig: dict, paper: dict, **extra) -> dict:
    caption = tex_to_text(fig["caption"])
    palette = fig.get("palette") or []
    return {
        "image": image_url(meta, fig, paper),
        "source": fig.get("anchor") or ("https://doi.org/" + paper["doi"] if paper.get("doi") else ""),
        "label": fig["label"],
        "type": taxonomy["plots"].get(fig["type"], {}).get("label", fig["type"]).lower(),
        "caption": caption if len(caption) <= 400 else caption[:400] + "…",
        "title": paper["title"], "authors": authors_short(paper), "venue": paper.get("venue") or "arXiv",
        "year": paper.get("year", ""), "doi": paper.get("doi", ""),
        "colors": fig["colormap"] + " colormap" if fig.get("colormap") else (", ".join(palette) or "as in the image"),
        **extra,
    }


def fill(text: str, vals: dict) -> str:
    return re.sub(r"\{(\w+)\}", lambda m: str(vals.get(m.group(1), m.group(0))), text)


def make(data: dict, figs: list[dict], template: str = "") -> str:
    """Prompt for one figure, or the board prompt for several."""
    meta, tx, papers = data["meta"], data["taxonomy"], data["papers"]
    prompts = meta.get("prompts", {})
    if len(figs) == 1:
        key = template or next(k for k in prompts if k != "board")
        return fill(prompts[key]["text"], values(meta, tx, figs[0], papers[figs[0]["paper"]]))
    board = prompts["board"]
    head = fill(board["text"], {"count": len(figs)})
    lines = [fill(board["figure"], values(meta, tx, f, papers[f["paper"]], n=i)) for i, f in enumerate(figs, 1)]
    return head + "\n\n" + "\n".join(lines)
