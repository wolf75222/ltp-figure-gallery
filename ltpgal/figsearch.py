#!/usr/bin/env python3
"""Search a figure gallery from the command line: for coding agents and scripts. Python 3.8+, no dependency.

    python3 figsearch.py "ion velocity distribution sheath" --type vdf --top 8
    python3 figsearch.py --like W4414798119-f3
    python3 figsearch.py --conventions --type map-2d
    python3 figsearch.py --types

The gallery is read from the site this script came from (downloaded once a day, then cached),
or from --gallery URL_OR_PATH.
"""
import argparse
import json
import os
import re
import sys
import time
import unicodedata
import urllib.request
from collections import Counter

SITE = "https://wolf75222.github.io/ltp-figure-gallery/"  # set when the site is built
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "figsearch")


def fold(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("œ", "oe").replace("æ", "ae").lower()


GREEK = dict(zip("alpha beta gamma delta epsilon varepsilon zeta eta theta kappa lambda mu nu xi pi rho sigma tau phi varphi "
                 "chi psi omega Gamma Delta Theta Lambda Sigma Phi Psi Omega times pm leq geq approx sim infty partial nabla".split(),
                 "αβγδϵεζηθκλμνξπρστϕφχψωΓΔΘΛΣΦΨΩ×±≤≥≈∼∞∂∇"))


def plain(s):
    """Readable text from a caption with TeX: Greek letters and symbols kept, other commands dropped."""
    def math(m):
        t = re.sub(r"\\([A-Za-z]+) ?", lambda c: GREEK.get(c.group(1), ""), m.group(1))
        return re.sub(r"[{}^_]", "", t)
    return " ".join(re.sub(r"\$([^$]{1,400})\$", math, s or "").split())


def load(source):
    if not source.startswith("http"):
        with open(source, encoding="utf-8") as f:
            return json.load(f)
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, re.sub(r"[^A-Za-z0-9]+", "_", source)[-120:] + ".json")
    if not os.path.exists(path) or time.time() - os.path.getmtime(path) > 86400:
        req = urllib.request.Request(source, headers={"User-Agent": "figsearch"})
        with urllib.request.urlopen(req, timeout=120) as r, open(path + ".tmp", "wb") as out:
            out.write(r.read())
        os.replace(path + ".tmp", path)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class Gallery:
    def __init__(self, data, base):
        self.base, self.data = base, data
        self.tx, self.papers, self.figs = data["taxonomy"], data["papers"], data["figures"]
        self.syn = data["meta"].get("synonyms", {})
        for f in self.figs:
            p = self.papers[f["paper"]]
            f["_cap"] = fold(plain(f["caption"]))
            f["_title"] = fold(p["title"])
            f["_abs"] = fold(p.get("abstract", ""))
            f["_tags"] = fold(" ".join([f["type"]] + f.get("tags", []) + f.get("quantities", []) + p.get("topics", [])
                                        + p.get("methods", []) + p.get("gases", [])))

    def label(self, group, key):
        return self.tx.get(group, {}).get(key, {}).get("label", key)

    def match(self, f, a):
        """Values of a facet for a figure: type, topic, method, gas, colormap, palette."""
        p = self.papers[f["paper"]]
        return {"type": [f["type"]] + f.get("tags", []), "topic": p.get("topics", []), "method": p.get("methods", []),
                "gas": p.get("gases", []), "colormap": [f.get("colormap") or ""], "palette": [f.get("cycle") or ""]}[a]

    def search(self, query, filters, years):
        terms = [[t] + self.syn.get(t, []) for t in re.findall(r'"[^"]+"|\S+', fold(query))]
        terms = [[a.strip('"') for a in alts] for alts in terms]
        out = []
        for f in self.figs:
            if any(v and not any(fold(v) == fold(x) or fold(x).startswith(fold(v)) for x in self.match(f, k)) for k, v in filters.items()):
                continue
            year = self.papers[f["paper"]].get("year") or 0
            if years and not years[0] <= year <= years[1]:
                continue
            score = 0.0
            for alts in terms:
                s = max([2.0 * (a in f["_cap"]) + 1.0 * (a in f["_title"]) + 1.0 * (a in f["_tags"]) + 0.5 * (a in f["_abs"])
                         for a in alts] or [0])
                if not s:
                    break
                score += s
            else:
                out.append((score + min(self.papers[f["paper"]].get("citations", 0), 500) / 5000, f))
        out.sort(key=lambda x: -x[0])
        return [f for _, f in out]

    def like(self, fid):
        figs = {f["id"]: f for f in self.figs}
        f = figs.get(fid)
        if not f:
            sys.exit("no figure %s" % fid)
        seen, out = {fid}, []
        for i in f.get("sim", []) + f.get("rel", []):
            g = self.figs[i]
            if g["id"] not in seen:
                seen.add(g["id"])
                out.append(g)
        return out

    def record(self, f):
        p = self.papers[f["paper"]]
        local = f.get("full") or f.get("thumb")
        return {k: v for k, v in {
            "id": f["id"], "type": self.label("plots", f["type"]), "label": f["label"],
            "caption": plain(f["caption"])[:300], "image": self.base + local if local else (f.get("images") or [""])[0],
            "source": f.get("anchor") or ("https://doi.org/" + p["doi"] if p.get("doi") else ""),
            "page": self.base + "#fig=" + f["id"],
            "paper": "%s (%s, %s)" % (p["title"], ", ".join(a.split()[-1] for a in p["authors"][:2]) + (" et al." if len(p["authors"]) > 2 else ""), p.get("year")),
            "colors": f.get("palette"), "colormap": f.get("colormap"), "palette": f.get("cycle"),
            "license": p.get("license"),
        }.items() if v}

    def conventions(self, figs):
        n = max(len(figs), 1)
        maps = Counter(f["colormap"] for f in figs if f.get("colormap"))
        pals = Counter(f["cycle"] for f in figs if f.get("cycle"))
        share = lambda c: ["%s %d%%" % (k, round(100 * v / n)) for k, v in c.most_common(5)]
        return {"figures": len(figs), "colormaps": share(maps), "palettes": share(pals),
                "frequent_colours": frequent_colours(figs)}


