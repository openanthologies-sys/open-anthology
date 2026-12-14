# Pipeline bugs and limitations found in the first-500 review

Written 2026-12-13 from an offline read of the repository (no source was fetched; `sources/cache/`
was empty, so nothing below was checked against a source page). Line counts given as "expected"
are **from memory** and are leads: confirm each against the source before acting. Companion file:
[selection-leads.md](selection-leads.md).

State at review: 363 poem files (101 core, 253 first-500, 9 `standard`); the last build reports
343 poems in the US edition and 307 in the life+70 edition. `canon/first-500-selection.csv` has
500 rows, of which 267 match an imported file by `work_id`.

## Status (2026-12-13, after the first repair pass)

- **A1, A2 fixed in the extractor and importer.** A repeated end anchor near the span is an error
  unless `end_occurrence` is given. Every Project Gutenberg and Wikisource span now records the verse
  lines next to it in the same run (`outside`); the importer refuses a span that cuts a poem unless
  the poem has `excerpt_of` or a `span_ok` reason, and the error names the corrected locator, which
  the extractor computes. Signatures, titles, dates, page-foot glosses and stanza numbers that
  continue the span's own sequence are handled.
- **A3 fixed.** A witness whose own span is cut gets `span_cut` and cannot make a poem level 2;
  `resolve_pg_witness` no longer stops at an Oxford Book gloss inside a poem.
- **Audit done** for all 363 poems, copy-texts and witnesses. Repaired by re-pointed locators (code,
  not hand edits): Mending Wall 11 to 45 lines, The Lamb 12 to 20, Helen of Kirconnell 4 to 40,
  La Belle Dame 44 to 48, Dryden's St Cecilia ode 54 to 64, Battle of the Baltic 63 to 72, Maud's
  lyric (its first two lines restored; now `excerpt_of: Maud`), and 15 witnesses cut at glosses or
  refrains. Declared rather than re-pointed: Summer Night (`excerpt_of: The Princess`), Lycidas,
  The Walrus and the Carpenter, When Icicles Hang, Sally in Our Alley (`span_ok`). All core poems
  are again at level 2 or 3. La Belle Dame's copy-text edition (DeWolfe 1884) misprints line 45
  ("And is this is why"); the scan check is recorded, and the poem should be re-pointed (rule 3).
  "Goe soule" (60 lines) was checked and is not cut in its source; its length is that edition's.
- **C1 fixed:** a section label printed as a title ("Book I", "Part II", "XXI") is shown as
  "Paradise Lost, Book I" in the heading, contents and indexes. **C3 fixed** (title casing).
  **C4 fixed:** edition citations from Project Gutenberg are built from the PG catalog and the
  title-page year, not copied title-page lines.
- **D, one fault fixed:** pages that set each verse line in its own paragraph (The Hunting of the
  Snark) now parse as lines; the poem is still to be re-imported. The footnote, illustration and
  `{{gap}}` faults recorded in the held files are already handled by the normalizer: those poems need
  only re-importing.
- Not done: the expected-length check from `works.csv` (the outside-span check covers the cases
  found), and sections B, C2, C5 to C8, E.

Fix section A before importing anything new: it affects poems already shipped at level 2 and 3.

## Status (2026-12-14, after the lead collection)

- **Leads imported:** about 740 poems from `docs/selection-leads.md`, in the `canon/imports/leads*`
  batches; poems still held are listed with their reasons in each batch's `-held.txt`. 29 poets
  were added to `canon/poets.csv`, and 85 poet pages were generated.
- **Normalizer VERSION 3** (`ebook_workshop/normalize.py`). The following are read as page apparatus in
  the parsing step, so typography still never changes a letter:
  - stanza numbers that count up (1, 2, 3 or i., ii.);
  - margin line numbers glued to a line ("315And");
  - braces;
  - a speaker label opening a song ("_Ami._");
  - section headings such as "II. _Rejection._";
  - Project Gutenberg footnote bodies and inline [A] markers;
  - Tyrwhitt's "[T. 12902." tags;
  - Skeat's variant-reading paragraphs (both "3565:" and "HEADING;" forms);
  - the Oxford Book's double gloss line.

  A first word set in capitals or with a drop capital ("SWeet", "I MUST") is read in sentence case.
  50 poems' texts changed, all re-derived offline; no level changed.
