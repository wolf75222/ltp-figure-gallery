<p align="center"><img src="docs/screenshot.png" width="880" alt="LTP Figures"></p>

<h1 align="center">LTP Figures</h1>

<p align="center">Find figures in low-temperature plasma papers by what they show.<br>
Distribution functions, sheath profiles, 2D maps, dispersion relations, moment models against PIC.</p>

---

A pipeline collects figures and captions from papers matching your keywords, classifies them, and writes a static site. One click turns any figure into a prompt an AI assistant can open and learn from.

**Live gallery:** [wolf75222.github.io/ltp-figure-gallery](https://wolf75222.github.io/ltp-figure-gallery/) (openly licensed papers only).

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
                arXiv API    captions    colours   llms.txt
```

| Step | |
|---|---|
| `discover` | Searches OpenAlex and the arXiv API with your keywords, scores title and abstract, merges preprints with their journal versions, keeps the best papers. Earlier results are kept if a search fails. |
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

## AI prompts

Every figure has a **Copy prompt** button (also on each card, or `P`). It copies one paragraph with the figure's URL, its caption, the paper and its colours, ready to paste into any AI assistant that can open links:

> Open this scientific figure and use it as a design reference: https://arxiv.org/html/2607.20278v1/figure09.png (source: https://arxiv.org/html/2607.20278#S4.F9). It is Figure 9, a distribution function plot from "A low-temperature plasma collisional framework for quadrature-based moment methods" by Taunay (arXiv, 2026); caption: "Moments of the electron VDF in the x-direction as computed with PIC and QBMM for t = 1–3 µs. (a–c) Density (M_0), (d–f) momentum (M_1), (g–i) energy (M_2), (j–l) skewness (M_3), and (m–o) kurtosis (M_4).". Describe its layout, panel arrangement, axes and scales, line and marker styles, colours (as in the image) and annotations, then write a self-contained matplotlib script that reproduces this design for my own data, with clear placeholders where my data goes.

- Templates: *Recreate in matplotlib*, *Adapt to my figure*, *Explain the figure*. Edit or add them under `[prompts]` in `gallery.toml`.
- **Copy image** puts the figure itself on the clipboard (PNG), for assistants that take pasted images.
- Saved figures: **Copy prompt** writes one comparison prompt for all of them.
- Terminal: `ltpgal prompt <figure-id>`, or `ltpgal search IVDF --compare --prompt`.

## Use

**Search.** Words, `"exact phrase"`, `-exclude`, `author:boeuf`, `year:2018-2026`, `type:vdf`. Filters show live counts; **Comparisons** keeps figures that confront methods (PIC ↔ moments, fluid ↔ kinetic, simulation ↔ experiment).

**Figure view.** Caption rendered from TeX, links to the figure in the source, BibTeX, related figures, and a private note (kept in your browser, searchable, exported).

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
| `ltpgal build [--public]` | write `site/` |
| `ltpgal update` | all four steps |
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
ltpgal/              discover, harvest, media, build, search, cli
ltpgal/sources/      arxiv, pdf, openaccess, library, tdm
web/                 site template: index.html, app.js, style.css
data/                papers.json, figures.json, curation.json
tests/               python -m unittest
```

Requires Python 3.11+, PyMuPDF, Pillow and NumPy.

Inspired by [cns-paper-figure-gallery](https://github.com/daydayup-xq/cns-paper-figure-gallery). Metadata from [OpenAlex](https://openalex.org) and [Crossref](https://www.crossref.org). MIT licence.
