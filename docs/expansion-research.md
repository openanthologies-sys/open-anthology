# Research for the expansion plan (6 December 2026)

Companion to [expansion-plan.md](expansion-plan.md). This file records what was looked up and
tested; the plan records what to build.

**How to read this file.** Every claim is in one of two classes, and they must not be mixed up:

- **Tested** — observed today by calling the service or reading the page. Safe to build on.
- **Lead** — recalled by the planning agent, not checked. Useful for knowing where to look, but
  every date, ID and title in a lead must be confirmed from a source (Wikidata, a catalog, a scan)
  before it enters project data. Sections made of leads say so in their heading.

---

## 1. Text and metadata sources: what was tested

### 1.1 Standard Ebooks (best structured source)

Tested against `standardebooks/john-keats_poetry` on GitHub.

- Each ebook is a GitHub repo under the `standardebooks` org. Verse lives in
  `src/epub/text/poetry.xhtml` (single file for a collection).
- Markup is regular and well-formed XML, so `xml.etree` can parse it with no third-party library:
  ```xml
  <article id="imitation-of-spenser" epub:type="z3998:poem">
    <h2 epub:type="title">Imitation of Spenser</h2>
    <p>                                   <!-- one <p> per stanza -->
      <span class="i1">Now Morning from her orient chamber came,</span>
      <br/>
      <span>And, in its middle space, a sky that never lowers.</span>
    </p>
  </article>
  ```
  `class="iN"` is the indent level. The `id` on each `<article>` is a ready-made stable locator.
- `LICENSE.md` dedicates the contributors' work to the public domain under CC0 1.0, and says the
  source text is "believed to be in the United States public domain". So SE covers US status only;
  the life+70 check is still ours.
- `xml:lang` is `en-GB` or `en-US` per book. SE modernizes some spelling and hyphenation as house
  style, so an SE text will differ in accidentals from the print edition it descends from.
- Raw files are at `https://raw.githubusercontent.com/standardebooks/<repo>/master/src/epub/text/<file>`.
  The GitHub search API is limited to 60 unauthenticated requests an hour; raw file fetches or a
  shallow `git clone` are not.
- Repos found by name search today (not exhaustive; a few were not found by these searches, so
  list the org properly before relying on this):
  - `*_poetry`: t-s-eliot, james-joyce, langston-hughes, john-keats, ring-lardner, george-macdonald,
    oscar-wilde, james-mcintyre, wilfred-owen, matthew-arnold, ambrose-bierce, maria-lowell,
    ameen-rihani, edward-thomas, thomas-gray, john-donne, william-shakespeare, mina-loy,
    robert-louis-stevenson, edgar-allan-poe, james-weldon-johnson, william-carlos-williams,
    voltairine-de-cleyre, c-s-lewis, georgia-douglas-johnson, w-b-yeats,
    frances-ellen-watkins-harper, sarah-louisa-forten-purvis, henry-van-dyke-jr, and two
    translated poets (fernando-pessoa, taras-shevchenko).
  - Other verse: `phillis-wheatley_poems-on-various-subjects-religious-and-moral`,
    `william-wordsworth_samuel-taylor-coleridge_lyrical-ballads`,
    `elizabeth-barrett-browning_sonnets-from-the-portuguese`,
    `john-henry-newman_verses-on-various-occasions`, `robert-w-service_songs-of-a-sourdough`,
    `john-a-lomax_songs-of-the-cattle-trail-and-cow-camp`.

### 1.2 Project Gutenberg

- **Access rules.** PG's robot policy says the main website is for human users and that automated
  access can get an IP blocked; bulk users are sent to mirrors. `robots.txt` itself only disallows
  `/ebooks/search`. Treat the policy page, not robots.txt, as the rule.
- **Mirror layout (tested).** `https://gutenberg.pglaf.org/6/6/6/1/66619/` lists `66619-0.txt`
  (UTF-8 text), `66619-h/` (HTML) and `old/`. The path is the ebook number's digits except the
  last, one per directory, then the full number. `aleph.gutenberg.org` did not answer today.
