# Changelog draft (sample output format)

> This is a hand-written sample showing the *shape* of the generated draft.
> Run the tool on a public repo to produce a real one.

## Core generator

- Collects text files from a local checkout, skipping build output,
  virtualenvs, and credential-looking files.
- Bundles the whole repo into one prompt with per-file boundaries and
  sends it in a single long-context call — no chunking, no RAG.
- Files touched: `changelog_generator.py`.
- User-visible change: one command turns a repo into grouped release-note
  drafts; `--dry-run` shows file/character counts before any spend.

## Safety

- API key is read only from the `SUBQ_API_KEY` environment variable and is
  never printed or stored.
- `.env*`, `*secret*`, `*.pem`, `*.key` and similar files are excluded
  automatically.
- To confirm: behaviour on repositories larger than the character cap
  (currently stops packing and reports how much was collected).

## Demo

- Static demo page in `docs/index.html` shows this output format without
  requiring an API key or login.
