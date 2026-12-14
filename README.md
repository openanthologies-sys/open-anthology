# Open Anthology

Two free ebooks built from public-domain sources, and the tools that build them:

- **An Open Anthology of Poetry in English**: a survey of poetry in English from the Middle Ages to
  the early twentieth century, every poem in the public domain.
- **One Hundred Essays**: essays and short prose from many traditions, in English or in
  public-domain English translations.

No text was typed in by hand. Each poem and essay is copied by machine from a named public-domain
edition (Project Gutenberg, Wikisource, Standard Ebooks and others), and its provenance file
records where it came from and how far it has been checked.

## Download

| Book | United States edition | Life+70 edition |
|---|---|---|
| Poetry, 500 poems | [500 poems, 228 poets](dist/open-anthology-500-us.epub) | [500 poems, 199 poets](dist/open-anthology-500-life70.epub) |
| Poetry, full | [1053 poems, 229 poets](dist/open-anthology-us.epub) | [913 poems, 199 poets](dist/open-anthology-life70.epub) |
| Poetry, core (about 100 poems) | [101 poems](dist/open-anthology-core-us.epub) | [93 poems](dist/open-anthology-core-life70.epub) |
| One Hundred Essays | [106 works, 102 authors](dist/one-hundred-essays-us.epub) | not built |

- **United States edition:** works that are in the public domain in the United States (published
  before 1931).
- **Life+70 edition:** only works that are also in the public domain where copyright lasts for the
  author's life plus 70 years, as in the UK and the EU. If you are outside the United States, use
  this one.

The files are EPUB 3. To read one on a Kindle, send the `.epub` with Send to Kindle, or convert it
with Calibre (see below).

These are working editions. They pass EPUBCheck, but the texts are still being checked and corrected.

## How far each text is checked

Every poem records a level:

| Level | Meaning |
|---|---|
| 0 | One transcription, no proofreading known. Never included in a book. |
| 1 | The copy-text comes from a proofread source (Standard Ebooks, Distributed Proofreaders via Project Gutenberg, or Wikisource quality 3 or 4). |
| 2 | Level 1, and a second, independent transcription agrees on every word, or each difference has been settled. |
| 3 | Level 2, and the text has been checked against a scan of the named edition. |

The core poems are all at level 2 or 3. The other poems are at level 1 or above. The essays are at
level 1. [docs/core-100-report.md](docs/core-100-report.md) and [docs/essays-report.md](docs/essays-report.md)
show where each work stands.

## Found an error?

Open an issue with the poem or essay and the line, and say which edition you compared against if
you can. A fix goes through the import pipeline: corrections are made to locators, extraction or
normalization, or recorded as an emendation backed by a scan of the page. Texts are never edited by
hand.

## Rights

Each work's year of first publication and its copy-text edition come from a cited source (a Wikidata
item, a catalog record or a title page). The builder leaves out any work that does not pass the
rules for the edition being built ([ebook_workshop/rights.py](ebook_workshop/rights.py)). This is not legal advice.

The poetry books' rights pages dedicate the project's own contribution (the selection, arrangement
and metadata) to the public domain under CC0 1.0. A license for the code, and for the essays book's
selection, has not been chosen yet.

## Building the books

Python 3.11 or later; the builder uses only the standard library.

```powershell
python -m ebook_workshop build --check                                        # life+70 edition, every poem
python -m ebook_workshop build --territory us --selection selections/first-500.toml --check
python -m ebook_workshop build --book essays --check                          # One Hundred Essays
python -m ebook_workshop kindle build\open-anthology-life70.epub                # AZW3 via Calibre
python -m unittest                                                            # tests
```

With uv, use `uv run python -m ebook_workshop ...`. Output goes to `build/` unless you pass `-o`.
The selection files in [selections/](selections) choose the 500-poem, full and core editions.

## How a text gets in

Texts enter only through the import pipeline, from a cached source and a locator that points at
the poem in that source:

```powershell
python -m ebook_workshop import --batch canon/imports/<batch>.toml --only <poet>/<work>
```

- A batch entry names the copy-text and any witnesses by locator (`gutenberg:<n>#start=...&end=...`,
  `wikisource:<page>@<revision>#...`, `se:...`).
- It also names the first-publication year and the source that gives it.
- The importer extracts the span and normalizes it.
- It checks the span holds the whole poem, collates the witnesses and sets the level.
- It writes `anthology/poems/<poet>/<slug>.txt` and its provenance file.

Sources are fetched politely (serial, cached, at least two seconds apart per host). Project
Gutenberg texts come from a mirror, never by crawling gutenberg.org.

```
anthology/
  book.toml                      title, editions, periods, cutoff year, held editions
  poets/<poet>.md                generated from Wikidata
  poems/<poet>/<slug>.txt        front matter + verse, written by the importer
  provenance/<poet>/<slug>.json  copy-text, witnesses, level
canon/                           selection data, import batches, adjudications
essays/                          the essays book (same layout)
sources/excerpts/                the source spans each text was taken from
```

## Documentation

- [docs/expansion-plan.md](docs/expansion-plan.md): the plan: selection, the text pipeline, verification and release.
- [docs/expansion-research.md](docs/expansion-research.md): what was tested (source APIs, rights, selection signals) and what is still a lead.
- [docs/anthology-plan.md](docs/anthology-plan.md): scope and copyright rules.
- [docs/essays-plan.md](docs/essays-plan.md): the essays book.
- [docs/prior-art.md](docs/prior-art.md): similar anthologies, and how this one differs.
- [docs/tooling-survey.md](docs/tooling-survey.md): open-source EPUB and Kindle tooling, and text sources.

Working notes:
- [docs/pipeline-limitations.md](docs/pipeline-limitations.md): known faults in the pipeline.
- [docs/selection-leads.md](docs/selection-leads.md): poems proposed for selection.
- [canon/adjudications-review.md](canon/adjudications-review.md): witness differences waiting for review.

## External tools

| Tool | Why | Install (Windows) |
|---|---|---|
| Java 21 + [EPUBCheck](https://github.com/w3c/epubcheck) 5.4 | Validation; `build --check` runs it when the environment variable `EPUBCHECK_JAR` points at `epubcheck.jar` | `winget install EclipseAdoptium.Temurin.21.JRE`, then unzip EPUBCheck |
| [Calibre](https://calibre-ebook.com) | `ebook kindle` → AZW3, and a second renderer | `winget install calibre.calibre` |
| Kindle Previewer 4 | Amazon's reference renderer (free, not open source) | `winget install Amazon.KindlePreviewer --interactive` |