- **Catalog (tested: HTTP 200, `text/csv`).** `https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv`
  is the offline catalog PG publishes for exactly this purpose. Use it for ID lookups.
- **Gutendex** (`gutendex.com`, a third-party JSON API over the catalog) answered some requests and
  returned 503 or hung on others today. Don't build on it; use the CSV.
- **Text shape, tested on #66619** (*Oxford Book of English Verse 1250–1900*): poems are headed
  `_1._ _Cuckoo Song_`, authors appear as capitalised headings, verse is indented four spaces with
  extra spaces for inner indents, italics are `_like this_`, and Quiller-Couch's glosses follow
  each poem as indented `word] meaning.` runs:
  ```
  _1._ _Cuckoo Song_

  c. 1250

      Sumer is icumen in,
        Lhude sing cuccu!
  ...
       lhude] loud. awe] ewe. lhouth] loweth. sterteth] leaps. swike]
       cease.
  ```
  Two consequences: per-book parsing rules are needed (each PG book has its own conventions), and
  period glosses can be captured as data instead of being written.
- **Trademark.** A PG file carries a licence that applies while the "Project Gutenberg" name is
  attached. Excerpts stored in this repo must not include the PG header or licence text. Crediting
  PG as the transcription source in plain words is a courtesy the project should keep; whoever
  writes the credits page should read PG's licence and trademark pages first (lead, not re-read today).

Ebook IDs and titles confirmed today through Gutendex. The notes column is commentary; the death
years given for Untermeyer and J. W. Johnson there are leads, the others came back in the lookup.
Lookups for the other anthologies named in §3.2 did not complete, so those have no IDs yet.

| ID | Title | Note |
|---|---|---|
| 66619 | The Oxford Book of English Verse, 1250–1900 (ed. Quiller-Couch) | glosses included |
| 1304 | "Bulchevy's Book of English Verse" | older PG transcription of the same anthology; a second witness |
| 19221, 32373 | The Golden Treasury (two PG editions) | two transcriptions, useful as witnesses for each other |
| 15553 | The Golden Treasury of American Songs and Lyrics | |
| 2619–2622 | The Home Book of Verse, vols 1–4 (Stevenson, 1872–1962) | Stevenson died 1962, so his arrangement and notes are not life+70 PD; the poems are judged individually |
| 30235 | Six Centuries of English Poetry (Baldwin, 1841–1925) | |
| 58992 | Modern American Poetry (Untermeyer) | Untermeyer died 1977: headnotes US-only |
| 11986 | The Book of American Negro Poetry (ed. J. W. Johnson, 1922) | |
| 13240 | A Short Biographical Dictionary of English Literature (Cousin, 1849–1910) | bio source, PD everywhere |
| 1321, 1459 | The Waste Land; Prufrock and Other Observations | US edition only |
| 1322 | Leaves of Grass | which edition must be checked |
| 2294 | Anthology of Massachusetts Poets | |

### 1.3 Wikisource

All tested against `en.wikisource.org/w/api.php`.

- A work with several printings has a **versions page** listing each one by edition and year
  (tested on "Ozymandias (Shelley)": 1818 *Examiner*, 1819 *Rosalind and Helen*, later anthologies).
  This is the cleanest way to pick a text from a named edition.
- A scan-backed text page transcludes scan pages:
  `<pages index="Songs of Innocence and of Experience, copy Z, 1826 (Library of Congress).pdf" include=42 />`.
- Proofreading status is machine-readable two ways:
  - `action=query&prop=proofread&titles=Page:<index>/<n>` returned
    `{"quality": 3, "quality_text": "Proofread"}`. Levels run 0–4; 3 is proofread once against the
    scan, 4 is validated by a second person.
  - `action=parse&page=<title>&prop=text` returns rendered HTML in which every transcluded scan
    page carries `data-page-quality="3"` and `data-page-name="Page:…"`. One call gives text and
    status together.
