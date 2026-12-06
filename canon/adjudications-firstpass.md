# Adjudications: agent first pass

Agent first pass by Claude, dated 2026-12-06. **Recommendations only; nothing has been accepted.** Every unaccepted record in `anthology/provenance/*/*.json` gets one recommendation; the owner decides. Machine-readable copy (exact `difference` keys): `build/adjudications-firstpass.json`.

Readings are quoted from the provenance records and excerpts. “Scan wikitext” means the Wikisource `Page:` wikitext fetched through `ebook_workshop.fetch.Fetcher` (19 pages); it is the proofread transcription, not the image, so it can show a reading is what the transcribers saw but cannot prove a copy-text slip. That is why there are no `adopt-witness` rows: likely OCR slips are `owner` rows (“view image”).

“Ready after fixes” means every current row is copy-stands / punctuation-only / artifact. Where the fix is a locator change (Frost, Spenser, Dekker, Grantchester, Peter Quince, Solitary Reaper), re-importing re-collates and may bring up new rows to review.

Key: `artifact:<kind>` pipeline problem (side and fix given) · `punctuation-only` collation tokenization bug · `copy-stands` real difference, copy-text stands · `adopt-witness` scan shows the copy transcription wrong · `version` witness prints another version, owner chooses copy-text · `owner` cannot decide here.

Totals (434 rows): artifact 51, punctuation-only 1, copy-stands 120, adopt-witness 0, version 226, owner 36

## Summary

| Poem | Rows | artifact | punctuation-only | copy-stands | adopt-witness | version | owner | Ready after fixes |
|---|---|---|---|---|---|---|---|---|
| alexander-pope/elegy-to-the-memory-of-an-unfortunate-lady | 5 |  |  | 5 |  |  |  | yes |
| anne-barnard/auld-robin-gray | 129 |  | 1 |  |  | 128 |  |  |
| anonymous/i-wish-i-were-where-helen-lies | 1 | 1 |  |  |  |  |  | yes |
| claude-mckay/if-we-must-die | 3 |  |  | 2 |  |  | 1 |  |
| claude-mckay/to-the-white-fiends | 1 |  |  | 1 |  |  |  | yes |
| clement-clarke-moore/a-visit-from-st-nicholas | 6 |  |  | 5 |  |  | 1 |  |
| edgar-allan-poe/the-raven | 7 | 1 |  | 4 |  |  | 2 |  |
| edmund-spenser/calm-was-the-day-and-through-the-trembling | 2 | 2 |  |  |  |  |  | yes |
| edna-st-vincent-millay/gods-world | 1 | 1 |  |  |  |  |  | yes |
| eugene-field/little-boy-blue | 1 |  |  | 1 |  |  |  | yes |
| george-wither/shall-i-wasting-in-despair | 37 |  |  |  |  | 34 | 3 |  |
| john-donne/a-hymn-to-god-the-father | 2 |  |  | 2 |  |  |  | yes |
| john-greenleaf-whittier/maud-muller | 3 |  |  | 1 |  |  | 2 |  |
| john-keats/la-belle-dame-sans-merci | 3 |  |  |  |  |  | 3 |  |
| john-keats/ode-on-a-grecian-urn | 1 |  |  | 1 |  |  |  | yes |
| john-milton/lallegro | 2 |  |  | 2 |  |  |  | yes |
| john-milton/lycidas | 6 | 2 |  |  |  |  | 4 |  |
| matthew-arnold/the-scholar-gipsy | 14 |  |  | 6 |  | 8 |  |  |
| phillips-brooks/o-little-town-of-bethlehem | 2 |  |  | 2 |  |  |  | yes |
| richard-lovelace/tell-me-not-sweet-i-am-unkind | 5 |  |  | 2 |  |  | 3 |  |
| richard-lovelace/when-love-with-unconfined-wings | 2 |  |  |  |  |  | 2 |  |
| robert-browning/home-thoughts-from-abroad | 2 |  |  | 2 |  |  |  | yes |
| robert-browning/madhouse-cells | 4 |  |  | 4 |  |  |  | yes |
| robert-burns/highland-mary | 39 | 1 |  |  |  | 38 |  |  |
| robert-burns/tam-o-shanter | 50 | 7 |  | 29 |  |  | 14 |  |
| robert-burns/to-a-mouse | 7 |  |  | 7 |  |  |  | yes |
| robert-frost/my-long-two-pointed-ladders-sticking-through-a | 1 | 1 |  |  |  |  |  | yes |
| robert-herrick/bid-me-to-live-and-i-will-live | 2 |  |  | 2 |  |  |  | yes |
| rudyard-kipling/recessional | 1 |  |  | 1 |  |  |  | yes |
| rupert-brooke/the-old-vicarage-grantchester | 1 | 1 |  |  |  |  |  | yes |
| samuel-taylor-coleridge/kubla-khan | 1 |  |  | 1 |  |  |  | yes |
| samuel-taylor-coleridge/love | 4 |  |  | 4 |  |  |  | yes |
| thomas-campbell/battle-of-the-baltic | 3 |  |  | 2 |  | 1 |  |  |
| thomas-carew/he-that-loves-a-rosy-cheek | 1 |  |  |  |  | 1 |  |  |
| thomas-dekker/art-thou-poor-yet-hast-thou-golden-slumbers | 1 | 1 |  |  |  |  |  | yes |
| thomas-hardy/woman-much-missed-how-you-call-to-me | 1 |  |  | 1 |  |  |  | yes |
| thomas-hood/the-bridge-of-sighs | 2 |  |  | 2 |  |  |  | yes |
| wallace-stevens/complacencies-of-the-peignoir-and-late | 1 |  |  |  |  |  | 1 |  |
| wallace-stevens/peter-quince-at-the-clavier | 1 | 1 |  |  |  |  |  | yes |
| william-blake/introduction | 4 |  |  | 4 |  |  |  | yes |
| william-blake/the-little-black-boy | 2 |  |  | 2 |  |  |  | yes |
| william-collins/to-evening | 48 | 31 |  | 1 |  | 16 |  |  |
| william-miller/willie-winkie | 3 |  |  | 3 |  |  |  | yes |
| william-shakespeare/when-in-disgrace-with-fortune-and-mens-eyes | 2 |  |  | 2 |  |  |  | yes |
| william-wordsworth/lucy-gray | 7 |  |  | 7 |  |  |  | yes |
| william-wordsworth/the-solitary-reaper | 13 | 1 |  | 12 |  |  |  | yes |

## alexander-pope/elegy-to-the-memory-of-an-unfortunate-lady

