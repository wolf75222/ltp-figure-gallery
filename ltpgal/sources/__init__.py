"""Figure sources, tried in the order set by [sources].order in gallery.toml.

Each source is a function (ctx, paper) -> Found. A source that does not apply to a paper
returns Found(name, "skip").
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Found:
    source: str
    status: str                 # ok | skip | none | blocked | not-pdf | no-figures | no-token | error
    figures: list[dict] = field(default_factory=list)
    url: str = ""


def registry() -> dict:
    from . import arxiv, library, openaccess, tdm
    return {
        "arxiv-html": arxiv.html,
        "arxiv-pdf": arxiv.pdf,
        "library": library.find,
        "open-access": openaccess.find,
        "tdm": tdm.find,
    }
