"""Build canon/excerpts/proposals-late.toml/.md drafts from the match outputs (m-*.txt). Every quoted line comes from those files (copied by code)."""
import json, re
from pathlib import Path
W = Path(__file__).parent
LAB = {"2619": "PG #2619 Stevenson (ed.), The Home Book of Verse vol. 1", "2620": "PG #2620 Stevenson (ed.), The Home Book of Verse vol. 2",
 "3650": "PG #3650 Carhart (ed.), Selections from American Poetry", "19316": "PG #19316 Henley, Lyra Heroica (1891)",
 "66619": "PG #66619 Quiller-Couch, Oxford Book of English Verse (1900)", "32262": "PG #32262 Alden, English Verse (1903)",
 "11122": "PG #11122 Martin, Choice Specimens of American Literature (1874)", "47476": "PG #47476 Stevenson, Poems of American History (1908)",
 "12925": "PG #12925 Carman (ed.), The World's Best Poetry vol. 10 (1904)", "43223": "PG #43223 Carman (ed.), The World's Best Poetry vol. 9 (1904)",
 "16786": "PG #16786 Carman (ed.), The World's Best Poetry vol. 3 (1904)", "12788": "PG #12788 Warner (ed.), Library of the World's Best Literature vol. 2 (1896)",
 "34224": "PG #34224 Warner (ed.), Library of the World's Best Literature vol. 9 (1896)", "16436": "PG #16436 Burt (ed.), Poems Every Child Should Know (1904)",
 "1490": "PG #1490 The New McGuffey Fourth Reader", "49339": "PG #49339 Judson & Bender, Graded Literature Readers, Fourth Book (1900)",
 "10811": "PG #10811 De La Salle Fifth Reader (revised edition 1922)", "30559": "PG #30559 Baldwin & Bender, Eighth Reader (1911)",
 "19721": "PG #19721 The Literary World Seventh Reader (1919)", "53206": "PG #53206 Squire, Selections from Modern Poets (1921)",
 "61286": "PG #61286 Masefield, Selected Poems (1922)", "23673": "PG #23673 The St. Gregory Hymnal (1920)",
 "ia:victorianantholo00steduoft": "IA victorianantholo00steduoft Stedman, A Victorian Anthology 1837-1895 (Houghton Mifflin, c1895; OCR)",
 "ia:americanantholog00steduoft": "IA americanantholog00steduoft Stedman, An American Anthology 1787-1900 (Houghton Mifflin, 1901 printing per IA metadata; OCR)",
 "ia:cu31924013295757": "IA cu31924013295757 Quiller-Couch, The Oxford Book of Victorian Verse (Clarendon, 1912; OCR)"}