Copy-text: THE POETICAL WORKS OF ALEXANDER POPE VOL. I. With Memoir, Critical Dissertation, and Explanatory Notes by THE REV. GEORGE GILFILLAN M.DCCC.LVI.  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 5 | Oh, | O, | pg:66619 | `copy-stands` | spelling-level (Oh/O, though/tho’, relics/reliques); copy edition (Gilfillan 1856) modernises, OBEV keeps the older form |
| 55 | though | tho’ | pg:66619 | `copy-stands` | spelling-level (Oh/O, though/tho’, relics/reliques); copy edition (Gilfillan 1856) modernises, OBEV keeps the older form |
| 59 | though | tho’ | pg:66619 | `copy-stands` | spelling-level (Oh/O, though/tho’, relics/reliques); copy edition (Gilfillan 1856) modernises, OBEV keeps the older form |
| 61 | though | tho’ | pg:66619 | `copy-stands` | spelling-level (Oh/O, though/tho’, relics/reliques); copy edition (Gilfillan 1856) modernises, OBEV keeps the older form |
| 68 | relics | reliques | pg:66619 | `copy-stands` | spelling-level (Oh/O, though/tho’, relics/reliques); copy edition (Gilfillan 1856) modernises, OBEV keeps the older form |

## anne-barnard/auld-robin-gray

Copy-text: The Song Book No. 4 (Glasgow, 1840)  
Summary: All three anthologies print the familiar 36-line text; the Song Book copy-text (scan p.20–22, validated q4) prints a different version (“sleep”/“rest”, “why didna Jenny dee”, “I’m come back, love”) plus a 4-line stanza (“Nae langer she wept…”, l.37–40) found in no witness. Scan wikitext p.21 (q4) reads “My fathre couldna work, and my mother doughtna spin;”, so “fathre” is the print itself, not a transcription slip. Owner: keep the Song Book (and decide whether its extra stanza and misprint stay) or re-base on an edition of the familiar text.  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 2 | world | warld | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 2 | sleep | rest | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 5 | he | — | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 6 | crown | croun | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | else | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | mak | make | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | crown | croun | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | pound, my | pund, young | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 8 | crown | croun | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 8 | pound | pund | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 9 | gane | awa’ | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 10 | brake | brak | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 10 | our | the | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 12 | a-courting to | a-courtin’ | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 13 | fathre | father | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 13 | doughtna | couldna | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 16 | Jenny, | ‘Jennie, | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 19 | The | His | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 19 | Jenny | Jamie | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | Oh! | Or | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | was | do | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | spared | live | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | me | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 21 | mither | mother | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | But | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 23 | So | — | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 23 | thoʻ | tho’ | pg:66619 | `punctuation-only` | same word: copy has U+02BB ʻ (modifier letter, counted as a letter by word_key) where OBEV has ’ |
| 23 | at | in | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 24 | Now | Sae | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 24 | is | he was | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 26 | sitting sae mournfully ae night | mournfu’ as I sat on the stane | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 28 | back, love, | hame | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | sair, | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 31 | wished | wish that | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | Oh! | And | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | do | was | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | live | born | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 34 | darena | daurna | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 34 | would | wad | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 35 | gudewife | gude wife aye | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | he | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 36 | to | unto | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 37 | ‘Nae langer she wept her tears were a spent Despair it was come, and she thou… | — | pg:66619 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 2 | world | warld | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 2 | sleep | rest | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 5 | he | — | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 6 | crown | croun | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | else | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | mak | make | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | crown | croun | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | pound, my | pund, young | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 8 | crown | croun | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 8 | pound | pund | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 9 | gane | awa’ | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 10 | brake | brak | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 10 | our | the | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 12 | a-courting to | a-courtin’ | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 13 | fathre | father | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 13 | doughtna | couldna | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 16 | Jenny, | Jennie, | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 19 | The | His | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 19 | Jenny | Jamie | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | Oh! | Or | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | was | do | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | spared | live | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 21 | urged | urgit | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 21 | mither | mother | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | But | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 23 | So | — | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 23 | thoʻ | but | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 24 | Now | Sae | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 24 | is | he was | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 26 | sitting sae mournfully ae night | mournfu’ as I sat on the stane | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 28 | back, love, | hame | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | sair, | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 30 | we tore ourselves | I bad him gang | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 31 | wished | wish that | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | Oh! | And | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | do | was | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | live | born | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 34 | darena | daurna | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 34 | would | wad | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 35 | gudewife | gude wife aye | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | he | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 36 | to | unto | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 37 | ‘Nae langer she wept her tears were a spent Despair it was come, and she thou… | — | pg:19221 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 2 | world | warld | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 2 | sleep | rest | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 5 | he | — | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 6 | crown | croun | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | else | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | mak | make | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | crown | croun | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 7 | pound, my | pund, young | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 8 | crown | croun | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 8 | pound | pund | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 9 | gane | awa’ | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 10 | brake | brak | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 10 | our cow | the kye | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 12 | a-courting to | a-courtin’ | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 13 | fathre | father | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 13 | doughtna | couldna | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 16 | Jenny, | “Jennie, | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 19 | The | His | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 19 | Jenny | Jamie | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | Oh! | Or | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | was | do | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 20 | spared | live | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | me | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 21 | mither | mother | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | But | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 23 | So | — | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 23 | thoʻ | though | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 23 | at | in | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 24 | Now | Sae | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 24 | is | he was | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 26 | sitting sae mournfully ae night | mournfu’ as I sat on the stane | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 28 | back, love, | hame | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | sair, | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 31 | wished | wish that | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | Oh! | And | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | do | was | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 32 | live | born | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 34 | darena | daurna | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 34 | would | wad | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 35 | gudewife | gude wife aye | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| None | — | he | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 36 | to | unto | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |
| 37 | ‘Nae langer she wept her tears were a spent Despair it was come, and she thou… | — | pg:2620 | `version` | Song Book (1840) prints a different version from OBEV/GT/HBV (see poem summary) |

## anonymous/i-wish-i-were-where-helen-lies

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| None | — | Unknown | pg:2620 | `artifact:attribution-line` | witness side (HBV, pg:2620): trailing attribution line “Unknown” read as verse; collate._ATTRIBUTION does not match bare “Unknown”/“Anonymous” |

## claude-mckay/if-we-must-die

Copy-text: Claude McKay, Harlem Shadows (New York, Harcourt, Brace and Company, 1922)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 5 | O | oh, | pg:11986 | `copy-stands` | interjection spelling (O/oh); copy is Harlem Shadows (1922), witness is the Johnson anthology |
| 9 | O | Oh, | pg:11986 | `copy-stands` | interjection spelling (O/oh); copy is Harlem Shadows (1922), witness is the Johnson anthology |
| 10 | show us | still be | pg:11986 | `owner` | scan wikitext p.79 (q3) also reads “let us show us brave”; looks like an OCR/print slip vs witness “still be” — view the page image before emending |

## claude-mckay/to-the-white-fiends

