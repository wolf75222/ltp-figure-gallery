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


_GREEK = {name: chr(code) for name, code in (
    ("alpha", 945), ("beta", 946), ("gamma", 947), ("delta", 948), ("epsilon", 1013), ("varepsilon", 949),
    ("zeta", 950), ("eta", 951), ("theta", 952), ("kappa", 954), ("lambda", 955), ("mu", 956), ("nu", 957),
    ("xi", 958), ("pi", 960), ("rho", 961), ("sigma", 963), ("tau", 964), ("phi", 981), ("varphi", 966),
    ("chi", 967), ("psi", 968), ("omega", 969), ("Gamma", 915), ("Delta", 916), ("Theta", 920), ("Lambda", 923),
    ("Sigma", 931), ("Phi", 934), ("Psi", 936), ("Omega", 937), ("SIUnitSymbolMicro", 181), ("times", 215),
    ("pm", 177), ("leq", 8804), ("geq", 8805), ("approx", 8776), ("sim", 8764), ("infty", 8734),
    ("partial", 8706), ("nabla", 8711), ("parallel", 8741), ("perp", 8869), ("cdot", 183))}


def tex_to_text(s: str) -> str:
    """Readable plain text from captions with inline TeX ($n_{e}$ -> n_e, \\mu -> μ)."""
    def math(m: re.Match) -> str:
        t = m.group(1)
        t = re.sub(r"\\(?:mathrm|text|textrm|mathbf|mathit|mathsf|operatorname|boldsymbol|bm)\s*", "", t)
        t = re.sub(r"\\([A-Za-z]+) ?", lambda c: _GREEK.get(c.group(1), "" if c.group(1) in ("left", "right") else c.group(1)), t)
        t = re.sub(r"\\[,;:! ]", " ", t)
        t = re.sub(r"([_^])\{([^{}]*)\}", lambda c: c.group(1) + (c.group(2) if len(c.group(2)) == 1 else "(" + c.group(2) + ")"), t)
        return " ".join(t.replace("{", "").replace("}", "").split())
    text = " ".join(re.sub(r"\$([^$]{1,400})\$", math, s or "").split())
    return re.sub(r"([(\[])\s+", r"\1", re.sub(r"\s+([,.;:)\]])", r"\1", text))
