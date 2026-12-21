"""Project paths and the domain profile (gallery.toml)."""
from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Paths:
    root: Path

    @property
    def data(self) -> Path:
        return self.root / "data"

    @property
    def papers(self) -> Path:
        return self.data / "papers.json"

    @property
    def figures(self) -> Path:
        return self.data / "figures.json"

    @property
    def curation(self) -> Path:
        return self.data / "curation.json"

    @property
    def library(self) -> Path:
        return self.data / "library.json"

    @property
    def web(self) -> Path:
        return self.root / "web"

    @property
    def site(self) -> Path:
        return self.root / "site"

    @property
    def media(self) -> Path:
        return self.site / "media"

    @property
    def cache(self) -> Path:
        default = Path.home() / ".cache" / "ltp-figure-gallery"
        return Path(os.environ.get("LTPGAL_CACHE", default)).expanduser()


def find_root(start: Path | None = None) -> Path:
    """Closest directory holding gallery.toml (cwd first, then the package's parent)."""
    for base in (start or Path.cwd(), Path(__file__).resolve().parent.parent):
        for d in (base, *base.parents):
            if (d / "gallery.toml").exists():
                return d
    raise SystemExit("gallery.toml not found (run from the project directory)")


def load(root: Path) -> dict:
    with open(root / "gallery.toml", "rb") as fh:
        return tomllib.load(fh)


def auth_headers(cfg: dict) -> dict[str, dict[str, str]]:
    """Per-host auth headers for the [http.tokens] whose environment variable is set."""
    out = {}
    for host, t in cfg.get("http", {}).get("tokens", {}).items():
        value = os.environ.get(t["env"], "")
        if value:
            out[host] = {t["header"]: t.get("prefix", "") + value}
    return out
