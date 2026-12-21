"""Vector embeddings of figures for semantic and visual search.

Caption text uses all-MiniLM-L6-v2, images use CLIP ViT-B/32, both through ONNX Runtime
(fastembed, optional: "uv sync --extra ml"). The browser runs the same models with
transformers.js, so typed queries and dropped images land in the same spaces.
Vectors are stored in data/embeddings.npz, computed only for new or changed figures.
"""
from __future__ import annotations

import zlib

import numpy as np

from . import store
from .text import tex_to_text

TEXT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
IMAGE_MODEL = "Qdrant/clip-ViT-B-32-vision"
BROWSER_MODELS = {"text": "Xenova/all-MiniLM-L6-v2", "image": "Xenova/clip-vit-base-patch32"}
DIMS = {"text": 384, "image": 512}


def text_of(fig: dict, paper: dict) -> str:
    return "%s. %s %s" % (fig["label"], tex_to_text(fig["caption"]), paper["title"])


def load(path) -> dict:
    """{"ids": [...], "text": float16 N x 384, "image": float16 N x 512 (NaN = none), "hash": uint32 N}"""
    if not path.exists():
        return {"ids": [], "text": np.zeros((0, DIMS["text"]), np.float16),
                "image": np.zeros((0, DIMS["image"]), np.float16), "hash": np.zeros(0, np.uint32)}
    z = np.load(path)
    return {"ids": z["ids"].tolist(), "text": z["text"], "image": z["image"], "hash": z["hash"]}


def save(path, e: dict) -> None:
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, ids=np.array(e["ids"]), text=e["text"], image=e["image"], hash=e["hash"])
    tmp.replace(path)


def run(ctx, *, public: bool = False, threads: int = 4, log=print) -> None:
    try:
        from fastembed import ImageEmbedding, TextEmbedding
    except ImportError:
        raise SystemExit("Embeddings need the ml extra: uv sync --extra ml")
    from .build import is_open
    path = ctx.paths.data / "embeddings.npz"
    papers = {p["id"]: p for p in store.load_papers(ctx.paths.papers) if not public or is_open(p)}
    figs = [f for f in store.load_figures(ctx.paths.figures)["figures"] if f["paper"] in papers]
    old = load(path)
    index = {fid: i for i, fid in enumerate(old["ids"])}

    ids, texts, hashes = [], [], []
    for f in figs:
        t = text_of(f, papers[f["paper"]])
        ids.append(f["id"])
        texts.append(t)
        hashes.append(zlib.crc32(t.encode()))
    n = len(ids)
    text_v = np.zeros((n, DIMS["text"]), np.float16)
    image_v = np.full((n, DIMS["image"]), np.nan, np.float16)
    todo_text, todo_image = [], []
    for i, (fid, h) in enumerate(zip(ids, hashes)):
        j = index.get(fid)
        if j is not None and old["hash"][j] == h:
            text_v[i] = old["text"][j]
        else:
            todo_text.append(i)
        if j is not None and not np.isnan(old["image"][j, 0]):
            image_v[i] = old["image"][j]
        else:
            media = figs[i].get("media") or {}
            local = media.get("thumb") and ctx.paths.site / media["thumb"]
            if local and local.exists():
                todo_image.append((i, str(local)))

    log("  text: %d new, image: %d new (of %d figures)" % (len(todo_text), len(todo_image), n))
    if todo_text:
        model = TextEmbedding(TEXT_MODEL, threads=threads)
        for i, v in zip(todo_text, model.embed([texts[i] for i in todo_text], batch_size=64)):
            text_v[i] = v
    if todo_image:
        model = ImageEmbedding(IMAGE_MODEL, threads=threads)
        for (i, _), v in zip(todo_image, model.embed([p for _, p in todo_image], batch_size=32)):
            image_v[i] = v
    save(path, {"ids": ids, "text": text_v, "image": image_v, "hash": np.array(hashes, np.uint32)})


def neighbours(vectors: np.ndarray, groups: list[str], k: int = 8, chunk: int = 1024) -> list[list[int]]:
    """Top-k cosine neighbours of each row, skipping rows of the same group (paper) and empty rows."""
    v = np.nan_to_num(vectors.astype(np.float32))
    norms = np.linalg.norm(v, axis=1)
    ok = norms > 0
    v[ok] /= norms[ok, None]
    g = np.array(groups)
    out = []
    for s in range(0, len(v), chunk):
        sims = v[s:s + chunk] @ v.T
        sims[g[s:s + chunk, None] == g[None, :]] = -2
        sims[:, ~ok] = -2
        top = np.argpartition(-sims, min(k, len(v) - 1), axis=1)[:, :k]
        for row, cand in enumerate(top):
            if not ok[s + row]:
                out.append([])
                continue
            cand = cand[np.argsort(-sims[row, cand])]
            out.append([int(c) for c in cand if sims[row, c] > 0.2])
    return out


def quantise(vectors: np.ndarray) -> bytes:
    """int8 rows (unit vectors x 127); empty rows stay zero."""
    v = np.nan_to_num(vectors.astype(np.float32))
    norms = np.linalg.norm(v, axis=1, keepdims=True)
    v = np.divide(v, norms, out=np.zeros_like(v), where=norms > 0)
    return np.round(v * 127).astype(np.int8).tobytes()
