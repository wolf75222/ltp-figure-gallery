<p align="center"><img src="docs/logo.svg" width="48" alt=""></p>

<h1 align="center">LTP Figures</h1>

<p align="center">Find figures in low-temperature plasma papers by what they show.<br>
<a href="https://wolf75222.github.io/ltp-figure-gallery/"><b>Open the gallery →</b></a></p>

<p align="center"><a href="https://wolf75222.github.io/ltp-figure-gallery/"><img src="docs/screenshot.png" width="600" alt="The gallery"></a></p>

A pipeline collects figures and captions from papers and theses found on OpenAlex, arXiv, HAL, Zenodo and NASA NTRS, through legal routes only, and builds a static site. Search by meaning or by image, filter by pressure or frequency, follow citations, compare figures side by side, and copy a one-line AI prompt for any figure.

```bash
uv sync --extra ml && uv run ltpgal update && uv run ltpgal serve
```

<p align="center"><b>Home</b> · <a href="docs/start.md">Start</a> · <a href="docs/explore.md">Explore</a> · <a href="docs/prompts.md">Prompts</a> · <a href="docs/sources.md">Sources</a> · <a href="docs/keywords.md">Keywords</a> · <a href="docs/configure.md">Configure</a> · <a href="docs/commands.md">Commands</a></p>

<p align="center"><sub>The public site only shows figures from papers under an open licence (Creative Commons or public domain), each linked to its source.</sub><br>
<sub>MIT licence · Inspired by <a href="https://github.com/daydayup-xq/cns-paper-figure-gallery">cns-paper-figure-gallery</a> · Metadata from <a href="https://openalex.org">OpenAlex</a> and <a href="https://www.crossref.org">Crossref</a></sub></p>
