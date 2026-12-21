<p align="center"><a href="../README.md">Home</a> · <a href="start.md">Start</a> · <a href="explore.md">Explore</a> · <b>Prompts</b> · <a href="sources.md">Sources</a> · <a href="keywords.md">Keywords</a> · <a href="configure.md">Configure</a> · <a href="commands.md">Commands</a></p>

# AI prompts

Every figure has a **Copy prompt** button (also on each card, or `P`). It copies one short line with the figure's URL, its caption and an instruction, ready to paste into any AI assistant that can open links:

> Recreate this figure in matplotlib with placeholder data, matching its layout, axes, styles and colours: https://arxiv.org/html/2607.20278v1/figure09.png (caption: "Moments of the electron VDF in the x-direction as computed with PIC and QBMM for t = 1–3 µs. (a–c) Density (M_0), (d–f) momentum (M_1), …")

| Template | Asks for |
|---|---|
| recreate | matplotlib, placeholder data |
| tikz | TikZ/pgfplots |
| adapt | use as a model for your own data |
| style | extract the style as rcParams |
| layout | layout variants |
| explain | what the figure shows |

Pick one in the figure view; it becomes the default. Edit or add templates under `[prompts]` in [`gallery.toml`](../gallery.toml).

**Copy image** puts the figure itself on the clipboard (PNG), for assistants that take pasted images.

**Saved figures.** **Copy prompt** in the tray writes one comparison prompt for all of them.

**Terminal.** `ltpgal prompt <figure-id>`, or `ltpgal search IVDF --compare --prompt`.

**Whole gallery.** `site/llms.txt` describes `site/data/gallery.json`, so an assistant given the folder or the URL can query the gallery directly.

## Coding agents

In the ··· menu, **Prompt for your coding agent** copies one line to give to Claude Code, Codex or Cursor:

> Before you make or restyle a scientific figure, read https://wolf75222.github.io/ltp-figure-gallery/agent.md and follow it. It gives you a search over figures of published low-temperature plasma papers: find figures like the one you are making, see which layouts and colours the field uses, then apply them within this project's own style.

[`agent.md`](https://wolf75222.github.io/ltp-figure-gallery/agent.md) has the agent keep the project's own style first, then search the gallery with `figsearch.py`, a Python script served with the site (no dependency):

```bash
curl -s -o /tmp/figsearch.py https://wolf75222.github.io/ltp-figure-gallery/figsearch.py
python3 /tmp/figsearch.py "ion velocity distribution sheath" --type vdf --top 8
python3 /tmp/figsearch.py --like W4414798119-f3
python3 /tmp/figsearch.py --conventions --type map-2d
```

Results give the image, source, paper, colours, colormap and named palette of each figure; `--conventions` gives the colormaps, palettes and colours most used for a kind of figure. Without Python, `data/types/<type>.json` and `data/styles.json` hold the same information.
