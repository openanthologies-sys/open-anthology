# Plan: an open anthology of poetry in English

Working title: **An Open Anthology of Poetry in English**. Don't use "Norton" anywhere in the
title or marketing.

## Scope

- English-language poetry from the beginnings to early modernism. Older-language poems
  (Old English, Middle Scots, etc.) appear in public-domain translations or original-text editions.
- About **1,200–1,800 poems by 250–350 poets**, the same order of magnitude as the Norton.
- Arranged **chronologically by poet's birth year**, grouped into periods (see `anthology/book.toml`).

## Copyright rules (enforced by `ebook_workshop/rights.py`)

As of 2026:

| Territory | Rule | Cutoff in 2026 |
|---|---|---|
| United States | Published 95+ years ago | Published **1930 or earlier** |
| Life + 70 (EU, UK, …) | Author dead 70+ years | Author died **1955 or earlier** |

Both cutoffs move forward every 1 January (`as_of` in `book.toml`).

- `ebook build --territory us` includes everything PD in the US, such as Frost's *North of Boston*
  (1914) and Eliot's *The Waste Land* (1922). Those poets aren't PD under life + 70, so on KDP
  that edition must be **restricted to US territory**.
- `--territory world` (the default) also requires life + 70. It drops Frost, Eliot, Stevens,
  Pound, Moore, W. C. Williams and others.
  - It keeps Yeats (d. 1939), Hardy (d. 1928), Owen (d. 1918), Dickinson, Hopkins and others.
- Traps:
  - **Posthumous editions.** Dickinson's 1890s printed texts are PD. The restored Johnson (1955)
    and Franklin (1998) texts are not. Hopkins (Bridges, 1918) is fine.
  - **Modern editions of old poems.** A 1990s edited or modernized Chaucer is copyrighted.
    Use pre-1931 editions or do our own modernization.
  - **Translations** carry their own copyright. Use pre-1931 translations only.
  - Every poem records `published` and `source`, so it can be audited.

## Text policy

- Each poem follows one named source edition (`source`, `source_url` in its front matter) and is
  marked `verified: yes` only after a line-by-line check against page scans (Wikisource,
  Internet Archive, HathiTrust).
- Normalize typography (curly quotes, em dashes, ellipses). Keep the source's spelling, except for
  a deliberate, documented modernization policy for 16th–17th-century texts (as Norton does).
  Chaucer and Spenser stay in original spelling, with glosses.

## Original editorial apparatus

This is what makes it better than the 1900–1912 anthologies, and what qualifies it as
"(Annotated)" under KDP's public-domain rules:

- Poet headnotes (100–250 words, written fresh)
- Glosses and footnotes for archaic words and allusions (format still to be designed: inline
  `[^1]` markers rendered as EPUB 3 popup footnotes, which Kindle supports)
- Period introductions
- A short essay on versification
- Indexes of first lines, titles and poets (already generated)

## Distribution

- **Personal use:** Send to Kindle with the EPUB directly, or Calibre to AZW3 to USB.
- **KDP:** PD content must be differentiated: the title gets the "(Annotated)" tag and the
  annotations must be substantial. Plain reprints of freely available texts are refused. PD titles
  aren't eligible for KDP Select or every royalty option, and KDP can't set a permanent price of
  $0. Free distribution works better through a project website, Standard-Ebooks-style, or a
  GitHub release.
- KDP needs a raster cover (JPEG, at least 1600×2560). That isn't generated yet.

## Pipeline

1. **Canon list.** Spreadsheet or CSV of candidate poets (birth/death years) and poems (first
   publication year), scored by how often they appear across the PD anthologies listed in
   `docs/prior-art.md`.
2. **Ingestion.** Importers for Gutenberg HTML, Standard Ebooks EPUBs and Wikisource pages that
   write `anthology/poems/<poet>/<poem>.txt` with source metadata. Raw downloads are cached in
   `sources/` (git-ignored).
3. **Verification pass** against scans, then flip `verified: yes`.
4. **Apparatus.** Headnotes, glosses, period intros.
5. **Build, then QA.** `ebook build` → `ebook check` (internal checks + EPUBCheck) → Kindle
   Previewer → `ebook kindle` (AZW3).

## Milestones

- [x] M0: project scaffold, source format, EPUB 3 builder, indexes, rights filter, sample poems
- [x] M1a: install EPUBCheck, Calibre and Kindle Previewer. The sample passes EPUBCheck 5.4 with no errors or warnings, and Calibre converts it to AZW3.
- [ ] M1b: check the sample visually in Kindle Previewer on device profiles (Paperwhite, Scribe, phone)
- [ ] M2: canon list (poets and candidate poems, with dates)
- [ ] M3: importers (Gutenberg, Standard Ebooks, Wikisource) and typography normalizer
- [ ] M4: footnote and gloss support, cover generation
- [ ] M5: full text ingestion and verification
- [ ] M6: apparatus writing, final QA, release
