<p align="center"><a href="../README.md">Home</a> · <a href="start.md">Start</a> · <b>Explore</b> · <a href="prompts.md">Prompts</a> · <a href="sources.md">Sources</a> · <a href="keywords.md">Keywords</a> · <a href="configure.md">Configure</a> · <a href="commands.md">Commands</a></p>

# Explore

| Feature | |
|---|---|
| **Search by meaning** (✦ in the search bar) | "ion VDF compared with PIC near the sheath edge" finds figures by what their caption says, not by exact words. Runs in the browser. |
| **Search by image** | Drop, paste or pick your own figure: the closest figures in the gallery come first. The image never leaves your computer. |
| **Similar and related** | Each figure shows the figures that look like it (image vectors) and those about the same thing (text vectors). "Show all" ranks the whole gallery. |
| **Parameters** | Pressure, frequency, voltage, magnetic field and power are read from captions and abstracts. Filter by range (type `10 mTorr`, `13.56 MHz`, `20 mT`) or see the **map** of what the literature covers. |
| **Citation graph** | Papers of the gallery linked by citations, grouped in communities (Louvain) and laid out so that each community has its own area. Click a paper to see what it cites and what cites it, or a community to filter the gallery. |
| **Colours** | Each figure shows the colours of its series (antialiased edges, black and greys left out), its colormap, and the named palette they come from: tab10, seaborn deep, ColorBrewer, Tableau, Plotly, MATLAB lines, Excel, Origin, gnuplot, Mathematica, ggplot2, Okabe-Ito, Paul Tol (34 in [`palettes.json`](../ltpgal/palettes.json)), or colours sampled from a colormap (`viridis (sampled)`). Copy them as hex, a Python list, a matplotlib cycler, TikZ or CSS, or find figures with similar colours. Filter by colormap or palette. |
| **Compare** | Save 2 to 4 figures, open **Saved**, then **Compare**: side by side with synchronised zoom (scroll) and pan (drag). |
| **Random** | The shuffle button (or `R`) shows figures picked at random from the current selection, one at a time or as a mosaic up to 20 × 20. Space draws again, the left arrow goes back, a click opens a figure. |
| **Follow** | Atom feeds of new figures, overall, per topic and per figure type. |

The language model (23 MB) and the image model (90 MB) load on first use from a CDN, then stay in the browser cache. They need the site served over http (`ltpgal serve` or the live site).

## Search

Suggestions appear as you type: topics, methods, figure types, quantities, gases, journals, colour palettes and authors, with their number of figures; pick one with the arrows and Enter to filter by it. Words, `"exact phrase"`, `-exclude`, `author:boeuf`, `year:2018-2026`, `type:vdf`. Words are looked up in captions, titles and abstracts, accents and ligatures ignored (boeuf finds Bœuf). Acronyms expand to their long forms (`HyQMOM` also finds "hyperbolic quadrature method of moments"); the list is `[synonyms]` in [`gallery.toml`](../gallery.toml). Filters show live counts.

## Figure view

Caption rendered from TeX, the paper's licence (what it allows on hover), clickable authors, journal, year and detected keywords, links to the figure in the source, BibTeX, palette, similar figures, citations inside the gallery.

## Navigation

The browser's Back button undoes the last change: a filter, a view, an opened figure. Settings used once (columns, theme, feeds, shortcuts) are in the ··· menu; the filters panel hides with the button at the top left.

## Collections

Save figures, export them as BibTeX, Markdown or JSON, or share them as a link that opens exactly that selection. **Shuffle** in the sort menu browses at random. Press `?` for shortcuts.