- Pages are mutable. Record the revision ID that was read.
- The transcription keeps the source's oddities. Blake's plate reads "What the hand dare sieze the
  fire?" and "And what shoulder, & what art," and the 1826 transcription preserves both. A text
  recalled from memory normalizes these without anyone noticing.
- Texts not backed by a scan exist too (plain pages with no `<pages>` tag). They are ordinary
  unverified transcriptions and count for less.

### 1.4 PoetryDB (`poetrydb.org`)

- Works: `GET /title/Ozymandias/author,title,linecount.json`; `/title,author/<t>;<a>/lines.json`.
- Covers 129 authors (list fetched), all pre-modern or Victorian, plus a few Americans. No Frost,
  no Yeats, no Dunbar-era Harlem Renaissance.
- No edition information at all, so it can never be a copy-text. It is a witness only.
- **Titles are unreliable keys.** Asking for Donne's "Holy Sonnet X" returned "Father, part of his
  double interest", not "Death, be not proud" (the numbering differs between editions). Whitman's
  "A Noiseless Patient Spider" was not found by title. Match by first line, never by title alone.

### 1.5 Wikidata and Wikipedia

- `wbsearchentities` found John Donne as `Q140412`, description "English poet and cleric (1572–1631)".
- `wbgetentities` returned birth (P569), death (P570), places (P19, P20), occupations (P106),
  citizenship (P27), gender (P21), the PG author ID (P1938 = 8886) and sitelinks to English
  Wikipedia and Wikisource (`Author:John Donne`).
- **Dates come in several values with different precision** (Donne's birth has `1572-00-00`,
  `1572-01-01` and `1572-01-22`). Read the statement rank and the precision field; don't take the
  first value.
- Wikidata content is CC0. Wikipedia text is CC BY-SA 4.0 (attribution and share-alike), which is
  why the plan links to Wikipedia instead of quoting it.
- Pageviews: `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/The_Tyger/monthly/2025010100/2025123100`
  returned 12 months totalling 149,348 views. A cheap, reproducible measure of present-day attention
  for any poem that has its own article.
- Wikimedia asks automated clients for a descriptive User-Agent with a contact. Use the project's
  public URL once it exists, not a personal address.

### 1.6 Internet Archive

- `advancedsearch.php` with `output=json` works for finding scans.
- **Catalog dates are not trustworthy.** A search for *Poems of Gerard Manley Hopkins*, year 1918,
  returned an item titled "Third edition. Enlarged and edited … by W. H. Gardner" filed under 1918.
  That edition is from 1948 and adds poems and notes still in copyright. Read the title page; never
  take the edition year from IA metadata.
- Not tested today: the per-item OCR text (`_djvu.txt`) and the search-inside API. Both are leads
  for an OCR witness and for deep links to a page image.

### 1.7 Literature in Context (UVA) — examined 6 December 2026, second pass

Read in a browser at `anthology.lib.virginia.edu/browse.html`; the site answers command-line
clients with an empty HTTP 202, so fetch its data from GitHub instead.

- **Size and scope.** 203 works listed (204 rows, one duplicate). It is an all-genre teaching
  anthology: novels, plays, essays, stories and verse. About 85 of the entries are poems or verse
  collections by my reading of the titles. Coverage is deep in a few places and absent in most:
  about ten poems each by Katherine Philips and Phillis Wheatley, six each by Donne and Bradstreet,
  then one to three by Chaucer, Marlowe, Herrick, Marvell, Rochester, Behn, Finch, Chudleigh,
  Montagu, Pope, Swift, Gray, Johnson, Goldsmith, Blake (*Songs* complete), Wordsworth, Coleridge,
  Keats, P. B. Shelley, the Brownings, Arnold, C. Rossetti, Whitman, Kipling, Yeats, Owen, Brooke,
  McKay, Eliot and W. C. Williams. No Shakespeare sonnets, Milton, Burns, Tennyson, Dickinson,
  Hopkins, Hardy, Dunbar or Frost.
