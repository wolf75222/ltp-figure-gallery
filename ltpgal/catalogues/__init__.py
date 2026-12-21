"""Catalogues searched for papers, one module each: OpenAlex (journals, preprints, theses, reports),
the arXiv API, HAL (French open archive, theses), Zenodo and NASA NTRS. Each `search` returns paper
records in the same shape; `ltpgal.discover` merges and ranks them."""
