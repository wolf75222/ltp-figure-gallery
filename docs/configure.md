<p align="center"><a href="../README.md">Home</a> · <a href="start.md">Start</a> · <a href="explore.md">Explore</a> · <a href="prompts.md">Prompts</a> · <a href="sources.md">Sources</a> · <a href="keywords.md">Keywords</a> · <b>Configure</b> · <a href="commands.md">Commands</a></p>

# Configure

Everything specific to the field lives in [`gallery.toml`](../gallery.toml): keywords and topic weights, figure types, methods, quantities, gases, colormaps, search synonyms, prompt templates. Edit a rule and run `ltpgal build`: figures are reclassified, nothing is downloaded again. Pointing the gallery at another field means editing this file only.

## Manual fixes

`data/curation.json`:

```json
{
  "figures": { "W4414798119-f3": { "type": "vdf", "note": "Clean IVDF layout", "pick": true } },
  "papers":  { "W2963021345": { "hidden": true } }
}
```

## Environment

| Variable | Use |
|---|---|
| `OPENALEX_API_KEY` | Free [OpenAlex key](https://help.openalex.org/api/authentication/). Without it, OpenAlex allows a small daily quota per IP. |
| `ELSEVIER_API_KEY`, `WILEY_TDM_TOKEN` | Publisher text-and-data-mining access. |
| `LTPGAL_CACHE` | Cache folder, default `~/.cache/ltp-figure-gallery`. |
