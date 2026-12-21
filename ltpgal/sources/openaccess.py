"""Open-access PDFs listed by OpenAlex: HAL, OSTI, institutional repositories, OA journals."""
from __future__ import annotations

from . import Found
from .pdf import extract


def find(ctx, paper: dict) -> Found:
    if not paper.get("oa"):
        return Found("open-access", "skip")
    status = "none"
    for loc in paper["oa"][:4]:
        r = ctx.http.get(loc["url"], "pdf")
        if not r.is_pdf:
            status = "blocked" if r.status in (401, 403, 429) else ("not-pdf" if r.ok else status)
            continue
        figures = extract(r.body)
        if not figures:
            status = "no-figures"
            continue
        for f in figures:
            f.update(pdf=loc["url"], anchor="%s#page=%d" % (loc["url"], f["page"] + 1))
        return Found("open-access", "ok", figures, loc["url"])
    return Found("open-access", status)
