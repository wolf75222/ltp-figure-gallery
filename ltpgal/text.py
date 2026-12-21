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
    ("partial", 8706), ("nabla", 8711), ("parallel", 8741), ("perp", 8869), ("cdot", 183), ("ast", 8727),
    ("star", 8902), ("varrho", 1009), ("ll", 8810), ("gg", 8811), ("lesssim", 8818), ("gtrsim", 8819),
    ("equiv", 8801), ("bot", 8869), ("propto", 8733), ("neq", 8800), ("upgamma", 947), ("updelta", 948),
    ("upmu", 956), ("uppi", 960), ("textmu", 181), ("textdegree", 176))}
_FUNCS = {"ln", "log", "exp", "sin", "cos", "tan", "sinh", "cosh", "tanh", "max", "min", "sup", "inf", "lim",
          "det", "arg", "erf"}
_UNWRAP = r"mathrm|text|textrm|mathbf|mathit|mathsf|operatorname|boldsymbol|bm|mbox|textup|textmd|textsc|" \
          r"textnormal|mathscr|mathfrak|EuFrak|emph|smash(?:\[\w\])?|ce"


def _drop_argument(t: str, names) -> str:
    """Remove commands and their braced argument, nested braces included."""
    for name in names:
        while (i := t.find("\\" + name)) >= 0:
            j = t.find("{", i)
            if j < 0:
                t = t[:i] + t[i + len(name) + 1:]
                continue
            depth, k = 0, j
            for k in range(j, len(t)):
                depth += {"{": 1, "}": -1}.get(t[k], 0)
                if depth == 0:
                    break
            t = t[:i] + t[k + 1:]
    return t


def _command(name: str) -> str:
    if name in _GREEK:
        return _GREEK[name]
    return name if name in _FUNCS else ""  # unknown commands print nothing rather than their name


def tex_to_text(s: str) -> str:
    """Readable plain text from captions with inline TeX ($n_{e}$ -> n_e, \\mu -> μ)."""
    def math(m: re.Match) -> str:
        t = m.group(1)
        t = _drop_argument(t, ("vphantom", "hphantom", "phantom"))
        t = re.sub(r"\\textsubscript\s*\{([^{}]*)\}", r"_{\1}", t)
        t = re.sub(r"\\textsuperscript\s*\{([^{}]*)\}", r"^{\1}", t)
        t = re.sub(r"\\(?:penalty|hskip|kern|hspace)\s*-?[\d.]*\s*(?:pt|em|ex|mm|mu)?", " ", t)
        t = re.sub(r"\\(?:" + _UNWRAP + r")\s*", "", t)
        t = re.sub(r"\\([A-Za-z]+) ?", lambda c: _command(c.group(1)), t)
        t = re.sub(r"\\[,;:! ]", " ", t)
        t = re.sub(r"([_^])\{([^{}]*)\}", lambda c: c.group(1) + (c.group(2) if len(c.group(2)) == 1 else "(" + c.group(2) + ")"), t)
        return " ".join(t.replace("{", "").replace("}", "").split())
    text = re.sub(r"\$([^$]{1,400})\$", math, s or "")
    text = re.sub(r"\\(?:text|textrm|mathrm|mbox|textit|textbf|emph|textup|ce)\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\ce(?=[A-Z(])", "", text)
    text = re.sub(r"\\[,;:! ]", " ", text)
    text = " ".join(re.sub(r"\\([A-Za-z]+) ?", lambda c: _command(c.group(1)), text).split())
    return re.sub(r"([(\[])\s+", r"\1", re.sub(r"\s+([,.;:)\]])", r"\1", text))


_WORD = re.compile(r"[^\W\d_]{3,}")
_LIGATURE = re.compile(r"(?:([^\W\d_]+) )?\b(ffi|ffl|fi|fl|ff) ([^\W\d_]+)")
_LIGATURE_END = re.compile(r"\b([^\W\d_]+(?:ffi|ffl|fi|fl|ff)) ([^\W\d_]+)")


def vocabulary(texts) -> set[str]:
    """Lower-case words of at least 3 letters found in the texts."""
    return {w.lower() for t in texts for w in _WORD.findall(t or "")}


def mend_ligatures(text: str, vocab: set[str]) -> str:
    """Undo ligature glyphs that PDF extraction left with spaces around them: 'pro fi les' -> 'profiles',
    'magnetic fi eld' -> 'magnetic field'. A join is kept only when it gives a word found intact in vocab."""
    def fix(m: re.Match) -> str:
        left, lig, right = m.group(1) or "", m.group(2), m.group(3)
        if left and (left + lig + right).lower() in vocab:
            return left + lig + right
        if (lig + right).lower() in vocab:
            return (left + " " if left else "") + lig + right
        return m.group(0)

    def fix_end(m: re.Match) -> str:  # 'backfl ow' -> 'backflow', but 'off set' stays
        a, b = m.group(1), m.group(2)
        return a + b if (a + b).lower() in vocab and b.lower() not in vocab else m.group(0)
    return _LIGATURE_END.sub(fix_end, _LIGATURE.sub(fix, text))


_SPACED = ((re.compile(r"([(\[])\s+"), r"\1"), (re.compile(r"\s+([)\]])"), r"\1"),
           (re.compile(r"(?<=[^\W_]|[)\]])\s+([,;])(?=\s|$)"), r"\1"),
           (re.compile(r"(?<=[^\W\d_]|[)\]])\s+\.(?=\s|$)"), "."))


def tidy_spacing(text: str) -> str:
    """Spaces PDF extraction puts inside brackets and before punctuation: '( a ) field ,' -> '(a) field,'."""
    for pattern, repl in _SPACED:
        text = pattern.sub(repl, text)
    return text
