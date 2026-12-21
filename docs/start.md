<p align="center"><a href="../README.md">Home</a> · <b>Start</b> · <a href="explore.md">Explore</a> · <a href="prompts.md">Prompts</a> · <a href="sources.md">Sources</a> · <a href="keywords.md">Keywords</a> · <a href="configure.md">Configure</a> · <a href="commands.md">Commands</a></p>

# Getting started

```bash
uv sync --extra ml     # or: pip install -e ".[ml]"
uv run ltpgal update   # discover → harvest → media → embed → graph → build
uv run ltpgal serve    # http://127.0.0.1:8000
```

The first run takes about 20 minutes for 400 papers. Every HTTP response is cached, so later runs only fetch what is new.

Requires Python 3.11+, PyMuPDF, Pillow and NumPy. The `ml` extra adds fastembed (ONNX Runtime) for the vectors behind semantic and image search.

## How it works

```
gallery.toml ─▶ discover ─▶ harvest ─▶ media ─▶ embed ─▶ graph ─▶ build ─▶ site/
                OpenAlex     figures     WebP      MiniLM    citations  gallery.json
                arXiv, HAL   captions    colours   CLIP      layout     feeds, llms.txt
```

| Step | Does |
|---|---|
| `discover` | Searches OpenAlex, the arXiv API, HAL (theses), Zenodo and NASA NTRS with your keywords, scores title and abstract, merges preprints with their journal versions, keeps the best papers. Earlier results are kept if a search fails. |
| `harvest` | Tries each [source](sources.md) in order until one returns figures with their captions. |
| `media` | Makes thumbnails, crops figures out of PDFs (arXiv figures from the arXiv PDF, one request per paper), detects palette and colormap. |
| `embed` | Text vectors of captions (all-MiniLM-L6-v2) and image vectors of figures (CLIP ViT-B/32), stored in `data/embeddings.npz`. |
| `graph` | Citations between gallery papers (OpenAlex, Crossref), stored in `data/citations.json`. |
| `build` | Classifies figures, extracts physical parameters, computes neighbours, lays out the citation graph, writes `site/` and Atom feeds. |

## Project layout

```
gallery.toml         domain profile
ltpgal/              discover, harvest, media, embed, graph, params, feeds, build, search, cli
ltpgal/sources/      arxiv, pdf, openaccess, library, tdm
web/                 index.html, style.css, app.js (core), views.js (map, graph, compare), ml.js (semantic and image search)
data/                papers.json, figures.json, embeddings.npz, citations.json, curation.json
tests/               python -m unittest
```
