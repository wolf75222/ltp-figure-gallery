"""Polite, cached HTTP client.

* one request at a time per host, spaced by a per-host interval (thread-safe);
* 200/404/410 answers are cached on disk (gzip), keyed by URL;
* retries with backoff on 429/5xx and network errors.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

USER_AGENT = "ltp-figure-gallery/0.2"
CACHED_STATUSES = (200, 404, 410)


@dataclass
class Response:
    status: int
    body: bytes
    url: str
    ctype: str = ""

    @property
    def ok(self) -> bool:
        return self.status == 200

    @property
    def text(self) -> str:
        return self.body.decode("utf-8", "replace")

    def json(self):
        return json.loads(self.body)

    @property
    def is_pdf(self) -> bool:
        return self.ok and self.body[:5] == b"%PDF-"


class Http:
    def __init__(self, cache_dir: Path, intervals: dict[str, float] | None = None,
                 headers: dict[str, dict[str, str]] | None = None):
        self.cache_dir = cache_dir
        self.intervals = {"default": 1.0, **(intervals or {})}
        self.host_headers = headers or {}
        self._next: dict[str, float] = {}
        self._locks: dict[str, threading.Lock] = {}
        self._guard = threading.Lock()
        self._dead: set[str] = set()   # hosts that did not answer during this run

    # -- politeness ----------------------------------------------------------
    def _wait_turn(self, host: str) -> None:
        with self._guard:
            lock = self._locks.setdefault(host, threading.Lock())
        with lock:
            now = time.monotonic()
            start = max(now, self._next.get(host, 0.0))
            self._next[host] = start + float(self.intervals.get(host, self.intervals["default"]))
        if start > now:
            time.sleep(start - now)

    # -- cache ---------------------------------------------------------------
    def _paths(self, url: str, ns: str) -> tuple[Path, Path]:
        key = hashlib.sha1(url.encode()).hexdigest()
        folder = self.cache_dir / ns / key[:2]
        return folder / (key + ".json"), folder / (key + ".gz")

    def cached(self, url: str, ns: str) -> Response | None:
        meta_p, body_p = self._paths(url, ns)
        if not meta_p.exists():
            return None
        meta = json.loads(meta_p.read_text())
        body = gzip.decompress(body_p.read_bytes()) if body_p.exists() else b""
        return Response(meta["status"], body, meta["url"], meta.get("ctype", ""))

    def _store(self, url: str, ns: str, resp: Response) -> None:
        meta_p, body_p = self._paths(url, ns)
        meta_p.parent.mkdir(parents=True, exist_ok=True)
        tmp = body_p.with_suffix(".tmp")
        tmp.write_bytes(gzip.compress(resp.body, compresslevel=5))
        os.replace(tmp, body_p)
        meta_p.write_text(json.dumps({"status": resp.status, "url": resp.url, "ctype": resp.ctype, "t": time.time()}))

    # -- public --------------------------------------------------------------
    def get(self, url: str, ns: str, *, max_age_days: float | None = None, refresh: bool = False,
            headers: dict[str, str] | None = None, timeout: float = 30) -> Response:
        if not refresh:
            meta_p, _ = self._paths(url, ns)
            if meta_p.exists():
                fresh = max_age_days is None or time.time() - json.loads(meta_p.read_text())["t"] < max_age_days * 86400
                if fresh:
                    return self.cached(url, ns)
        host = urllib.parse.urlsplit(url).hostname or ""
        if host in self._dead:
            return Response(0, b"", url)
        hdrs = {"User-Agent": USER_AGENT, **self.host_headers.get(host, {}), **(headers or {})}
        resp = Response(0, b"", url)
        for attempt in range(4):
            self._wait_turn(host)
            try:
                req = urllib.request.Request(url, headers=hdrs)
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    resp = Response(r.status, r.read(), r.geturl(), r.headers.get("Content-Type", ""))
                break
            except urllib.error.HTTPError as err:
                resp = Response(err.code, b"", url, err.headers.get("Content-Type", "") if err.headers else "")
                wait = (err.headers.get("Retry-After") or "") if err.headers else ""
                if err.code == 429 and wait.isdigit() and int(wait) > 60:
                    self._dead.add(host)  # quota exhausted for hours: stop asking this run
                    break
                if err.code in (429, 500, 502, 503, 504) and attempt < 3:
                    time.sleep(4 * 2 ** attempt)
                    continue
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
                if attempt < 1:
                    time.sleep(3)
                    continue
                self._dead.add(host)
                return Response(0, b"", url)
        if resp.status in CACHED_STATUSES:
            self._store(url, ns, resp)
        return resp
