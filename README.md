<p align="center"><img src="docs/screenshot.png" width="880" alt="LTP Figures"></p>

<h1 align="center">LTP Figures</h1>

<p align="center">Find figures in low-temperature plasma papers by what they show.<br>
Distribution functions, sheath profiles, 2D maps, dispersion relations, moment models against PIC.</p>

---

A pipeline collects figures and captions from papers matching your keywords, classifies them, and writes a static site. No server, no account, no external requests from the page except figure images.

## Quick start

```bash
uv sync                # or: pip install -e .
uv run ltpgal update   # discover → harvest → media → build
uv run ltpgal serve    # http://127.0.0.1:8000
```

The first run takes about 20 minutes for 400 papers. Every HTTP response is cached, so later runs only fetch what is new.

## How it works

```
gallery.toml ─▶ discover ─▶ harvest ─▶ media ─▶ build ─▶ site/
                OpenAlex     figures     WebP      gallery.json
                scoring      captions    colours   llms.txt
```

| Step | |
|---|---|
| `discover` | Searches OpenAlex with your keywords, scores title and abstract, keeps the best papers. |
| `harvest` | Tries each source in order until one returns figures with their captions. |
| `media` | Makes thumbnails, crops figures out of PDFs, detects palette and colormap. |
| `build` | Classifies figures (type, compared methods, quantities) and writes `site/`. |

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

To reach closed papers:

- index your own PDFs: `ltpgal import ~/Zotero/storage --add`;
- run `ltpgal harvest --retry --only tdm` from a subscribing network (campus, VPN);
- set `ELSEVIER_API_KEY` or `WILEY_TDM_TOKEN` for those publishers.

AIP (Phys. Plasmas, J. Appl. Phys.) registers no TDM link: use your library or an open copy.

Coverage of the default profile, December 2026:

| | papers |
|---|---:|
| found | 400 |
| with figures | 145 |
| ↳ open-access PDF | 72 |
| ↳ arXiv HTML | 59 |
| ↳ arXiv PDF | 9 |
| ↳ publisher TDM | 5 |
| figures | 1,482 |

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

## Use

**Site.** Search with `/`, filters with live counts, a switch for figures that compare methods, figure view with captions rendered from TeX, related figures, BibTeX, links to the figure in the source. Saved figures export to BibTeX, Markdown or JSON. Press `?` for shortcuts.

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
| `ltpgal media [--force]` | thumbnails and colours |
| `ltpgal build [--public]` | write `site/` |
| `ltpgal update` | all four steps |
| `ltpgal import DIR... [--add]` | index your PDFs by DOI |
| `ltpgal search QUERY [--type T] [--topic T] [--method M] [--compare] [--json]` | search |
| `ltpgal status` | coverage per source |
| `ltpgal serve [--port 8000]` | preview `site/` |

Cache: `~/.cache/ltp-figure-gallery` (override with `LTPGAL_CACHE`).

## Publishing

`site/` is a plain static folder. Figures belong to their authors and publishers: keep the site private, or run `ltpgal build --public` to include only papers under an open licence (Creative Commons, public domain).

## Project

```
gallery.toml         domain profile
ltpgal/              discover, harvest, media, build, search, cli
ltpgal/sources/      arxiv, pdf, openaccess, library, tdm
web/                 site template: index.html, app.js, style.css
data/                papers.json, figures.json, curation.json
tests/               python -m unittest
```

Requires Python 3.11+, PyMuPDF, Pillow and NumPy.

Inspired by [cns-paper-figure-gallery](https://github.com/daydayup-xq/cns-paper-figure-gallery). Metadata from [OpenAlex](https://openalex.org) and [Crossref](https://www.crossref.org). MIT licence.
