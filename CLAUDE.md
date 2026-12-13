# ebook-workshop

Read `docs/expansion-plan.md` before starting work; it has the work packages and the rules below in full. `docs/expansion-research.md` records which facts were tested and which are only leads.

- **Machines copy; people and agents only point.** Never type, recall, complete or correct poem text. Text enters through the import pipeline from a cached source, by locator. If an import is wrong, fix the locator, extractor or normalizer, or add an emendation with scan evidence.
- Never put a date, place or publication fact into project data without a source ID (Wikidata QID, catalog number, title-page URL).
- Don't write prose for the book. Poet notes are a fact line generated from Wikidata plus, optionally, an attributed quotation from a public-domain reference work, extracted by locator. Never copy notes from modern anthologies or from RPO.
- The seven sample poems and headnotes in `anthology/` were typed from memory for the scaffold. They are to be replaced through the pipeline (plan WP10), not patched.
- Every poem needs `published` (first publication year) and `source`. Never add a poem without a public-domain basis (see `docs/expansion-plan.md` §3.7 and `docs/expansion-research.md` §2).
- The builder (`ebook_workshop/`) is stdlib-only Python 3.11+, importers included.
- Run: `python -m ebook_workshop build --check`; tests: `python -m unittest`.
- Output target is EPUB 3 + NCX. Kindle conversion happens downstream (Send to Kindle or Calibre AZW3).
- Fetch politely: serial, cached, at least 2 s apart per host; Project Gutenberg from a mirror and the catalog CSV, never by crawling gutenberg.org.
- Don't create a remote, push, publish a release or open an account. Those are the owner's decisions. Owner's decision (2026-12-13): this repo (poems and the essays book) will be public, hosted on a separate GitHub account the owner creates; the owner makes that switch, never an agent. Record decisions as `owner`, never a personal name, and keep local paths and personal details out of tracked files. Work kept private lives in a separate private clone, not here; don't mention it in tracked files.
- The cover is `anthology/cover.jpg`, exported from `covers/cover-d-ring.svg` by `covers/export_cover.ps1` (regenerate the SVGs with `python covers/make_covers.py`).