- **Still held:**
  - Blake's "And did those feet": margin numbers separated by a space ("20 Walk").
  - Tennyson's "Mariana": numerals on their own lines, a stray blank line, and the OCR slip "1 am".
  - The Mask of Anarchy: its scan pages are not proofread.
  - 18 Poe poems: Wikisource navigation text.
- **Known text faults** in imported poems:
  - Coleridge's lime-tree bower ("{Now") needs a scan emendation.
  - The Ballad of Reading Gaol has lost its drop-capital letter.
  - stevens/complacencies-of-the-peignoir-and-late is "Sunday Morning", titled by its first line.
- **Not done:**
  - title-page year detection in `locate`;
  - Library of Congress files have no `<div type="poem">`;
  - a witness that does not resolve is dropped without a message;
  - italics that run over several lines;
  - many `published` years are only upper bounds ("by 1900").
- **Owner decisions, 2026-12-14:**
  - A short edition (`selections/first-500.toml`, 500 poems in the US edition) and a full edition
    (`selections/full.toml`, every poem).
  - The Oxford Book's 1931 impression is held from every edition (`held_editions` in
    `anthology/book.toml`) until a poem's text is checked against a printing dated 1900.

## A. Wrong text shipped: poems cut short by repeated anchor lines

**A1. A start anchor with `occurrence=2` on a single-poem page starts inside the poem.** When a
poem's opening line recurs later in the same poem, the extractor (rightly) refused the ambiguous
anchor, and the locator was then given `occurrence=2`, which picks the later one. Found by
comparing line counts:

| Poem file | Tier, level | Lines imported | Expected (memory) |
|---|---|---|---|
| `robert-frost/mending-wall` | core, 3 | 11 | about 45 |
| `john-keats/la-belle-dame-sans-merci` | core, 2 | 44 | 48 (first stanza missing) |
| `william-blake/the-lamb` | core, 2 | 12 | 20 |

**A2. An end anchor that recurs stops at its first occurrence.** `extract.py` errors on a repeated
start anchor but silently takes the first match of a repeated end anchor (`end_occurrence`
defaults to 1). `anonymous/i-wish-i-were-where-helen-lies` ("Helen of Kirconnell", core, level 2)
has 4 lines; expected about 40. Any poem with a refrain or a repeated closing line is at risk.

**A3. Collation cannot see either fault**, because each witness is cut with the same anchors, so
the clipped witnesses agree with the clipped copy-text. "Mending Wall" is recorded with two
agreeing independent witnesses of 11 lines each and level 3.

Fixes to make:

- Extractor: a repeated end anchor is an error unless `end_occurrence` is given, the same as the
  start anchor. For `wikisource:` single-poem pages and title-bounded Project Gutenberg sections,
  report how many verse lines of the page or section fall outside the span, and fail when lines
  lie before the start or after the end without an explicit `excerpt_of`.
- Collation: locate each witness by first line and take the witness's own extent (to its next
  heading), not the copy-text's anchors; a witness longer than the copy-text is a substantive
  difference ("missing lines").
