# Essays anthology: plan and research

Status: plan written 2026-12-06 for an implementing agent. A second book in this repo, built with the
poetry anthology's pipeline. Read `docs/expansion-plan.md` and `docs/core-100-report.md` first for the
pipeline and its vocabulary; this document only says what is different.

## 1. What the book is

One hundred short prose works, all in the public domain in the United States, that are still worth
reading now. The owner's brief:

- Short prose that **defined new and lasting ideas**, **reframed thinking on a subject**, and is
  **well written**.
- Two strands. **Lineage**: writings our present worldview descends from and that still repay a
  visit. **Branch**: writings from a tradition that was not taken up, or was set aside, and may be
  worth reconsidering.
- Translations are welcome without a quota, as long as the translation is good and itself public
  domain.
- The book is **mostly for the owner's own reading**. Owner's decision (2026-12-13): it may be
  public with the poetry repo.

"Essay" is read broadly: essays, lectures, speeches, letters, pamphlets, dialogues, and
self-contained chapters. Fiction, verse and scripture are out. Working title: *One Hundred Essays*
(the owner may rename it; keep the title in one place, `essays/book.toml`).

## 2. Decisions already made

| # | Decision |
|---|---|
| E1 | Built for one reader; public with the repo (owner, 2026-12-13). No agent creates a remote, pushes, releases or opens an account. Same rule as `CLAUDE.md`. |
| E2 | **Rights gate: public domain in the US** as of the build year (published by 1930 in 2026; by 1931 from 1 Jan 2027). For a translation, the *translation* must also pass. Record `life70` status per work but do not gate on it. |
| E3 | **Machines copy.** Essay text enters only by locator through fetch, extract and normalize, exactly as poems do. Never type, recall, complete or correct text. |
| E4 | **Shipping gate is level 1**: one proofread source (Project Gutenberg, Standard Ebooks, or Wikisource at proofread quality 3 or 4). A second witness is collated when one is cheap to find and the result is *reported*, not required. This is looser than the poetry gate on purpose; see §6. |
| E5 | **No written prose.** Each essay gets a generated fact line (author, dates, first publication, translator, source) and theme tags. No introductions, summaries or "why it matters" notes. |
| E6 | **Selection is curated, then checked by data.** The longlist in §4 is the starting pool. The agent may add candidates but must record each addition and its reason in `essays/canon/longlist.csv`. |
| E7 | **Whole works or cuts at the source's own boundaries.** An excerpt is a chapter, section, numbered letter or numbered paper named by locator. Never cut inside a section by judgment. |
| E8 | **Length.** Target 1,500 to 12,000 words. Hard cap 20,000 per work. Whole book between 450,000 and 650,000 words. |
| E9 | **At most three works per author**; aim for at least 70 authors. |
| E10 | Stdlib-only Python, polite fetching, PG from the mirror and catalog CSV. Same as the poetry work. |

## 3. Selection

### 3.1 Tests for a place in the hundred

A work needs all three:

1. **Idea**: it introduced, crystallised or sharply reframed an idea that is still in use or still
   argued over. Record which, as a tag from §3.3, not as a sentence.
2. **Writing**: it is read for its prose, not only cited. Evidence, any one of: it appears in a
   pre-1931 essay anthology indexed as a signal (§3.2); it has a Standard Ebooks edition; its
   Wikipedia article exists in 15 or more languages.
3. **Readable alone**: it stands without the rest of a book or a course of lectures around it.

### 3.2 Signals (data, as in `canon/`)

Put these under `essays/canon/signals/`, one CSV per source, using the existing indexer pattern.

