| [←&nbsp;Explore](explore.md) | [Home](../README.md) · [Start](start.md) · [Explore](explore.md) · Prompts · [Sources](sources.md) · [Configure](configure.md) · [Commands](commands.md) | [Sources&nbsp;→](sources.md) |
|:--|:-:|--:|

# AI prompts

Every figure has a **Copy prompt** button (also on each card, or `P`). It copies one short line with the figure's URL, its caption and an instruction, ready to paste into any AI assistant that can open links:

> Recreate this figure in matplotlib with placeholder data, matching its layout, axes, styles and colours: https://arxiv.org/html/2607.20278v1/figure09.png (caption: "Moments of the electron VDF in the x-direction as computed with PIC and QBMM for t = 1–3 µs. (a–c) Density (M_0), (d–f) momentum (M_1), …")

| Template | Asks for |
|---|---|
| recreate | matplotlib, placeholder data |
| tikz | TikZ/pgfplots |
| adapt | use as a model for your own data |
| style | extract the style as rcParams |
| critique | what works, what to fix |
| layout | layout variants |
| caption | rewrite the caption |
| explain | what the figure shows |

Pick one in the figure view; it becomes the default. Edit or add templates under `[prompts]` in [`gallery.toml`](../gallery.toml).

**Copy image** puts the figure itself on the clipboard (PNG), for assistants that take pasted images.

**Saved figures.** **Copy prompt** in the tray writes one comparison prompt for all of them.

**Terminal.** `ltpgal prompt <figure-id>`, or `ltpgal search IVDF --compare --prompt`.

**Whole gallery.** `site/llms.txt` describes `site/data/gallery.json`, so an assistant given the folder or the URL can query the gallery directly.