P = [  # work_id, match file, rank, w0, w1, [(anth, cluster w0)], spec, copy status
 ("henry-wadsworth-longfellow/evangeline", "m-evangeline.txt", [(1, 524, 665, [("47476", 524)]), (2, 809, 887, [("ia:americanantholog00steduoft", 809), ("11122", 864)]), (3, 1298, 1380, [("ia:americanantholog00steduoft", 1298)])]),
 ("john-greenleaf-whittier/snow-bound-a-winter-idyl", "m-snow-bound-a-winter-idyl.txt", [(1, 1, 65, [("11122", 1), ("ia:americanantholog00steduoft", 31)]), (2, 155, 211, [("ia:americanantholog00steduoft", 155), ("30559", 155)]), (3, 392, 437, [("ia:americanantholog00steduoft", 392)])]),
 ("arthur-hugh-clough/the-bothie-of-tober-na-vuolich", "m-the-bothie-of-tober-na-vuolich.txt", [(1, 549, 613, [("ia:victorianantholo00steduoft", 549)]), (2, 1726, 1783, [("34224", 1726)]), (3, 1822, 1847, [("32262", 1822)])]),
 ("algernon-charles-swinburne/tristram-of-lyonesse", "m-tristram-of-lyonesse.txt", [(1, 261, 280, [("32262", 261)]), (2, 3386, 3397, [("32262", 3386)])]),
 ("james-russell-lowell/a-fable-for-critics", "m-a-fable-for-the-critics.txt", [(1, 524, 573, [("3650", 524), ("12925", 546)]), (2, 1294, 1333, [("3650", 1294), ("12925", 1294)]), (3, 872, 911, [("3650", 873), ("12925", 872)])]),
 ("james-thomson/city-of-dreadful-night", "m-the-city-of-dreadful-night.txt", [(1, 1040, 1123, [("ia:victorianantholo00steduoft", 1040)]), (2, 43, 49, [("32262", 43)])]),
 ("matthew-arnold/sohrab-and-rustum", "m-sohrab-and-rustum.txt", [(1, 453, 526, [("ia:victorianantholo00steduoft", 453), ("19316", 470), ("43223", 399)]), (2, 875, 892, [("32262", 875), ("ia:victorianantholo00steduoft", 875), ("19316", 470)])]),
 ("matthew-arnold/tristram-and-iseult", "m-tristram-and-iseult.txt", [(1, 529, 563, [("12788", 529)])]),
 ("walt-whitman/song-of-myself", "m-song-of-myself.txt", [(1, 895, 926, [("19316", 895), ("ia:americanantholog00steduoft", 904)]), (2, 100, 130, [("ia:americanantholog00steduoft", 100), ("16436", 99)]), (3, 1, 37, [("16436", 1), ("ia:americanantholog00steduoft", 6)])]),
 ("g-k-chesterton/the-ballad-of-the-white-horse", "m-the-ballad-of-the-white-horse.txt", [(1, 2443, 2589, [("53206", 2443)])]),
 ("henry-wadsworth-longfellow/the-song-of-hiawatha", "m-hiawatha.txt", [(1, 646, 807, [("16436", 646), ("1490", 646), ("1490", 759)]), (2, 4833, 4937, [("16786", 4833), ("ia:americanantholog00steduoft", 4833)]), (3, 1582, 1693, [("49339", 1582), ("10811", 1582)])]),
 ("elizabeth-barrett-browning/aurora-leigh", "m-aurora.txt", [(1, 850, 889, [("ia:victorianantholo00steduoft", 850), ("12925", 850)]), (2, 29, 63, [("ia:victorianantholo00steduoft", 29)]), (3, 997, 1054, [("ia:victorianantholo00steduoft", 997)])]),
 ("coventry-patmore/the-angel-in-the-house", "m-angel.txt", [(1, 3573, 3621, [("2620", 3573), ("66619", 3573), ("ia:victorianantholo00steduoft", 3573)]), (2, 560, 632, [("2619", 560)]), (3, 932, 999, [("ia:victorianantholo00steduoft", 932)])]),
 ("henry-wadsworth-longfellow/the-courtship-of-miles-standish", "m-standish.txt", [(1, 495, 539, [("47476", 495)]), (2, 810, 921, [("47476", 810)]), (3, 1, 41, [("19721", 1)])]),
 ("john-henry-newman/the-dream-of-gerontius", "m4-gerontius.txt", [(1, 806, 824, [("23673", 806)])]),
 ("john-masefield/the-everlasting-mercy", "m-mercy.txt", [(1, 266, 333, [("61286", 266)]), (2, 1671, 1690, [("61286", 1671)])]),
]
SPEC = {"m-hiawatha.txt": "Wikisource scan pages, held locator in canon/imports/first-500-victorian-r2-held.txt (normalized body: work/hiawatha.txt)",
 "m-aurora.txt": "PG #56621 (1857 London edition, DP-credited), body lines 94-11858", "m-angel.txt": "PG #4099 (Cassell 1891, transcribed by David Price; not DP), body lines 230-5190",
 "m-standish.txt": "PG #54414 (1905 Chicago edition, no producer credit), body lines 35-1460", "m4-gerontius.txt": "PG #48927 (Egan school edition, 1903 copyright, DP-credited), body lines 708-1897",
 "m-mercy.txt": "PG #41467 (Sidgwick & Jackson 1913 impression; Al Haines), body lines 88-1888"}