- Table-of-contents indexes of public-domain essay anthologies. Catalog-confirmed on Project
  Gutenberg: *Harvard Classics* vol. 28 *Essays English and American* (#21962); *The Oxford Book of
  American Essays* (#40196); *A Century of English Essays* (#32267); *Modern Essays*, ed. Morley
  (#38280). Leads to look up in the catalog: other Harvard Classics essay volumes (27, 32, 34, 37),
  *English Essays from Sidney to Macaulay*, *Selected English Essays* (Peacock), *The World's Best
  Essays* (Brewer).
- Present-day signals: Wikipedia pageviews and sitelink counts for the work's own article, through
  the existing `wikidata.py` and pageview code. Many essays have no article of their own; a missing
  signal is not a mark against a work here.
- Standard Ebooks catalogue membership.

Signals inform the choice. They do not make it: the poetry Core 100 showed that a pool drawn from a
few old anthologies misses much of what matters now.

### 3.3 Coverage targets

Write these into `essays/canon/coverage-targets.toml` and report against them. They are floors, and
an unmet floor is reported, not papered over.

| Axis | Floor |
|---|---|
| Strand | lineage 55 to 70; branch 30 to 45 |
| Translated | at least 25 |
| Outside Europe and North America (origin of the author's tradition) | at least 12 |
| Women | at least 15 |
| Before 1600 | at least 12 |
| 1600 to 1799 | at least 15 |
| 1800 to 1899 | at least 25 |
| 1900 to 1930 | at least 15 |
| Themes | at least 5 in each of: self and conduct; knowledge and science; politics and liberty; justice and equality; economy and work; religion and doubt; art and writing; nature and place; death and time; technology and the future |

Tags are data: `strand`, `themes` (one to three), `form` (essay, speech, letter, dialogue, lecture,
pamphlet, chapter), `language` (original), `translator`.

## 4. Longlist (leads)

About 190 candidates. **Everything in this section is a lead from memory**: titles, years and
translators must be confirmed from a source before they enter project data. A Gutenberg number
marked `#` was confirmed to exist in `pg_catalog.csv` on 2026-12-06 with the stated author or
translator; that the essay is inside that book is still to be tested. `L` is lineage, `B` is branch.

### Antiquity and the classical traditions

- Plato, *Apology*, tr. Jowett (#1656) L
- Plato, the cave, *Republic* VII opening section, tr. Jowett L
- Thucydides, Pericles' funeral oration; the Melian dialogue, tr. Crawley (#7142) L
- Aristotle, *Nicomachean Ethics* VIII (friendship), a pre-1931 translation L
- Epicurus, Letter to Menoeceus, in Diogenes Laertius X, tr. Yonge (#57342) B
- Zhuangzi, "The Identity of Contraries" and "Autumn Floods", tr. Giles (#59709) B
- Mozi, "Universal Love", tr. Legge, in *The Chinese Classics* vol. 2 prolegomena (#2941 is the
  prolegomena volume; check which) B
- Mencius, on human nature (Book VI part 1), tr. Legge B
- The Buddha, the Fire Sermon, tr. Warren, *Buddhism in Translations* (1896) B
- Cicero, *On Old Age* or *On Friendship*, tr. Shuckburgh (#2808) L
- Lucretius is verse: out.
- Seneca, *On the Shortness of Life*, tr. Stewart (Bohn, *Minor Dialogues*, 1889; Wikisource). The
  Loeb translation is 1932 and fails the gate. L
- Seneca, Letters 7, 47 (on slaves), 88, tr. Gummere (Loeb 1917 to 1925; Wikisource) L
- Epictetus, *Enchiridion*, tr. Higginson (#45109) or Long (#10661) L
- Plutarch, "On Contentedness of Mind" or "Consolation to His Wife", tr. Shilleto (#23639) L
- Marcus Aurelius, *Meditations* Book II, tr. Long (#6920, #15877) L
- Lucian, "The Way to Write History" or "Hermotimus", tr. Fowler (#6327 and following) B
- Longinus, *On the Sublime* (selected chapters), tr. Havell or Roberts L
- Augustine, *Confessions* II (the pear theft) or XI (time), tr. Pusey (#3296) L
- Boethius, *Consolation* Book II prose sections, tr. James (#14328) L

### Medieval to 1600

- Al-Ghazali, *Deliverance from Error*, tr. Field as *The Confessions of Al Ghazzali* (#58977) B
- Sei Shonagon, *Pillow Book* selections, tr. Waley 1928 (#76016) B
- Kamo no Chomei, *Hojoki*, tr. Dixon (1892) or Sadler (1928) B
- Yoshida Kenko, *Essays in Idleness*, tr. Porter (1914) or Sansom (1911), selected sections B
- Maimonides, *Guide for the Perplexed*, a chapter, tr. Friedlander B
- Petrarch, "The Ascent of Mont Ventoux", tr. Robinson (1898) L
- Christine de Pizan: no pre-1931 translation known; skip unless found.
- Machiavelli, *The Prince* chs. 15 to 18, tr. Marriott (#1232) L
- Erasmus, a section of *The Praise of Folly*, tr. Wilson (#9371), or "Dulce bellum inexpertis" B
- Thomas More: fiction-adjacent; skip.
- Montaigne, tr. Cotton, ed. Hazlitt (#3581 and following; complete in #3600, to confirm): "Of
  Cannibals"; "That to Study Philosophy Is to Learn to Die"; "Of the Education of Children"; "Of
  Friendship"; "Of Solitude"; "Of Experience" (long; check length) L
- Bacon, *Essays* (#575): "Of Studies", "Of Truth", "Of Death", "Of Revenge"; the Idols, from
  *Novum Organum* I aphorisms 38 to 68 L
- Sidney, *Defence of Poesie* (#1962): over the length cap; skip or note.

### 1600 to 1799

- Galileo, Letter to the Grand Duchess Christina, if a pre-1931 translation exists L
- Descartes, *Discourse on Method* parts 1 to 4, tr. Veitch L
- Pascal, the wager and "the thinking reed", *Pensées*, tr. Trotter (#18269) L
- Milton, *Areopagitica* (#608); near the cap L
- Browne, *Hydriotaphia* ch. 5 (#586) B
- Margaret Cavendish; Mary Astell, *A Serious Proposal* extract: check sources B
- Locke, *Letter Concerning Toleration* (over cap; consider an excerpt at its own divisions) L
- Swift, *A Modest Proposal* (#1080) L
- Addison and Steele, *Spectator* papers (#12030): e.g. No. 10, No. 26 (Westminster Abbey), No. 69
  (the Royal Exchange) L
- Johnson, *Rambler* No. 4 (fiction), No. 60 (biography); *Idler* No. 31 or 103 (#11397, #43656,
  #12050) L
- Hume, "Of the Standard of Taste"; "Of Miracles" (*Enquiry* X); "Of Suicide" (#36120, #53791) L
- Voltaire, *Philosophical Dictionary* entries: "Tolerance", "Fanaticism" (#18569) L
- Rousseau, *Discourse on the Arts and Sciences* part 1, tr. Cole B
- Adam Smith, *Wealth of Nations* I.1 to I.2 (division of labour) (#3300) L
- Kant, "What Is Enlightenment?" (find a pre-1931 translation; Wikisource lead); *Perpetual
  Peace*, tr. Campbell Smith (#50922), preliminary and definitive articles L
- Burke, a section of the *Reflections*; Paine, *The Crisis* No. 1 (#3741) L
- Madison, *Federalist* No. 10 and No. 51 (#1404) L
- Jefferson, Declaration of Independence; Virginia Statute for Religious Freedom L
- Wollstonecraft, *Vindication of the Rights of Woman* ch. 2 (#3420) L
- Judith Sargent Murray, "On the Equality of the Sexes" (1790) L
- Olympe de Gouges, *Declaration of the Rights of Woman*: translation lead L
- Malthus, *Essay on Population* chs. 1 to 2 (#4239) L
- Condorcet, tenth epoch of the *Sketch*, a pre-1931 translation B

### 1800 to 1899

- Wordsworth, Preface to *Lyrical Ballads* (#16550) L
- Lamb, "Dream-Children", "A Dissertation upon Roast Pig", "The Superannuated Man" (#10343) L
- Hazlitt, "On the Pleasure of Hating", "On Going a Journey", "The Indian Jugglers", "On the
  Feeling of Immortality in Youth" (#3020, #39269) L
- De Quincey, "On the Knocking at the Gate in Macbeth" (#10708) L
- Shelley, *A Defence of Poetry* (#5428) L
- Carlyle, "Signs of the Times" B
- Tocqueville, "Unlimited Power of the Majority" (vol. 1 ch. 15) and "What Sort of Despotism
  Democratic Nations Have to Fear" (vol. 2), tr. Reeve (#815, #816) L
- Leopardi, "Dialogue between Nature and an Icelander", tr. Edwardes (#52356) B
- Emerson, "Self-Reliance", "Circles", "Experience", "The American Scholar" (#2944, #2945, #16643) L
- Thoreau, "Civil Disobedience" (#71), "Walking" (#1022), "Life Without Principle" L
- Margaret Fuller, "The Great Lawsuit" (over cap) or a section of *Woman in the Nineteenth
  Century* (#8642) L
- William Apess, "An Indian's Looking-Glass for the White Man" (1833) B
- Douglass, "What to the Slave Is the Fourth of July?" (1852); check #99 and Wikisource L
- Declaration of Sentiments (1848); Stanton, "The Solitude of Self" (1892) L
- Sojourner Truth's 1851 speech: the familiar text is a later rewriting. Use only the 1851
  *Anti-Slavery Bugle* report if a proofread source exists; otherwise skip. L
- Lincoln, Lyceum Address; Second Inaugural; Gettysburg Address (#2653 to #2659) L
- Poe, "The Philosophy of Composition" (#55749) L
- Bastiat, "That Which Is Seen, and That Which Is Not Seen" (#15962); "The Candlemakers'
  Petition" (#44145 or #20161) L
- Schopenhauer, tr. Saunders: "On Thinking for Oneself", "On Noise", "On the Sufferings of the
  World", "On Reading and Books" (#10714, #10732) B
- Kierkegaard, selections tr. Hollander 1923 (#60333) B
- Mill, *On Liberty* ch. 2 (long; check) or ch. 3 (#34901); *Subjection of Women* ch. 1 (#27083) L
- Harriet Taylor Mill, "Enfranchisement of Women" (1851) L
- Marx and Engels, *Manifesto* part 1, tr. Moore 1888 L
- Darwin, *Origin* ch. 14 "Recapitulation and Conclusion" (#1228) L
- T. H. Huxley, "On a Piece of Chalk" (#16729); "Evolution and Ethics" (#2940) L
- Samuel Butler, "Darwin among the Machines" (1863; check #3279 *Canterbury Pieces*) B
- Newman, *Idea of a University* Discourse V (#24526) B
- Arnold, "Sweetness and Light" (*Culture and Anarchy* ch. 1) (#4212) L
- Ruskin, "Traffic" (#26716); "The Nature of Gothic" (over cap) B
- Pater, Conclusion to *The Renaissance* (#2398) L
- Clifford, "The Ethics of Belief" (#50189) L
- Peirce, "The Fixation of Belief"; "How to Make Our Ideas Clear" (#65274) L
- William James, "The Will to Believe" (#26659); "On a Certain Blindness in Human Beings" and
  "What Makes a Life Significant" (#16287); "The Moral Equivalent of War" (#20768) L
- Nietzsche, "On Truth and Falsity in Their Ultramoral Sense", tr. Mügge (#51548) B
- Tolstoy, *A Confession* (over cap; chapters 1 to 4 as a unit?), "Patriotism and Government", "A
  Letter to a Hindu", tr. Maude; find sources B
- Dostoevsky, Pushkin speech: translation lead B
- Stevenson, "An Apology for Idlers", "Aes Triplex" (#386) L
- Morris, "Useful Work versus Useless Toil" (#3053) B
- Wilde, "The Soul of Man under Socialism" (#1017); "The Decay of Lying" (#887) B
- Kropotkin, "Law and Authority"; *Mutual Aid* conclusion (#4341) B
- Holmes Jr., "The Path of the Law" (#2373) L
- Warren and Brandeis, "The Right to Privacy" (1890) L
- Anna Julia Cooper, "Womanhood a Vital Element" (#61741) L
- Ida B. Wells, *Southern Horrors* (#14975) L
- Booker T. Washington, Atlanta Exposition Address (*Up from Slavery* ch. 14, #2376) L
- Vivekananda, Chicago addresses (1893) B
- José Rizal, "The Indolence of the Filipino", tr. Derbyshire (#6885) B
- Alice Meynell, "The Rhythm of Life" (#1276) B
- Veblen, "Conspicuous Consumption" (*Leisure Class* ch. 4, #833) L
- Jane Addams, "The Subjective Necessity for Social Settlements" (1892) L
- Twain, "Fenimore Cooper's Literary Offenses"; "Corn-pone Opinions" (published 1923; #68604) L

### 1900 to 1930

- Du Bois, "Of Our Spiritual Strivings" (#408); "The Souls of White Folk" (#15210); "Criteria of
  Negro Art" (1926) L
- Zitkala-Ša, "Why I Am a Pagan" (1902; in #10376 as "The Great Spirit", to confirm) B
- Okakura, "The Cup of Humanity" (*Book of Tea* ch. 1, #769) B
- Russell, "A Free Man's Worship" (#25447) L
- Chesterton, "A Piece of Chalk", "On Lying in Bed" (#8092); "The Ethics of Elfland" (#130) B
- Poincaré, "Mathematical Creation", tr. Halsted (#39713) L
- Freud, a short paper in a pre-1931 translation (Brill, or *Collected Papers* 1924 to 1925) L
- Gandhi, *Hind Swaraj* chapters on civilisation and passive resistance (#40461) B
- Tagore, "Nationalism in the West" (#40766) B
- Emma Goldman, "Anarchism: What It Really Stands For" (#2162) B
- Charlotte Perkins Gilman, *Women and Economics* ch. 1 (#57913) L
- Helen Keller, *The World I Live In*, a chapter (#27683) B
- Jack London, "What Life Means to Me" (#4953) B
- Randolph Bourne, "Trans-National America" (#69426); "The Handicapped" (#67628); "The State"
  (#68626; over cap?) L
- Eugene Debs, Statement to the Court (1918) B
- T. S. Eliot, "Tradition and the Individual Talent" (#57795) L
- Mencken, one from *Prejudices* (#53538 and following) L
- Beerbohm, "Going Out for a Walk" (#1956) L
- Woolf, "Modern Fiction", "On Not Knowing Greek", "Montaigne" (#64457); "Mr. Bennett and Mrs.
  Brown" (1924); "On Being Ill" (1926); *A Room of One's Own* ch. 1 or 3 (1929) L
- J. B. S. Haldane, "On Being the Right Size" (1926); *Daedalus* (#70955) L
- Langston Hughes, "The Negro Artist and the Racial Mountain" (*The Nation*, 1926) L
- Zora Neale Hurston, "How It Feels to Be Colored Me" (1928) L
- Alain Locke, "The New Negro" (1925) L
- Keynes, "Economic Possibilities for Our Grandchildren" (1930 periodical printing; the 1931 book
  fails the gate until 2027) L
- Ortega y Gasset, Unamuno, Lu Xun, Benjamin, Weber, Simmel: English translations are after 1930.
  Out.
- Orwell, "A Hanging" (1931): eligible from 1 Jan 2027. Note it; do not include in a 2026 build.

### Gaps to hunt

The list is thin on: Arabic and Persian prose beyond al-Ghazali; India before 1850; Africa; Latin
America (Martí, Bolívar: look for pre-1931 translations); Chinese prose after the classics; science
writing by practitioners (Faraday, Maxwell, Pasteur, Curie). Search for sources, record what was
tried in the report, and leave a floor unmet before stretching a rule.

## 5. Sources and rights

- **Order of preference for copy-text**: Standard Ebooks (CC0, typographically clean, names its
  sources); Project Gutenberg plain text from the mirror; Wikisource pages backed by a scan at
  quality 3 or 4. Periodical-only pieces (Hughes, Hurston, Haldane, Keynes) will likely need
  scan-backed Wikisource; if none exists, the work drops out rather than being typed.
- **Known source facts** are in `docs/expansion-research.md` §1. Reuse `fetch.py` and its cache. The
  Core 100 worktree has a 477 MB cache at
  `sources/cache` of the poetry worktree
  with `sources/manifest.json`; copying it into the new worktree saves refetching the catalog and
  the Wikidata calls. Read it; do not write to that worktree.
- **Rights data per work**: `published` (first publication year, with a source ID), author death
  year (Wikidata), and for translations `translator`, translator death year, and
  `translation_published` with a source ID. The US gate applies to the translation's publication
  year as well as the original's. Extend `rights.py` for this; a translation with no sourced
  translation year does not ship.
- **Year evidence**: the poetry work held back 14 poems for "no year" or "no named edition". For
  prose accept, in order: Wikidata P577 for the work; the year the source itself states for the
  essay; `by YEAR` from the title page of the copy-text edition. A Project Gutenberg header naming
  the print edition counts as naming the edition.
- **Traps**: posthumous publications (Twain pieces first printed after 1930 are still in
  copyright); revised editions of translations (a "revised 1950" Jowett is not the 1892 text);
  modern editors' introductions and notes inside a PG book are not part of the essay and may be in
  copyright in the source's country. Extract the essay only.

## 6. Pipeline changes for prose

Keep poetry working: all existing tests must still pass. Add prose alongside, in new modules where
that is practical (`prose.py` for extraction and normalization, and so on), and make additive
changes to shared files (`cli.py`, `epub.py`, `rights.py`, `importer.py`).

- **Second book.** `essays/` beside `anthology/`, with its own `book.toml`, `works/<author>/<slug>.txt`,
  `authors/`, `provenance/`, and `canon/`. The CLI takes `--book essays` (default stays the poetry
  book).
- **Extraction.** Locators as for poems, with start and end anchors that fall on the source's
  structural boundaries (heading to next heading). Extractors return blocks: paragraph, heading,
  block quotation, verse quotation, list, footnote, thought break.
- **Normalization.** Unwrap Project Gutenberg's hard-wrapped lines into paragraphs; keep `_italics_`;
  keep embedded verse as verse; keep the author's and translator's footnotes as endnotes to the
  essay; drop page numbers, Gutenberg boilerplate, illustration captions and transcriber's notes.
  Greek and other scripts pass through unchanged. Rules must be deterministic and tested on fixtures
  cut from real sources.
- **Proof of copying.** As for poems: the raw excerpt is committed under `sources/excerpts/`, and an
  offline test proves each work file equals `normalize(excerpt)` plus listed emendations.
- **Verification levels.** Level 1: one proofread source. Level 2: a second independent witness of
  the *same edition or translation* agrees on every word, or the differences are listed. Collate
  on word tokens with paragraph alignment (`difflib` is enough). Write the count and a sample of
  differences to the provenance file. **Do not draft hundreds of adjudications**: the poetry run
  produced 401 for 22 poems and they are still waiting on the owner. For this book a difference is
  information for the report, and the copy-text stands.
- **Sanity checks that do gate**, because they catch extraction faults rather than variant readings:
  word count within 2% of the source span; no leftover line-wrap hyphens, page markers or
  boilerplate; every footnote marker has its note; start and end anchors matched exactly once; the
  first and last sentences are printed in the report for a person to eyeball.
- **Book structure.** Chronological by first publication, in parts by era. Each essay opens with
  title, author, the generated fact line, then the text. Back matter, all generated: a contents by
  theme, a contents by strand, a sources and rights table, and a translator index.
- **Cover.** Add a variant to `covers/make_covers.py` in the same ring design with a different
  ground colour and the new title; export with `covers/export_cover.ps1`.

## 7. Work packages

| WP | Work | Done when |
|---|---|---|
| EW1 | Second-book support and prose block model in the builder | A two-essay fixture book builds and passes EPUBCheck; poetry build unchanged |
| EW2 | Prose extractors and normalizer for PG text, Standard Ebooks XHTML, Wikisource | Fixtures from each source round-trip; sanity checks implemented |
| EW3 | Rights for translations | Tests cover: PD original with post-1930 translation is refused; missing translation year is refused |
| EW4 | Longlist as data, signals, coverage report | `essays/canon/longlist.csv` holds every §4 lead plus additions, each with status and reason |
| EW5 | Resolve leads to locators | Each candidate is `located`, `no-source`, `fails-rights` or `over-length`, with the evidence |
| EW6 | Choose the hundred | `essays/canon/selection.csv`; coverage report; caps and floors checked |
| EW7 | Import, verify, build | 100 works at level 1 or better, or fewer with each shortfall explained |
| EW8 | Report | `docs/essays-report.md`, generated where possible: what shipped, what dropped and why, coverage against floors, total words, every place a rule was bent |

Order: EW1 to EW3 on fixtures first, then EW4 and EW5 across the whole longlist before choosing.
Choosing before locating was the costliest mistake of the poetry run: 29 of its chosen 100 turned
out to have no copy-text. **Select only from works already located and cleared.**

## 8. Lessons from the poetry run, applied

1. Locate before selecting (above).
2. Match a work inside a collection by its heading *and* its opening words, never by title alone.
3. Old anthologies give anthologists' titles and trimmed texts. Use them as signals, not copy-text.
4. Rate limits on Wikidata and Wikisource are the slow step. Batch, cache, and run long fetches in
   the background while doing other work.
5. A strict gate that depends on a person's rulings stalls. Gates here are ones a machine can
   pass or fail.
6. Generated reports, not hand-written ones, so the report cannot drift from the data.
7. Commit in small steps with the tests passing.

## 9. Rules for the implementing agent

- Never type, recall, complete or correct essay text. Fix the locator, extractor or normalizer.
- No date, place or publication fact in project data without a source ID.
- No prose written for the book.
- Do not create a remote, push, publish or open an account.
- Do not modify the poetry anthology's data (`anthology/`, `canon/`) or weaken its tests.
- When a rule here blocks a work, drop the work and record why. Do not bend the rule.
- Decide details yourself and record them in the report. Stop for the owner only if a decision
  would break one of E1 to E10.
