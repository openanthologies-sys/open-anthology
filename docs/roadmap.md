# Roadmap: long-term goals

Written 2026-12-08 after the first complete builds of both books. This is a list of what to do
next and what to wait for, not a schedule. Dates, titles and translators below that carry no source
ID are **leads from memory**: confirm each from a source before it enters project data
(`CLAUDE.md`, "machines copy; people and agents only point").

## 1. Where the two books stand

| Book | State | Branch |
|---|---|---|
| Poetry, *An Open Anthology of Poetry in English* | Core 100 complete at level 2 or 3; expansion towards 500 in progress | `claude/core-100-560850` |
| Essays, *One Hundred Essays* | 100 essays and 6 short pieces, about 603,000 words, all level 1; final selection made by hand on 2026-12-08 | `claude/essays-100-e76171` |

Neither branch is merged to `main`. The essays branch was cut from the poetry branch and adds
`essays/` plus additive changes to shared modules, so merge poetry first, then essays.

## 2. Texts to source or proofread

These were wanted for the essays book and dropped only because no proofread text exists on Project
Gutenberg, Standard Ebooks or scan-backed Wikisource. `docs/essays-report.md` records what was
searched for each.

### 2.1 Three routes

1. **Proofread on Wikisource.** Upload or find the scan, proofread the pages to quality 3 or 4, and
   import by the existing `wikisource:` locator. Slowest, but the result is public and needs no new
   rule. Best for short periodical pieces.
2. **Local OCR with the owner's proofreading.** Take the Internet Archive scan and its OCR text,
   have the owner correct it against the page images, and commit the corrected text with the scan
   reference. This needs a new rule in `docs/essays-plan.md` (the first exception to "proofread
   sources only") and a way to record who proofread what. Not yet approved.
3. **Pipeline work.** Some texts exist but the extractor or normalizer cannot yet read them.

### 2.2 Queue, most wanted first

| Work | What exists | Route |
|---|---|---|
| Zora Neale Hurston, "How It Feels to Be Colored Me" (1928) | periodical scan only | 1 or 2 |
| Langston Hughes, "The Negro Artist and the Racial Mountain" (1926) | periodical scan only | 1 or 2 |
| W. E. B. Du Bois, "Criteria of Negro Art" (1926) | periodical scan only | 1 or 2 |
| Elizabeth Cady Stanton, "The Solitude of Self" (1892) | Wikisource page not backed by a scan | 1 |
| Muhammad Iqbal, *The Reconstruction of Religious Thought in Islam* (1930) | Wikisource lectures marked no-scan; Internet Archive | 1 or 2 |
| S. Radhakrishnan, *The Hindu View of Life* (1927) | Internet Archive only | 2 |
| Ernest Renan, "What Is a Nation?" (English by 1896) | Internet Archive only | 2 |
| Giuseppe Mazzini, *The Duties of Man* | Internet Archive; unscanned transcriptions online | 2 |
| Wang Chong, *Lun Heng*, tr. Forke (1907) | Internet Archive only | 2 |
| Mencius, Book VI part 1, tr. Legge | no level-1 text; an unattributed web transcription | 2 |
| José Enrique Rodó, *Ariel*, tr. Stimson (1922) | Internet Archive only | 2 |
| Hu Shih, English essays 1919 to 1930; Fung Yu-lan, "Why China Has No Science" (1922) | periodicals; one unscanned Wikisource page | 1 or 2 |
| Edward Wilmot Blyden, "Mohammedanism and the Negro Race" (1887) | Wikisource author page lists it without pages | 1 |
| Halide Edib, *Turkey Faces West* (1930); Ibn Battuta, tr. Gibb (1929); Usama ibn Munqidh, tr. Hitti (1929) | Internet Archive only | 2 |
| Spinoza, *Theologico-Political Treatise* ch. 20, tr. Elwes | PG text is a sentence-numbered edition | 3 |
| Ahad Ha'am, *Selected Essays*, tr. Simon (PG #67667) | the mirror timed out repeatedly | 3: retry |
| Kant, "What Is Enlightenment?" | only a 1963 translation on Wikisource | find a pre-1931 translation |
| Carlyle, "Signs of the Times"; Hazlitt, "On the Pleasure of Hating" | not in the PG or SE editions used | 1, or another edition |
| Keynes, "Economic Possibilities for Our Grandchildren" (1930 printing); Haldane, "On Being the Right Size" (1926) | periodical scans only | 1 or 2; or wait (§3) |
| Kamo no Chomei, *Hojoki*; Yoshida Kenko, *Essays in Idleness*; Sei Shonagon | no proofread text; Waley's Sei Shonagon interleaves his own prose | 1 or 2 |
| Locke, *A Letter Concerning Toleration*; Galileo, Letter to the Grand Duchess; Olympe de Gouges; Judith Sargent Murray; William Apess; Eugene Debs, statement to the court; Sojourner Truth, the 1851 report | none found | search again; 1 |

### 2.3 Unrenewed US works

A work first published in the United States between 1931 and 1963 whose copyright was not renewed is
already in the public domain there. The pipeline's rights check does not model this. Adding a
renewal lookup (the Stanford renewal database covers books; periodicals need the Catalog of
Copyright Entries) could open essays from American magazines of the 1930s to 1950s. This is a lead:
check the rule and the data sources before building on it.

## 3. What enters the US public domain, and when

On 1 January each year, works published 96 years earlier enter the US public domain. `as_of` in each
`book.toml` drives the check, so a rebuild in the new year admits them. The candidates below are
leads from memory: confirm publication years.

| From | Published in | Essays worth checking | Poetry worth checking |
|---|---|---|---|
| 1 Jan 2027 | 1931 | Orwell, "A Hanging"; Keynes, *Essays in Persuasion* (with "Economic Possibilities"); *Symposium on Chinese Culture*, ed. Sophia Chen Zen | Owen's 1931 edition; Frost and Millay poems of 1931 |
| 1 Jan 2028 | 1932 | Woolf, *The Common Reader: Second Series* ("How Should One Read a Book?"); Russell, "In Praise of Idleness" (magazine printing); Ortega y Gasset, *The Revolt of the Masses* in English; the Loeb Seneca *Moral Essays* vol. 2 | |
| 1 Jan 2029 | 1933 | Jung, *Modern Man in Search of a Soul* in English | Yeats, *The Winding Stair and Other Poems* |
| 1 Jan 2030 | 1934 | Hu Shih, *The Chinese Renaissance*; Fukuzawa's *Autobiography* in English | |
| 1 Jan 2031 | 1935 | Russell, *In Praise of Idleness* (the book); Lin Yutang, *My Country and My People* | Stevens, *Ideas of Order* |
| 1 Jan 2032 | 1936 | Orwell, "Shooting an Elephant" | |
| Later | | Woolf, *The Death of the Moth* (1942): 2038. Orwell, "Politics and the English Language" (1946): 2042 | Auden, later Eliot, later Stevens |

Each December: list that year's candidates, locate texts, and rebuild after 1 January with `as_of`
raised. Editions published outside the US follow the same 95-year rule for US purposes.

For a life+70 edition the test is the author's (and translator's) death year: authors who died in
1956 enter on 1 January 2027 (Mencken, Beerbohm), 1957 the year after, and so on. The essays book
records life+70 status but does not yet build that edition.