- **Text basis is the first printing, stated per work.** "Ozymandias" follows *The Examiner*,
  11 January 1818 ("desart", "Traveller", signed "Glirastes"); "The Rime of the Ancyent Marinere"
  follows *Lyrical Ballads* 1798; Donne follows *Poems* 1633; Owen follows the 1920 Sassoon edition.
  The source note also declares emendations (a missing closing quotation mark was added to
  "Ozymandias").
- **Format.** Each work has TEI/XML, PDF and EPUB downloads, and many have page images of the
  source. The TEI is clean for verse: `<div type="poem">`, `<lg met="sonnet">`, `<l n="1">…</l>`,
  `<pb facs="pageImages/1.png"/>`, and a `<sourceDesc>` with place, publisher and date. `xml.etree`
  can read it.
- **On GitHub.** Organisation `LiteratureInContext`; TEI files are in the `LiC-data` repo under
  `data/<Author>/<file>.xml` (branch `main`, pushed November 2026; the app repo was pushed
  1 December 2026). The project is active.
- **Licence statements disagree.** Site footer: original content CC BY 4.0. TEI header of the file
  examined: CC BY-SA 4.0. Badge on the work page: CC BY-NC-SA 4.0. The `LICENSE` file in `LiC-data`
  is GPL-3 and concerns the application code. The poem texts are public domain whatever the
  licence says; the headnotes, annotations and audio are theirs.
- **Data quality.** The TEI for "Ozymandias" names the poem "Ode to the West Wind" in its
  `<sourceDesc>` title. Trust the text and the page image, check the metadata.

What it is good for here:

1. **An independent witness family.** These are fresh transcriptions from first printings, not
   descended from Project Gutenberg, so agreement with a PG-family text satisfies the plan's
   independence rule for verification level 2. Where a page image is attached it also supplies the
   scan link for level 3.
2. **A copy-text option** when the first printing is the edition wanted. It will differ in
   spelling and punctuation from later collected editions, so expect many accidentals in collation.
3. **A selection signal** for present-day teaching (one file in `canon/signals/`).

What not to take: headnotes and annotations (licensed, and the licence is unclear), and their
EPUBs as building blocks. Credit the project wherever its transcription is used. Add a locator
form `lic:<Author>/<file>` to the plan's table.

### 1.8 Collation experiment

A 40-line stdlib script compared the repo's seven hand-typed sample poems with PoetryDB.

| Poem | Lines | Identical after quote/dash folding | Same words |
|---|---|---|---|
| Sonnet 18 | 14 | 7 | 14 |
| The Tyger | 24 | 7 | 24 (after `&`=and, `water'd`=watered) |
| Ozymandias | 14 | 4 | 14 |
| Pied Beauty | 11 | 11 | 11 |
| Holy Sonnet 10 | — | wrong poem returned | — |
| A Noiseless Patient Spider | — | not found | — |
| The Road Not Taken | — | Frost not in PoetryDB | — |

What this shows:

1. Wording agreed everywhere a match was found, but **punctuation and capitals differed on about
   half the lines**. Those are differences between editions, not mistakes. "Verified" only means
   something relative to a named edition.
2. A naive word comparison raised false alarms on `&`/`and`, `water'd`/`watered`, a dash with no
   spaces, and quotation marks attached to words. The comparison needs real tokenization and an
   equivalence table.
3. Looking a poem up by title failed two times out of six. First-line matching is required.
4. The sample texts mix editions (original Blake punctuation, modern Shakespeare). They should be
   replaced by imported texts, not patched.

---

## 2. Copyright research

Tested through search results today unless marked as a lead. Nothing here is legal advice; the
project should say so publicly.

- **US, published works.** Published 1930 or earlier is PD in 2026. On 1 January 2027 that becomes
  1931. Bump `as_of` then.