def frequent_colours(figs, count=8):
    """Most used series colours; near duplicates (antialiasing, compression) count as one."""
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    counts = Counter(c for f in figs for c in f.get("palette", [])[:4])
    chosen = []
    for c, _ in counts.most_common():
        if all(sum((x - y) ** 2 for x, y in zip(rgb(c), rgb(d))) > 48 ** 2 for d in chosen):
            chosen.append(c)
        if len(chosen) == count:
            break
    return chosen


def main(argv=None):
    ap = argparse.ArgumentParser(description="Search the figures of a gallery (keywords, synonyms and abstracts included).")
    ap.add_argument("query", nargs="?", default="", help='words or "exact phrases"; acronyms expand (HyQMOM, IVDF, PIC...)')
    for name in ("type", "topic", "method", "gas", "colormap", "palette"):
        ap.add_argument("--" + name, help="keep figures with this %s (id or prefix)" % name)
    ap.add_argument("--years", help="e.g. 2015-2026")
    ap.add_argument("--like", metavar="ID", help="figures that look like this one or are about the same thing")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--conventions", action="store_true", help="colormaps, palettes and colours most used in the results")
    ap.add_argument("--types", action="store_true", help="list figure types, topics and methods")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--gallery", default=SITE + "data/gallery.json", help="URL or path of gallery.json")
    a = ap.parse_args(argv)
    base = a.gallery.rsplit("data/gallery.json", 1)[0] if a.gallery.startswith("http") else ""
    g = Gallery(load(a.gallery), base)
    if a.types:
        groups = (("type", "plots", lambda f: [f["type"]]), ("topic", "topics", lambda f: g.match(f, "topic")),
                  ("method", "methods", lambda f: g.match(f, "method")), ("gas", "gases", lambda f: g.match(f, "gas")))
        for name, group, get in groups:
            counts = Counter(k for f in g.figs for k in get(f))
            print("%s: %s" % (name, ", ".join("%s (%s, %d)" % (k, g.label(group, k), n) for k, n in counts.most_common())))
        return
    years = tuple(int(y) for y in a.years.split("-")) if a.years else None
    if years and len(years) == 1:
        years = (years[0], years[0])
    filters = {k: getattr(a, k) for k in ("type", "topic", "method", "gas", "colormap", "palette") if getattr(a, k)}
    figs = g.like(a.like) if a.like else g.search(a.query, filters, years)
    if a.conventions:
        out = g.conventions(figs)
    else:
        out = [g.record(f) for f in figs[: a.top]]
    if a.json or a.conventions:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    print("%d figures%s" % (len(figs), ", first %d:" % min(a.top, len(figs)) if figs else ""))
    for r in out:
        print("\n- %s · %s · %s" % (r["id"], r["type"], r["paper"]))
        print("  %s" % r.get("caption", ""))
        print("  image: %s" % r.get("image", ""))
        print("  source: %s" % r.get("source", ""))
        extra = ", ".join(x for x in (r.get("colormap"), r.get("palette"), " ".join(r.get("colors", [])[:4])) if x)
        if extra:
            print("  colours: %s" % extra)


if __name__ == "__main__":
    main()
