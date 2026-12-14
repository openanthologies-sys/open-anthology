# ebook-workshop

**Download (EPUB, private working drafts):**
- **[An Open Anthology of Poetry in English](dist/open-anthology-500-us.epub)**: US edition, 500 poems by 228 poets
  ([life+70 variant](dist/open-anthology-500-life70.epub), 500 poems)
- **[An Open Anthology of Poetry in English, full](dist/open-anthology-us.epub)**: every poem in the anthology, US edition,
  1053 poems by 229 poets ([life+70 variant](dist/open-anthology-life70.epub), 913 poems)
- **[One Hundred Essays](dist/one-hundred-essays-us.epub)**: US edition, 106 works by 102 authors

Tools for processing and creating Kindle-ready ebooks. The first project is
**An Open Anthology of Poetry in English**: a large, Norton-style survey anthology in
which every poem is in the public domain.

- [docs/tooling-survey.md](docs/tooling-survey.md): open-source Kindle/EPUB tooling and text sources
- [docs/prior-art.md](docs/prior-art.md): does this anthology already exist? (No. Closest matches listed.)
- [docs/anthology-plan.md](docs/anthology-plan.md): scope and copyright rules
- [docs/expansion-plan.md](docs/expansion-plan.md): **current plan** — selection, source-based text pipeline, verification, public release, work packages
- [docs/expansion-research.md](docs/expansion-research.md): what was tested (source APIs, rights, selection signals) and what is still a lead

## Download the current edition

**[Core edition, US (EPUB)](dist/open-anthology-core-us.epub)**: the poems in the core tier (all 100 selected
works, 101 poems in the US build), each checked against an independent witness (level 2) or a quality-4 scan (level 3).
[docs/core-100-report.md](docs/core-100-report.md) shows where each of the 100 works stands.
[Life+70 variant](dist/open-anthology-core-life70.epub): only the poems that are also public domain under life+70.

This is a private working edition, not a release. Send the `.epub` to a Kindle with Send to Kindle.

The sample poems and headnotes under `anthology/` were typed from memory to exercise the builder.
They will be replaced by texts imported from named sources; don't treat them as checked.

## Quick start

Python 3.11+ and nothing else (the builder uses only the standard library).

```powershell
python -m ebook_workshop build --check              # world edition: PD in US and life+70
python -m ebook_workshop build --territory us       # US edition: adds e.g. Frost, Eliot (pre-1931)
python -m ebook_workshop kindle build\open-anthology-of-poetry.epub   # AZW3 via Calibre
python -m unittest                                  # tests
python -m ebook_workshop adjudicate ui             # adjudicate witness differences beside the scan page
```

With uv you can also use `uv run ebook build`.

Output goes to `build/`. To read it on a Kindle, either:

- **Send to Kindle** (email, app or web): send the `.epub` directly, and Amazon converts it.
- **USB:** run `ebook kindle` (needs Calibre) and copy the `.azw3` to the device's `documents/` folder.

## Adding poems

```
anthology/
  book.toml                         title, identifier, periods, as_of year
  poets/<poet-slug>.md              front matter (name, born, died) + headnote
  poems/<poet-slug>/<poem>.txt      front matter + verse
```

A poem file:

```
---
title: Pied Beauty
published: 1918                     # first publication year: drives the copyright check
source: Poems of Gerard Manley Hopkins, ed. Robert Bridges (1918)
source_url: https://...
verified: no                         # yes once checked line-by-line against scans
---
Glory be to God for dappled things—
   For skies of couple-colour as a brinded cow;
```

- A blank line starts a new stanza.
- Leading spaces are indentation (each space renders as 0.5em).
- `_text_` renders as italics.
- Long lines get a hanging indent automatically, so wrapped lines on a small screen stay
  distinguishable from real line breaks.

## External tools

| Tool | Why | Install (this machine) |
|---|---|---|
| Java (Temurin 21 JRE) + [EPUBCheck](https://github.com/w3c/epubcheck) 5.4 | Required validation; `build --check` runs it automatically | `winget install EclipseAdoptium.Temurin.21.JRE`; EPUBCheck unzipped to `%LOCALAPPDATA%\Programs\epubcheck`, with user env var `EPUBCHECK_JAR` pointing at `epubcheck.jar` |
| [Calibre](https://calibre-ebook.com) | `ebook kindle` → AZW3, plus a second renderer | `winget install calibre.calibre` |
| Kindle Previewer 4 | Amazon's reference renderer (free, not open source). Open the `.epub` in the app. | `winget install Amazon.KindlePreviewer --interactive` (the silent install doesn't take). Installs as an MSIX app with a `kindlepreviewer4` command. The v3-style `-convert` command line returned exit 1 on the first try and hasn't been looked into yet. |
| [Sigil](https://sigil-ebook.com) | Hand-editing EPUBs (optional) | not installed |
