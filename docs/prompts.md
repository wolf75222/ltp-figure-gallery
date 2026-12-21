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

> Before you make or restyle a scientific figure, read https://wolf75222.github.io/ltp-figure-gallery/agent.md and follow it: look at how low-temperature plasma papers draw that kind of figure and which colours they use, then fit what you learn to this project's style.

[`agent.md`](https://wolf75222.github.io/ltp-figure-gallery/agent.md) tells the agent to keep the project's own style first, then to read the figures of the same kind (`data/types/<type>.json`: caption, image, source, colours, colormap) and the colour conventions of the field (`data/styles.json`: colormaps and colour cycles most used per figure type), and to name the references it used. With `ltpgal serve`, the same files cover your private gallery at `http://127.0.0.1:8000/agent.md`.