Copy-text: The Book of American Negro Poetry, ed. James Weldon Johnson (New York, Harcourt, Brace and company, 1922)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 3 | even | every | pg:11986 | `copy-stands` | scan wikitext p.187 (validated q4) reads “for even one”; PG 11986 is a separate transcription of the same book — owner may confirm on image |

## clement-clarke-moore/a-visit-from-st-nicholas

Copy-text: Selections from the American Poets, ed. William Cullen Bryant (New York, Harper & Brothers, 1840)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 6 | through | in | pg:2619 | `copy-stands` | witness (HBV) prints a different textual tradition; Bryant’s Selections stands |
| 21 | now, | and | pg:2619 | `copy-stands` | witness (HBV) prints a different textual tradition; Bryant’s Selections stands |
| 22 | Blixen | Blitzen! | pg:2619 | `copy-stands` | scan wikitext p.289 (q3) reads “Donder and Blixen”: the copy edition’s spelling; witness uses Blitzen |
| None | — | dry | pg:2619 | `owner` | copy (q3, p.290) lacks “dry” before “leaves”; could be an OCR drop — view the page image |
| 40 | on | of | pg:2619 | `copy-stands` | witness (HBV) prints a different textual tradition; Bryant’s Selections stands |
| 44 | bowl full | bowlful | pg:2619 | `copy-stands` | witness (HBV) prints a different textual tradition; Bryant’s Selections stands |

## edgar-allan-poe/the-raven

Copy-text: THE RAVEN BY EDGAR ALLAN POE ILLUSTRATED BY GUSTAVE DORÉ [Illustration] WITH COMMENT BY EDMUND C. STEDMAN NEW YORK HARPER & BROTHERS, PUBLISHERS, FRANKLIN SQUARE 1884  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 32 | somewhat | something | pg:1065 | `copy-stands` | witness prints an earlier/different state (pg:25525 has “Angels whose faint”, “Soon I heard again”); Doré edition text stands |
| 57 | further | farther | pg:1065 | `owner` | both witnesses read “farther”; copy (PG 17192) has no scan — check the edition’s page image |
| 32 | again | — | pg:25525 | `copy-stands` | witness prints an earlier/different state (pg:25525 has “Angels whose faint”, “Soon I heard again”); Doré edition text stands |
| None | — | again | pg:25525 | `copy-stands` | witness prints an earlier/different state (pg:25525 has “Angels whose faint”, “Soon I heard again”); Doré edition text stands |
| 57 | further | farther | pg:25525 | `owner` | both witnesses read “farther”; copy (PG 17192) has no scan — check the edition’s page image |
| None | — | faint | pg:25525 | `copy-stands` | witness prints an earlier/different state (pg:25525 has “Angels whose faint”, “Soon I heard again”); Doré edition text stands |
| None | — | Published 1845. | pg:25525 | `artifact:trailer-line` | witness side (pg:25525): editorial note “Published 1845.” after the poem read as verse; trim the witness end anchor or drop trailing date notes in collate |

## edmund-spenser/calm-was-the-day-and-through-the-trembling

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| None | — | There in a meadow by the river’s side, A flock of nymphs I chancéd to espy, A… | pg:19221 | `artifact:locator-end-early` | copy side: end anchor is the refrain “Sweet Thames! run softly…”, which matched its first occurrence (18 lines, scan p.47 only); witnesses run to l.30. Fix the copy locator extent (and make extract._ws_excerpt honour end_occurrence); then re-collate |
| None | — | There, in a Meadow, by the Rivers side, A Flocke of Nymphes I chauncèd to esp… | pg:66619 | `artifact:locator-end-early` | copy side: end anchor is the refrain “Sweet Thames! run softly…”, which matched its first occurrence (18 lines, scan p.47 only); witnesses run to l.30. Fix the copy locator extent (and make extract._ws_excerpt honour end_occurrence); then re-collate |

## edna-st-vincent-millay/gods-world

