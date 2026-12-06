# Core 100: status report

Generated from the repository state (canon/core-selection.csv, canon/imports/core-100.toml, anthology/). **Not yet the first complete private edition**: 33 of the 100 selected works are in the core tier at level 2 or 3; the rest are listed below with what each still needs.

## Editions built

| Edition | Poems | Check |
|---|---|---|
| `build --territory us --selection selections/core.toml` | 33 | structural OK, EPUBCheck OK |
| `build --territory life70 --selection selections/core.toml` | 31 (Pound, Frost excluded: life+70) | structural OK, EPUBCheck OK |
| `build --territory us` | 61 | structural OK, EPUBCheck OK |
| `build --territory life70` | 57 | structural OK, EPUBCheck OK |

The core selection admits only `tier = core` poems at level 2 or better (`include.min_level` in selections/core.toml).

## In the core tier (33)

| Work | Poem file | Level | Published | Evidence |
|---|---|---|---|---|
| john-keats/ode-to-a-nightingale | john-keats/ode-to-a-nightingale | 2 | 1820 | wikidata:Q3349126 P577 |
| william-shakespeare/i-2 | william-shakespeare/sonnet-18 | 2 | 1609 | wikidata:Q2527863 P577 |
| robert-herrick/to-the-virgins-to-make-much-of-time | robert-herrick/to-the-virgins-to-make-much-of-time | 2 | 1648 | wikidata:Q4196945 P577 |
| john-keats/to-autumn | john-keats/to-autumn | 2 | 1820 | wikidata:Q2075298 P577 |
| percy-bysshe-shelley/ozymandias-of-egypt | percy-bysshe-shelley/ozymandias | 3 | 1818 | wikidata:Q662166 P577 |
| william-shakespeare/iii-2 | william-shakespeare/when-to-the-sessions-of-sweet-silent-thought | 2 | 1609 | wikidata:Q662550 P577 (P361 of Q2609021) |
| john-keats/on-first-looking-into-chapmans-homer | john-keats/on-first-looking-into-chapmans-homer | 2 | 1816 | wikidata:Q7090981 P577 |
| john-milton/on-his-blindness | john-milton/sonnet-16 | 2 | 1673 | by 1673: title page of the copy-text edition, https://en.wikisource.or |
| william-blake/the-tiger | william-blake/the-tyger | 2 | 1794 | wikidata:Q2503329 P577 |
| william-shakespeare/vii | william-shakespeare/being-your-slave-what-should-i-do-but | 2 | 1609 | wikidata:Q662550 P577 (P361 of Q257129) |
| william-shakespeare/xi | william-shakespeare/they-that-have-power-to-hurt-and-will | 2 | 1609 | wikidata:Q662550 P577 (P361 of Q3490609) |
| robert-frost/mending-wall | robert-frost/mending-wall | 3 | 1930 | by 1930: title page of the copy-text edition, https://en.wikisource.or |
| lord-byron/she-walks-in-beauty | lord-byron/she-walks-in-beauty | 3 | 1815 | by 1815: title page of the copy-text edition, https://en.wikisource.or |
| william-ernest-henley/invictus | william-ernest-henley/out-of-the-night-that-covers-me | 2 | 1904 | by 1904: title page of the copy-text edition, https://en.wikisource.or |
| joyce-kilmer/trees | joyce-kilmer/trees | 3 | 1913 | wikidata:Q7837713 P577 |
| rupert-brooke/v-the-soldier | rupert-brooke/the-soldier | 3 | 1915 | by 1915: title page of the copy-text edition, https://en.wikisource.or |
| john-donne/death | john-donne/holy-sonnet-10 | 2 | 1633 | wikidata:Q2088281 P577 |
| john-dryden/a-song-for-st-cecilias-day-1687 | john-dryden/from-harmony-from-heavenly-harmony | 2 | 1687 | wikidata:Q111981807 P577 |
| laurence-binyon/for-the-fallen | laurence-binyon/for-the-fallen | 3 | 1914 | by 1914: title page of the copy-text edition, https://en.wikisource.or |
| alfred-tennyson/maud | alfred-tennyson/maud | 3 | 1855 | wikidata:Q6792271 P577 |
| edwin-arlington-robinson/richard-cory | edwin-arlington-robinson/richard-cory | 3 | 1921 | by 1921: title page of the copy-text edition, https://en.wikisource.or |
| ezra-pound/in-a-station-of-the-metro | ezra-pound/in-a-station-of-the-metro | 2 | 1913 | wikidata:Q16386278 P577 |
| ralph-waldo-emerson/brahma | ralph-waldo-emerson/brahma | 2 | 1857 | wikidata:Q4955493 P577 |
| arthur-hugh-clough/say-not-the-struggle-naught-availeth | arthur-hugh-clough/say-not-the-struggle-naught-availeth | 2 | 1878 | by 1878: title page of the copy-text edition, https://en.wikisource.or |
| robert-herrick/delight-in-disorder | robert-herrick/a-sweet-disorder-in-the-dress | 2 | 1861 | by 1861: title page of the copy-text edition, https://en.wikisource.or |
| robert-herrick/to-anthea-who-may-command-him-anything | robert-herrick/bid-me-to-live-and-i-will-live | 2 | 1861 | by 1861: title page of the copy-text edition, https://en.wikisource.or |
| john-suckling/why-so-pale-and-wan | john-suckling/why-so-pale-and-wan-fond-lover | 2 | 1861 | by 1861: title page of the copy-text edition, https://en.wikisource.or |
| edna-st-vincent-millay/gods-world | edna-st-vincent-millay/gods-world | 2 | 1926 | by 1926: title page of the copy-text edition, https://en.wikisource.or |
| richard-crashaw/wishes-to-his-supposed-mistress | richard-crashaw/whoeer-she-be | 2 | 1861 | by 1861: title page of the copy-text edition, https://en.wikisource.or |
| edmund-waller/on-a-girdle | edmund-waller/that-which-her-slender-waist-confined | 2 | 1861 | by 1861: title page of the copy-text edition, https://en.wikisource.or |
| george-herbert/the-pulley | george-herbert/when-god-at-first-made-man | 2 | 1861 | by 1861: title page of the copy-text edition, https://en.wikisource.or |
| henry-vaughan/the-retreat | henry-vaughan/happy-those-early-days-when-i | 2 | 1861 | by 1861: title page of the copy-text edition, https://en.wikisource.or |
| emily-dickinson/the-railway-train | emily-dickinson/the-railway-train | 3 | 1891 | wikidata:Q5980190 P577 |