- **US, late first publication.** The Hirtle chart (Cornell) has a row for works created before
  1978 and first published before 2003: protected for life+70 or until 31 December 2047, whichever
  is longer. Poems of long-dead authors first printed from manuscript between 1931 and 2002 are
  therefore usually still protected in the US. What counts is when *this poem* was first published.
- **US, 1931–1963 without renewal** (lead). Works from these years are PD if the copyright was not
  renewed. Proving that takes a renewal search per title. Out of scope for now; the data model
  should leave room for it.
- **UK 2039 rule.** Works unpublished when the 1988 Act took effect, by authors who died before
  1969, stay protected until 31 December 2039 (gov.uk copyright notice on duration). Affects
  manuscript poems printed late; does not affect anything printed before 1931.
- **King James Bible.** Under Crown prerogative in the UK, administered by Cambridge University
  Press; PD elsewhere. Sources disagree on whether the UK right is perpetual or ends in 2039. The
  Book of Common Prayer psalter is in the same position (lead).
- **"Life+70" is not "world".** Leads to confirm: Mexico uses life+100, Colombia life+80, Spain
  life+80 for authors who died before 7 December 1987; Canada and Australia moved to life+70
  without reviving expired rights. The edition should be named for its rule, not called "world".
- **Compilation copyright** (lead). A modern anthology's selection and arrangement can be protected
  even when every poem is free. Counting appearances across many lists and applying our own
  criteria is different from reproducing one editor's table of contents; do the first.

### Corrections to existing project docs

- `docs/anthology-plan.md` said the world edition drops Wallace Stevens. Stevens died in 1955, so
  life+70 expired on 1 January 2026 and `rights.py` already allows him. Fixed in the doc.
- Entering life+70 PD on 1 January 2027 (lead, confirm dates): Walter de la Mare and A. A. Milne,
  both died 1956.

### Edition traps to encode as data (leads; confirm each)

| Poet | Safe basis | Trap |
|---|---|---|
| Emily Dickinson | 1890, 1891, 1896 series; *The Single Hound* (1914); *Further Poems* (1929) | Poems first printed in 1935 and 1945 collections; the Johnson (1955) and Franklin (1998) texts |
| G. M. Hopkins | Bridges edition (1918); second edition (1930) | Poems added in the 1948 third edition |
| Wilfred Owen | Sassoon edition (1920) | Poems first added in Blunden's 1931 edition (US PD from 2027) |
| John Clare | Poems printed in his lifetime; Blunden and Porter (1920) | Poems first printed from manuscript in 1935 and later |
| Edward Taylor | — | First printed 1939 |
| Emily Brontë | 1846 and 1850 printings | Poems first printed in Hatfield (1941) |
| Chaucer, Langland, the *Gawain* poet | Skeat and other 19th-century editions | Any modern edited or modernized text |
| W. B. Yeats | Collections through 1930 | *The Winding Stair* (1933) and later are not US PD |

### Famous poems that are not available (leads)

A list like this should become data, so the book can print "not yet in the public domain, free in
year N" for the absences readers will notice. Candidates: Auden, "Funeral Blues"; Dylan Thomas,
"Do not go gentle"; Hughes, "Harlem" and "Let America Be America Again"; Frye, "Do not stand at my
grave and weep" (1930s, author died 2004); Angelou, "Still I Rise"; Plath; Larkin; Bishop; Brooks.

---

## 3. Selection signals

### 3.1 Sources found today

