# Adjudications: agent first pass

Agent first pass by Claude, dated 2026-12-06. Recommendations only; nothing has been accepted.

Every unaccepted record in `anthology/provenance/*/*.json` gets one recommendation; the owner decides. Machine-readable copy (exact `difference` keys): `build/adjudications-firstpass.json`. Readings are quoted from the provenance records and excerpts; Wikisource page quality is read from the copy excerpts (quality 4 = validated, 3 = proofread once). A transcription is not the page image, so likely OCR slips are `owner` rows (view image) rather than `adopt-witness`.

Key: `artifact:<kind>` pipeline or locator problem (side and fix given) · `punctuation-only` collation treated punctuation as substantive · `copy-stands` real difference, copy-text stands · `adopt-witness` scan shows the copy transcription wrong · `version` witness prints another version, owner chooses copy-text · `owner` cannot decide here.

Totals (377 rows, 41 poems): artifact 2, punctuation-only 0, copy-stands 121, adopt-witness 0, version 190, owner 64

## Summary

| Poem | Rows | artifact | punctuation-only | copy-stands | adopt-witness | version | owner | Ready after fixes |
|---|---|---|---|---|---|---|---|---|
| alexander-pope/elegy-to-the-memory-of-an-unfortunate-lady | 5 |  |  | 5 |  |  |  | yes |
| anne-barnard/auld-robin-gray | 128 |  |  |  |  | 125 | 3 |  |
| claude-mckay/if-we-must-die | 3 |  |  | 2 |  |  | 1 |  |
| claude-mckay/to-the-white-fiends | 1 |  |  | 1 |  |  |  | yes |
| clement-clarke-moore/a-visit-from-st-nicholas | 6 |  |  | 5 |  |  | 1 |  |
| edgar-allan-poe/the-raven | 6 |  |  | 4 |  |  | 2 |  |
| edmund-spenser/calm-was-the-day-and-through-the-trembling | 5 |  |  | 1 |  |  | 4 |  |
| eugene-field/little-boy-blue | 1 |  |  | 1 |  |  |  | yes |
| george-wither/shall-i-wasting-in-despair | 37 |  |  |  |  | 28 | 9 |  |
| john-donne/a-hymn-to-god-the-father | 2 |  |  | 2 |  |  |  | yes |
| john-greenleaf-whittier/maud-muller | 3 |  |  | 1 |  |  | 2 |  |
| john-keats/la-belle-dame-sans-merci | 3 |  |  |  |  |  | 3 |  |
| john-keats/ode-on-a-grecian-urn | 1 |  |  | 1 |  |  |  | yes |
| john-milton/lallegro | 2 |  |  | 2 |  |  |  | yes |
| john-milton/lycidas | 4 |  |  |  |  |  | 4 |  |
| matthew-arnold/the-scholar-gipsy | 14 |  |  | 6 |  | 8 |  |  |
| phillips-brooks/o-little-town-of-bethlehem | 2 |  |  | 2 |  |  |  | yes |
| richard-lovelace/tell-me-not-sweet-i-am-unkind | 5 |  |  | 2 |  |  | 3 |  |
| richard-lovelace/when-love-with-unconfined-wings | 2 |  |  |  |  |  | 2 |  |
| robert-browning/home-thoughts-from-abroad | 2 |  |  | 2 |  |  |  | yes |
| robert-browning/madhouse-cells | 4 |  |  | 4 |  |  |  | yes |
| robert-burns/highland-mary | 39 |  |  |  |  | 24 | 15 |  |
| robert-burns/tam-o-shanter | 45 |  |  | 31 |  |  | 14 |  |
| robert-burns/to-a-mouse | 7 |  |  | 7 |  |  |  | yes |
| robert-herrick/bid-me-to-live-and-i-will-live | 2 |  |  | 2 |  |  |  | yes |
| rudyard-kipling/recessional | 1 |  |  | 1 |  |  |  | yes |
| rupert-brooke/the-old-vicarage-grantchester | 1 | 1 |  |  |  |  |  | yes |
| samuel-taylor-coleridge/kubla-khan | 1 |  |  | 1 |  |  |  | yes |
| samuel-taylor-coleridge/love | 4 |  |  | 4 |  |  |  | yes |
| thomas-campbell/battle-of-the-baltic | 3 |  |  | 2 |  | 1 |  |  |
| thomas-carew/he-that-loves-a-rosy-cheek | 1 |  |  |  |  | 1 |  |  |
| thomas-hardy/woman-much-missed-how-you-call-to-me | 1 | 1 |  |  |  |  |  | yes |
| thomas-hood/the-bridge-of-sighs | 2 |  |  | 2 |  |  |  | yes |
| wallace-stevens/complacencies-of-the-peignoir-and-late | 1 |  |  |  |  |  | 1 |  |
| william-blake/introduction | 4 |  |  | 4 |  |  |  | yes |
| william-blake/the-little-black-boy | 2 |  |  | 2 |  |  |  | yes |
| william-collins/to-evening | 3 |  |  |  |  | 3 |  |  |
| william-miller/willie-winkie | 3 |  |  | 3 |  |  |  | yes |
| william-shakespeare/when-in-disgrace-with-fortune-and-mens-eyes | 2 |  |  | 2 |  |  |  | yes |
| william-wordsworth/lucy-gray | 7 |  |  | 7 |  |  |  | yes |
| william-wordsworth/the-solitary-reaper | 12 |  |  | 12 |  |  |  | yes |

## alexander-pope/elegy-to-the-memory-of-an-unfortunate-lady