## Imported, waiting for adjudication (25, `tier = core-pending`)

Level 1: a witness differs in wording. Each difference needs an adjudication (plan §3.4): an agent may draft one with a scan URL; the owner accepts it. `build/verification.html` lists them.

| Work | Poem file | Open differences |
|---|---|---|
| anne-barnard/auld-robin-gray | anne-barnard/auld-robin-gray | 129 |
| ben-jonson/hymn-to-diana | ben-jonson/queen-and-huntress-chaste-and-fair | 3 |
| claude-mckay/if-we-must-die | claude-mckay/if-we-must-die | 3 |
| clement-clarke-moore/a-vtstt-from-st-nicholas | clement-clarke-moore/a-visit-from-st-nicholas | 8 |
| edmund-sears/christmas-carols | edmund-sears/it-came-upon-the-midnight-clear | 7 |
| george-wither/the-lovers-resolution | george-wither/shall-i-wasting-in-despair | 38 |
| john-keats/la-belle-dame-sans-merci | john-keats/la-belle-dame-sans-merci | 10 |
| john-milton/lycidas | john-milton/lycidas | 73 |
| percy-bysshe-shelley/to-a-skylark | percy-bysshe-shelley/to-a-skylark | 10 |
| phillips-brooks/o-little-town-of-bethlehem | phillips-brooks/o-little-town-of-bethlehem | 2 |
| richard-lovelace/to-lucasta-going-to-the-wars | richard-lovelace/tell-me-not-sweet-i-am-unkind | 6 |
| robert-browning/home-thoughts-from-abroad | robert-browning/home-thoughts-from-abroad | 3 |
| robert-browning/porphyrias-lover | robert-browning/madhouse-cells | 9 |
| robert-burns/ae-fond-kiss | robert-burns/ae-fond-kiss | 0 |
| robert-burns/highland-mary | robert-burns/highland-mary | 40 |
| robert-frost/after-apple-picking | robert-frost/my-long-two-pointed-ladders-sticking-through-a | 1 |
| rudyard-kipling/recessional | rudyard-kipling/recessional | 1 |
| samuel-taylor-coleridge/kubla-khan | samuel-taylor-coleridge/kubla-khan | 1 |
| sarah-josepha-hale/marys-lamb | sarah-josepha-hale/marys-lamb | 1 |
| thomas-campbell/the-battle-of-the-baltic | thomas-campbell/battle-of-the-baltic | 4 |
| william-blake/reeds-of-innocence | william-blake/introduction | 6 |
| william-blake/the-little-black-boy | william-blake/the-little-black-boy | 7 |
| william-miller/willie-winkie | william-miller/willie-winkie | 4 |
| william-shakespeare/ii-2 | william-shakespeare/when-in-disgrace-with-fortune-and-mens-eyes | 2 |
| william-wordsworth/the-solitary-reaper | william-wordsworth/the-solitary-reaper | 20 |