| Signal | What it measures | Access |
|---|---|---|
| Tables of contents of PD anthologies on PG (§1.2 and §4) | How the canon looked 1860–1930 | Parse from the texts |
| *Granger's Index*, via Harmon's *The Top 500 Poems* (1992) and *The Classic Hundred Poems* (1998) | Most-anthologized poems; Harmon ranks, he does not choose | Print books; use the rank list as a checklist |
| Poetry Out Loud anthology (US recitation contest) | What teachers and students choose to speak aloud now; entries are tagged pre-20th-century | Official PDF each year, e.g. `poetryoutloud.org/wp-content/uploads/2026/01/POL-Anthology-2025-2026-FINAL.pdf` |
| Wikipedia pageviews and number of language editions | Present-day attention, worldwide reach | REST API (§1.5) and Wikidata sitelinks |
| R. Matz, anthology data for Shakespeare's Sonnets (`mason.gmu.edu/~rmatz/anthology_data.html`, with `.xls`) | Which sonnets were anthologized, by year, 1803 onward | Download; settles which sonnets to include |
| LitHub, "The Most Anthologized Poems of the Last 25 Years" (20 anthologies) | Recent anthology frequency | Article; mostly in-copyright poems, useful for the "not available" list |
| NEH EDSITEment AP Literature poem lists | US classroom use | Web pages |

Leads not checked today: Poetry By Heart (UK recitation timeline), GCSE and A-level set lists,
Open Syllabus (title-level assignment counts), Wikisource and PG download counts.

### 3.2 Coverage sources by tradition (leads)

These are where to look for poets the 1900-era Oxford and Golden Treasury canon left out. Confirm
each title's PG or Wikisource presence and each poet's dates.