Copy-text: THE POETICAL WORKS OF ALEXANDER POPE VOL. I. With Memoir, Critical Dissertation, and Explanatory Notes by THE REV. GEORGE GILFILLAN M.DCCC.LVI. (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 5 | Oh, | O, | OBEV | variant | copy-stands | Copy reads “Oh,” (“Oh, ever beauteous, ever friendly! tell,”), OBEV reads “O,”: spelling/elision-level; OBEV keeps its own older form, the Gilfillan (1856) copy-text stands. |
| 55 | though | tho’ | OBEV | variant | copy-stands | Copy reads “though” (“What, though no friends in sable weeds appear,”), OBEV reads “tho’”: spelling/elision-level; OBEV keeps its own older form, the Gilfillan (1856) copy-text stands. |
| 59 | though | tho’ | OBEV | variant | copy-stands | Copy reads “though” (“What, though no weeping loves thy ashes grace,”), OBEV reads “tho’”: spelling/elision-level; OBEV keeps its own older form, the Gilfillan (1856) copy-text stands. |
| 61 | though | tho’ | OBEV | variant | copy-stands | Copy reads “though” (“What, though no sacred earth allow thee room,”), OBEV reads “tho’”: spelling/elision-level; OBEV keeps its own older form, the Gilfillan (1856) copy-text stands. |
| 68 | relics | reliques | OBEV | variant | copy-stands | Copy reads “relics” (“The ground, now sacred by thy relics made.”), OBEV reads “reliques”: spelling/elision-level; OBEV keeps its own older form, the Gilfillan (1856) copy-text stands. |

## anne-barnard/auld-robin-gray

Copy-text: The Song Book No. 4 (Glasgow, 1840) (level 1)  
**Copy-text choice.** Copy-text choice is the real question: the Song Book (Glasgow 1840; copy pages 20-22 at Wikisource quality 4) prints a different version from all three anthologies (“sleep”/“rest”, “why didna Jenny dee”, “I’m come back, love”) plus a 4-line stanza (“Nae langer she wept…”) no witness has. Keep the Song Book (and decide on its misprint “fathre”) or re-base on an edition of the familiar 36-line text.  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 2 | world | warld | OBEV | version | version | Copy reads “world” where OBEV reads “warld” (“And a’ the warld to rest are gane,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 2 | sleep | rest | OBEV | version | version | Copy reads “sleep” where OBEV reads “rest” (“And a’ the warld to rest are gane,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 5 | he | — | OBEV | version | version | Copy reads “he” where OBEV reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 6 | crown | croun | OBEV | version | version | Copy reads “crown” where OBEV reads “croun” (“But saving a croun he had naething else beside:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | else | OBEV | version | version | Copy reads (nothing) where OBEV reads “else” (“But saving a croun he had naething else beside:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | mak | make | OBEV | version | version | Copy reads “mak” where OBEV reads “make” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | crown | croun | OBEV | version | version | Copy reads “crown” where OBEV reads “croun” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | pound, my | pund, young | OBEV | version | version | Copy reads “pound, my” where OBEV reads “pund, young” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 8 | crown | croun | OBEV | version | version | Copy reads “crown” where OBEV reads “croun” (“And the croun and the pund were baith for me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 8 | pound | pund | OBEV | version | version | Copy reads “pound” where OBEV reads “pund” (“And the croun and the pund were baith for me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 9 | gane | awa’ | OBEV | version | version | Copy reads “gane” where OBEV reads “awa’” (“He hadna been awa’ a week but only twa,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 10 | brake | brak | OBEV | version | version | Copy reads “brake” where OBEV reads “brak” (“When my father brak his arm, and the cow was stown awa’;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 10 | our | the | OBEV | version | version | Copy reads “our” where OBEV reads “the” (“When my father brak his arm, and the cow was stown awa’;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 12 | a-courting to | a-courtin’ | OBEV | version | version | Copy reads “a-courting to” where OBEV reads “a-courtin’” (“And auld Robin Gray came a-courtin’ me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 13 | fathre | father | OBEV | version | owner | Copy reads “My fathre couldna work, and my mother doughtna spin;”, OBEV reads “My father couldna work, and my mother couldna spin;”: the copy page (Song Book p.21, quality 4) itself reads “fathre”, a misprint in the Song Book; if the Song Book stays as copy-text, view the image and emend with scan evidence. |
| 13 | doughtna | couldna | OBEV | version | version | Copy reads “doughtna” where OBEV reads “couldna” (“My father couldna work, and my mother couldna spin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 16 | Jenny, | ‘Jennie, | OBEV | version | version | Copy reads “Jenny,” where OBEV reads “‘Jennie,” (“Said, ‘Jennie, for their sakes, O, marry me!’”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 19 | The | His | OBEV | version | version | Copy reads “The” where OBEV reads “His” (“His ship it was a wrack—Why didna Jamie dee?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 19 | Jenny | Jamie | OBEV | version | version | Copy reads “Jenny” where OBEV reads “Jamie” (“His ship it was a wrack—Why didna Jamie dee?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | Oh! | Or | OBEV | version | version | Copy reads “Oh!” where OBEV reads “Or” (“Or why do I live to cry, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | was | do | OBEV | version | version | Copy reads “was” where OBEV reads “do” (“Or why do I live to cry, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | spared | live | OBEV | version | version | Copy reads “spared” where OBEV reads “live” (“Or why do I live to cry, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | me | OBEV | version | version | Copy reads (nothing) where OBEV reads “me” (“My father urged me sair: my mother didna speak;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 21 | mither | mother | OBEV | version | version | Copy reads “mither” where OBEV reads “mother” (“My father urged me sair: my mother didna speak;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | But | OBEV | version | version | Copy reads (nothing) where OBEV reads “But” (“But she look’d in my face till my heart was like to break:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 23 | So | — | OBEV | version | version | Copy reads “So” where OBEV reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 23 | at | in | OBEV | version | version | Copy reads “at” where OBEV reads “in” (“They gi’ed him my hand, tho’ my heart was in the sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 24 | Now | Sae | OBEV | version | version | Copy reads “Now” where OBEV reads “Sae” (“Sae auld Robin Gray he was gudeman to me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 24 | is | he was | OBEV | version | version | Copy reads “is” where OBEV reads “he was” (“Sae auld Robin Gray he was gudeman to me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 26 | sitting sae mournfully ae night | mournfu’ as I sat on the stane | OBEV | version | version | Copy reads “sitting sae mournfully ae night” where OBEV reads “mournfu’ as I sat on the stane” (“When mournfu’ as I sat on the stane at the door,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 28 | back, love, | hame | OBEV | version | version | Copy reads “back, love,” where OBEV reads “hame” (“Till he said, ‘I’m come hame to marry thee.’”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | sair, | OBEV | version | version | Copy reads (nothing) where OBEV reads “sair,” (“O sair, sair did we greet, and muckle did we say;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 31 | wished | wish that | OBEV | version | version | Copy reads “wished” where OBEV reads “wish that” (“I wish that I were dead, but I’m no like to dee;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | Oh! | And | OBEV | version | version | Copy reads “Oh!” where OBEV reads “And” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | do | was | OBEV | version | version | Copy reads “do” where OBEV reads “was” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | live | born | OBEV | version | version | Copy reads “live” where OBEV reads “born” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 34 | darena | daurna | OBEV | version | version | Copy reads “darena” where OBEV reads “daurna” (“I daurna think on Jamie, for that wad be a sin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 34 | would | wad | OBEV | version | version | Copy reads “would” where OBEV reads “wad” (“I daurna think on Jamie, for that wad be a sin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 35 | gudewife | gude wife aye | OBEV | version | version | Copy reads “gudewife” where OBEV reads “gude wife aye” (“But I’ll do my best a gude wife aye to be,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | he | OBEV | version | version | Copy reads (nothing) where OBEV reads “he” (“For auld Robin Gray he is kind unto me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 36 | to | unto | OBEV | version | version | Copy reads “to” where OBEV reads “unto” (“For auld Robin Gray he is kind unto me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 37 | ‘Nae langer she wept her tears were a spent Despair it was come, and she thought it content; She thought it content, but her cheek it grew pale, And she dropp’d like a lily broke down by the hail. | — | OBEV | version | version | Copy reads “‘Nae langer she wept her tears were a spent Despair it was come, and she thought it content; She thought it content, but her cheek it grew pale, And she dropp’d like a lily broke down by the hail.” where OBEV reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 2 | world | warld | PG Golden Treasury | version | version | Copy reads “world” where PG Golden Treasury reads “warld” (“And a’ the warld to rest are gane,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 2 | sleep | rest | PG Golden Treasury | version | version | Copy reads “sleep” where PG Golden Treasury reads “rest” (“And a’ the warld to rest are gane,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 5 | he | — | PG Golden Treasury | version | version | Copy reads “he” where PG Golden Treasury reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 6 | crown | croun | PG Golden Treasury | version | version | Copy reads “crown” where PG Golden Treasury reads “croun” (“But saving a croun he had naething else beside:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | else | PG Golden Treasury | version | version | Copy reads (nothing) where PG Golden Treasury reads “else” (“But saving a croun he had naething else beside:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | mak | make | PG Golden Treasury | version | version | Copy reads “mak” where PG Golden Treasury reads “make” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | crown | croun | PG Golden Treasury | version | version | Copy reads “crown” where PG Golden Treasury reads “croun” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | pound, my | pund, young | PG Golden Treasury | version | version | Copy reads “pound, my” where PG Golden Treasury reads “pund, young” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 8 | crown | croun | PG Golden Treasury | version | version | Copy reads “crown” where PG Golden Treasury reads “croun” (“And the croun and the pund were baith for me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 8 | pound | pund | PG Golden Treasury | version | version | Copy reads “pound” where PG Golden Treasury reads “pund” (“And the croun and the pund were baith for me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 9 | gane | awa’ | PG Golden Treasury | version | version | Copy reads “gane” where PG Golden Treasury reads “awa’” (“He hadna been awa’ a week but only twa,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 10 | brake | brak | PG Golden Treasury | version | version | Copy reads “brake” where PG Golden Treasury reads “brak” (“When my father brak his arm, and the cow was stown awa;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 10 | our | the | PG Golden Treasury | version | version | Copy reads “our” where PG Golden Treasury reads “the” (“When my father brak his arm, and the cow was stown awa;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 12 | a-courting to | a-courtin’ | PG Golden Treasury | version | version | Copy reads “a-courting to” where PG Golden Treasury reads “a-courtin’” (“And auld Robin Gray came a-courtin’ me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 13 | fathre | father | PG Golden Treasury | version | owner | Copy reads “My fathre couldna work, and my mother doughtna spin;”, PG Golden Treasury reads “My father couldna work, and my mother couldna spin;”: the copy page (Song Book p.21, quality 4) itself reads “fathre”, a misprint in the Song Book; if the Song Book stays as copy-text, view the image and emend with scan evidence. |
| 13 | doughtna | couldna | PG Golden Treasury | version | version | Copy reads “doughtna” where PG Golden Treasury reads “couldna” (“My father couldna work, and my mother couldna spin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 16 | Jenny, | Jennie, | PG Golden Treasury | version | version | Copy reads “Jenny,” where PG Golden Treasury reads “Jennie,” (“Said, Jennie, for their sakes, O, marry me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 19 | The | His | PG Golden Treasury | version | version | Copy reads “The” where PG Golden Treasury reads “His” (“His ship it was a wrack—Why didna Jamie dee?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 19 | Jenny | Jamie | PG Golden Treasury | version | version | Copy reads “Jenny” where PG Golden Treasury reads “Jamie” (“His ship it was a wrack—Why didna Jamie dee?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | Oh! | Or | PG Golden Treasury | version | version | Copy reads “Oh!” where PG Golden Treasury reads “Or” (“Or why do I live to cry, Wae’s me?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | was | do | PG Golden Treasury | version | version | Copy reads “was” where PG Golden Treasury reads “do” (“Or why do I live to cry, Wae’s me?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | spared | live | PG Golden Treasury | version | version | Copy reads “spared” where PG Golden Treasury reads “live” (“Or why do I live to cry, Wae’s me?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 21 | urged | urgit | PG Golden Treasury | version | version | Copy reads “urged” where PG Golden Treasury reads “urgit” (“My father urgit sair: my mother didna speak;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 21 | mither | mother | PG Golden Treasury | version | version | Copy reads “mither” where PG Golden Treasury reads “mother” (“My father urgit sair: my mother didna speak;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | But | PG Golden Treasury | version | version | Copy reads (nothing) where PG Golden Treasury reads “But” (“But she look’d in my face till my heart was like to break:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 23 | So | — | PG Golden Treasury | version | version | Copy reads “So” where PG Golden Treasury reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 23 | tho’ | but | PG Golden Treasury | version | version | Copy reads “tho’” where PG Golden Treasury reads “but” (“They gi’ed him my hand, but my heart was at the sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 24 | Now | Sae | PG Golden Treasury | version | version | Copy reads “Now” where PG Golden Treasury reads “Sae” (“Sae auld Robin Gray he was gudeman to me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 24 | is | he was | PG Golden Treasury | version | version | Copy reads “is” where PG Golden Treasury reads “he was” (“Sae auld Robin Gray he was gudeman to me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 26 | sitting sae mournfully ae night | mournfu’ as I sat on the stane | PG Golden Treasury | version | version | Copy reads “sitting sae mournfully ae night” where PG Golden Treasury reads “mournfu’ as I sat on the stane” (“When mournfu’ as I sat on the stane at the door,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 28 | back, love, | hame | PG Golden Treasury | version | version | Copy reads “back, love,” where PG Golden Treasury reads “hame” (“Till he said, I’m come hame to marry thee.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | sair, | PG Golden Treasury | version | version | Copy reads (nothing) where PG Golden Treasury reads “sair,” (“O sair, sair did we greet, and muckle did we say;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 30 | we tore ourselves | I bad him gang | PG Golden Treasury | version | version | Copy reads “we tore ourselves” where PG Golden Treasury reads “I bad him gang” (“We took but ae kiss, and I bad him gang away;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 31 | wished | wish that | PG Golden Treasury | version | version | Copy reads “wished” where PG Golden Treasury reads “wish that” (“I wish that I were dead, but I’m no like to dee;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | Oh! | And | PG Golden Treasury | version | version | Copy reads “Oh!” where PG Golden Treasury reads “And” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | do | was | PG Golden Treasury | version | version | Copy reads “do” where PG Golden Treasury reads “was” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | live | born | PG Golden Treasury | version | version | Copy reads “live” where PG Golden Treasury reads “born” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 34 | darena | daurna | PG Golden Treasury | version | version | Copy reads “darena” where PG Golden Treasury reads “daurna” (“I daurna think on Jamie, for that wad be a sin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 34 | would | wad | PG Golden Treasury | version | version | Copy reads “would” where PG Golden Treasury reads “wad” (“I daurna think on Jamie, for that wad be a sin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 35 | gudewife | gude wife aye | PG Golden Treasury | version | version | Copy reads “gudewife” where PG Golden Treasury reads “gude wife aye” (“But I’ll do my best a gude wife aye to be,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | he | PG Golden Treasury | version | version | Copy reads (nothing) where PG Golden Treasury reads “he” (“For auld Robin Gray he is kind unto me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 36 | to | unto | PG Golden Treasury | version | version | Copy reads “to” where PG Golden Treasury reads “unto” (“For auld Robin Gray he is kind unto me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 37 | ‘Nae langer she wept her tears were a spent Despair it was come, and she thought it content; She thought it content, but her cheek it grew pale, And she dropp’d like a lily broke down by the hail. | — | PG Golden Treasury | version | version | Copy reads “‘Nae langer she wept her tears were a spent Despair it was come, and she thought it content; She thought it content, but her cheek it grew pale, And she dropp’d like a lily broke down by the hail.” where PG Golden Treasury reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 2 | world | warld | HBV | version | version | Copy reads “world” where HBV reads “warld” (“And a’ the warld to rest are gane,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 2 | sleep | rest | HBV | version | version | Copy reads “sleep” where HBV reads “rest” (“And a’ the warld to rest are gane,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 5 | he | — | HBV | version | version | Copy reads “he” where HBV reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 6 | crown | croun | HBV | version | version | Copy reads “crown” where HBV reads “croun” (“But saving a croun he had naething else beside:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | else | HBV | version | version | Copy reads (nothing) where HBV reads “else” (“But saving a croun he had naething else beside:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | mak | make | HBV | version | version | Copy reads “mak” where HBV reads “make” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | crown | croun | HBV | version | version | Copy reads “crown” where HBV reads “croun” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 7 | pound, my | pund, young | HBV | version | version | Copy reads “pound, my” where HBV reads “pund, young” (“To make the croun a pund, young Jamie gaed to sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 8 | crown | croun | HBV | version | version | Copy reads “crown” where HBV reads “croun” (“And the croun and the pund were baith for me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 8 | pound | pund | HBV | version | version | Copy reads “pound” where HBV reads “pund” (“And the croun and the pund were baith for me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 9 | gane | awa’ | HBV | version | version | Copy reads “gane” where HBV reads “awa’” (“He hadna been awa’ a week but only twa,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 10 | brake | brak | HBV | version | version | Copy reads “brake” where HBV reads “brak” (“When my father brak his arm, and the kye was stown awa’;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 10 | our cow | the kye | HBV | version | version | Copy reads “our cow” where HBV reads “the kye” (“When my father brak his arm, and the kye was stown awa’;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 12 | a-courting to | a-courtin’ | HBV | version | version | Copy reads “a-courting to” where HBV reads “a-courtin’” (“And auld Robin Gray came a-courtin’ me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 13 | fathre | father | HBV | version | owner | Copy reads “My fathre couldna work, and my mother doughtna spin;”, HBV reads “My father couldna work, and my mother couldna spin;”: the copy page (Song Book p.21, quality 4) itself reads “fathre”, a misprint in the Song Book; if the Song Book stays as copy-text, view the image and emend with scan evidence. |
| 13 | doughtna | couldna | HBV | version | version | Copy reads “doughtna” where HBV reads “couldna” (“My father couldna work, and my mother couldna spin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 16 | Jenny, | “Jennie, | HBV | version | version | Copy reads “Jenny,” where HBV reads ““Jennie,” (“Said, “Jennie, for their sakes, O, marry me!””): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 19 | The | His | HBV | version | version | Copy reads “The” where HBV reads “His” (“His ship it was a wrack - Why didna Jamie dee?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 19 | Jenny | Jamie | HBV | version | version | Copy reads “Jenny” where HBV reads “Jamie” (“His ship it was a wrack - Why didna Jamie dee?”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | Oh! | Or | HBV | version | version | Copy reads “Oh!” where HBV reads “Or” (“Or why do I live to cry, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | was | do | HBV | version | version | Copy reads “was” where HBV reads “do” (“Or why do I live to cry, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 20 | spared | live | HBV | version | version | Copy reads “spared” where HBV reads “live” (“Or why do I live to cry, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | me | HBV | version | version | Copy reads (nothing) where HBV reads “me” (“My father urged me sair: my mother didna speak;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 21 | mither | mother | HBV | version | version | Copy reads “mither” where HBV reads “mother” (“My father urged me sair: my mother didna speak;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | But | HBV | version | version | Copy reads (nothing) where HBV reads “But” (“But she looked in my face till my heart was like to break:”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 23 | So | — | HBV | version | version | Copy reads “So” where HBV reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 23 | tho’ | though | HBV | version | version | Copy reads “tho’” where HBV reads “though” (“They gi’ed him my hand, though my heart was in the sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 23 | at | in | HBV | version | version | Copy reads “at” where HBV reads “in” (“They gi’ed him my hand, though my heart was in the sea;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 24 | Now | Sae | HBV | version | version | Copy reads “Now” where HBV reads “Sae” (“Sae auld Robin Gray he was gudeman to me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 24 | is | he was | HBV | version | version | Copy reads “is” where HBV reads “he was” (“Sae auld Robin Gray he was gudeman to me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 26 | sitting sae mournfully ae night | mournfu’ as I sat on the stane | HBV | version | version | Copy reads “sitting sae mournfully ae night” where HBV reads “mournfu’ as I sat on the stane” (“When mournfu’ as I sat on the stane at the door,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 28 | back, love, | hame | HBV | version | version | Copy reads “back, love,” where HBV reads “hame” (“Till he said, “I’m come hame to marry thee.””): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | sair, | HBV | version | version | Copy reads (nothing) where HBV reads “sair,” (“O, sair, sair did we greet, and muckle did we say;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 31 | wished | wish that | HBV | version | version | Copy reads “wished” where HBV reads “wish that” (“I wish that I were dead, but I’m no like to dee;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | Oh! | And | HBV | version | version | Copy reads “Oh!” where HBV reads “And” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | do | was | HBV | version | version | Copy reads “do” where HBV reads “was” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 32 | live | born | HBV | version | version | Copy reads “live” where HBV reads “born” (“And why was I born to say, Wae’s me!”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 34 | darena | daurna | HBV | version | version | Copy reads “darena” where HBV reads “daurna” (“I daurna think on Jamie, for that wad be a sin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 34 | would | wad | HBV | version | version | Copy reads “would” where HBV reads “wad” (“I daurna think on Jamie, for that wad be a sin;”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 35 | gudewife | gude wife aye | HBV | version | version | Copy reads “gudewife” where HBV reads “gude wife aye” (“But I’ll do my best a gude wife aye to be,”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| None | — | he | HBV | version | version | Copy reads (nothing) where HBV reads “he” (“For auld Robin Gray he is kind unto me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 36 | to | unto | HBV | version | version | Copy reads “to” where HBV reads “unto” (“For auld Robin Gray he is kind unto me.”): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |
| 37 | ‘Nae langer she wept her tears were a spent Despair it was come, and she thought it content; She thought it content, but her cheek it grew pale, And she dropp’d like a lily broke down by the hail. | — | HBV | version | version | Copy reads “‘Nae langer she wept her tears were a spent Despair it was come, and she thought it content; She thought it content, but her cheek it grew pale, And she dropp’d like a lily broke down by the hail.” where HBV reads (nothing) ((nothing)): the Song Book (1840) prints a different version from OBEV/GT/HBV; owner chooses the copy-text. |

## claude-mckay/if-we-must-die

Copy-text: Claude McKay, Harlem Shadows (New York, Harcourt, Brace and Company, 1922) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 5 | O | oh, | PG #11986 | variant | copy-stands | Copy reads “O” (“If we must die, O let us nobly die,”), PG #11986 reads “oh,”: interjection spelling; Harlem Shadows (1922) stands over the Johnson anthology. |
| 9 | O | Oh, | PG #11986 | variant | copy-stands | Copy reads “O” (“O kinsmen! we must meet the common foe!”), PG #11986 reads “Oh,”: interjection spelling; Harlem Shadows (1922) stands over the Johnson anthology. |
| 10 | show us | still be | PG #11986 | variant | owner | Copy reads “Though far outnumbered let us show us brave,”, PG #11986 reads “Though far outnumbered, let us still be brave,”: copy page (Harlem Shadows p.79, quality 3) reads “let us show us brave”, an OCR-shaped slip against the witness’s “still be”; view the page image before emending. |

## claude-mckay/to-the-white-fiends

Copy-text: The Book of American Negro Poetry, ed. James Weldon Johnson (New York, Harcourt, Brace and company, 1922) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 3 | even | every | PG #11986 | variant | copy-stands | Copy reads “even” (“And shoot down ten of you for even one”), PG #11986 reads “every”: the copy page (BANP p.187) is validated (quality 4) and reads “for even one”; PG 11986 is a separate transcription of the same book, so the owner may confirm on the image, but nothing shows the copy wrong. |

## clement-clarke-moore/a-visit-from-st-nicholas

Copy-text: Selections from the American Poets, ed. William Cullen Bryant (New York, Harper & Brothers, 1840) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 6 | through | in | HBV | variant | copy-stands | Copy reads “through” (“While visions of sugarplums danced through their heads;”), HBV reads “in”: HBV prints another textual tradition of the poem; Bryant’s Selections (1840) stands. |
| 21 | now, | and | HBV | variant | copy-stands | Copy reads “now,” (““Now, Dasher! now, Dancer! now, Prancer! now, Vixen!”), HBV reads “and”: HBV prints another textual tradition of the poem; Bryant’s Selections (1840) stands. |
| 22 | Blixen | Blitzen! | HBV | variant | copy-stands | Copy reads “Blixen” (“On! Comet, on! Cupid, on! Donder and Blixen—”), HBV reads “Blitzen!”: the copy page (p.289) reads “Donder and Blixen”, the copy edition’s own spelling; HBV prints “Blitzen”. |
| None | — | dry | HBV | variant | owner | Copy reads “As leaves that before the wild hurricane fly,”, HBV reads “As dry leaves that before the wild hurricane fly,”: the copy (p.290, quality 3) lacks “dry” before “leaves”; could be an OCR drop or Bryant’s text — view the page image. |
| 40 | on | of | HBV | variant | copy-stands | Copy reads “on” (“And the beard on his chin was as white as the snow.”), HBV reads “of”: HBV prints another textual tradition of the poem; Bryant’s Selections (1840) stands. |
| 44 | bowl full | bowlful | HBV | variant | copy-stands | Copy reads “bowl full” (“That shook, when he laugh’d, like a bowl full of jelly.”), HBV reads “bowlful”: HBV prints another textual tradition of the poem; Bryant’s Selections (1840) stands. |

## edgar-allan-poe/the-raven

Copy-text: THE RAVEN BY EDGAR ALLAN POE ILLUSTRATED BY GUSTAVE DORÉ [Illustration] WITH COMMENT BY EDMUND C. STEDMAN NEW YORK HARPER & BROTHERS, PUBLISHERS, FRANKLIN SQUARE 1884 (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 32 | somewhat | something | PG #1065 | variant | copy-stands | Copy reads “somewhat” (“Soon again I heard a tapping, somewhat louder than before.”), PG #1065 reads “something”: the witness prints another state of the poem (PG 25525 “Angels whose faint”, “Soon I heard again”; PG 1065 “something louder”); the Doré (1884) text stands. |
| 57 | further | farther | PG #1065 | check-scan | owner | Copy reads “Nothing further then he uttered—not a feather then he fluttered—”, PG #1065 reads “Nothing farther then he uttered; not a feather then he fluttered—”: both witnesses read “farther” against the copy’s “further”; PG 17192 has no scan, so check the Doré edition’s page image. |
| 32 | again | — | PG #25525 | variant | copy-stands | Copy reads “again” (“Soon again I heard a tapping, somewhat louder than before.”), PG #25525 reads (nothing): the witness prints another state of the poem (PG 25525 “Angels whose faint”, “Soon I heard again”; PG 1065 “something louder”); the Doré (1884) text stands. |
| None | — | again | PG #25525 | variant | copy-stands | Copy reads (nothing) (“Soon again I heard a tapping, somewhat louder than before.”), PG #25525 reads “again”: the witness prints another state of the poem (PG 25525 “Angels whose faint”, “Soon I heard again”; PG 1065 “something louder”); the Doré (1884) text stands. |
| 57 | further | farther | PG #25525 | check-scan | owner | Copy reads “Nothing further then he uttered—not a feather then he fluttered—”, PG #25525 reads “Nothing farther then he uttered—not a feather then he fluttered—”: both witnesses read “farther” against the copy’s “further”; PG 17192 has no scan, so check the Doré edition’s page image. |
| None | — | faint | PG #25525 | variant | copy-stands | Copy reads (nothing) (“Swung by seraphim whose foot-falls tinkled on the tufted floor.”), PG #25525 reads “faint”: the witness prints another state of the poem (PG 25525 “Angels whose faint”, “Soon I heard again”; PG 1065 “something louder”); the Doré (1884) text stands. |

## edmund-spenser/calm-was-the-day-and-through-the-trembling

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 27 | crept | cropt | PG Golden Treasury | check-scan | owner | Copy reads “And with fine fingers crept full feateously”, PG Golden Treasury reads “And with fine fingers cropt full feateously”: both PG Golden Treasury and OBEV read “cropt”; the copy page (GT 1861 p.48) is only quality 3, so “crept” is a likely OCR slip — view the image and emend. |
| 80 | flowere, | flowers, | PG Golden Treasury | variant | owner | Copy reads “Scatter’d with flowere, through Thessaly they stream.”, PG Golden Treasury reads “Scatter’d with flowers, through Thessaly they stream,”: both witnesses read “flowers”/“Flowres”; “flowere” on the copy page (p.49, quality 3, which also shows OCR-like stray full stops nearby) is a likely OCR slip — view the image and emend. |
| 27 | crept | cropt | OBEV | check-scan | owner | Copy reads “And with fine fingers crept full feateously”, OBEV reads “And with fine Fingers cropt full feateously”: both PG Golden Treasury and OBEV read “cropt”; the copy page (GT 1861 p.48) is only quality 3, so “crept” is a likely OCR slip — view the image and emend. |
| 80 | flowere, | Flowres, | OBEV | variant | owner | Copy reads “Scatter’d with flowere, through Thessaly they stream.”, OBEV reads “Scattred with Flowres, through Thessaly they streeme,”: both witnesses read “flowers”/“Flowres”; “flowere” on the copy page (p.49, quality 3, which also shows OCR-like stray full stops nearby) is a likely OCR slip — view the image and emend. |
| 80 | stream. | streeme, | OBEV | variant | copy-stands | Copy reads “stream.” (“Scatter’d with flowere, through Thessaly they stream.”), OBEV reads “streeme,”: OBEV keeps old spelling (“streeme”); the GT copy-text’s “stream” stands. |

## eugene-field/little-boy-blue

Copy-text: Eugene Field, Poems of Childhood (New York, C. Scribner's Sons, 1904) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 17 | Aye, | Ay, | HBV | variant | copy-stands | Copy reads “Aye,” (“Aye, faithful to Little Boy Blue they stand,”), HBV reads “Ay,”: spelling (Aye/Ay); Field’s own Poems of Childhood stands. |

## george-wither/shall-i-wasting-in-despair

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861) (level 1)  
**Copy-text choice.** Copy-text choice is the real question: OBEV and HBV print another version (“make pale my cheeks”, “silly heart”, “well-deservings”, “She that bears a noble mind”); PG Golden Treasury agrees with the copy everywhere except lines 20, 23, 32, where all three witnesses read “my own”, “be not such”, “how great” against the copy’s “mine own”, “seem not such”, “though great” (copy p.99, quality 3) — view that page image.  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| None | — | make pale | OBEV | version | version | Copy reads (nothing) where OBEV reads “make pale” (“Or make pale my cheeks with care”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 3 | make pale | — | OBEV | version | version | Copy reads “make pale” where OBEV reads (nothing) ((nothing)): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 7 | be | think | OBEV | version | version | Copy reads “be” where OBEV reads “think” (“If she think not well of me,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 7 | so to | well of | OBEV | version | version | Copy reads “so to” where OBEV reads “well of” (“If she think not well of me,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 9 | foolish | silly | OBEV | version | version | Copy reads “foolish” where OBEV reads “silly” (“Shall my silly heart be pined”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 19 | merit’s value | well-deservings | OBEV | version | version | Copy reads “merit’s value” where OBEV reads “well-deservings” (“Or her well-deservings known”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 20 | mine | my | OBEV | version | owner | Copy reads “Make me quite forget mine own?”, OBEV reads “Make me quite forget my own?”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |
| 22 | gain her | merit | OBEV | version | version | Copy reads “gain her” where OBEV reads “merit” (“Which may merit name of Best,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 23 | seem | be | OBEV | version | owner | Copy reads “If she seem not such to me.”, OBEV reads “If she be not such to me,”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |
| 27 | Those | She | OBEV | version | version | Copy reads “Those” where OBEV reads “She” (“She that bears a noble mind,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 27 | bear | bears | OBEV | version | version | Copy reads “bear” where OBEV reads “bears” (“She that bears a noble mind,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 28 | Where they want of riches | If not outward helps she | OBEV | version | version | Copy reads “Where they want of riches” where OBEV reads “If not outward helps she” (“If not outward helps she find,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 29 | Think | Thinks | OBEV | version | version | Copy reads “Think” where OBEV reads “Thinks” (“Thinks what with them he would do”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 29 | they | he | OBEV | version | version | Copy reads “they” where OBEV reads “he” (“Thinks what with them he would do”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 30 | Who | That | OBEV | version | version | Copy reads “Who” where OBEV reads “That” (“That without them dares her woo;”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 30 | dare to | dares her | OBEV | version | version | Copy reads “dare to” where OBEV reads “dares her” (“That without them dares her woo;”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 32 | though | how | OBEV | version | owner | Copy reads “What care I though great she be?”, OBEV reads “What care I how great she be?”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |
| 20 | mine | my | PG Golden Treasury | check-scan | owner | Copy reads “Make me quite forget mine own?”, PG Golden Treasury reads “Make me quite forget my own?”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |
| 23 | seem | be | PG Golden Treasury | check-scan | owner | Copy reads “If she seem not such to me.”, PG Golden Treasury reads “If she be not such to me,”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |
| 32 | though | how | PG Golden Treasury | check-scan | owner | Copy reads “What care I though great she be?”, PG Golden Treasury reads “What care I how great she be?”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |
| None | — | make pale | HBV | version | version | Copy reads (nothing) where HBV reads “make pale” (“Or make pale my cheeks with care”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 3 | make pale | — | HBV | version | version | Copy reads “make pale” where HBV reads (nothing) ((nothing)): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 7 | be | think | HBV | version | version | Copy reads “be” where HBV reads “think” (“If she think not well of me,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 7 | so to | well of | HBV | version | version | Copy reads “so to” where HBV reads “well of” (“If she think not well of me,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 9 | foolish | silly | HBV | version | version | Copy reads “foolish” where HBV reads “silly” (“Shall my silly heart be pined”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 19 | merit’s value | well-deservings | HBV | version | version | Copy reads “merit’s value” where HBV reads “well-deservings” (“Or her well-deservings known”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 20 | mine | my | HBV | version | owner | Copy reads “Make me quite forget mine own?”, HBV reads “Make me quite forget my own?”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |
| 22 | gain her | merit | HBV | version | version | Copy reads “gain her” where HBV reads “merit” (“Which may merit name of Best,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 23 | seem | be | HBV | version | owner | Copy reads “If she seem not such to me.”, HBV reads “If she be not such to me,”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |
| 27 | Those | She | HBV | version | version | Copy reads “Those” where HBV reads “She” (“She that bears a noble mind,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 27 | bear | bears | HBV | version | version | Copy reads “bear” where HBV reads “bears” (“She that bears a noble mind,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 28 | Where they want of riches | If not outward helps she | HBV | version | version | Copy reads “Where they want of riches” where HBV reads “If not outward helps she” (“If not outward helps she find,”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 29 | Think | Thinks | HBV | version | version | Copy reads “Think” where HBV reads “Thinks” (“Thinks what with them he would do”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 29 | they | he | HBV | version | version | Copy reads “they” where HBV reads “he” (“Thinks what with them he would do”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 30 | Who | That | HBV | version | version | Copy reads “Who” where HBV reads “That” (“That without them dares her woo;”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 30 | dare to | dares her | HBV | version | version | Copy reads “dare to” where HBV reads “dares her” (“That without them dares her woo;”): OBEV/HBV print the other version of the poem; owner chooses the copy-text. |
| 32 | though | how | HBV | version | owner | Copy reads “What care I though great she be?”, HBV reads “What care I how great she be?”: all three witnesses (including PG Golden Treasury, which otherwise agrees with the copy) read against the copy here; copy page GT p.99 is quality 3 — view the image. |

## john-donne/a-hymn-to-god-the-father

Copy-text: The Poems of John Donne, ed. Herbert J. C. Grierson, vol. 1 (Oxford, Clarendon Press, 1912) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 8 | sin | sins | OBEV | variant | copy-stands | Copy reads “sin” (“Others to sin, and made my sin their door?”), OBEV reads “sins”: OBEV’s own reading; Grierson (1912) stands. |
| 13 | I have | I’ve | OBEV | variant | copy-stands | Copy reads “I have” (“I have a sin of fear, that when I have spun”), OBEV reads “I’ve”: OBEV’s own reading; Grierson (1912) stands. |

## john-greenleaf-whittier/maud-muller

Copy-text: John Greenleaf Whittier, The Complete Poetical Works of John Greenleaf Whittier (Boston & New York, Houghton, Mifflin and Company, 1895) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 3 | health | wealth | HBV | variant | owner | Copy reads “Beneath her torn hat glowed the health”, HBV reads “Beneath her torn hat glowed the wealth”: copy page p.79 (quality 3) reads “glowed the health”; witness “wealth” — possible OCR slip, view image. |
| 10 | tilled | filled | HBV | variant | owner | Copy reads “And a nameless longing tilled her breast,—”, HBV reads “And a nameless longing filled her breast, -”: copy page p.79 (quality 3) reads “longing tilled her breast”; witness “filled” — OCR-shaped f/t slip, view image and emend. |
| 105 | of | — | HBV | variant | copy-stands | Copy reads “of” (“For of all sad words of tongue or pen,”), HBV reads (nothing): HBV drops “of”; Whittier’s Complete Poetical Works (1895) stands. |

## john-keats/la-belle-dame-sans-merci

Copy-text: John Keats, The Poetical Works of John Keats (Boston, DeWolfe, Fiske & Company, 1884) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 41 | is | — | OBEV | check-scan | owner | Copy reads “And is this is why I sojourn here,”, OBEV reads (nothing): copy page p.258 (quality 3) reads “And is this is why”, all three witnesses lack the first “is” — a likely transcription slip; view image and emend. |
| 41 | is | — | PG Golden Treasury | check-scan | owner | Copy reads “And is this is why I sojourn here,”, PG Golden Treasury reads (nothing): copy page p.258 (quality 3) reads “And is this is why”, all three witnesses lack the first “is” — a likely transcription slip; view image and emend. |
| 41 | is | — | HBV | check-scan | owner | Copy reads “And is this is why I sojourn here,”, HBV reads (nothing): copy page p.258 (quality 3) reads “And is this is why”, all three witnesses lack the first “is” — a likely transcription slip; view image and emend. |

## john-keats/ode-on-a-grecian-urn

Copy-text: KEATS POEMS PUBLISHED IN 1820 Edited with Introduction and Notes by M. ROBERTSON Oxford At the Clarendon Press 1909 (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 37 | this | its | OBEV | variant | copy-stands | Copy reads “this” (“Is emptied of this folk, this pious morn?”), OBEV reads “its”: OBEV’s own reading; Robertson’s 1820-text edition stands. |

## john-milton/lallegro

Copy-text: The Academy Series of English Classics MILTON MINOR POEMS L'Allegro Il Penseroso Comus Arcades On the Nativity Lycidas On Shakespeare At a Solemn Music Sonnets WITH INTRODUCTION AND NOTES BY SAMUEL THURBER ALLYN AND BACON Boston and Chicago COPYRIGHT, 1901, BY SAMUEL THURBER. (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 70 | landskip | landscape | PG Golden Treasury | variant | copy-stands | Copy reads “landskip” (“Whilst the landskip round it measures:”), PG Golden Treasury reads “landscape”: spelling (landskip/landscape/Lantskip); the Thurber edition stands. |
| 70 | landskip | Lantskip | OBEV | variant | copy-stands | Copy reads “landskip” (“Whilst the landskip round it measures:”), OBEV reads “Lantskip”: spelling (landskip/landscape/Lantskip); the Thurber edition stands. |

## john-milton/lycidas

Copy-text: John Milton, Comus and other poems by John Milton (London, Cambridge University Press Warehouse, 1906) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 127 | contagian | contagion | OBEV | check-scan | owner | Copy reads “Rot inwardly and foul contagian spread:”, OBEV reads “Rot inwardly, and foul contagion spread:”: copy page p.66 (quality 4, validated) reads “contagian”; both witnesses “contagion” — a misprint in the 1906 edition or a transcription slip; view image, emend with scan evidence. |
| 155 | they | thy | OBEV | variant | owner | Copy reads “Wash far away, where ere they bones are hurld,”, OBEV reads “Wash far away, where ere thy bones are hurld,”: copy page p.67 (quality 4) reads “where ere they bones”; witnesses “thy” — view image, emend with scan evidence if a misprint. |
| 127 | contagian | contagion | PG Golden Treasury | check-scan | owner | Copy reads “Rot inwardly and foul contagian spread:”, PG Golden Treasury reads “Rot inwardly, and foul contagion spread:”: copy page p.66 (quality 4, validated) reads “contagian”; both witnesses “contagion” — a misprint in the 1906 edition or a transcription slip; view image, emend with scan evidence. |
| 155 | where ere they | where’er thy | PG Golden Treasury | variant | owner | Copy reads “Wash far away, where ere they bones are hurld,”, PG Golden Treasury reads “Wash far away,—where’er thy bones are hurl’d;”: copy page p.67 (quality 4) reads “where ere they bones”; witnesses “thy” — view image, emend with scan evidence if a misprint. |

## matthew-arnold/the-scholar-gipsy

Copy-text: POETICAL WORKS OF MATTHEW ARNOLD First Complete Edition printed September 1890. Reprinted November and December 1890. July 1891. POETICAL WORKS OF MATTHEW ARNOLD London MacMillan And Co. and New York 1891 (level 1)  
**Copy-text choice.** Copy (1890 collected edition, PG 27739, no scan) and both witnesses (Standard Ebooks, OBEV) differ at four places (l.76, 100, 172, 175) where the witnesses agree with each other: a different authorial state; owner decides which state to print. The remaining rows are spelling-level and the copy stands.  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 43 | enquired; | inquir’d. | Standard Ebooks | variant | copy-stands | Copy reads “enquired;” (“Met him, and of his way of life enquired;”), Standard Ebooks reads “inquir’d.”: spelling/elision-level; the copy edition’s form stands. |
| 76 | punt’s rope chops | slow punt swings | Standard Ebooks | check-scan | version | Copy reads “punt’s rope chops” where Standard Ebooks reads “slow punt swings” (“As the slow punt swings round:”): both witnesses (Standard Ebooks and OBEV) agree on the other reading: a different authorial state from the 1890 collected text; owner chooses. |
| 87 | anemony, | anemone | Standard Ebooks | check-scan | copy-stands | Copy reads “anemony,” (“Of flowers—the frail-leaf’d, white anemony,”), Standard Ebooks reads “anemone”: spelling/elision-level; the copy edition’s form stands. |
| 100 | wast | wert | Standard Ebooks | check-scan | version | Copy reads “wast” where Standard Ebooks reads “wert” (“But, when they came from bathing, thou wert gone.”): both witnesses (Standard Ebooks and OBEV) agree on the other reading: a different authorial state from the 1890 collected text; owner chooses. |
| 125 | tow’rd | towards | Standard Ebooks | check-scan | copy-stands | Copy reads “tow’rd” (“Thy face tow’rd Hinksey and its wintry ridge?”), Standard Ebooks reads “towards”: spelling/elision-level; the copy edition’s form stands. |
| 172 | Light | Vague | Standard Ebooks | check-scan | version | Copy reads “Light” where Standard Ebooks reads “Vague” (“Vague half-believers of our casual creeds,”): both witnesses (Standard Ebooks and OBEV) agree on the other reading: a different authorial state from the 1890 collected text; owner chooses. |
| 175 | vague | weak | Standard Ebooks | check-scan | version | Copy reads “vague” where Standard Ebooks reads “weak” (“Whose weak resolves never have been fulfill’d;”): both witnesses (Standard Ebooks and OBEV) agree on the other reading: a different authorial state from the 1890 collected text; owner chooses. |
| 43 | enquired; | inquired. | OBEV | variant | copy-stands | Copy reads “enquired;” (“Met him, and of his way of life enquired;”), OBEV reads “inquired.”: spelling/elision-level; the copy edition’s form stands. |
| 76 | punt’s rope chops | slow punt swings | OBEV | check-scan | version | Copy reads “punt’s rope chops” where OBEV reads “slow punt swings” (“As the slow punt swings round:”): both witnesses (Standard Ebooks and OBEV) agree on the other reading: a different authorial state from the 1890 collected text; owner chooses. |
| 87 | anemony, | anemone | OBEV | check-scan | copy-stands | Copy reads “anemony,” (“Of flowers—the frail-leaf’d, white anemony,”), OBEV reads “anemone”: spelling/elision-level; the copy edition’s form stands. |
| 100 | wast | wert | OBEV | check-scan | version | Copy reads “wast” where OBEV reads “wert” (“But, when they came from bathing, thou wert gone.”): both witnesses (Standard Ebooks and OBEV) agree on the other reading: a different authorial state from the 1890 collected text; owner chooses. |
| 125 | tow’rd | towards | OBEV | check-scan | copy-stands | Copy reads “tow’rd” (“Thy face tow’rd Hinksey and its wintry ridge?”), OBEV reads “towards”: spelling/elision-level; the copy edition’s form stands. |
| 172 | Light | Vague | OBEV | check-scan | version | Copy reads “Light” where OBEV reads “Vague” (“Vague half-believers of our casual creeds,”): both witnesses (Standard Ebooks and OBEV) agree on the other reading: a different authorial state from the 1890 collected text; owner chooses. |
| 175 | vague | weak | OBEV | check-scan | version | Copy reads “vague” where OBEV reads “weak” (“Whose weak resolves never have been fulfill’d;”): both witnesses (Standard Ebooks and OBEV) agree on the other reading: a different authorial state from the 1890 collected text; owner chooses. |

## phillips-brooks/o-little-town-of-bethlehem

Copy-text: The University Hymn Book, ed. W.S. Milner, Rev. Alexander MacMillan &  Ernest MacMillian (music) (Oxford University Press, 1912) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 29 | heavenly | Christmas | HBV | variant | copy-stands | Copy reads “heavenly” (“We hear the heavenly angels”), HBV reads “Christmas”: HBV prints another hymnal text; the University Hymn Book stands. |
| 32 | Immanuel. | Emmanuel! | HBV | variant | copy-stands | Copy reads “Immanuel.” (“Our Lord Immanuel.”), HBV reads “Emmanuel!”: HBV prints another hymnal text; the University Hymn Book stands. |

## richard-lovelace/tell-me-not-sweet-i-am-unkind

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 10 | you | thou | OBEV | variant | copy-stands | Copy reads “you” (“As you too shall adore;”), OBEV reads “thou”: the witness has its own reading “thou”; the GT copy-text stands. |
| 10 | shall | shalt | OBEV | check-scan | owner | Copy reads “As you too shall adore;”, OBEV reads “As thou too shalt adore;”: copy page GT 1861 p.87 (quality 3) reads “As you too shall adore”, while PG Golden Treasury reads “As you too shalt adore” — two GT transcriptions disagree; view image. |
| 10 | shall | shalt | PG Golden Treasury | check-scan | owner | Copy reads “As you too shall adore;”, PG Golden Treasury reads “As you too shalt adore;”: copy page GT 1861 p.87 (quality 3) reads “As you too shall adore”, while PG Golden Treasury reads “As you too shalt adore” — two GT transcriptions disagree; view image. |
| 10 | you | thou | HBV | variant | copy-stands | Copy reads “you” (“As you too shall adore;”), HBV reads “thou”: the witness has its own reading “thou”; the GT copy-text stands. |
| 10 | shall | shalt | HBV | check-scan | owner | Copy reads “As you too shall adore;”, HBV reads “As thou too shalt adore;”: copy page GT 1861 p.87 (quality 3) reads “As you too shall adore”, while PG Golden Treasury reads “As you too shalt adore” — two GT transcriptions disagree; view image. |

## richard-lovelace/when-love-with-unconfined-wings

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 5 | he | lie | PG Golden Treasury | check-scan | owner | Copy reads “When I he tangled in her hair”, PG Golden Treasury reads “When I lie tangled in her hair”: copy page GT 1861 p.96 (quality 3) reads “When I he tangled”; witnesses “lie” — classic OCR li/h slip, view image and emend. |
| 5 | he | lie | OBEV | check-scan | owner | Copy reads “When I he tangled in her hair”, OBEV reads “When I lie tangled in her hair”: copy page GT 1861 p.96 (quality 3) reads “When I he tangled”; witnesses “lie” — classic OCR li/h slip, view image and emend. |

## robert-browning/home-thoughts-from-abroad

Copy-text: Robert Browning, Bells and Pomegranates, Second Series, ed. Thomas James Wise (London, Ward, Lock & Company, Ltd., 1897) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 3 | who | whoever | HBV | variant | copy-stands | Copy reads “who” (“And who wakes in England”), HBV reads “whoever”: the copy is Bells and Pomegranates; HBV prints Browning’s later text. |
| 17 | are | look | HBV | variant | copy-stands | Copy reads “are” (“And though the fields are rough with hoary dew,”), HBV reads “look”: the copy is Bells and Pomegranates; HBV prints Browning’s later text. |

## robert-browning/madhouse-cells

Copy-text: Robert Browning, Bells and Pomegranates, First Series, ed. Thomas James Wise (London, Ward, Lock, 1896) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 30 | And | So, | OBEV | check-scan | copy-stands | Copy reads “And” (“And she was come through wind and rain.”), OBEV reads “So,”: copy page p.195 reads “And she was come” / “Proud, very proud”, the Bells and Pomegranates text; the witnesses print a later revision. |
| 32 | Proud, very | Happy and | OBEV | check-scan | copy-stands | Copy reads “Proud, very” (“Proud, very proud; at last I knew”), OBEV reads “Happy and”: copy page p.195 reads “And she was come” / “Proud, very proud”, the Bells and Pomegranates text; the witnesses print a later revision. |
| 30 | And | So, | HBV | check-scan | copy-stands | Copy reads “And” (“And she was come through wind and rain.”), HBV reads “So,”: copy page p.195 reads “And she was come” / “Proud, very proud”, the Bells and Pomegranates text; the witnesses print a later revision. |
| 32 | Proud, very | Happy and | HBV | check-scan | copy-stands | Copy reads “Proud, very” (“Proud, very proud; at last I knew”), HBV reads “Happy and”: copy page p.195 reads “And she was come” / “Proud, very proud”, the Bells and Pomegranates text; the witnesses print a later revision. |

## robert-burns/highland-mary

Copy-text: Anonymous, Five excellent love songs (Falkirk, T. Johnston, 1811) (level 1)  
**Copy-text choice.** Copy-text choice is the real question: the copy is the 1811 Falkirk chapbook; its pages 7-8 (quality 4) read “unfaulds ber robes”, “Higland Mary”, “thav wraps”, “O pale, pale new”, “bosom’s care.”, all against the three anthologies. Re-base on a better Burns text, or keep the chapbook and emend its misprints with scan evidence.  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 5 | unfaulds ber | unfauld her | OBEV | version | owner | Copy reads “There simmer first unfaulds ber robes,”, OBEV reads “There simmer first unfauld her robes,”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 6 | they | the | OBEV | version | version | Copy reads “they” where OBEV reads “the” (“And there the langest tarry;”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 8 | of | O’ | OBEV | version | version | Copy reads “of” where OBEV reads “O’” (“O’ my sweet Highland Mary.”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 8 | dear | sweet | OBEV | version | version | Copy reads “dear” where OBEV reads “sweet” (“O’ my sweet Highland Mary.”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 16 | Higland | Highland | OBEV | version | owner | Copy reads “was my sweet Higland Mary.”, OBEV reads “Was my sweet Highland Mary.”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 17 | mony | monie | OBEV | version | version | Copy reads “mony” where OBEV reads “monie” (“Wi’ monie a vow and lock’d embrace”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 20 | ourselves | oursels | OBEV | version | version | Copy reads “ourselves” where OBEV reads “oursels” (“We tore oursels asunder;”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 22 | flow’r so | flower sae | OBEV | version | version | Copy reads “flow’r so” where OBEV reads “flower sae” (“That nipt my flower sae early!”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 24 | thav | That | OBEV | version | owner | Copy reads “thav wraps my Highland Mary.”, OBEV reads “That wraps my Highland Mary!”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 25 | new, | now, | OBEV | version | owner | Copy reads “O pale, pale new, those rosy lips,”, OBEV reads “O pale, pale now, those rosy lips”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 27 | ay | aye | OBEV | version | version | Copy reads “ay” where OBEV reads “aye” (“And closed for aye the sparkling glance”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 31 | care. | core | OBEV | version | owner | Copy reads “But still within my bosom’s care.”, OBEV reads “But still within my bosom’s core”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 5 | unfaulds ber | unfauld her | PG Golden Treasury | version | owner | Copy reads “There simmer first unfaulds ber robes,”, PG Golden Treasury reads “There simmer first unfauld her robes,”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 6 | they | the | PG Golden Treasury | version | version | Copy reads “they” where PG Golden Treasury reads “the” (“And there the langest tarry;”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 8 | of | O’ | PG Golden Treasury | version | version | Copy reads “of” where PG Golden Treasury reads “O’” (“O’ my sweet Highland Mary.”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 8 | dear | sweet | PG Golden Treasury | version | version | Copy reads “dear” where PG Golden Treasury reads “sweet” (“O’ my sweet Highland Mary.”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 16 | Higland | Highland | PG Golden Treasury | version | owner | Copy reads “was my sweet Higland Mary.”, PG Golden Treasury reads “Was my sweet Highland Mary.”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 20 | ourselves | oursels | PG Golden Treasury | version | version | Copy reads “ourselves” where PG Golden Treasury reads “oursels” (“We tore oursels asunder;”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 21 | oh! | O! | PG Golden Treasury | version | version | Copy reads “oh!” where PG Golden Treasury reads “O!” (“But O! fell Death’s untimely frost,”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 22 | flow’r so | flower sae | PG Golden Treasury | version | version | Copy reads “flow’r so” where PG Golden Treasury reads “flower sae” (“That nipt my flower sae early!”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 24 | thav | That | PG Golden Treasury | version | owner | Copy reads “thav wraps my Highland Mary.”, PG Golden Treasury reads “That wraps my Highland Mary!”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 25 | new, | now, | PG Golden Treasury | version | owner | Copy reads “O pale, pale new, those rosy lips,”, PG Golden Treasury reads “O pale, pale now, those rosy lips,”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 27 | ay | aye | PG Golden Treasury | version | version | Copy reads “ay” where PG Golden Treasury reads “aye” (“And closed for aye the sparkling glance”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 31 | care. | core | PG Golden Treasury | version | owner | Copy reads “But still within my bosom’s care.”, PG Golden Treasury reads “But still within my bosom’s core”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 5 | unfaulds ber | unfauld her | HBV | version | owner | Copy reads “There simmer first unfaulds ber robes,”, HBV reads “There simmer first unfauld her robes,”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 6 | they | the | HBV | version | version | Copy reads “they” where HBV reads “the” (“And there the langest tarry;”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 8 | of | O’ | HBV | version | version | Copy reads “of” where HBV reads “O’” (“O’ my sweet Highland Mary.”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 8 | dear | sweet | HBV | version | version | Copy reads “dear” where HBV reads “sweet” (“O’ my sweet Highland Mary.”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 13 | angel-wings, | angel’s wings | HBV | version | version | Copy reads “angel-wings,” where HBV reads “angel’s wings” (“The golden hours on angel’s wings”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 16 | Higland | Highland | HBV | version | owner | Copy reads “was my sweet Higland Mary.”, HBV reads “Was my sweet Highland Mary.”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 20 | ourselves | oursels | HBV | version | version | Copy reads “ourselves” where HBV reads “oursels” (“We tore oursels asunder;”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 21 | oh! | O! | HBV | version | version | Copy reads “oh!” where HBV reads “O!” (“But, O! fell Death’s untimely frost,”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 22 | nipt | nipped | HBV | version | version | Copy reads “nipt” where HBV reads “nipped” (“That nipped my flower sae early!”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 22 | flow’r so | flower sae | HBV | version | version | Copy reads “flow’r so” where HBV reads “flower sae” (“That nipped my flower sae early!”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 24 | thav | That | HBV | version | owner | Copy reads “thav wraps my Highland Mary.”, HBV reads “That wraps my Highland Mary!”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 25 | new, | now, | HBV | version | owner | Copy reads “O pale, pale new, those rosy lips,”, HBV reads “O pale, pale now, those rosy lips,”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |
| 27 | ay | aye | HBV | version | version | Copy reads “ay” where HBV reads “aye” (“And closed for aye the sparkling glance”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 29 | mould’ring | moldering | HBV | version | version | Copy reads “mould’ring” where HBV reads “moldering” (“And moldering now in silent dust”): chapbook copy-text against the standard text; owner chooses the copy-text. |
| 31 | care. | core | HBV | version | owner | Copy reads “But still within my bosom’s care.”, HBV reads “But still within my bosom’s core”: the copy page (chapbook p.7-8, quality 4) has this misprint itself; keep the chapbook and emend with scan evidence, or re-base the copy-text. |

## robert-burns/tam-o-shanter

Copy-text: THE COMPLETE WORKS OF ROBERT BURNS: CONTAINING HIS POEMS, SONGS, AND CORRESPONDENCE. WITH A NEW LIFE OF THE POET, AND NOTICES, CRITICAL AND BIOGRAPHICAL, BY ALLAN CUNNINGHAM. ELEGANTLY ILLUSTRATED. BOSTON: PHILLIPS, SAMPSON, AND COMPANY. NEW YORK: J.C. DERBY. 1855 (level 1)  
Copy is PG 18500 (Cunningham 1855) with no scan. Seven words where both witnesses agree against the copy (Kirkton, nor, near, crummock, ae, thy, strang) need the edition’s page images or a re-based copy-text; the rest are Scots/English spelling and elision, where the copy stands.  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 2 | neebors neebors | neibors, neibors, | PG #1279 | variant | copy-stands | Copy reads “neebors neebors” (“And drouthy neebors neebors meet,”), PG #1279 reads “neibors, neibors,”: Scots/English spelling or elision; the copy edition’s form stands. |
| 6 | gettin’ | getting | PG #1279 | check-scan | copy-stands | Copy reads “gettin’” (“An’ gettin’ fou and unco happy,”), PG #1279 reads “getting”: Scots/English spelling or elision; the copy edition’s form stands. |
| 26 | roaring | roarin’ | PG #1279 | check-scan | copy-stands | Copy reads “roaring” (“The smith and thee gat roaring fou on;”), PG #1279 reads “roarin’”: Scots/English spelling or elision; the copy edition’s form stands. |
| 28 | Kirton | Kirkton | PG #1279 | check-scan | owner | Copy reads “Thou drank wi’ Kirton Jean till Monday.”, PG #1279 reads “Thou drank wi’ Kirkton Jean till Monday,”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 43 | vera | very | PG #1279 | check-scan | copy-stands | Copy reads “vera” (“Tam lo’ed him like a vera brither;”), PG #1279 reads “very”: Scots/English spelling or elision; the copy edition’s form stands. |
| 46 | ay | aye | PG #1279 | check-scan | copy-stands | Copy reads “ay” (“And ay the ale was growing better:”), PG #1279 reads “aye”: Scots/English spelling or elision; the copy edition’s form stands. |
| 54 | himself | himsel | PG #1279 | check-scan | copy-stands | Copy reads “himself” (“E’en drown’d himself amang the nappy!”), PG #1279 reads “himsel”: Scots/English spelling or elision; the copy edition’s form stands. |
| 67 | or | nor | PG #1279 | check-scan | owner | Copy reads “Nae man can tether time or tide;”, PG #1279 reads “Nae man can tether Time nor Tide,”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 89 | foord, Whare | ford, Where | PG #1279 | check-scan | copy-stands | Copy reads “foord, Whare” (“By this time he was cross the foord,”), PG #1279 reads “ford, Where”: Scots/English spelling or elision; the copy edition’s form stands. |
| None | — | near | PG #1279 | check-scan | owner | Copy reads “Near and more the thunders roll;”, PG #1279 reads “Near and more near the thunders roll,”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 141 | o’ | of | PG #1279 | check-scan | copy-stands | Copy reads “o’” (“Wi’ mair o’ horrible and awfu’,”), PG #1279 reads “of”: Scots/English spelling or elision; the copy edition’s form stands. |
| 142 | would | wad | PG #1279 | check-scan | copy-stands | Copy reads “would” (“Which ev’n to name would be unlawfu’.”), PG #1279 reads “wad”: Scots/English spelling or elision; the copy edition’s form stands. |
| 150 | linket | linkit | PG #1279 | check-scan | copy-stands | Copy reads “linket” (“And linket at it in her sark!”), PG #1279 reads “linkit”: Scots/English spelling or elision; the copy edition’s form stands. |
| 161 | cummock, | crummock. | PG #1279 | variant | owner | Copy reads “Lowping an’ flinging on a cummock,”, PG #1279 reads “Louping an’ flinging on a crummock.”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 163 | kenn’d | kent | PG #1279 | check-scan | copy-stands | Copy reads “kenn’d” (“But Tam kenn’d what was what fu’ brawlie,”), PG #1279 reads “kent”: Scots/English spelling or elision; the copy edition’s form stands. |
| 164 | a | ae | PG #1279 | check-scan | owner | Copy reads “There was a winsome wench and walie,”, PG #1279 reads “There was ae winsome wench and waulie”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 175 | kenn’d the | ken’d thy | PG #1279 | variant | owner | Copy reads “Ah! little kenn’d the reverend grannie,”, PG #1279 reads “Ah! little ken’d thy reverend grannie,”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 182 | strung,) | strang), | PG #1279 | variant | owner | Copy reads “(A souple jade she was and strung,)”, PG #1279 reads “(A souple jade she was and strang),”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 200 | screech | skreich | PG #1279 | variant | copy-stands | Copy reads “screech” (“Wi’ mony an eldritch screech and hollow.”), PG #1279 reads “skreich”: Scots/English spelling or elision; the copy edition’s form stands. |
| 206 | key-stane of | key-stone o’ | PG #1279 | variant | copy-stands | Copy reads “key-stane of” (“And win the key-stane of the brig;”), PG #1279 reads “key-stone o’”: Scots/English spelling or elision; the copy edition’s form stands. |
| 222 | run | rin | PG #1279 | check-scan | copy-stands | Copy reads “run” (“Or cutty-sarks run in your mind,”), PG #1279 reads “rin”: Scots/English spelling or elision; the copy edition’s form stands. |
| 2 | neebors neebors | neibors neibors | PG #75462 | variant | copy-stands | Copy reads “neebors neebors” (“And drouthy neebors neebors meet,”), PG #75462 reads “neibors neibors”: Scots/English spelling or elision; the copy edition’s form stands. |
| 6 | gettin’ | getting | PG #75462 | check-scan | copy-stands | Copy reads “gettin’” (“An’ gettin’ fou and unco happy,”), PG #75462 reads “getting”: Scots/English spelling or elision; the copy edition’s form stands. |
| 26 | roaring | roarin’ | PG #75462 | check-scan | copy-stands | Copy reads “roaring” (“The smith and thee gat roaring fou on;”), PG #75462 reads “roarin’”: Scots/English spelling or elision; the copy edition’s form stands. |
| 28 | Kirton | Kirkton | PG #75462 | check-scan | owner | Copy reads “Thou drank wi’ Kirton Jean till Monday.”, PG #75462 reads “Thou drank wi’ Kirkton Jean till Monday.”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 43 | vera | very | PG #75462 | check-scan | copy-stands | Copy reads “vera” (“Tam lo’ed him like a vera brither;”), PG #75462 reads “very”: Scots/English spelling or elision; the copy edition’s form stands. |
| 46 | ay | aye | PG #75462 | check-scan | copy-stands | Copy reads “ay” (“And ay the ale was growing better:”), PG #75462 reads “aye”: Scots/English spelling or elision; the copy edition’s form stands. |
| 54 | himself | himsel | PG #75462 | check-scan | copy-stands | Copy reads “himself” (“E’en drown’d himself amang the nappy!”), PG #75462 reads “himsel”: Scots/English spelling or elision; the copy edition’s form stands. |
| 67 | or | nor | PG #75462 | check-scan | owner | Copy reads “Nae man can tether time or tide;”, PG #75462 reads “Nae man can tether time nor tide;”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 89 | foord, Whare | ford, Where | PG #75462 | check-scan | copy-stands | Copy reads “foord, Whare” (“By this time he was cross the foord,”), PG #75462 reads “ford, Where”: Scots/English spelling or elision; the copy edition’s form stands. |
| None | — | near | PG #75462 | check-scan | owner | Copy reads “Near and more the thunders roll;”, PG #75462 reads “Near and more near the thunders roll:”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 135 | bluid red-rusted; | blude red rusted; | PG #75462 | variant | copy-stands | Copy reads “bluid red-rusted;” (“Five tomahawks, wi’ bluid red-rusted;”), PG #75462 reads “blude red rusted;”: Scots/English spelling or elision; the copy edition’s form stands. |
| 141 | o’ | of | PG #75462 | check-scan | copy-stands | Copy reads “o’” (“Wi’ mair o’ horrible and awfu’,”), PG #75462 reads “of”: Scots/English spelling or elision; the copy edition’s form stands. |
| 142 | would | wad | PG #75462 | check-scan | copy-stands | Copy reads “would” (“Which ev’n to name would be unlawfu’.”), PG #75462 reads “wad”: Scots/English spelling or elision; the copy edition’s form stands. |
| 150 | linket | linkit | PG #75462 | check-scan | copy-stands | Copy reads “linket” (“And linket at it in her sark!”), PG #75462 reads “linkit”: Scots/English spelling or elision; the copy edition’s form stands. |
| 161 | Lowping an’ | Louping and | PG #75462 | variant | copy-stands | Copy reads “Lowping an’” (“Lowping an’ flinging on a cummock,”), PG #75462 reads “Louping and”: Scots/English spelling or elision; the copy edition’s form stands. |
| 161 | cummock, | crummock, | PG #75462 | variant | owner | Copy reads “Lowping an’ flinging on a cummock,”, PG #75462 reads “Louping and flinging on a crummock,”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 163 | kenn’d | kent | PG #75462 | check-scan | copy-stands | Copy reads “kenn’d” (“But Tam kenn’d what was what fu’ brawlie,”), PG #75462 reads “kent”: Scots/English spelling or elision; the copy edition’s form stands. |
| 164 | a | ae | PG #75462 | check-scan | owner | Copy reads “There was a winsome wench and walie,”, PG #75462 reads “There was ae winsome wench and walie”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 166 | kenn’d | kent | PG #75462 | variant | copy-stands | Copy reads “kenn’d” (“(Lang after kenn’d on Carrick shore;”), PG #75462 reads “kent”: Scots/English spelling or elision; the copy edition’s form stands. |
| 175 | kenn’d the | kent thy | PG #75462 | variant | owner | Copy reads “Ah! little kenn’d the reverend grannie,”, PG #75462 reads “Ah! little kent thy reverend grannie”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 182 | strung,) | strang); | PG #75462 | variant | owner | Copy reads “(A souple jade she was and strung,)”, PG #75462 reads “(A souple jad she was, and strang);”: both witnesses agree against the copy on a word; PG 18500 has no scan — check the 1855 edition’s page images or re-base the copy-text. |
| 200 | screech | skriech | PG #75462 | variant | copy-stands | Copy reads “screech” (“Wi’ mony an eldritch screech and hollow.”), PG #75462 reads “skriech”: Scots/English spelling or elision; the copy edition’s form stands. |
| 206 | of | o’ | PG #75462 | variant | copy-stands | Copy reads “of” (“And win the key-stane of the brig;”), PG #75462 reads “o’”: Scots/English spelling or elision; the copy edition’s form stands. |
| 222 | run | rin | PG #75462 | check-scan | copy-stands | Copy reads “run” (“Or cutty-sarks run in your mind,”), PG #75462 reads “rin”: Scots/English spelling or elision; the copy edition’s form stands. |

## robert-burns/to-a-mouse

Copy-text: THE COMPLETE WORKS OF ROBERT BURNS: CONTAINING HIS POEMS, SONGS, AND CORRESPONDENCE. WITH A NEW LIFE OF THE POET, AND NOTICES, CRITICAL AND BIOGRAPHICAL, BY ALLAN CUNNINGHAM. ELEGANTLY ILLUSTRATED. BOSTON: PHILLIPS, SAMPSON, AND COMPANY. NEW YORK: J.C. DERBY. 1855 (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 22 | foggage | faggage | HBV | variant | copy-stands | Copy reads “foggage” (“O’ foggage green!”), HBV reads “faggage”: HBV varies spelling and elision; Burns’s Complete Works (1855) stands. |
| 24 | and | an’ | HBV | variant | copy-stands | Copy reads “and” (“Baith snell and keen!”), HBV reads “an’”: HBV varies spelling and elision; Burns’s Complete Works (1855) stands. |
| 29 | past | passed | HBV | variant | copy-stands | Copy reads “past” (“‘Till, crash! the cruel coulter past”), HBV reads “passed”: HBV varies spelling and elision; Burns’s Complete Works (1855) stands. |
| 30 | thro’ | through | HBV | variant | copy-stands | Copy reads “thro’” (“Out thro’ thy cell.”), HBV reads “through”: HBV varies spelling and elision; Burns’s Complete Works (1855) stands. |
| 41 | nought | naught | HBV | variant | copy-stands | Copy reads “nought” (“An’ lea’e us nought but grief and pain,”), HBV reads “naught”: HBV varies spelling and elision; Burns’s Complete Works (1855) stands. |
| 41 | and | an’ | HBV | variant | copy-stands | Copy reads “and” (“An’ lea’e us nought but grief and pain,”), HBV reads “an’”: HBV varies spelling and elision; Burns’s Complete Works (1855) stands. |
| 47 | tho’ | though | HBV | variant | copy-stands | Copy reads “tho’” (“An’ forward, tho’ I canna see,”), HBV reads “though”: HBV varies spelling and elision; Burns’s Complete Works (1855) stands. |

## robert-herrick/bid-me-to-live-and-i-will-live

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861) (level 2)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| None | — | will | OBEV | variant | copy-stands | Copy reads “yet I will keep”, OBEV reads “And, having none, yet will I keep”: word-order variant; PG Golden Treasury agrees with the GT copy-text. |
| None | — | will | HBV | variant | copy-stands | Copy reads “yet I will keep”, HBV reads “And having none, yet will I keep”: word-order variant; PG Golden Treasury agrees with the GT copy-text. |

## rudyard-kipling/recessional

Copy-text: Multiple, Poems That Every Child Should Know, ed. Mary Elizabeth Burt (New York, Grosset & Dunlap, 1904) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 30 | Amen. | — | OBEV | variant | copy-stands | Copy reads “Amen.” (“Thy mercy on Thy People, Lord! Amen.”), OBEV reads (nothing): the copy edition prints the closing “Amen.”; OBEV omits it. |

## rupert-brooke/the-old-vicarage-grantchester

Copy-text: Rupert Brooke, 1914 and other poems (London, Sidgwick & Jackson, 1915) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 34 | εἴθε γενοίμην | [Greek: eithe genoímaen] | PG #9484 | variant | artifact:pg-greek-placeholder | Witness side: PG 9484 transliterates the Greek as “[Greek: eithe genoímaen]” against the copy’s “εἴθε γενοίμην”; not a reading. Fix: have the normalizer treat a PG “[Greek: …]” span as a non-comparable token (or map it to the copy’s Greek) so it never collates as substantive. |

## samuel-taylor-coleridge/kubla-khan

Copy-text: The Hundred Best Poems (lyrical) in the English language - second series, ed. Adam Luke Gowans (1904) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 12 | oh! | O, | OBEV | variant | copy-stands | Copy reads “oh!” (“But oh! that deep romantic chasm which slanted”), OBEV reads “O,”: interjection spelling (oh!/O,). |

## samuel-taylor-coleridge/love

Copy-text: THE COMPLETE POETICAL WORKS OF SAMUEL TAYLOR COLERIDGE INCLUDING POEMS AND VERSIONS OF POEMS NOW PUBLISHED FOR THE FIRST TIME EDITED WITH TEXTUAL AND BIBLIOGRAPHICAL NOTES BY ERNEST HARTLEY COLERIDGE M.A., HON. F.R.S.L. IN TWO VOLUMES VOL. I: POEMS [Illustration] OXFORD AT THE CLARENDON PRESS 1912 (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 13 | leant | leaned | Standard Ebooks | variant | copy-stands | Copy reads “leant” (“She leant against the arméd man,”), Standard Ebooks reads “leaned”: E. H. Coleridge’s Complete Poetical Works (1912) stands; the witness prints its own form or the earlier Lyrical Ballads word order. |
| None | — | low, the | Standard Ebooks | variant | copy-stands | Copy reads (nothing) (“The deep, the low, the pleading tone”), Standard Ebooks reads “low, the”: E. H. Coleridge’s Complete Poetical Works (1912) stands; the witness prints its own form or the earlier Lyrical Ballads word order. |
| 13 | leant | lean’d | PG Golden Treasury | variant | copy-stands | Copy reads “leant” (“She leant against the arméd man,”), PG Golden Treasury reads “lean’d”: E. H. Coleridge’s Complete Poetical Works (1912) stands; the witness prints its own form or the earlier Lyrical Ballads word order. |
| 13 | leant | leaned | HBV | variant | copy-stands | Copy reads “leant” (“She leant against the arméd man,”), HBV reads “leaned”: E. H. Coleridge’s Complete Poetical Works (1912) stands; the witness prints its own form or the earlier Lyrical Ballads word order. |

## thomas-campbell/battle-of-the-baltic

Copy-text: Thomas Campbell, The poetical works of Thomas Campbell (London, Edward Moxon, 1837) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 29 | havock | havoc | OBEV | check-scan | copy-stands | Copy reads “havock” (“And the havock did not slack,”), OBEV reads “havoc”: spelling (havock/havoc); the 1837 Moxon text stands. |
| 29 | havock | havoc | PG Golden Treasury | check-scan | copy-stands | Copy reads “havock” (“And the havock did not slack,”), PG Golden Treasury reads “havoc”: spelling (havock/havoc); the 1837 Moxon text stands. |
| None | — | Brave hearts! to Britain’s pride Once so faithful and so true, On the deck of fame that died With the gallant good Riou: Soft sigh the winds of heaven o’er their grave! While the billow mournful rolls And the mermaid’s song condoles Singing glory to the souls Of the brave! | PG Golden Treasury | variant | version | PG Golden Treasury adds a stanza (“Brave hearts! to Britain’s pride…”) after the copy’s last line “Elsinore!”; Campbell’s 1837 text ends there; owner decides extent (recommend the copy stands). |

## thomas-carew/he-that-loves-a-rosy-cheek

Copy-text: The Golden Treasury of English Songs and Lyrics, ed. Francis Turner Palgrave (Cambridge, MacMillan & Co., Ltd., 1861) (level 2)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| None | — | No tears, Celia, now shall win My resolved heart to return; I have searched thy soul within, And find naught but pride and scorn; I have learned thy arts, and now Can disdain as much as thou. Some power, in my revenge, convey That love to her I cast away. | HBV | variant | version | HBV prints further lines (“No tears, Celia, now shall win…”, “Some power, in my revenge, convey…”) after the copy’s last line “Lovely cheeks or lips or eyes.”; GT and OBEV print 12 lines; owner decides extent (recommend the GT copy stands). |

## thomas-hardy/woman-much-missed-how-you-call-to-me

Copy-text: Thomas Hardy, Satires of Circumstance (London Macmillan, 1914) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 17 | December 1912. | — | PG #65807 | variant | artifact:dateline-as-verse | Copy side: the copy’s line 17 is the dateline “December 1912.”, collated as a verse line that PG 65807 lacks; not a reading. Fix: have the Wikisource extractor/normalizer mark an italic month-and-year line after the last stanza as a dateline (kept for display, excluded from collation). |

## thomas-hood/the-bridge-of-sighs

Copy-text: Thomas Hood, The Poetical Works of Thomas Hood (New York, G. P. Putnam's sons, 1873) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 91 | Through | Thro’ | OBEV | check-scan | copy-stands | Copy reads “Through” (“Through muddy impurity,”), OBEV reads “Thro’”: elision (Through/Thro’); the copy edition’s form stands. |
| 91 | Through | Thro’ | PG Golden Treasury | check-scan | copy-stands | Copy reads “Through” (“Through muddy impurity,”), PG Golden Treasury reads “Thro’”: elision (Through/Thro’); the copy edition’s form stands. |

## wallace-stevens/complacencies-of-the-peignoir-and-late

Copy-text: Poetry, a magazine of verse, Volume 7 (October 1915-March 1916), ed. Harriet Monroe (Chicago, 1916) (level 1)  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 10 | sonic | some | PG #65807 | variant | owner | Copy reads “Seem things in sonic procession of the dead,”, PG #65807 reads “Seem things in some procession of the dead,”: copy page Poetry vol. 7 p.113 (quality 3) reads “Seem things in sonic procession”; witness “some” — OCR-shaped m/ni slip, view image and emend. |

## william-blake/introduction

Copy-text: William Blake, Songs of Innocence and of Experience, copy Z (relief etching, printed 1826; Library of Congress) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 6 | chear. | cheer. | OBEV | check-scan | copy-stands | Copy reads “chear.” (“So I piped with merry chear.”), OBEV reads “cheer.”: Blake’s spelling “chear” (copy Z); the witnesses modernise. |
| 10 | chear | cheer!’ | OBEV | variant | copy-stands | Copy reads “chear” (“Sing thy songs of happy chear”), OBEV reads “cheer!’”: Blake’s spelling “chear” (copy Z); the witnesses modernise. |
| 6 | chear. | cheer. | HBV | check-scan | copy-stands | Copy reads “chear.” (“So I piped with merry chear.”), HBV reads “cheer.”: Blake’s spelling “chear” (copy Z); the witnesses modernise. |
| 10 | chear | cheer!” | HBV | variant | copy-stands | Copy reads “chear” (“Sing thy songs of happy chear”), HBV reads “cheer!””: Blake’s spelling “chear” (copy Z); the witnesses modernise. |

## william-blake/the-little-black-boy

Copy-text: William Blake, Songs of Innocence and of Experience, copy Z (relief etching, printed 1826; Library of Congress) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 16 | Is | Are | OBEV | check-scan | copy-stands | Copy reads “Is” (“Is but a cloud, and like a shady grove.”), OBEV reads “Are”: copy page p.9 reads “Is but a cloud”; the witnesses regularise to “Are”, not an OCR-shaped difference. |
| 16 | Is | Are | HBV | check-scan | copy-stands | Copy reads “Is” (“Is but a cloud, and like a shady grove.”), HBV reads “Are”: copy page p.9 reads “Is but a cloud”; the witnesses regularise to “Are”, not an OCR-shaped difference. |

## william-collins/to-evening

Copy-text: William Collins, The Poetical Works of William Collins (London, William Pickering, 1830) (level 1)  
**Copy-text choice.** Copy (Pickering 1830) reads “brawling springs” where all three anthologies read “solemn springs”: the anthologies print a different state of the poem; owner chooses.  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 3 | brawling | solemn | OBEV | check-scan | version | Copy reads “brawling” where OBEV reads “solemn” (“Like thy own solemn springs,”): the anthologies print a different state of the poem from Pickering’s (1830) text; owner chooses. |
| 3 | brawling | solemn | PG Golden Treasury | check-scan | version | Copy reads “brawling” where PG Golden Treasury reads “solemn” (“Like thy own solemn springs,”): the anthologies print a different state of the poem from Pickering’s (1830) text; owner chooses. |
| 3 | brawling | solemn | HBV | check-scan | version | Copy reads “brawling” where HBV reads “solemn” (“Like thy own solemn springs,”): the anthologies print a different state of the poem from Pickering’s (1830) text; owner chooses. |

## william-miller/willie-winkie

Copy-text: Multiple, Poems That Every Child Should Know, ed. Mary Elizabeth Burt (New York, Grosset & Dunlap, 1904) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 4 | now | noo | HBV | variant | copy-stands | Copy reads “now” (““Are the weans in their bed?—for it’s now ten o’clock.””), HBV reads “noo”: HBV uses broader Scots spellings and omits the last stanza; Burt (1904) stands. |
| 11 | crowin’ | crawin’ | HBV | variant | copy-stands | Copy reads “crowin’” (“Rumblin’ tumblin’ roun’ about, crowin’ like a cock,”), HBV reads “crawin’”: HBV uses broader Scots spellings and omits the last stanza; Burt (1904) stands. |
| 17 | Wearie is the mither that has a storie wean, A wee stumpie stoussie that canna rin his lane, That has a battle aye wi’ sleep before he’ll close an ee; But a kiss frae aff his rosy lips gies strength anew to me. | — | HBV | variant | copy-stands | Copy reads “Wearie is the mither that has a storie wean, A wee stumpie stoussie that canna rin his lane, That has a battle aye wi’ sleep before he’ll close an ee; But a kiss frae aff his rosy lips gies strength anew to me.” (“Wearie is the mither that has a storie wean,”), HBV reads (nothing): HBV uses broader Scots spellings and omits the last stanza; Burt (1904) stands. |

## william-shakespeare/when-in-disgrace-with-fortune-and-mens-eyes

Copy-text: The Works of William Shakespeare (1887), as transcribed in Project Gutenberg #100 and corrected by Standard Ebooks against scans of that edition (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 6 | possess’d, | possest, | OBEV | check-scan | copy-stands | Copy reads “possess’d,” (“Featured like him, like him with friends possess’d,”), OBEV reads “possest,”: spelling (possess’d/possest). |
| 6 | possess’d, | possest, | PG Golden Treasury | check-scan | copy-stands | Copy reads “possess’d,” (“Featured like him, like him with friends possess’d,”), PG Golden Treasury reads “possest,”: spelling (possess’d/possest). |

## william-wordsworth/lucy-gray

Copy-text: William Wordsworth, Poems, vol. I (London, Longman, Hurst, Rees, Orme, and Brown, 1815) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 23 | faggot-band; | fagot-brand. | HBV | variant | copy-stands | Copy reads “faggot-band;” (“And snapped a faggot-band;”), HBV reads “fagot-brand.”: the copy is the 1815 Poems; HBV prints Wordsworth’s later revised text. |
| 38 | a | the | HBV | variant | copy-stands | Copy reads “a” (“At day-break on a hill they stood”), HBV reads “the”: the copy is the 1815 Poems; HBV prints Wordsworth’s later revised text. |
| None | — | They wept, | HBV | variant | copy-stands | Copy reads (nothing) (“A furlong from their door.”), HBV reads “They wept,”: the copy is the 1815 Poems; HBV prints Wordsworth’s later revised text. |
| 42 | now they | — | HBV | variant | copy-stands | Copy reads “now they” (“And, turning homeward, now they cried”), HBV reads (nothing): the copy is the 1815 Poems; HBV prints Wordsworth’s later revised text. |
| 46 | downward | downwards | HBV | variant | copy-stands | Copy reads “downward” (“Then downward from the steep hill’s edge”), HBV reads “downwards”: the copy is the 1815 Poems; HBV prints Wordsworth’s later revised text. |
| 49 | long | low | HBV | variant | copy-stands | Copy reads “long” (“And by the long stone-wall:”), HBV reads “low”: the copy is the 1815 Poems; HBV prints Wordsworth’s later revised text. |
| 55 | The | Those | HBV | variant | copy-stands | Copy reads “The” (“The footmarks, one by one,”), HBV reads “Those”: the copy is the 1815 Poems; HBV prints Wordsworth’s later revised text. |

## william-wordsworth/the-solitary-reaper

Copy-text: William Wordsworth, Poems, In Two Volumes, vol. Volume 2 (London, Longman, Hurst, Rees, and Orme, 1807) (level 1)  
**Ready to accept after fixes** (every row copy-stands / punctuation-only / artifact).  

| Line | Copy | Witness | Witness source | Category | Recommendation | Reason |
|---|---|---|---|---|---|---|
| 10 | So sweetly | More welcome notes | OBEV | check-scan | copy-stands | Copy reads “So sweetly” (“So sweetly to reposing bands”), OBEV reads “More welcome notes”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 10 | reposing | weary | OBEV | check-scan | copy-stands | Copy reads “reposing” (“So sweetly to reposing bands”), OBEV reads “weary”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| None | — | so thrilling ne’er | OBEV | variant | copy-stands | Copy reads (nothing) (“No sweeter voice was ever heard”), OBEV reads “so thrilling ne’er”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 25 | Whate’er | Whatever | OBEV | variant | copy-stands | Copy reads “Whate’er” (“Whate’er the theme, the Maiden sung”), OBEV reads “Whatever”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 25 | sung | sang | OBEV | check-scan | copy-stands | Copy reads “sung” (“Whate’er the theme, the Maiden sung”), OBEV reads “sang”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 10 | So sweetly | More welcome notes | PG Golden Treasury | check-scan | copy-stands | Copy reads “So sweetly” (“So sweetly to reposing bands”), PG Golden Treasury reads “More welcome notes”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 10 | reposing | weary | PG Golden Treasury | check-scan | copy-stands | Copy reads “reposing” (“So sweetly to reposing bands”), PG Golden Treasury reads “weary”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 25 | sung | sang | PG Golden Treasury | check-scan | copy-stands | Copy reads “sung” (“Whate’er the theme, the Maiden sung”), PG Golden Treasury reads “sang”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 10 | So sweetly | More welcome notes | HBV | check-scan | copy-stands | Copy reads “So sweetly” (“So sweetly to reposing bands”), HBV reads “More welcome notes”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 10 | reposing | weary | HBV | check-scan | copy-stands | Copy reads “reposing” (“So sweetly to reposing bands”), HBV reads “weary”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| None | — | so thrilling ne’er | HBV | variant | copy-stands | Copy reads (nothing) (“No sweeter voice was ever heard”), HBV reads “so thrilling ne’er”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
| 25 | sung | sang | HBV | check-scan | copy-stands | Copy reads “sung” (“Whate’er the theme, the Maiden sung”), HBV reads “sang”: the copy is the 1807 first edition (pages 24-25, quality 4); the witness prints the later revision or its own spelling. |