q = lambda s: " ".join(s.split()).replace("\\", "\\\\").replace('"', '\\"')
toml, md = ["# DRAFT: excerpt research, late works (paused 2026-12-08). Every entry status = \"draft\"; see work/ and the resume note.",
 "# first_line_number counts non-blank lines of the work text named in `numbered_in`, section headings and speaker labels excluded.",
 "# Evidence first/last are the anthology's lines that matched by code (cluster ends), not yet trimmed to the anthology's own excerpt bounds.", ""], []
md += ["# Excerpt proposals: late works (DRAFT, paused)", "", "| work | rank | lines (numbered in work text) | count | evidence | copy-text status |", "|---|---|---|---|---|---|"]
for wid, mf, ps in P:
    rows = [json.loads(l) for l in (W / mf).read_text(encoding="utf-8").splitlines() if l.startswith("{")]
    head = (W / mf).read_text(encoding="utf-8").splitlines()[0]
    for rank, w0, w1, evs in ps:
        ev = []
        for a, cw in evs:
            c = [x for x in rows if x["anth"] == a and x["w0"] <= w1 and x["w1"] >= w0]
            if not c: print("no cluster", wid, a, cw); continue
            r = min(c, key=lambda x: abs(x["w0"] - cw))
            h = q(r["above"][-1]) if r["above"] else ""
            ev.append(f'{LAB[a]}: near heading \'{h}\'; first \'{q(r["afirst"])}\'; last \'{q(r["alast"])}\' (source lines {r["a0"]}-{r["a1"]}; {r["hits"]} lines matched; work lines {r["w0"]}-{r["w1"]})')
        imported = mf in ("m-hiawatha.txt",) or wid.split("/")[1] in mf or mf.startswith("m-the-") or mf in ("m-evangeline.txt", "m-sohrab-and-rustum.txt", "m-song-of-myself.txt", "m-tristram-of-lyonesse.txt", "m-a-fable-for-the-critics.txt", "m-tristram-and-iseult.txt", "m-snow-bound-a-winter-idyl.txt")
        numbered = SPEC.get(mf, "the imported poem's body (" + head.split()[1] + ")")
        toml += ["[[excerpt]]", f'status = "draft"', f'work_id = "{wid}"', f"rank = {rank}", f'passage = "lines {w0}-{w1} (section label not yet resolved)"',
                 f"lines = {w1 - w0 + 1}", f"first_line_number = {w0}", f'numbered_in = "{q(numbered)}"', 'excerpt_of = ""  # whole work title, from the poem file / works.csv when finalized',
                 f'excerpt_evidence = "{q("; ".join(e.split(": near")[0] for e in ev))}"', "evidence = ["] + [f'  "{e}",' for e in ev] + ["]", "leads = []",
                 'copy = ""  # next step: work/passage.py computes the sub-locator and verifies it by extract()', 'edition = ""', 'level_estimate = ""', 'notes = ""', ""]
        md.append(f"| {wid} | {rank} | {w0}-{w1} | {w1 - w0 + 1} | {len(ev)} | not computed |")
Path("canon/excerpts/proposals-late.toml").write_text("\n".join(toml), encoding="utf-8")
md += ["", "Not proposed (no period-anthology evidence found in the corpus searched): edwin-arlington-robinson/the-man-who-died-twice, richard-francis-burton/the-kasidah (PG #6036), c-s-lewis/dymer (PG #70106; 1926 US edition, PD in the US only).",
 "william-morris/the-earthly-paradise: evidence found for 'An Apology' (PG #35227 Hueffer selection, DP-credited, body lines 2473-2522; Stedman 1895) and the Prologue opening ('Forget six counties', PG #35227 lines 2529-2555), but no whole-work text for Part I yet (Wikisource 1870 volumes are untranscribed; PG #30332 is Part II only), so no draft entry.",
 "", "Status: DRAFT. Recommendations deferred until passages are trimmed to the anthologies' own bounds, section labels resolved and copy locators verified."]
Path("canon/excerpts/proposals-late.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(len([t for t in toml if t == "[[excerpt]]"]), "entries")