| Area | Period anthologies and collections to index | Poets to check first |
|---|---|---|
| African American | *The Book of American Negro Poetry* (1922, PG #11986 confirmed); Kerlin, *Negro Poets and Their Poems* (1923); Cullen (ed.), *Caroling Dusk* (1927); Locke (ed.), *The New Negro* (1925) | Wheatley, Horton, Harper, Dunbar, J. W. Johnson, McKay, Cullen, G. D. Johnson, Toomer, Hughes (US only), Spencer (US only) |
| Spirituals and oral tradition | *Slave Songs of the United States* (1867); Child, *English and Scottish Popular Ballads* (1882–98); Percy's *Reliques* (1765); Lomax, *Cowboy Songs* (1910); Sharp's folk-song collections | Anonymous |
| Women (pre-1900) | Rowton, *The Female Poets of Great Britain* (1848); Sharp, *Women's Voices* (1887); Squire, *A Book of Women's Verse* (1921); Teasdale, *The Answering Voice* (1917) | Julian of Norwich is prose; Mary Sidney, Lanyer, Wroth, Bradstreet, Philips, Behn, Finch, Montagu, Barbauld, Charlotte Smith, Hemans, Landon, the Brontës, Barrett Browning, C. Rossetti, Michael Field, Levy, Mew, Meynell, Teasdale, Millay (US only), Amy Lowell, H.D. (US only), Moore (US only) |
| Labouring-class | Southey, *Lives of Uneducated Poets* (1831) | Duck, Collier, Yearsley, Burns, Bloomfield, Clare, Elliott, Hood's "Song of the Shirt", Chartist verse |
| Scotland and Ireland | *The Edinburgh Book of Scottish Verse* (1910); *The Dublin Book of Irish Verse* (1909); Brooke and Rolleston, *A Treasury of Irish Poetry* (1900) | Henryson, Dunbar, Fergusson, Burns, Hogg; Moore, Mangan, Ferguson, Yeats, Ledwidge |
| Canada | *The Oxford Book of Canadian Verse* (1913); Garvin, *Canadian Poets* (1916) | Lampman, Carman, Roberts, D. C. Scott, E. Pauline Johnson, McCrae |
| Australia and New Zealand | Stevens, *An Anthology of Australian Verse* (1907); *The Oxford Book of Australasian Verse* (1918) | Harpur, Kendall, Gordon, Paterson, Lawson, Gilmore (check dates), Brennan, Mansfield |
| South Asia | Dunn, *The Bengali Book of English Verse* (1918) | Derozio, Toru Dutt, Naidu, Tagore's own English *Gitanjali* (1912), Aurobindo |
| Caribbean and Africa | McKay, *Songs of Jamaica* (1912) | McKay, Pringle (South Africa) |
| Indigenous North America | E. Pauline Johnson, *Flint and Feather* (1912) | Jane Johnston Schoolcraft, John Rollin Ridge, Posey, Zitkala-Ša. Avoid period "interpretations" of Native song by non-Native editors unless clearly framed as such |
| Modernist turn | Monroe and Henderson, *The New Poetry* (1917); *Des Imagistes* (1914); *Some Imagist Poets* (1915–17); *Georgian Poetry* (1912–22); Untermeyer (PG #58992 confirmed) | Hardy, Housman, Yeats, Owen, Rosenberg, E. Thomas, Lawrence, Stevens, Eliot, Pound, Williams, Loy, Sandburg, Masters, Robinson, Frost |

### 3.3 Translations worth considering (leads)

The test is that the translation is itself a landmark English poem. Candidates: King James Bible
(Psalm 23, Ecclesiastes 3, Song of Songs, 1 Corinthians 13); FitzGerald, *Rubáiyát* (1859);
Chapman's Homer and Pope's Homer (excerpts); Dryden's Virgil (excerpt); Wyatt and Surrey from
Petrarch; Mary Sidney's Psalms; D. G. Rossetti from Villon and Dante; Tennyson, "The Battle of
Brunanburh"; Gummere's *Beowulf* (1909, excerpt); Weston's *Sir Gawain* (1898, excerpt); Tagore's
*Gitanjali*; Pound, *Cathay* (1915, US only); Waley, *A Hundred and Seventy Chinese Poems* (1918,
US only). A pre-1931 translation of "Pangur Bán" and of the Old English elegies needs finding.

### 3.4 Form coverage checklist (the planning agent's list; edit freely)

Sonnet (Petrarchan, Shakespearean, sequence) · traditional ballad · literary ballad · ode · elegy ·
pastoral · epic and long-narrative excerpt · mock-epic and satire · heroic couplet · blank verse ·
dramatic monologue · song from a play · hymn and carol · spiritual · work song, shanty, cowboy song ·
blues lyric · nursery rhyme · nonsense and limerick · epigram and epitaph · riddle · alliterative
verse · French fixed forms (villanelle, sestina, rondeau, triolet, ballade) · pattern poem
(Herbert's "Easter Wings") · dialect verse (Burns, Barnes, Dunbar, McKay) · free verse · prose
poem · imagist miniature and cinquain.

Pattern poems and very long lines (Whitman, Blake's prophetic books) are the cases where Kindle
layout needs a test before bulk import.

---

## 4. Biographical sources that already exist

| Source | Rights | Coverage | Fit |
|---|---|---|---|
| **Wikidata** | CC0 | Nearly every poet; dates, places, a one-phrase description | The default. Machine-checkable. |
| **Cousin, *A Short Biographical Dictionary of English Literature*** (1910; PG #13240 confirmed; author died 1910) | PD everywhere | British and some American writers to about 1900, a paragraph each | Best single source for a short quoted bio |
| *Dictionary of National Biography* (1885–1900), on Wikisource (lead) | PD | British and Irish, long entries | Quote the opening sentences only |
| *Encyclopædia Britannica*, 11th ed. (1911), on Wikisource (lead) | PD | Major figures | Same |
| J. W. Johnson's notes in *The Book of American Negro Poetry* (1922) | PD everywhere (Johnson died 1938) | The African American poets of that book | Period voice from inside the tradition |
| Stedman, *An American Anthology* (1900) and *A Victorian Anthology* (1895), biographical notes (lead) | PD | 19th-century American and British | Short notes |
| Untermeyer's headnotes (PG #58992) | US only | Early modernists | US edition only |
| Wikipedia lead paragraphs | CC BY-SA 4.0 | Everyone | Link to, don't copy |

Period sources carry period judgments and are thin or dismissive on women and on non-white poets.
They should appear as dated, attributed quotations, and be left out where they misrepresent.

---

## 5. Public-project models

| Project | What it does | What to take from it |
|---|---|---|
| **Standard Ebooks** | One GitHub repo per book, CC0, strict style manual, volunteers; readers can either open a pull request or use a simple error-report form | CC0 for the editorial layer; two contribution paths (technical and non-technical); a written style manual |
| **Literature in Context: An Open Anthology of Literature in English** (`anthology.lib.virginia.edu`; UVA and Marymount; NEH-funded) | Classroom anthology of 203 works in all genres, about 85 of them verse. Each text is transcribed from a named first printing, with TEI, PDF and EPUB downloads and often page images; data on GitHub; active in late 2026 | The closest existing project in spirit, and missing from `prior-art.md` until now. It does not fill the gap (it is a per-work teaching site with large holes in poetry coverage), but it is a usable source: see §1.7. Its pairing of every text with its first printing and page images is the standard to match. |
| **GITenberg** | Put PG books on GitHub for corrections by pull request | Showed that a mirror alone attracts few contributors; a project needs a reason to exist beyond hosting |
| **Project Gutenberg / Distributed Proofreaders** | Page-by-page proofreading by many people | Upstream; report errors found by collation back to them |

No GitHub project was found that builds a broad, verified poetry anthology as an EPUB with
community contributions.

---

## Sources consulted

- [Project Gutenberg: Information About Robot Access](https://gutenberg.org/policy/robot_access.html)
- [Project Gutenberg: Offline Catalogs and Feeds](https://www.gutenberg.org/ebooks/offline_catalogs)
- [Project Gutenberg: Mirroring How-To](https://gutenberg.org/help/mirroring.html)
- [MediaWiki: ProofreadPage proofread props API](https://www.mediawiki.org/wiki/Extension:Proofread_Page/Proofread_props_API)
- [Wikisource: Help:Page Status](https://en.wikisource.org/wiki/Help:Page_Status)
- [Standard Ebooks Manual: High Level Structural Patterns](https://standardebooks.org/manual/1.8.1/7-high-level-structural-patterns)
- [Standard Ebooks: Report errors](https://standardebooks.org/contribute/report-errors)
- [Cornell University Library: What is the Public Domain?](https://guides.library.cornell.edu/copyright/publicdomain)
- [gov.uk: Copyright Notice: Duration of copyright (term)](https://www.gov.uk/government/publications/copyright-notice-duration-of-copyright-term/copyright-notice-duration-of-copyright-term)
- [UCL Copyright blog: Unpublished works and 2039](https://blogs.ucl.ac.uk/copyright/2014/08/21/unpublished-works-and-2039)
- [Wikipedia: King James Version](https://www.wikipedia.org/wiki/KJV)
- [Wikipedia: 2027 in public domain](https://www.wikipedia.org/wiki/2027_in_public_domain)
- [Public Domain Review: What Will Enter the Public Domain in 2027?](https://publicdomainreview.org/features/entering-the-public-domain/2027/)
- [Poetry Foundation: Hit Singles](https://poetryfoundation.org/articles/68445/hit-singles)
- [LitHub: The Most Anthologized Poems of the Last 25 Years](https://lithub.com/the-most-anthologized-poems-of-the-last-25-years/)
- [Poetry Out Loud anthology 2025–2026 (PDF)](https://poetryoutloud.org/wp-content/uploads/2026/01/POL-Anthology-2025-2026-FINAL.pdf)
- [R. Matz: Shakespeare's Sonnets anthology data](https://mason.gmu.edu/~rmatz/anthology_data.html)
- [NEH EDSITEment: Twenty-One Poems for AP Literature and Composition](https://edsitement.neh.gov/feature/twenty-one-poems-ap-literature-and-composition)
- [Literature in Context: About](https://anthology.lib.virginia.edu/about.html)
- [GITenberg](https://gitenberg.github.io)