Copy-text: Edna St. Vincent Millay, Poems (London, Martin Secker, 1926)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| None | — | Edna St. Vincent Millay [1892- | pg:2621 | `artifact:attribution-line` | witness side (HBV, pg:2621): “Edna St. Vincent Millay [1892-” — collate._ATTRIBUTION requires a closing bracket; allow an open date range |

## eugene-field/little-boy-blue

Copy-text: Eugene Field, Poems of Childhood (New York, C. Scribner's Sons, 1904)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 17 | Aye, | Ay, | pg:2619 | `copy-stands` | spelling (Aye/Ay); copy is Field’s own Poems of Childhood |

## george-wither/shall-i-wasting-in-despair

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861)  
Summary: OBEV and HBV print a different version (“make pale my cheeks”, “silly heart”, “well-deservings”, “She that bears a noble mind… If not outward helps she find”); the copy-text is Palgrave’s GT text. Owner chooses which text the book prints; recommend keeping GT if the book follows Palgrave.  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| None | — | make pale | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 3 | make pale | — | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 7 | be | think | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 7 | so to | well of | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 9 | foolish | silly | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 19 | merit’s value | well-deservings | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 20 | mine | my | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 22 | gain her | merit | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 23 | seem | be | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 27 | Those | She | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 27 | bear | bears | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 28 | Where they want of riches | If not outward helps she | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 29 | Think | Thinks | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 29 | they | he | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 30 | Who | That | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 30 | dare to | dares her | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 32 | though | how | pg:66619 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 20 | mine | my | pg:19221 | `owner` | two transcriptions of the Golden Treasury disagree; scan wikitext p.99 (q3) agrees with the copy (e.g. “If she seem not such to me.”); not an OCR-shaped error, probably a different GT printing — confirm on image |
| 23 | seem | be | pg:19221 | `owner` | two transcriptions of the Golden Treasury disagree; scan wikitext p.99 (q3) agrees with the copy (e.g. “If she seem not such to me.”); not an OCR-shaped error, probably a different GT printing — confirm on image |
| 32 | though | how | pg:19221 | `owner` | two transcriptions of the Golden Treasury disagree; scan wikitext p.99 (q3) agrees with the copy (e.g. “If she seem not such to me.”); not an OCR-shaped error, probably a different GT printing — confirm on image |
| None | — | make pale | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 3 | make pale | — | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 7 | be | think | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 7 | so to | well of | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 9 | foolish | silly | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 19 | merit’s value | well-deservings | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 20 | mine | my | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 22 | gain her | merit | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 23 | seem | be | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 27 | Those | She | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 27 | bear | bears | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 28 | Where they want of riches | If not outward helps she | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 29 | Think | Thinks | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 29 | they | he | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 30 | Who | That | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 30 | dare to | dares her | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |
| 32 | though | how | pg:2620 | `version` | OBEV/HBV print the other version of the poem (see summary) |

## john-donne/a-hymn-to-god-the-father

Copy-text: The Poems of John Donne, ed. Herbert J. C. Grierson, vol. 1 (Oxford, Clarendon Press, 1912)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 8 | sin | sins | pg:66619 | `copy-stands` | Grierson (1912) text stands; OBEV variant (sins, I’ve) |
| 13 | I have | I’ve | pg:66619 | `copy-stands` | Grierson (1912) text stands; OBEV variant (sins, I’ve) |

## john-greenleaf-whittier/maud-muller

Copy-text: John Greenleaf Whittier, The Complete Poetical Works of John Greenleaf Whittier (Boston & New York, Houghton, Mifflin and Company, 1895)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 3 | health | wealth | pg:2620 | `owner` | scan wikitext p.79 (q3) reads “glowed the health”; witness “wealth” — possible OCR w→h, view image |
| 10 | tilled | filled | pg:2620 | `owner` | scan wikitext p.79 (q3) reads “longing tilled her breast”; witness “filled” — typical OCR f→t, view image |
| 105 | of | — | pg:2620 | `copy-stands` | HBV variant (“For all sad words”); Whittier’s Complete Poetical Works stands |

## john-keats/la-belle-dame-sans-merci

Copy-text: John Keats, The Poetical Works of John Keats (Boston, DeWolfe, Fiske & Company, 1884)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 41 | is | — | pg:66619 | `owner` | scan wikitext p.258 (q3) reads “And is this is why I sojourn here,”; all three witnesses lack the first “is” — likely a transcription slip, view image then emend |
| 41 | is | — | pg:19221 | `owner` | scan wikitext p.258 (q3) reads “And is this is why I sojourn here,”; all three witnesses lack the first “is” — likely a transcription slip, view image then emend |
| 41 | is | — | pg:2620 | `owner` | scan wikitext p.258 (q3) reads “And is this is why I sojourn here,”; all three witnesses lack the first “is” — likely a transcription slip, view image then emend |

## john-keats/ode-on-a-grecian-urn

Copy-text: KEATS POEMS PUBLISHED IN 1820 Edited with Introduction and Notes by M. ROBERTSON Oxford At the Clarendon Press 1909  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 37 | this | its | pg:66619 | `copy-stands` | Robertson’s 1820-text edition stands; OBEV variant (its/this) |

## john-milton/lallegro

Copy-text: The Academy Series of English Classics MILTON MINOR POEMS L'Allegro Il Penseroso Comus Arcades On the Nativity Lycidas On Shakespeare At a Solemn Music Sonnets WITH INTRODUCTION AND NOTES BY SAMUEL THURBER ALLYN AND BACON Boston and Chicago COPYRIGHT, 1901, BY SAMUEL THURBER.  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 70 | landskip | landscape | pg:19221 | `copy-stands` | spelling (landskip/landscape/Lantskip) |
| 70 | landskip | Lantskip | pg:66619 | `copy-stands` | spelling (landskip/landscape/Lantskip) |

## john-milton/lycidas

Copy-text: John Milton, Comus and other poems by John Milton (London, Cambridge University Press Warehouse, 1906)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 69 | Næra ‘s | Neæra’s | pg:66619 | `artifact:apostrophe-after-italics` | copy side: wikitext “''Næra''{{'}}s” becomes “_Næra_‘s” — normalize._curl_line treats “_” as an opening context and emits ‘; then collate splits “‘s”. Fix _curl_line (a “_” closing italics after a letter counts as a word end). Residual Næra/Neæra is the 1906 edition’s spelling → copy-stands |
| 127 | contagian | contagion | pg:66619 | `owner` | scan wikitext p.66 (validated q4) reads “foul contagian spread”; both witnesses “contagion” — printer’s or transcription error; view image, emend with scan evidence if a misprint |
| 155 | they | thy | pg:66619 | `owner` | scan wikitext p.67 (validated q4) reads “where ere they bones are hurld”; witnesses “thy” — view image; emend with scan evidence if a misprint |
| 69 | Næra ‘s | Neaera’s | pg:19221 | `artifact:apostrophe-after-italics` | copy side: wikitext “''Næra''{{'}}s” becomes “_Næra_‘s” — normalize._curl_line treats “_” as an opening context and emits ‘; then collate splits “‘s”. Fix _curl_line (a “_” closing italics after a letter counts as a word end). Residual Næra/Neæra is the 1906 edition’s spelling → copy-stands |
| 127 | contagian | contagion | pg:19221 | `owner` | scan wikitext p.66 (validated q4) reads “foul contagian spread”; both witnesses “contagion” — printer’s or transcription error; view image, emend with scan evidence if a misprint |
| 155 | where ere they | where’er thy | pg:19221 | `owner` | scan wikitext p.67 (validated q4) reads “where ere they bones are hurld”; witnesses “thy” — view image; emend with scan evidence if a misprint |

## matthew-arnold/the-scholar-gipsy

Copy-text: POETICAL WORKS OF MATTHEW ARNOLD First Complete Edition printed September 1890. Reprinted November and December 1890. July 1891. POETICAL WORKS OF MATTHEW ARNOLD London MacMillan And Co. and New York 1891  
Summary: Copy (PG 27739, 1890 Poetical Works) has “punt’s rope chops”, “Light half-believers”, “vague resolves”, “thou wast”; SE and OBEV agree on “slow punt swings”, “Vague”, “weak”, “wert”. These are two authorial states, not slips. Owner chooses the copy-text state.  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 43 | enquired; | inquir’d. | se:matthew-arnold_poetry | `copy-stands` | spelling/elision-level; copy edition’s form |
| 76 | punt’s rope chops | slow punt swings | se:matthew-arnold_poetry | `version` | copy (1890 collected) and both witnesses (SE, OBEV) agree on a different reading — different authorial state |
| 87 | anemony, | anemone | se:matthew-arnold_poetry | `copy-stands` | spelling/elision-level; copy edition’s form |
| 100 | wast | wert | se:matthew-arnold_poetry | `version` | copy (1890 collected) and both witnesses (SE, OBEV) agree on a different reading — different authorial state |
| 125 | tow’rd | towards | se:matthew-arnold_poetry | `copy-stands` | spelling/elision-level; copy edition’s form |
| 172 | Light | Vague | se:matthew-arnold_poetry | `version` | copy (1890 collected) and both witnesses (SE, OBEV) agree on a different reading — different authorial state |
| 175 | vague | weak | se:matthew-arnold_poetry | `version` | copy (1890 collected) and both witnesses (SE, OBEV) agree on a different reading — different authorial state |
| 43 | enquired; | inquired. | pg:66619 | `copy-stands` | spelling/elision-level; copy edition’s form |
| 76 | punt’s rope chops | slow punt swings | pg:66619 | `version` | copy (1890 collected) and both witnesses (SE, OBEV) agree on a different reading — different authorial state |
| 87 | anemony, | anemone | pg:66619 | `copy-stands` | spelling/elision-level; copy edition’s form |
| 100 | wast | wert | pg:66619 | `version` | copy (1890 collected) and both witnesses (SE, OBEV) agree on a different reading — different authorial state |
| 125 | tow’rd | towards | pg:66619 | `copy-stands` | spelling/elision-level; copy edition’s form |
| 172 | Light | Vague | pg:66619 | `version` | copy (1890 collected) and both witnesses (SE, OBEV) agree on a different reading — different authorial state |
| 175 | vague | weak | pg:66619 | `version` | copy (1890 collected) and both witnesses (SE, OBEV) agree on a different reading — different authorial state |

## phillips-brooks/o-little-town-of-bethlehem

Copy-text: The University Hymn Book, ed. W.S. Milner, Rev. Alexander MacMillan &  Ernest MacMillian (music) (Oxford University Press, 1912)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 29 | heavenly | Christmas | pg:2619 | `copy-stands` | hymn-book text stands; HBV variant (Christmas, Emmanuel) |
| 32 | Immanuel. | Emmanuel! | pg:2619 | `copy-stands` | hymn-book text stands; HBV variant (Christmas, Emmanuel) |

## richard-lovelace/tell-me-not-sweet-i-am-unkind

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 10 | you | thou | pg:66619 | `copy-stands` | witness prints “thou” (different text); GT stands |
| 10 | shall | shalt | pg:66619 | `owner` | scan wikitext p.87 (q3) reads “As you too shall adore;” but PG GT reads “As you too shalt adore;” — two GT transcriptions disagree; view image |
| 10 | shall | shalt | pg:19221 | `owner` | scan wikitext p.87 (q3) reads “As you too shall adore;” but PG GT reads “As you too shalt adore;” — two GT transcriptions disagree; view image |
| 10 | you | thou | pg:2620 | `copy-stands` | witness prints “thou” (different text); GT stands |
| 10 | shall | shalt | pg:2620 | `owner` | scan wikitext p.87 (q3) reads “As you too shall adore;” but PG GT reads “As you too shalt adore;” — two GT transcriptions disagree; view image |

## richard-lovelace/when-love-with-unconfined-wings

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 5 | he | lie | pg:19221 | `owner` | scan wikitext p.96 (q3) reads “When I he tangled in her hair”; witnesses “lie” — classic OCR li→h, view image and emend |
| 5 | he | lie | pg:66619 | `owner` | scan wikitext p.96 (q3) reads “When I he tangled in her hair”; witnesses “lie” — classic OCR li→h, view image and emend |

## robert-browning/home-thoughts-from-abroad

Copy-text: Robert Browning, Bells and Pomegranates, Second Series, ed. Thomas James Wise (London, Ward, Lock & Company, Ltd., 1897)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 3 | who | whoever | pg:2621 | `copy-stands` | copy is the first edition (Bells and Pomegranates); HBV prints the later revised text |
| 17 | are | look | pg:2621 | `copy-stands` | copy is the first edition (Bells and Pomegranates); HBV prints the later revised text |

## robert-browning/madhouse-cells

Copy-text: Robert Browning, Bells and Pomegranates, First Series, ed. Thomas James Wise (London, Ward, Lock, 1896)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 30 | And | So, | pg:66619 | `copy-stands` | scan wikitext p.195 (q3) reads “And she was come”; witnesses print Browning’s later revision (“So, she was come”, “Happy and proud”) |
| 32 | Proud, very | Happy and | pg:66619 | `copy-stands` | scan wikitext p.195 (q3) reads “And she was come”; witnesses print Browning’s later revision (“So, she was come”, “Happy and proud”) |
| 30 | And | So, | pg:2620 | `copy-stands` | scan wikitext p.195 (q3) reads “And she was come”; witnesses print Browning’s later revision (“So, she was come”, “Happy and proud”) |
| 32 | Proud, very | Happy and | pg:2620 | `copy-stands` | scan wikitext p.195 (q3) reads “And she was come”; witnesses print Browning’s later revision (“So, she was come”, “Happy and proud”) |

## robert-burns/highland-mary

Copy-text: Anonymous, Five excellent love songs (Falkirk, T. Johnston, 1811)  
Summary: Copy-text is the 1811 Falkirk chapbook; scan wikitext p.7–8 (validated q4) reads “unfaulds ber robes”, “Higland Mary”, “thav wraps”, “O pale, pale new”, “bosom’s care.” — printer’s errors in the chapbook itself, faithfully transcribed. Owner: re-base on a better edition of Burns, or keep the chapbook and emend its misprints with scan evidence.  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 5 | unfaulds ber | unfauld her | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 6 | they | the | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 8 | of | O’ | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 8 | dear | sweet | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 16 | Higland | Highland | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 17 | mony | monie | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 20 | ourselves | oursels | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 22 | flow’r so | flower sae | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 24 | thav | That | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 25 | new, | now, | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 27 | ay | aye | pg:66619 | `version` | chapbook copy-text vs standard text (see summary) |
| 29 | And mould’ring now in silent dust, that heart that lo’ed me dearly! But still… | — | pg:66619 | `artifact:witness-end-early` | witness side (OBEV): end anchor “That dwelt on me sae kindly!” stops 4 lines short; set end to the last line “Shall live my Highland Mary.” |
| 5 | unfaulds ber | unfauld her | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 6 | they | the | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 8 | of | O’ | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 8 | dear | sweet | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 16 | Higland | Highland | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 20 | ourselves | oursels | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 21 | oh! | O! | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 22 | flow’r so | flower sae | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 24 | thav | That | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 25 | new, | now, | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 27 | ay | aye | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 31 | care. | core | pg:19221 | `version` | chapbook copy-text vs standard text (see summary) |
| 5 | unfaulds ber | unfauld her | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 6 | they | the | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 8 | of | O’ | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 8 | dear | sweet | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 13 | angel-wings, | angel’s wings | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 16 | Higland | Highland | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 20 | ourselves | oursels | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 21 | oh! | O! | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 22 | nipt | nipped | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 22 | flow’r so | flower sae | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 24 | thav | That | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 25 | new, | now, | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 27 | ay | aye | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 29 | mould’ring | moldering | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |
| 31 | care. | core | pg:2620 | `version` | chapbook copy-text vs standard text (see summary) |

## robert-burns/tam-o-shanter

Copy-text: THE COMPLETE WORKS OF ROBERT BURNS: CONTAINING HIS POEMS, SONGS, AND CORRESPONDENCE. WITH A NEW LIFE OF THE POET, AND NOTICES, CRITICAL AND BIOGRAPHICAL, BY ALLAN CUNNINGHAM. ELEGANTLY ILLUSTRATED. BOSTON: PHILLIPS, SAMPSON, AND COMPANY. NEW YORK: J.C. DERBY. 1855  
Summary: Copy-text PG 18500 (no scan) differs from two independent witnesses in ~7 word readings (Kirton, “Near and more” missing “near”, or/nor, cummock, a/ae, the/thy, strung/strang). Spelling/elision rows can stand; the word rows need the edition’s page images or a better-attested copy-text.  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 2 | neebors neebors | neibors, neibors, | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 6 | gettin’ | getting | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 26 | roaring | roarin’ | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 28 | Kirton | Kirkton | pg:1279 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 43 | vera | very | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 46 | ay | aye | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 50 | chorus:[105] | chorus: | pg:1279 | `artifact:footnote-marker` | copy side: “[105]” PG footnote reference kept as a word; strip r"\[\d+\]" in normalize.parse_pg_text |
| 54 | himself | himsel | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 67 | or | nor | pg:1279 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 89 | foord, Whare | ford, Where | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| None | — | near | pg:1279 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 140 | heft:[106] | heft; | pg:1279 | `artifact:footnote-marker` | copy side: “[106]” footnote reference; strip in normalize.parse_pg_text |
| 141 | o’ | of | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 142 | would | wad | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 150 | linket | linkit | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 161 | cummock, | crummock. | pg:1279 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 163 | kenn’d | kent | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 164 | a | ae | pg:1279 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 175 | kenn’d the | ken’d thy | pg:1279 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 182 | strung,) | strang), | pg:1279 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 200 | screech | skreich | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 206 | key-stane[107] of | key-stone o’ | pg:1279 | `artifact:footnote-marker` | copy side: “[107]” footnote reference; after stripping, residual “of/o’” (and key-stone) is spelling-level → copy-stands |
| 206 | brig; | brig;^1 | pg:1279 | `artifact:footnote-marker` | witness side (pg:1279): “^1” footnote marker; strip r"\^\d+" in normalize.parse_pg_text |
| 222 | run | rin | pg:1279 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 2 | neebors neebors | neibors neibors | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 6 | gettin’ | getting | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 26 | roaring | roarin’ | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 28 | Kirton | Kirkton | pg:75462 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 43 | vera | very | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 46 | ay | aye | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 50 | chorus:[105] | chorus: | pg:75462 | `artifact:footnote-marker` | copy side: “[105]” PG footnote reference kept as a word; strip r"\[\d+\]" in normalize.parse_pg_text |
| 54 | himself | himsel | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 67 | or | nor | pg:75462 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 89 | foord, Whare | ford, Where | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| None | — | near | pg:75462 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 135 | bluid red-rusted; | blude red rusted; | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 140 | heft:[106] | heft; | pg:75462 | `artifact:footnote-marker` | copy side: “[106]” footnote reference; strip in normalize.parse_pg_text |
| 141 | o’ | of | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 142 | would | wad | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 150 | linket | linkit | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 161 | Lowping an’ | Louping and | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 161 | cummock, | crummock, | pg:75462 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 163 | kenn’d | kent | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 164 | a | ae | pg:75462 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 166 | kenn’d | kent | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 175 | kenn’d the | kent thy | pg:75462 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 182 | strung,) | strang); | pg:75462 | `owner` | both witnesses agree against the copy on a word (Kirkton, near, nor, crummock, ae, thy, strang); PG 18500 has no scan — check its page images or re-base the copy-text |
| 200 | screech | skriech | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |
| 206 | key-stane[107] of | key-stane o’ | pg:75462 | `artifact:footnote-marker` | copy side: “[107]” footnote reference; after stripping, residual “of/o’” (and key-stone) is spelling-level → copy-stands |
| 222 | run | rin | pg:75462 | `copy-stands` | spelling/elision-level Scots vs English form; copy edition’s form |

## robert-burns/to-a-mouse

Copy-text: THE COMPLETE WORKS OF ROBERT BURNS: CONTAINING HIS POEMS, SONGS, AND CORRESPONDENCE. WITH A NEW LIFE OF THE POET, AND NOTICES, CRITICAL AND BIOGRAPHICAL, BY ALLAN CUNNINGHAM. ELEGANTLY ILLUSTRATED. BOSTON: PHILLIPS, SAMPSON, AND COMPANY. NEW YORK: J.C. DERBY. 1855  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 22 | foggage | faggage | pg:2621 | `copy-stands` | HBV modernises/varies spelling and elision (passed, through, though, naught, an’); Burns’s Complete Works stands |
| 24 | and | an’ | pg:2621 | `copy-stands` | HBV modernises/varies spelling and elision (passed, through, though, naught, an’); Burns’s Complete Works stands |
| 29 | past | passed | pg:2621 | `copy-stands` | HBV modernises/varies spelling and elision (passed, through, though, naught, an’); Burns’s Complete Works stands |
| 30 | thro’ | through | pg:2621 | `copy-stands` | HBV modernises/varies spelling and elision (passed, through, though, naught, an’); Burns’s Complete Works stands |
| 41 | nought | naught | pg:2621 | `copy-stands` | HBV modernises/varies spelling and elision (passed, through, though, naught, an’); Burns’s Complete Works stands |
| 41 | and | an’ | pg:2621 | `copy-stands` | HBV modernises/varies spelling and elision (passed, through, though, naught, an’); Burns’s Complete Works stands |
| 47 | tho’ | though | pg:2621 | `copy-stands` | HBV modernises/varies spelling and elision (passed, through, though, naught, an’); Burns’s Complete Works stands |

## robert-frost/my-long-two-pointed-ladders-sticking-through-a

Copy-text: Robert Frost, Collected Poems of Robert Frost (Henry Holt and Company, 1930)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 43 | The Code There were three in the meadow by the brook Gathering up windrows, p… | — | pg:65807 | `artifact:locator-overrun` | copy side: end anchor “‘Don’t let it bother you. You’ve found out something” lies in the next poem, so “The Code” (title and ~24 lines) is in the copy and the poem file; set end=“Or just some human sleep.” (as the witness) and re-import |

## robert-herrick/bid-me-to-live-and-i-will-live

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| None | — | will | pg:66619 | `copy-stands` | word order variant (I will / will I); PG GT agrees with the copy |
| None | — | will | pg:2620 | `copy-stands` | word order variant (I will / will I); PG GT agrees with the copy |

## rudyard-kipling/recessional

Copy-text: Multiple, Poems That Every Child Should Know, ed. Mary Elizabeth Burt (New York, Grosset & Dunlap, 1904)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 30 | Amen. | — | pg:66619 | `copy-stands` | copy edition prints the closing “Amen.”; OBEV omits it |

## rupert-brooke/the-old-vicarage-grantchester

Copy-text: Rupert Brooke, 1914 and other poems (London, Sidgwick & Jackson, 1915)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 34 | εἴθε γενοίμην would I were In Grantchester, in Grantchester! Some, it may be,… | — | pg:9484 | `artifact:witness-end-early` | witness side (pg:9484): end anchor “Where ’das Betreten’s’ not ’verboten’ …” is l.33, so 108 lines read as missing; set the witness end to “And is there honey still for tea?” |

## samuel-taylor-coleridge/kubla-khan

Copy-text: The Hundred Best Poems (lyrical) in the English language - second series, ed. Adam Luke Gowans (1904)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 12 | oh! | O, | pg:66619 | `copy-stands` | interjection spelling (oh!/O,) |

## samuel-taylor-coleridge/love

Copy-text: THE COMPLETE POETICAL WORKS OF SAMUEL TAYLOR COLERIDGE INCLUDING POEMS AND VERSIONS OF POEMS NOW PUBLISHED FOR THE FIRST TIME EDITED WITH TEXTUAL AND BIBLIOGRAPHICAL NOTES BY ERNEST HARTLEY COLERIDGE M.A., HON. F.R.S.L. IN TWO VOLUMES VOL. I: POEMS [Illustration] OXFORD AT THE CLARENDON PRESS 1912  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 13 | leant | leaned | se:william-wordsworth_samuel-taylor-coleridge_lyrical-ballads | `copy-stands` | copy (EHC Complete Poetical Works) stands; leant/leaned is spelling, word order is the earlier Lyrical Ballads state |
| None | — | low, the | se:william-wordsworth_samuel-taylor-coleridge_lyrical-ballads | `copy-stands` | copy (EHC Complete Poetical Works) stands; leant/leaned is spelling, word order is the earlier Lyrical Ballads state |
| 13 | leant | lean’d | pg:19221 | `copy-stands` | copy (EHC Complete Poetical Works) stands; leant/leaned is spelling, word order is the earlier Lyrical Ballads state |
| 13 | leant | leaned | pg:2620 | `copy-stands` | copy (EHC Complete Poetical Works) stands; leant/leaned is spelling, word order is the earlier Lyrical Ballads state |

## thomas-campbell/battle-of-the-baltic

Copy-text: Thomas Campbell, The poetical works of Thomas Campbell (London, Edward Moxon, 1837)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 29 | havock | havoc | pg:66619 | `copy-stands` | spelling (havock/havoc); scan wikitext p.103 (q3) reads “havock” |
| 29 | havock | havoc | pg:19221 | `copy-stands` | spelling (havock/havoc); scan wikitext p.103 (q3) reads “havock” |
| None | — | Brave hearts! to Britain’s pride Once so faithful and so true, On the deck of… | pg:19221 | `version` | GT prints an extra stanza (“Brave hearts! to Britain’s pride…”) absent from Campbell’s 1837 text, which ends at “Elsinore!”; recommend the copy stands |

## thomas-carew/he-that-loves-a-rosy-cheek

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| None | — | No tears, Celia, now shall win My resolved heart to return; I have searched t… | pg:2620 | `version` | HBV prints further stanzas (“No tears, Celia…”, “Some power…”); GT/OBEV print 12 lines. Owner decides extent; recommend the GT copy stands |

## thomas-dekker/art-thou-poor-yet-hast-thou-golden-slumbers

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| None | — | Canst drink the waters of the crispéd spring? O sweet content! Swimm’st thou … | pg:19221 | `artifact:locator-end-early` | copy side: end anchor is the refrain “Then hey nonny nonny…”, matched at its first occurrence (10 of 20 lines). Add end_occurrence=2 to the copy locator — extract._ws_excerpt currently ignores end_occurrence (takes en[0]); fix it to mirror extract_pg — and widen the page range if stanza 2 runs onto p.53 |

## thomas-hardy/woman-much-missed-how-you-call-to-me

Copy-text: Thomas Hardy, Satires of Circumstance (London Macmillan, 1914)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 17 | December 1912. | — | pg:65807 | `copy-stands` | the copy edition prints the dateline “December 1912.”; anthology omits it (consider marking it as a dateline, not a verse line) |

## thomas-hood/the-bridge-of-sighs

Copy-text: Thomas Hood, The Poetical Works of Thomas Hood (New York, G. P. Putnam's sons, 1873)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 91 | Through | Thro’ | pg:66619 | `copy-stands` | elision (Through/Thro’); copy edition’s form |
| 91 | Through | Thro’ | pg:19221 | `copy-stands` | elision (Through/Thro’); copy edition’s form |

## wallace-stevens/complacencies-of-the-peignoir-and-late

Copy-text: Poetry, a magazine of verse, Volume 7 (October 1915-March 1916), ed. Harriet Monroe (Chicago, 1916)  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 10 | sonic | some | pg:65807 | `owner` | scan wikitext p.113 (q3) reads “Seem things in sonic procession”; witness “some” — classic OCR m→ni/e→c, view image and emend |

## wallace-stevens/peter-quince-at-the-clavier

Copy-text: Wallace Stevens, Harmonium (New York, Alfred A. Knopf, 1923)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| None | — | In the green water, clear and warm, Susanna lay. She searched The touch of sp… | pg:65807 | `artifact:locator-extent` | copy side: copy (Harmonium p.130 only) and the Untermeyer witness end at “Pulse pizzicati of Hosanna.” (section I, 15 lines); pg:65807 runs on into section II. If the whole poem is meant, re-point the copy end anchor to its last line; owner confirms extent |

## william-blake/introduction

Copy-text: William Blake, Songs of Innocence and of Experience, copy Z (relief etching, printed 1826; Library of Congress)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 6 | chear. | cheer. | pg:66619 | `copy-stands` | Blake’s spelling “chear” (copy Z); witnesses modernise |
| 10 | chear | cheer!’ | pg:66619 | `copy-stands` | Blake’s spelling “chear” (copy Z); witnesses modernise |
| 6 | chear. | cheer. | pg:2619 | `copy-stands` | Blake’s spelling “chear” (copy Z); witnesses modernise |
| 10 | chear | cheer!” | pg:2619 | `copy-stands` | Blake’s spelling “chear” (copy Z); witnesses modernise |

## william-blake/the-little-black-boy

Copy-text: William Blake, Songs of Innocence and of Experience, copy Z (relief etching, printed 1826; Library of Congress)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 16 | Is | Are | pg:66619 | `copy-stands` | scan wikitext p.9 (q3) reads “Is but a cloud”; witnesses regularise to “Are” (not an OCR-shaped error) |
| 16 | Is | Are | pg:2619 | `copy-stands` | scan wikitext p.9 (q3) reads “Is but a cloud”; witnesses regularise to “Are” (not an OCR-shaped error) |

## william-collins/to-evening

Copy-text: William Collins, The Poetical Works of William Collins (London, William Pickering, 1830)  
Summary: Pickering 1830 prints “brawling springs”, “Then let me rove some wild and heathy scene; / Or find some ruin…”, “smiling Peace”, “love thy favourite name” and gives the other readings as “Variations” notes; OBEV and HBV print the other text (“solemn”, “lead, calm votaress, where some sheety lake…”, “rose-lipp’d Health”, “hymn”). Owner chooses which text the book prints; the line-number and “Variations.” rows are artifacts either way.  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 3 | brawling | solemn | pg:66619 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 4 | 4 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 10 | 10 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 15 | 15 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 20 | 20 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 25 | 25 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 29 | let me rove | lead, calm votaress, where | pg:66619 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 29 | wild and heathy scene; | sheety lake Cheers the lone heath, | pg:66619 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 30 | find | — | pg:66619 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 30 | ruin, ’midst | time-hallow’d pile, Or upland fallows grey Reflect | pg:66619 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 30 | dreary dells, 30 Whose walls more awful nod By thy religious gleams. | last cool gleam. | pg:66619 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 35 | 35 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 40 | 40 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 45 | 45 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 49 | 49 | — | pg:66619 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 50 | smiling Peace, | rose-lipp’d Health | pg:66619 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 52 | love | hymn | pg:66619 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 53 | Variations. | — | pg:66619 | `artifact:locator-overrun` | copy side: heading “Variations.” after the poem is in the poem file; the copy end anchor “And hymn thy favourite name!” is not the copy’s last line — set end=“And love thy favourite name!” |
| 3 | brawling | solemn | pg:19221 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 4 | 4 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 10 | 10 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 15 | 15 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 20 | 20 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 25 | 25 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 30 | 30 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 35 | 35 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 40 | 40 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 45 | 45 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 49 | 49 | — | pg:19221 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 53 | Variations. | — | pg:19221 | `artifact:locator-overrun` | copy side: heading “Variations.” after the poem is in the poem file; the copy end anchor “And hymn thy favourite name!” is not the copy’s last line — set end=“And love thy favourite name!” |
| 3 | brawling | solemn | pg:2621 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 4 | 4 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 10 | 10 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 15 | 15 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 20 | 20 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 25 | 25 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 29 | let me rove | lead, calm votaress, where | pg:2621 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 29 | wild and heathy scene; | sheety lake Cheers the lone heath, | pg:2621 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 30 | find | — | pg:2621 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 30 | ruin, ’midst | time-hallowed pile, Or upland fallows gray Reflect | pg:2621 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 30 | dreary dells, 30 Whose walls more awful nod By thy religious gleams. | last cool gleam. | pg:2621 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 35 | 35 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 40 | 40 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 45 | 45 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 49 | 49 | — | pg:2621 | `artifact:line-number` | copy side: printed margin line number ({{pline}}) captured; fix in progress — an uncommitted working-tree change adds "wst-pline" to normalize._SKIP_CLASSES and the re-collated `substantive` lists no longer carry these keys (checked: re-collating the poem file against pg:19221 leaves only 3:brawling and 53:Variations); redraft adjudications to drop these rows |
| 52 | love | hymn | pg:2621 | `version` | Pickering (1830) prints the 1746 text; anthologies print the revised text (see summary) |
| 52 | favourite | favorite | pg:2621 | `copy-stands` | US spelling in HBV |
| 53 | Variations. | — | pg:2621 | `artifact:locator-overrun` | copy side: heading “Variations.” after the poem is in the poem file; the copy end anchor “And hymn thy favourite name!” is not the copy’s last line — set end=“And love thy favourite name!” |

## william-miller/willie-winkie

Copy-text: Multiple, Poems That Every Child Should Know, ed. Mary Elizabeth Burt (New York, Grosset & Dunlap, 1904)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 4 | now | noo | pg:2619 | `copy-stands` | HBV uses broader Scots spellings (noo, crawin’) and omits the last stanza; Burt stands |
| 11 | crowin’ | crawin’ | pg:2619 | `copy-stands` | HBV uses broader Scots spellings (noo, crawin’) and omits the last stanza; Burt stands |
| 17 | Wearie is the mither that has a storie wean, A wee stumpie stoussie that cann… | — | pg:2619 | `copy-stands` | HBV uses broader Scots spellings (noo, crawin’) and omits the last stanza; Burt stands |

## william-shakespeare/when-in-disgrace-with-fortune-and-mens-eyes

Copy-text: The Works of William Shakespeare (1887), as transcribed in Project Gutenberg #100 and corrected by Standard Ebooks against scans of that edition  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 6 | possess’d, | possest, | pg:66619 | `copy-stands` | spelling (possess’d/possest) |
| 6 | possess’d, | possest, | pg:19221 | `copy-stands` | spelling (possess’d/possest) |

## william-wordsworth/lucy-gray

Copy-text: William Wordsworth, Poems, vol. I (London, Longman, Hurst, Rees, Orme, and Brown, 1815)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 23 | faggot-band; | fagot-brand. | pg:2619 | `copy-stands` | copy is the 1815 Poems; HBV prints Wordsworth’s later revised text |
| 38 | a | the | pg:2619 | `copy-stands` | copy is the 1815 Poems; HBV prints Wordsworth’s later revised text |
| None | — | They wept, | pg:2619 | `copy-stands` | copy is the 1815 Poems; HBV prints Wordsworth’s later revised text |
| 42 | now they | — | pg:2619 | `copy-stands` | copy is the 1815 Poems; HBV prints Wordsworth’s later revised text |
| 46 | downward | downwards | pg:2619 | `copy-stands` | copy is the 1815 Poems; HBV prints Wordsworth’s later revised text |
| 49 | long | low | pg:2619 | `copy-stands` | copy is the 1815 Poems; HBV prints Wordsworth’s later revised text |
| 55 | The | Those | pg:2619 | `copy-stands` | copy is the 1815 Poems; HBV prints Wordsworth’s later revised text |

## william-wordsworth/the-solitary-reaper

Copy-text: William Wordsworth, Poems, In Two Volumes, vol. Volume 2 (London, Longman, Hurst, Rees, and Orme, 1807)  
**Ready to accept after fixes** (all rows copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Recommendation | Reason |
|---|---|---|---|---|---|
| 10 | So sweetly | More welcome notes | pg:66619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| 10 | reposing | weary | pg:66619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| None | — | so thrilling ne’er | pg:66619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| 25 | Whate’er | Whatever | pg:66619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| 25 | sung | sang | pg:66619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| None | — | 529. Perfect Woman She was a phantom of delight When first she gleam’d upon m… | pg:66619 | `artifact:witness-overrun` | witness side (OBEV): end anchor “To haunt, to startle, and waylay.” is in the next poem (529 “Perfect Woman”); set the witness end to “Long after it was heard no more.” |
| 10 | So sweetly | More welcome notes | pg:19221 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| 10 | reposing | weary | pg:19221 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| 25 | sung | sang | pg:19221 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| 10 | So sweetly | More welcome notes | pg:2619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| 10 | reposing | weary | pg:2619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| None | — | so thrilling ne’er | pg:2619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
| 25 | sung | sang | pg:2619 | `copy-stands` | copy is the 1807 first edition (scan p.24 validated q4 reads “So sweetly to reposing bands”); witnesses print the later revision |
