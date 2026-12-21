"""Text normalisation and rule matching shared by discovery and classification.

Rules are plain phrases. Matching ignores case and punctuation ("PIC/MCC" == "pic mcc"),
accepts a trailing plural "s", and treats a trailing "*" as a prefix ("realizab*").
"""
from __future__ import annotations

import html
import re
from functools import lru_cache

_NON_WORD = re.compile(r"[^a-z0-9+]+")
_TAGS = re.compile(r"<[^>]+>")


def clean(text: str | None) -> str:
    """Strip markup and collapse whitespace."""
    return " ".join(_TAGS.sub("", html.unescape(text or "")).split())


def norm(text: str | None) -> str:
    text = (text or "").lower().replace("×", " x ")
    return " ".join(_NON_WORD.sub(" ", text).split())


@lru_cache(maxsize=None)
def rule(term: str) -> re.Pattern:
    prefix = term.endswith("*")
    body = re.escape(norm(term.rstrip("*")))
    return re.compile(r"(?<![a-z0-9])" + body + ("" if prefix else r"s?(?![a-z0-9])"))


def hits(terms, ntext: str) -> list[str]:
    return [t for t in terms if rule(t).search(ntext)]


def first_hit(terms, ntext: str) -> int | None:
    found = [m.start() for m in (rule(t).search(ntext) for t in terms) if m]
    return min(found) if found else None


def matching(groups: dict, ntext: str, key: str = "patterns") -> list[str]:
    """Ids of the groups whose patterns occur in ntext, in config order."""
    return [gid for gid, g in groups.items() if hits(g.get(key, ()), ntext)]
