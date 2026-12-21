<p align="center"><a href="../README.md">Home</a> · <a href="start.md">Start</a> · <b>Explore</b> · <a href="prompts.md">Prompts</a> · <a href="sources.md">Sources</a> · <a href="configure.md">Configure</a> · <a href="commands.md">Commands</a></p>

# Explore

| Feature | |
|---|---|
| **Search by meaning** (✦ in the search bar) | "ion VDF compared with PIC near the sheath edge" finds figures by what their caption says, not by exact words. Runs in the browser. |
| **Search by image** | Drop, paste or pick your own figure: the closest figures in the gallery come first. The image never leaves your computer. |
| **Similar and related** | Each figure shows the figures that look like it (image vectors) and those about the same thing (text vectors). "Show all" ranks the whole gallery. |
| **Parameters** | Pressure, frequency, voltage, magnetic field and power are read from captions and abstracts. Filter by range (type `10 mTorr`, `13.56 MHz`, `20 mT`) or see the **map** of what the literature covers. |
| **Citation graph** | Papers of the gallery linked by citations, grouped in communities (Louvain) and laid out so that each community has its own area. Click a paper to see what it cites and what cites it, or a community to filter the gallery. |
| **Colours** | Each figure shows the colours of its series (antialiased edges, black and greys left out), the colormap it uses and, on hover, the known palette it most likely follows: matplotlib, MATLAB, seaborn, ggplot, Okabe-Ito, Origin… Copy them as hex, a Python list, a matplotlib cycler, TikZ or CSS, or find figures with similar colours. Filter by colormap or colour cycle. |
| **Compare** | Save 2 to 4 figures, open **Saved**, then **Compare**: side by side with synchronised zoom (scroll) and pan (drag). |
| **Random** | The dice button (or `R`) shows one figure at a time, picked at random from the current selection. Click or press Space for the next one, `S` to save it. |
| **Follow** | Atom feeds of new figures, overall, per topic and per figure type. |

The language model (23 MB) and the image model (90 MB) load on first use from a CDN, then stay in the browser cache. They need the site served over http (`ltpgal serve` or the live site).

## Search

Words, `"exact phrase"`, `-exclude`, `author:boeuf`, `year:2018-2026`, `type:vdf`. Words are looked up in captions, titles and abstracts. Acronyms expand to their long forms (`HyQMOM` also finds "hyperbolic quadrature method of moments"); the list is `[synonyms]` in [`gallery.toml`](../gallery.toml). Filters show live counts.

## Figure view

Caption rendered from TeX, clickable authors, journal, year and detected keywords, links to the figure in the source, BibTeX, palette, similar figures, citations inside the gallery.

## Collections

Save figures, export them as BibTeX, Markdown or JSON, or share them as a link that opens exactly that selection. **Shuffle** in the sort menu browses at random. Press `?` for shortcuts.
