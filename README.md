<p align="center"><img src="docs/screenshot.png" width="880" alt="LTP Figures"></p>

<h1 align="center">LTP Figures</h1>

<p align="center">Find figures in low-temperature plasma papers by what they show.<br>
Distribution functions, sheath profiles, 2D maps, dispersion relations, moment models against PIC.</p>

---

A pipeline collects figures and captions from papers matching your keywords, classifies them, and writes a static site. One click turns any figure into a prompt an AI assistant can open and learn from.

**Live gallery:** [wolf75222.github.io/ltp-figure-gallery](https://wolf75222.github.io/ltp-figure-gallery/) (openly licensed papers only).

## Quick start

```bash
uv sync --extra ml     # or: pip install -e ".[ml]"  (ml: embeddings for semantic and image search)
uv run ltpgal update   # discover → harvest → media → embed → graph → build
uv run ltpgal serve    # http://127.0.0.1:8000
```

The first run takes about 20 minutes for 400 papers. Every HTTP response is cached, so later runs only fetch what is new.

## How it works

```
gallery.toml ─▶ discover ─▶ harvest ─▶ media ─▶ embed ─▶ graph ─▶ build ─▶ site/
                OpenAlex     figures     WebP      MiniLM    citations  gallery.json
                arXiv API    captions    colours   CLIP      layout     feeds, llms.txt
```

| Step | |
|---|---|
| `discover` | Searches OpenAlex and the arXiv API with your keywords, scores title and abstract, merges preprints with their journal versions, keeps the best papers. Earlier results are kept if a search fails. |
| `harvest` | Tries each source in order until one returns figures with their captions. |
| `media` | Makes thumbnails, crops figures out of PDFs (arXiv figures from the arXiv PDF, one request per paper), detects palette and colormap. |
| `embed` | Text vectors of captions (all-MiniLM-L6-v2) and image vectors of figures (CLIP ViT-B/32), stored in `data/embeddings.npz`. |
| `graph` | Citations between gallery papers (OpenAlex, Crossref), stored in `data/citations.json`. |
| `build` | Classifies figures, extracts physical parameters, computes neighbours, lays out the citation graph, writes `site/` and Atom feeds. |

## Sources

Only legal access routes. A page that answers with a bot check or a paywall is skipped, never worked around.

| Source | Gets figures from | Access |
|---|---|---|
| `arxiv-html` | arXiv's HTML version (LaTeXML), ar5iv as fallback | open |
| `library` | PDFs you already have, e.g. Zotero storage | your copies |
| `open-access` | OA PDFs listed by OpenAlex: HAL, OSTI, repositories, OA journals | open |
| `arxiv-pdf` | arXiv submissions without HTML | open |
| `tdm` | Publisher text-and-data-mining links registered at Crossref | open, subscription network or token |

PDF figures are located from the page layout (caption, vector graphics, images), in one- and two-column layouts.

arXiv is read at the pace it asks for: 15 s between requests on arxiv.org (robots.txt), 3 s on its API and OAI-PMH. Images of arXiv figures are shown straight from arXiv rather than downloaded.

To reach closed papers:

- index your own PDFs: `ltpgal import ~/Zotero/storage --add`;
- run `ltpgal harvest --retry --only tdm` from a subscribing network (campus, VPN);
- set `ELSEVIER_API_KEY` or `WILEY_TDM_TOKEN` for those publishers.

OpenAlex allows a small daily quota per IP without a key. Set `OPENALEX_API_KEY` (free, [openalex.org](https://help.openalex.org/api/authentication/)) for regular use.

AIP (Phys. Plasmas, J. Appl. Phys.) registers no TDM link: use your library or an open copy.

Coverage of the default profile, December 2026:

| | papers |
|---|---:|
| found (OpenAlex + arXiv) | 800 |
| with figures | 441 |
| ↳ arXiv HTML | 288 |
| ↳ open-access PDF | 91 |
| ↳ arXiv PDF | 60 |
| ↳ publisher TDM | 2 |
| figures | 4,685 |

`ltpgal status` prints the same table for your gallery, with the reason for each paper left out.

## Configure

Everything specific to the field lives in [`gallery.toml`](gallery.toml): keywords and topic weights, figure types, methods, quantities, gases, colormaps. Edit a rule and run `ltpgal build`: figures are reclassified, nothing is downloaded again. Pointing the gallery at another field means editing this file only.

Manual fixes go in `data/curation.json`:

```json
{
  "figures": { "W4414798119-f3": { "type": "vdf", "note": "Clean IVDF layout", "pick": true } },
  "papers":  { "W2963021345": { "hidden": true } }
}
```

## AI prompts

Every figure has a **Copy prompt** button (also on each card, or `P`). It copies one short line with the figure's URL, its caption and an instruction, ready to paste into any AI assistant that can open links:

> Recreate this figure in matplotlib with placeholder data, matching its layout, axes, styles and colours: https://arxiv.org/html/2607.20278v1/figure09.png (caption: "Moments of the electron VDF in the x-direction as computed with PIC and QBMM for t = 1–3 µs. (a–c) Density (M_0), (d–f) momentum (M_1), …")

- Templates: recreate in matplotlib, recreate in TikZ/pgfplots, use as a model, extract the style (rcParams), critique, layout variants, rewrite the caption, explain. Pick one in the figure view; it becomes the default. Edit or add templates under `[prompts]` in `gallery.toml`.
- **Copy image** puts the figure itself on the clipboard (PNG), for assistants that take pasted images.
- Saved figures: **Copy prompt** writes one comparison prompt for all of them.
- Terminal: `ltpgal prompt <figure-id>`, or `ltpgal search IVDF --compare --prompt`.

## Explore

| | |
|---|---|
| **Search by meaning** (✦ in the search bar) | "ion VDF compared with PIC near the sheath edge" finds figures by what their caption says, not by exact words. Runs in the browser. |
| **Search by image** | Drop, paste or pick your own figure: the closest figures in the gallery come first. The image never leaves your computer. |
| **Similar and related** | Each figure shows the figures that look like it (image vectors) and those about the same thing (text vectors); "Show all" ranks the whole gallery. |
| **Parameters** | Pressure, frequency, voltage, magnetic field and power are read from captions and abstracts. Filter by range (type `10 mTorr`, `13.56 MHz`, `20 mT`) or see the **map** of what the literature covers. |
| **Citation graph** | Papers of the gallery linked by citations, grouped in communities. Click a paper to see what it cites and what cites it. |
| **Compare** | Put 2 to 4 figures side by side with synchronised zoom (scroll) and pan (drag). |
| **Follow** | Atom feeds of new figures, overall, per topic and per figure type. |

The language model (23 MB) and the image model (90 MB) load on first use from a CDN, then stay in the browser cache. They need the site served over http (`ltpgal serve` or the live site).

## Use

**Search.** Words, `"exact phrase"`, `-exclude`, `author:boeuf`, `year:2018-2026`, `type:vdf`. Filters show live counts.

**Figure view.** Caption rendered from TeX, clickable authors, journal, year and detected keywords, links to the figure in the source, BibTeX, palette, similar figures, citations inside the gallery.

**Collections.** Save figures, export them as BibTeX, Markdown or JSON, or share them as a link that opens exactly that selection. **Shuffle** in the sort menu browses at random. Press `?` for shortcuts.

**Terminal.**

```bash
ltpgal search IVDF --type vdf --compare
ltpgal search sheath --type profiles --json
```

**Assistants.** `site/llms.txt` describes `site/data/gallery.json`, so an assistant given the folder or the URL can query the gallery directly.

## Commands

| | |
|---|---|
| `ltpgal discover [--max N] [--refresh]` | find papers |
| `ltpgal harvest [--limit N] [--retry] [--reparse] [--only SOURCES]` | collect figures |
| `ltpgal media [--force] [--public]` | thumbnails and colours |
| `ltpgal embed [--public]` | text and image vectors (needs the `ml` extra) |
| `ltpgal graph` | citations between gallery papers |
| `ltpgal build [--public]` | write `site/` |
| `ltpgal update` | all the steps above |
| `ltpgal import DIR... [--add]` | index your PDFs by DOI |
| `ltpgal search QUERY [--type T] [--topic T] [--method M] [--compare] [--json] [--prompt]` | search |
| `ltpgal prompt ID... [--template NAME]` | AI prompt for figures |
| `ltpgal status` | coverage per source |
| `ltpgal serve [--port 8000]` | preview `site/` |

Cache: `~/.cache/ltp-figure-gallery` (override with `LTPGAL_CACHE`).

## Publishing

`site/` is a plain static folder. Figures belong to their authors and publishers: keep the site private, or run `ltpgal build --public` to include only papers under an open licence (Creative Commons, public domain).

The [Pages workflow](.github/workflows/pages.yml) builds the public site on every push and deploys it to GitHub Pages. Once a month it also looks for new papers and commits the updated data. Add an `OPENALEX_API_KEY` repository secret so that search is not limited by the shared quota of GitHub's runners.

## Project

```
gallery.toml         domain profile
ltpgal/              discover, harvest, media, embed, graph, params, feeds, build, search, cli
ltpgal/sources/      arxiv, pdf, openaccess, library, tdm
web/                 site: index.html, style.css, app.js (core), views.js (map, graph, compare), ml.js (semantic and image search)
data/                papers.json, figures.json, embeddings.npz, citations.json, curation.json
tests/               python -m unittest
```

Requires Python 3.11+, PyMuPDF, Pillow and NumPy; the `ml` extra adds fastembed (ONNX Runtime) for `embed`.

Inspired by [cns-paper-figure-gallery](https://github.com/daydayup-xq/cns-paper-figure-gallery). Metadata from [OpenAlex](https://openalex.org) and [Crossref](https://www.crossref.org). MIT licence.