## Imported but held back (14)

Removed from anthology/ because the copy-text has no named edition (the Standard Ebooks collection draws on several scans and does not say which one this poem follows) or the poem has no sourced year. The locators stay in canon/imports/core-100.toml.

- edgar-allan-poe/annabel-lee (edgar-allan-poe/annabel-lee) no edition
- edgar-allan-poe/to-helen (edgar-allan-poe/to-helen) no year no edition
- john-donne/song (john-donne/song) no year
- matthew-arnold/the-scholar-gipsy (matthew-arnold/the-scholar-gipsy) no edition
- samuel-taylor-coleridge/love (samuel-taylor-coleridge/love) no year no edition
- samuel-taylor-coleridge/the-ancient-mariner (samuel-taylor-coleridge/the-rime-of-the-ancient-mariner) no year no edition
- t-s-eliot/portrait-of-a-lady (t-s-eliot/portrait-of-a-lady-i-iii) no year no edition
- thomas-gray/elegy-written-in-a-country-churchyard (thomas-gray/elegy-written-in-a-country-churchyard) no edition
- thomas-gray/ode-on-a-distant-prospect-of-eton-college (thomas-gray/ode-on-a-distant-prospect-of-eton-college) no year no edition
- thomas-gray/the-bard (thomas-gray/the-bard) no edition
- walt-whitman/o-captain-my-captain (walt-whitman/o-captain-my-captain) no edition
- william-butler-yeats/the-lake-isle-of-innisfree (william-butler-yeats/the-lake-isle-of-innisfree) no year no edition
- william-shakespeare/let-me-not-to-the-marriage-of-true (william-shakespeare/xviii) no year
- william-wordsworth/she-dwelt-among-th-untrodden-ways (william-wordsworth/ii-3) no year no edition

## No copy-text found (28)

No Standard Ebooks article and no scan-backed Wikisource page (quality 3-4, edition by 1930) was found by first line, or the page found was the wrong text. These need a locator pointed by hand or another source.

- alexander-pope/elegy-to-the-memory-of-an-unfortunate-lady
- alfred-tennyson/the-millers-daughter
- andrew-marvell/thoughts-in-a-garden
- andrew-marvell/to-his-coy-mistress
- arthur-davison-ficke/the-three-sisters
- ben-jonson/to-celia
- carl-sandburg/chicago
- caroline-keppel/robin-adair
- christopher-marlowe/the-passionate-shepherd-to-his-love
- christopher-smart/song-to-david
- dante-gabriel-rossetti/the-blessed-damozel
- edmund-spenser/prothalamion
- george-peele/a-farewell-to-arms
- h-d/oread
- john-milton/lallegro
- lord-byron/well-go-no-more-a-roving
- mary-howitt/the-spider-and-the-fly
- percy-bysshe-shelley/ode-to-the-west-wind
- richard-lovelace/to-althea-from-prison
- robert-browning/meeting-at-night
- robert-burns/a-red-red-rose
- robert-henryson/robin-and-makyne
- thomas-moore/the-light-of-other-days
- walter-scott/proud-maisie
- walter-scott/the-rovers-adieu
- william-cowper/to-mary-unwin
- william-dunbar/lament-for-the-makers
- william-wordsworth/daffodils

## Already in the anthology from WP10 (4)

Sonnet 18, Holy Sonnet X, The Tyger, Ozymandias: marked `tier: core`.

## Known issues

- Titles: scan pages transcluded without a heading (Golden Treasury pages, Frost's *Collected Poems*) were imported with the first line as title (`title_from = "first-line"`). The page heading should be taken with a `title=` anchor.
- `robert-browning/madhouse-cells` is Porphyria's Lover under its 1842 section heading; the title anchor should name the poem.
- Years marked `by YEAR` are upper bounds from the copy-text edition's title page; the book prints no date for them.
- Coverage floors left unmet are in canon/core-selection-unmet.txt.
