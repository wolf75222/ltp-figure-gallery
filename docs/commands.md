<p align="center"><a href="../README.md">Home</a> · <a href="start.md">Start</a> · <a href="explore.md">Explore</a> · <a href="prompts.md">Prompts</a> · <a href="sources.md">Sources</a> · <a href="keywords.md">Keywords</a> · <a href="configure.md">Configure</a> · <b>Commands</b></p>

# Commands

| Command | Does |
|---|---|
| `ltpgal discover [--max N] [--refresh]` | find papers |
| `ltpgal harvest [--limit N] [--retry] [--reparse] [--only SOURCES]` | collect figures |
| `ltpgal media [--force] [--public] [--colours] [--trim]` | thumbnails and colours (`--colours`: colours only; `--trim`: remove frame lines and page rules from the saved images) |
| `ltpgal embed [--public]` | text and image vectors (needs the `ml` extra) |
| `ltpgal graph` | citations between gallery papers |
| `ltpgal build [--public]` | write `site/` |
| `ltpgal update` | all the steps above |
| `ltpgal import DIR... [--add]` | index your PDFs by DOI |
| `ltpgal search QUERY [--type T] [--topic T] [--method M] [--compare] [--json] [--prompt]` | search |
| `ltpgal prompt ID... [--template NAME]` | AI prompt for figures |
| `ltpgal status` | coverage per source |
| `ltpgal serve [--port 8000]` | preview `site/` |

## Examples

```bash
ltpgal search IVDF --type vdf --compare
ltpgal search sheath --type profiles --json
ltpgal harvest --retry --only tdm
```

## Tests

```bash
uv run python -m unittest discover -s tests
```

Browser tests click through the built site in Chromium, WebKit (Safari) and Firefox, at desktop and phone sizes:

```bash
uv run playwright install chromium webkit firefox
LTPGAL_UI=1 uv run python -m unittest tests.test_ui
```

## Publish

`site/` is a plain static folder. Figures belong to their authors and publishers: keep the site private, or run `ltpgal build --public` to include only papers under an open licence (Creative Commons, public domain).

The [Pages workflow](../.github/workflows/pages.yml) builds the public site on every push and deploys it to GitHub Pages. Once a month it also looks for new papers and commits the updated data. Add an `OPENALEX_API_KEY` repository secret so that search is not limited by the shared quota of GitHub's runners.