## 4. Essays book: open work

- **Second-source collation.** No essay has been compared against another source. Run it and report
  the differences; under plan decision E4 the copy-text stands.
- **Thin traditions.** Hindu, Jewish, conservative, Buddhist, pragmatist, Japanese and Indigenous
  writing each rest on a single work. Africa has two authors and Latin America three, one of them
  a 979-word address. §2 is the way to fix this.
- **Short pieces.** Six works under 1,000 words are in the book but not counted in the hundred.
  Replace Mozi, Liang Qichao and Nabuco with fuller texts when sources allow.
- **Years.** Some first-publication years are still upper bounds from the copy-text edition.
- **Life+70 edition** and an essays cover variant are not built.
- **Title.** *One Hundred Essays* is a working title.

## 5. Poetry book: open work

- **Scale.** Grow from the Core 100 towards about 500 in period batches, importing whole
  collections where one source covers a poet.
- **Unmet floors.** Women poets, Black poets, medieval and anonymous verse, the eighteenth century,
  Wales, Canada, Africa and Indigenous North America are all under their floors
  (`canon/core-selection-unmet.txt`).
- **Titles.** Several poems carry a first line, a section heading or an editor's title in place of
  the familiar one.
- **Going public.** Owner's decision (2026-12-13): the repository goes public on a separate GitHub
  account the owner creates. Public scaffolding (licences, issue forms, release workflow) is in
  `docs/expansion-plan.md` and is not built.

## 6. Shared pipeline

- Merge both branches to `main`.
- A prune command: dropping a work from a selection still means deleting its files by hand.
- The rights module: unrenewed US works (§2.3) and a yearly "newly public domain" report (§3).
- If route 2 in §2.1 is approved: a verification level for owner-proofread OCR, with the scan
  reference and the proofreader recorded.
