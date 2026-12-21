"""Physical parameters quoted in captions and abstracts, converted to SI.

"p = 10, 50 and 100 mTorr" -> pressure [1.33, 6.67, 13.3] Pa. Values outside a plausible
range for low-temperature plasmas are dropped.
"""
from __future__ import annotations

import re

from .text import tex_to_text

# unit -> (parameter, factor to SI). Case-sensitive: "mT" is a field, "G" is gauss.
UNITS = {
    "mTorr": ("pressure", 0.133322), "Torr": ("pressure", 133.322), "kPa": ("pressure", 1e3), "Pa": ("pressure", 1.0),
    "mbar": ("pressure", 100.0), "atm": ("pressure", 101325.0),
    "GHz": ("frequency", 1e9), "MHz": ("frequency", 1e6), "kHz": ("frequency", 1e3),
    "kV": ("voltage", 1e3), "V": ("voltage", 1.0),
    "mT": ("field", 1e-3), "T": ("field", 1.0), "kG": ("field", 0.1), "G": ("field", 1e-4), "Gauss": ("field", 1e-4),
    "kW": ("power", 1e3), "W": ("power", 1.0),
}
RANGES = {"pressure": (1e-3, 1e6), "frequency": (1e3, 3e11), "voltage": (0.1, 1e5), "field": (1e-5, 20.0),
          "power": (1e-3, 1e7)}
NAMES = {"pressure": ("Pressure", "Pa"), "frequency": ("Frequency", "Hz"), "voltage": ("Voltage", "V"),
         "field": ("Magnetic field", "T"), "power": ("Power", "W")}

_NUM = r"\d+(?:\.\d+)?"
_RX = re.compile(r"(?<![\w.])(%s(?:\s*(?:–|-|to|and|or|,)\s*%s)*)\s?(%s)(?![A-Za-z/])"
                 % (_NUM, _NUM, "|".join(sorted(UNITS, key=len, reverse=True))))


def extract(text: str) -> dict[str, list[float]]:
    out: dict[str, set[float]] = {}
    for m in _RX.finditer(tex_to_text(text)):
        name, factor = UNITS[m.group(2)]
        lo, hi = RANGES[name]
        for n in re.findall(_NUM, m.group(1)):
            v = float(n) * factor
            if lo <= v <= hi:
                out.setdefault(name, set()).add(float("%.4g" % v))
    return {k: sorted(v)[:8] for k, v in out.items()}


def merge(*dicts: dict) -> dict[str, list[float]]:
    out: dict[str, set[float]] = {}
    for d in dicts:
        for k, vals in d.items():
            out.setdefault(k, set()).update(vals)
    return {k: sorted(v)[:12] for k, v in out.items()}
