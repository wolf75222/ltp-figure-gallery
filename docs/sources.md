<p align="center"><a href="../README.md">Home</a> · <a href="start.md">Start</a> · <a href="explore.md">Explore</a> · <a href="prompts.md">Prompts</a> · <b>Sources</b> · <a href="keywords.md">Keywords</a> · <a href="configure.md">Configure</a> · <a href="commands.md">Commands</a></p>

# Sources

Only legal access routes. A page that answers with a bot check or a paywall is skipped, never worked around.

| Source | Gets figures from | Access |
|---|---|---|
| `arxiv-html` | arXiv's HTML version (LaTeXML), ar5iv as fallback | open |
| `library` | PDFs you already have, e.g. Zotero storage | your copies |
| `open-access` | OA PDFs listed by OpenAlex: HAL, OSTI, repositories, OA journals | open |
| `arxiv-pdf` | arXiv submissions without HTML | open |
| `tdm` | Publisher text-and-data-mining links registered at Crossref | open, subscription network or token |

Theses come from HAL, the French open archive, with their full text and licence; theses and reports from university and lab repositories worldwide come through OpenAlex; open preprints, theses, reports, posters and author copies of journal papers come from Zenodo, with their licence; public NASA reports and conference papers come from the NASA Technical Reports Server, US government works being in the public domain. Their PDFs go through `open-access`; figures numbered by chapter (Figure 3.2) are kept apart.

PDF figures are located from the page layout (caption, vector graphics, images), in one- and two-column layouts.

arXiv is read at the pace it asks for: 15 s between requests on arxiv.org (robots.txt), 3 s on its API and OAI-PMH.

## Closed papers

- Index your own PDFs: `ltpgal import ~/Zotero/storage --add`.
- Run `ltpgal harvest --retry --only tdm` from a subscribing network (campus, VPN).
- Set `ELSEVIER_API_KEY` or `WILEY_TDM_TOKEN` for those publishers.

AIP (Phys. Plasmas, J. Appl. Phys.) registers no TDM link: use your library or an open copy.

## Coverage

Default profile, December 2026:

| | papers |
|---|---:|
| found (OpenAlex, arXiv, HAL, Zenodo, NASA NTRS) | 2,000 |
| with figures | 1,525 |
| ↳ open-access PDF | 762 |
| ↳ arXiv HTML | 666 |
| ↳ arXiv PDF | 95 |
| ↳ publisher TDM | 2 |
| figures | 16,401 |

The public site shows the 7,978 figures of the 751 papers under an open licence.

`ltpgal status` prints the same table for your gallery, with the reason for each paper left out.