- Add an expected-length check: `works.csv` has a `lines` column that is empty for all 4,581 rows.
  Fill it from the anthology indexers (they know each entry's span) and from the copy-text page,
  and flag an import shorter than 80% of it.
- Audit every existing poem once the cache is refilled. Start with the 43 locators that carry
  `occurrence=` and with poems that have refrains. Further suspects by length (from memory):
  `walter-raleigh/goe-soule-the-bodies-guest` (60 lines; often printed with 78),
  `john-dryden/from-harmony-from-heavenly-harmony` (54; the ode has 63),
  `thomas-campbell/battle-of-the-baltic` (63; 72), `anonymous/cradle-song` (8).
- Add regression fixtures for the four confirmed cases.

## B. Selection data

**B1. The present-day signal only sees poems that have their own Wikidata item**, and the
chooser gives no floor place to a work without that signal. Results: the long tail of the 500 is
whatever has a Wikipedia article (hymns, bush ballads, curiosities), while famous poems inside a
collection or with no article never rank. Medieval lyrics and ballads in the Oxford Book cannot
fill their own floors (`period=The Middle Ages` 31 of 40, `anonymous` 7 of 40). Options: count the
poet's pageviews at a discount for works without an article; add the "most anthologized" checklists
of plan §1.3 (3), which were never built; let an owner-reviewed leads list
([selection-leads.md](selection-leads.md)) act as a signal of weight comparable to one anthology.

**B2. The 500 contains about 150 rows that cannot or should not be imported.** Examples in
`canon/first-500-selection.csv`: works not in the public domain or with no year (Tolkien, five
rows; Auden, four; Roethke; C. S. Lewis; David Jones; Hughes's "Harlem" and "Montage of a Dream
Deferred"); works not composed in English (Cavafy, Baranauskas, Akhundov, Iqbal, Devkota, Qu Yuan,
Gurajada Apparao); prose or whole books (Wilde's "The Portrait of Mr. W. H.", Crowley's *White
Stains*, "Dictes and Sayings of the Philosophers", *The Columbiad*, *Poly-Olbion*, *Hudibras*,
*Troy Book*, *The Earthly Paradise*); and items by people who are not poets (Tesla, Patton). Some
are already excluded in `canon/first-500-overrides.toml`, but the CSV was not regenerated, so it
still lists them. Fix the filters, then regenerate:

- language: require a positive English basis for every Wikidata-only work, not only on one branch
  of `blocked()`;
- kind: reject Wikidata items that are books, collections, prose, hymn tunes or songs unless an
  excerpt is named;
- rights: a row with empty `territory` must never be chosen (34 rows have none).

**B3. Wrong authors and regions from Wikidata.** Old English poems are credited to the editor of a
reader ("james-bright/the-battle-of-maldon"); Lydgate's *Fall of Princes* to Boccaccio; "In the
Sweet By-and-By" to the wrong person. Tolkien fills `floor:region=Africa` by birthplace. Region
should need more than place of birth (a tag with a source, as plan §1.2 says for voices).

**B4. Voice tags are missing, so floors read as unmet when the poets are present.**
`voice=labouring-class` is 0 of 2 although Clare and Burns are in the book; no poet is tagged
Indigenous. `poets.csv` `tags` needs filling, each with a source ID.

**B5. Selection and imports have drifted apart.** 96 poem files have a `work_id` slug that is in
no selection row (imported under a first-line slug or a different title), and 233 selection rows
have no file. `works.csv` `status` and `tier` are never updated (every row is `candidate`, tier
blank), so no command can answer "what is selected but not imported". Record the mapping
(`imported_as`) in data and have the importer update `status`.

**B6. Duplicate works in the index.** The same poem appears under several titles (Shakespeare
sonnets as `i-2`, `ii`, `xviii` and "Sonnet 18"; "Daffodils" and its first line; "The Tiger" and
"The Tyger"; "Ozymandias of Egypt"), and one duplicate import overwrote a core file once. The
first-line dedupe exists but ran after these rows were chosen; make it a hard check at choose time.

**B7. Bad data in signal files.** `wikidata-poems.csv` has a first line in Chinese for "In
Flanders Fields" (P1922 read without a language filter); a 1970 publication year for Burns's
"Comin' Through the Rye"; an OCR title "A Vtstt from St. Nicholas". Sonnet titles from the Oxford
Book index are bare roman numerals.

**B8. Period anthology coverage is narrow.** Ten books, English and American, 1861 to 1922. No
indexed source for: American verse before 1900 (Stedman was not found on Project Gutenberg),
Canada, Australia, Ireland, India, the Harlem Renaissance after 1922, Old and Middle English, or
women's anthologies. Candidate books to look for are listed in the leads file, part 3.

## C. Imported poems: metadata and presentation

**C1. Excerpts print a section label as the title.** "Book I" (*Paradise Lost*), "Part II" (*An
Essay on Criticism*), "Epistle I", "XXI", "Canto III", "First Sestiad", "Buke Eleuenth", "Section
35", "III". The reader needs "from *Paradise Lost*, Book I". `excerpt_of` exists on only 30 files;
check the builder prints it as the heading. `alfred-tennyson/maud` (72 lines, one lyric of the
poem) is an excerpt with no `excerpt_of`; so is the Oxford Book's cut of "Hymn on the Morning of
Christ's Nativity" if it prints the Hymn alone (216 lines).

**C2. Editors' titles and first-edition titles hide well-known poems.** "Summer Night" (Tennyson),
"The Last Sonnet" (Keats), "A Ditty" (Sidney), "The Parting" (Drayton), "Hope" and "Success"
(Dickinson), "Last Lines" (Emily Brontë), "Ubique", "Inexorable", "An Elegy Wrote in a Country
Church Yard", "The forward youth that would appear". The `title_evidence` rule was applied to the
core only. Apply it to all, and add an index of first lines so readers can find a poem under any
title.

**C3. Title casing is wrong where a heading was all capitals:** "Iii. the Dead", "L'allegro".

**C4. `edition` holds raw title-page or transcriber text** for some Project Gutenberg imports:
`blind-harry/...` begins "Transcriber's Note Italics are indicated by..."; Brooke's reads "1914
AND OTHER POEMS BY RUPERT BROOKE LONDON SIDGWICK & JACKSON LIMITED 3 ADAM STREET...". These print
on the Sources page.

**C5. 189 of 363 poems carry an upper-bound year** (`by YEAR` from the copy-text edition), so a
Renaissance lyric is dated 1861 and "Mending Wall" 1930. Rights are unaffected, but the dates
print, and order-by-date and the "published" line mislead. Source first-publication years from
the poet's collection or Wikidata, and print upper bounds as "by 1861", not "1861".

**C6. Copy-texts on low rungs.** Many first-500 poems follow Palgrave (32 dated 1861), the Oxford
Book, hymnals and school readers (*Poems That Every Child Should Know* for Raleigh's "The Lie", in
archaic spelling; *The Army and Navy Hymnal*; hymnal cuts of Watts and Wesley). Plan §3.4 rule 1
says these are never the copy-text when anything higher exists. `canon/copy-text-rungs.toml`
covers the core only. Record rungs for all, and re-point where a poet's edition exists.

**C7. Works far over the length limit were imported whole.** *Tristram of Lyonesse* (4,493 lines,
tier `standard`), *The Man Who Died Twice* (1,253), *Absalom and Achitophel* (1,031), *Mazeppa*
(869), Arnold's *Tristram and Iseult* (828), *The Rape of the Lock* (798), *The Grave* (767),
*Charmides* (666). Plan §1.6 sets about 700 lines. Nine files have tier `standard`, which no
selection file includes; decide whether they are in or out and prune (the roadmap already asks for
a prune command).

**C8. Per-poet balance is odd because of the article signal.** Wilde is represented by
"Charmides", "The Sphinx" and "The Harlot's House" but not his best-known poem; Tennyson by "The
Miller's Daughter"; Pound by two early ballads; Cummings by "Puella Mea" only; Robinson by a
1,253-line narrative. The leads file lists the expected poems for each.

## D. Normalizer and extractor faults already recorded in held files

These block poems that are selected and located (`canon/imports/*-held.txt`); fixing them recovers
poems without new research.

- Wikisource pages that set each verse line as its own `<p>`: every line becomes a stanza
  (*The Hunting of the Snark*).
- Project Gutenberg school editions: trailing line numbers after a single space and
  `[Footnote N: ...]` blocks are kept as verse ("The Present Crisis").
- `[Illustration: ...]` captions kept as stanzas (Riley).
- Oxford Book indexer: an entry's last line recorded mid-poem, so the span stops early ("The Old
  Cloak"). This is the same class as A2: check every indexer-made span.
- Oxford Book entries that are unmarked cuts of longer poems ("A Song to David", the chorus from
  *Hellas*): need `excerpt_of`.

## E. Things to test before the modernist leads are imported

- **Typography that is the poem.** Cummings (lower case, spacing, broken words), Williams's
  stepped lines, Pound, Marianne Moore's syllabic indents, Stein. The normalizer converts quotes
  and dashes and re-bases indentation; the title-caser would capitalise Cummings's titles. Add
  fixtures before importing any of them.
- **Dialect apostrophes** (Dunbar, Burns, Barnes, McKay's Jamaican poems, MacDiarmid): the
  curly-quote rule for leading apostrophes needs tests on these.
- **Old and Middle English characters** (thorn, yogh, eth, macrons) through normalizer, EPUB fonts
  and Kindle.
- **Rights traps to add to `rights_notes.toml`** (all leads; confirm each): poems first printed
  long after the poet's death from manuscript (Edward Taylor, 1939; Smart's *Jubilate Agno*, 1939;
  Tuckerman's "The Cricket", 1950; much of Gurney, Clare and Dickinson; Hopkins is safe from the
  1918 edition only; Owen from the 1920 edition, not Blunden's of 1931; Rosenberg from the 1922
  edition); later revised texts of early poems (Auden, Moore's "Poetry", Yeats's revisions,
  Ransom); 1931 and later printings of 1920s poems (Hart Crane's *Collected Poems*, Lawrence's
  *Last Poems* of 1932, Millay's *Fatal Interview* of 1931, Williams's "This Is Just to Say" of
  1934). The life+70 edition also needs the translator's or editor's death year for translations
  and for edited Old English texts.
- **Unrenewed US works** (roadmap §2.3) are still not modelled.
