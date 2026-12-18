# Whole-Repo Changelog Generator (built with Savant)

Pack an entire public codebase into **one prompt** — no chunking, no RAG, no
retrieval pipeline — and let a long-context model draft grouped release notes
in a single call.

Built for the SubQ **Contextmaxxing** contest with
[Savant](https://subq.ai) (`subq-savant-1.4`), and demoed as a Shipmas
Open build.

## What it does

`changelog_generator.py` walks a local checkout of a public repository,
collects its main text files (source, docs, config), bundles them into one
prompt with clear file boundaries, and asks Savant to produce a Markdown
changelog draft grouped by feature area: what changed, which files it
touches, and what users would notice. Anything the model cannot ground in
the code is marked "to confirm" instead of being invented.

## Why whole-repo context beats chunking for release notes

Release notes are a *global* summary task: the same feature often spans the
UI, the API layer, config, and docs. Chunk-and-retrieve pipelines see
fragments and tend to miss cross-cutting changes or duplicate them. With a
multi-million-token context window, the model can hold the whole repo at
once and group changes by feature the way a human release manager would —
in one call, with no embedding index to build or maintain.

## Quickstart

Requires Python 3.9+. No third-party dependencies.

```bash
# 1) Dry-run first: count files/chars and write the prompt bundle.
#    No network, no cost.
python3 changelog_generator.py --repo /path/to/public-repo --dry-run

# 2) Verify your API key with a one-line ping.
#    The key is read only from the environment variable.
export SUBQ_API_KEY="your-key-here"
python3 changelog_generator.py --ping

# 3) Generate the changelog draft.
python3 changelog_generator.py --repo /path/to/public-repo --out CHANGELOG-draft.md
```

On Windows PowerShell, set the key with:

```powershell
$env:SUBQ_API_KEY = "your-key-here"
python changelog_generator.py --ping
```

## Cost note

At Savant list price (~$0.10 per million input tokens, ~$0.50 per million
output tokens), generating notes for a ~1M-token repository with ~10k
tokens of output costs roughly **$0.11**. The dry-run mode prints the exact
file and character counts before you spend anything.

## Safety

- **Public repositories only.** Do not point this at private or proprietary
  code you are not allowed to share with a third-party API.
- The API key is read only from the `SUBQ_API_KEY` environment variable.
  It is never printed, logged, or written to disk by this tool.
- Credential-looking files (`.env*`, `*credential*`, `*secret*`, `*.pem`,
  `*.key`, …) are excluded from the prompt bundle automatically.
- Generated output is a *draft*: review it before publishing, especially
  version numbers and dates.

## Demo

`docs/index.html` is a static, no-login demo page showing a pre-generated
example so anyone can see the output format without an API key. It can be
served directly via GitHub Pages (Settings → Pages → deploy from `main`
branch, `/docs` folder).

See `examples/sample-output.md` for the shape of a generated draft.

## License

MIT — see `LICENSE`.
