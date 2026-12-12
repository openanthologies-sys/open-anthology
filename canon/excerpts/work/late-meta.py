# metadata table for late-gen.py (exec'd). Evidence tuples: (anthology id, heading line, first line, last line[, note]); all indices into the cached anthology text; text is printed by code.
import ast, re as _re
_src = open(W / "draft-v0-superseded.py", encoding="utf-8").read()
LAB = ast.literal_eval(_re.search(r"LAB = (\{.*?\})\nP = \[", _src, _re.S).group(1))
LAB["35227"] = "PG #35227 Hueffer (ed.), A Selection from the Poems of William Morris (Leipzig: Tauchnitz, 1886; DP Canada)"
IA_V, IA_A = "ia:victorianantholo00steduoft", "ia:americanantholog00steduoft"
TITLES = {"walt-whitman/song-of-myself": "Song of Myself", "henry-wadsworth-longfellow/evangeline": "Evangeline", "john-greenleaf-whittier/snow-bound-a-winter-idyl": "Snow-Bound: A Winter Idyl",
 "matthew-arnold/sohrab-and-rustum": "Sohrab and Rustum", "james-russell-lowell/a-fable-for-the-critics": "A Fable for Critics", "henry-wadsworth-longfellow/the-song-of-hiawatha": "The Song of Hiawatha",
 "elizabeth-barrett-browning/aurora-leigh": "Aurora Leigh", "henry-wadsworth-longfellow/the-courtship-of-miles-standish": "The Courtship of Miles Standish", "arthur-hugh-clough/the-bothie-of-tober-na-vuolich": "The Bothie of Tober-na-Vuolich",
 "james-thomson/city-of-dreadful-night": "The City of Dreadful Night", "g-k-chesterton/the-ballad-of-the-white-horse": "The Ballad of the White Horse", "coventry-patmore/the-angel-in-the-house": "The Angel in the House",
 "john-masefield/the-everlasting-mercy": "The Everlasting Mercy", "john-henry-newman/the-dream-of-gerontius": "The Dream of Gerontius", "william-morris/the-earthly-paradise": "The Earthly Paradise"}
_imp = "the imported poem's body (anthology/poems/%s.txt)"
NUMBERED = {w: _imp % w for w in TITLES}
NUMBERED["james-russell-lowell/a-fable-for-the-critics"] = _imp % "james-russell-lowell/a-fable-for-the-critics"
NUMBERED["james-thomson/city-of-dreadful-night"] = _imp % "james-thomson/the-city-of-dreadful-night"
NUMBERED["henry-wadsworth-longfellow/the-song-of-hiawatha"] = "the normalized body of the held Wikisource locator (canon/imports/first-500-victorian-r2-held.txt; copy in canon/excerpts/work/hiawatha.txt); not yet imported"
NUMBERED["elizabeth-barrett-browning/aurora-leigh"] = "PG #56621 body lines 94-11858 (Chapman and Hall 1857); the First Book is numbered from the start of the poem"
NUMBERED["henry-wadsworth-longfellow/the-courtship-of-miles-standish"] = "PG #54414 body lines 35-1460 (printed line numbers and [Illustration] blocks dropped; the importer must do the same)"
NUMBERED["coventry-patmore/the-angel-in-the-house"] = "PG #4099 body lines 230-5190 (canto subtitles and prelude titles count as lines; unproofread text)"
NUMBERED["john-masefield/the-everlasting-mercy"] = "PG #41467 body lines 88-1888"
NUMBERED["john-henry-newman/the-dream-of-gerontius"] = "PG #48927 body lines 708-1897 (Egan ed.)"
NUMBERED["william-morris/the-earthly-paradise"] = "the Apology as printed in PG #35227 (body lines 2476-2522); the whole work is not available as one text, so the line number within the work is assumed 1 (the Apology opens the work) and is unverified"
def _poem_ed(p):
    t = open(W.parents[2] / "anthology/poems" / (p + ".txt"), encoding="utf-8").read()
    return re.search(r"^edition: (.*)$", t, re.M).group(1).strip(), re.search(r"^verified: (\S+)", t, re.M).group(1)
def imp(wid, poem=None):
    e, v = _poem_ed(poem or wid); return e + "; copy-text as in the poem file", v
W_LEV = lambda v, qual: f"{v} (poem file `verified: {v}`; passage pages min Wikisource quality {qual})"
META, EV, PARKED = {}, {}, []
def M(wid, rank, passage, ev, edition, level, notes="", **kw):
    META[(wid, rank)] = dict(passage=passage, edition=edition, level=level, notes=notes, **kw); EV[(wid, rank)] = ev
# ---- song of myself
w = "walt-whitman/song-of-myself"; ed, v = imp(w)
M(w, 1, "Section 35 (the sea-fight), ll. 895-926 of the work text", [("19316", 9088, 9091, 9144, "work lines 895-926"), (IA_A, None, 40519, 40721, "OCR; Stedman prints the whole sea-fight from line 826, in two pieces, under FIRST LYRICAL PERIOD, Leaves of Grass")], ed, W_LEV(v, 3), "Source labels by code: sections 33-35 precede; section 36 follows, so the passage is the whole of section 35.")
M(w, 2, "Section 6 (the child and the grass), ll. 100-130", [(IA_A, 40361, 40363, 40459, "OCR; Stedman prints Section 6 under the heading LEAVES OF GRASS"), ("16436", None, 11929, 11938, "Burt prints the first six lines only (work lines 99-104) as a separate piece")], ed, W_LEV(v, 3), "Starts at the opening of section 6 and ends at the end of section 6 (section 7 follows).")
M(w, 3, "Sections 1-2 (opening), ll. 1-37", [("16436", None, 11901, 11927, "Burt headnote ends on the line above; work lines 1-37"), (IA_A, None, 40339, 40359, "OCR; Stedman prints from work line 6")], ed, W_LEV(v, 3), "Ends at the end of section 2 (section 3 follows).")
# ---- evangeline
w = "henry-wadsworth-longfellow/evangeline"; ed, v = imp(w)
M(w, 1, "Part the First, V (The Embarkation), ll. 524-665 of the work text (the whole of section V; Part the Second follows)", [("47476", 12547, 12553, 12651, "'THE EMBARKATION'; abridged with gaps and a * * * * * break, work lines 524-665")], ed, W_LEV(v, 4), "Stevenson's Poems of American History (1908) prints the embarkation abridged (about 73 of the 142 lines); the proposal is the whole section so that it is self-contained. 142 lines.")
M(w, 2, "Part the Second, II (On the Atchafalaya), ll. 808-887", [(IA_A, 24505, 24507, 24640, "OCR; heading 'ON THE ATCHAFALAYA'; Stedman prints work lines 808-883 and 887 with a gap"), ("11122", 17954, 17956, 17986, "'SONG OF THE MOCKING-BIRD, AT SUNSET', work lines 864-887 only")], ed, W_LEV(v, 4), "Ends at the end of section II (section III follows). The mocking-bird song (864-887) is the commonly reprinted tail.")
M(w, 3, "Part the Second, V (The Finding of Gabriel), ll. 1298-1380", [(IA_A, 24643, 24645, 24901, "OCR; heading 'THE FINDING OF GABRIEL'")], ed, W_LEV(v, 4), "Section V runs on to the end of the poem (1399); Stedman stops at the line in copy_last.")
# ---- snow-bound
w = "john-greenleaf-whittier/snow-bound-a-winter-idyl"; ed, v = imp(w)
M(w, 1, "The storm: the opening, ll. 1-65 (the poem prints no section labels)", [("11122", 18203, 18205, 18249, "'DESCRIPTION OF A SNOW STORM', work lines 1-53"), (IA_A, 27452, 27454, 27507, "OCR; 'THE WORLD TRANSFORMED', work lines 31-65")], ed, W_LEV(v, 3), "Union of Martin (1-53) and Stedman (31-65). The start anchor is the drop-cap line as the scan prints it (see copy_first; the drop cap is missing there).")
M(w, 2, "Firelight, ll. 155-211", [(IA_A, 27510, 27512, 27593, "OCR; heading 'FIRELIGHT'"), ("30559", 2253, 2256, 2281, "'A WINTER EVENING IN OLD NEW ENGLAND', work lines 155-178 only")], ed, W_LEV(v, 3))
M(w, 3, "The Sister, ll. 392-437", [(IA_A, 27635, 27637, 27700, "OCR; heading 'SISTER'")], ed, W_LEV(v, 3))
# ---- sohrab
w = "matthew-arnold/sohrab-and-rustum"; ed, v = imp(w)
M(w, 1, "The Combat (Rustum slays Sohrab), ll. 448-526", [(IA_V, 37511, 37513, 37722, "OCR; heading 'THE COMBAT' under FROM 'SOHRAB AND RUSTUM'"), ("19316", 9501, 9503, 9945, "Lyra Heroica prints 'THE DUEL' as one run, work lines 470-892, which contains lines 470-526")], ed, W_LEV(v, 4), "Stedman's Combat opens at work line 448 (see the evidence first line); the earlier draft's start at 453 was only the first matching cluster line.")
M(w, 2, "The Oxus (closing simile), ll. 875-892 (the last 18 lines of the poem)", [("32262", None, 9178, 9195, "Alden quotes it as a metrical illustration"), (IA_V, 37724, 37726, 37761, "OCR; heading 'OXUS'; last line damaged by the OCR"), ("19316", 9501, 9503, 9945, "the same lines close Lyra Heroica's 'THE DUEL'")], ed, W_LEV(v, 4), "Short; self-contained as a coda. Three independent period anthologies print it.")
M(w, 3, "The Duel and death of Sohrab, ll. 470-892 (to the end of the poem)", [("19316", 9498, 9503, 9945, "'THE DEATH OF SOHRAB' / 'THE DUEL'; work lines 470-892"), ("43223", 1369, 1373, 1792, "'THE SLAYING OF SOHRAB'; work lines 399-867 (starts earlier, stops before the Oxus coda)")], ed, W_LEV(v, 4), "423 lines: over the 300 target, under the 700 ceiling. Offered for owners who want the whole ending.")
# ---- fable
w = "james-russell-lowell/a-fable-for-the-critics"; ed, v = imp(w)
M(w, 1, "The Emerson sketch, ll. 524-590", [("3650", 9104, 9106, 9140, "'I. Emerson.' (Selections); work lines 524-573, abridged"), ("12925", 14695, 14697, 14716, "'RALPH WALDO EMERSON'; work lines 546-590")], ed, W_LEV(v, 3), "Union of the two prints (Carhart 524-573, World's Best Poetry 546-590); the poem file's source is a Wikisource transclusion of the 1848 Putnam edition (IA fableforcritics00loweiala).")
M(w, 2, "Poe and Longfellow, ll. 1294-1333", [("3650", 9292, 9294, 9322, "'VI. Poe and Longfellow.'"), ("12925", 14719, 14721, 14726, "'EDGAR ALLAN POE', only the first six lines (1294-1299)")], ed, W_LEV(v, 3))
M(w, 3, "The Whittier sketch, ll. 872-911", [("3650", 9174, 9176, 9202, "heading printed 'III. Whinier.' in the PG text (sic); work lines 872-911"), ("12925", 14729, 14731, 14743, "'JOHN GREENLEAF WHITTIER'; work lines 872-900")], ed, W_LEV(v, 3))
# ---- hiawatha
w = "henry-wadsworth-longfellow/the-song-of-hiawatha"
ed = "Longfellow, The Song of Hiawatha (Boston: Ticknor and Fields, 1855); Wikisource Index:Song of Hiawatha (1855).djvu (revid 11379456, Progress V)"
lv = "1 (Wikisource page transcriptions, min quality 3; the poem's held locator is held for markup errors on scan pages /139 and /214, which these passages do not touch)"
M(w, 1, "III. Hiawatha's Childhood (the whole canto), ll. 646-807", [("1490", 2817, 2821, 2992, "'HIAWATHA'S CHILDHOOD'; prints the whole canto in two runs, work lines 646-807"), ("16436", None, 3588, 3690, "Burt prints lines 646-740 only")], ed, lv, "Not yet imported; the work line numbers come from hiawatha.txt, the normalized held body.")
M(w, 2, "XX. The Famine, the death of Minnehaha, ll. 4833-4937 (to the end of the canto; XXI follows)", [("16786", 11068, 11073, 11177, "'THE DEATH OF MINNEHAHA' from 'THE SONG OF HIAWATHA'"), (IA_A, 24938, 24940, 25079, "OCR; heading 'THE DEATH OF MINNEHAHA'")], ed, lv)
M(w, 3, "VII. Hiawatha's Sailing (the birch canoe), ll. 1582-1693 (from the start of the canto)", [("10811", 4298, 4301, 4400, "'THE BIRCH CANOE'; work lines 1582-1687"), ("49339", None, 2956, 3067, "work lines 1582-1693 (no heading line before the text)")], ed, lv)
# ---- aurora
w = "elizabeth-barrett-browning/aurora-leigh"
ed = "Aurora Leigh (London: Chapman and Hall, 1857); Wikisource Index:Aurora Leigh a Poem.djvu (revid 13522344, Progress C), page transcriptions of the First Book (revision 4622082); numbered in PG #56621"
M(w, 1, "First Book, ll. 850-889 ('The Poets')", [(IA_V, 25633, 25635, 25705, "OCR; heading 'THE POETS'"), ("12925", 15613, 15615, 15625, "'READING', work lines 850-860 only")], ed, "1 (Wikisource q3 pages; second witness PG #56621 is not independent proof of every word)", "The scan pages 39-41 are quality 3, not validated.")
M(w, 2, "First Book, ll. 29-63 ('Motherless')", [(IA_V, 25540, 25542, 25603, "OCR; heading 'MOTHERLESS' under FROM 'AURORA LEIGH'"), ("12925", None, 13255, 13261, "work lines 48-53 only")], ed, "3 (Wikisource, quality 4 on both pages)")
M(w, 3, "First Book, ll. 997-1054 ('The Ferment of New Wine')", [(IA_V, 25707, 25709, 25824, "OCR; heading 'THE FERMENT OF NEW WINE'")], ed, "1 (Wikisource q3 pages)")
# ---- standish
w = "henry-wadsworth-longfellow/the-courtship-of-miles-standish"
ed = "The Courtship of Miles Standish, Minnehaha Edition (Chicago: Thompson & Thomas, copyright 1905 by S. C. Andrews), PG #54414; the Distributed Proofreaders credit is in the superseded file old/54414-0.txt (the current file has none)"
lv = "1 (DP-credited PG text; verify against a second witness for level 2)"
vn = "after dropping printed line numbers and [Illustration] blocks, which the importer would have to do"
M(w, 1, "IV. John Alden, the war-token (from line 100 of the chapter), ll. 438-481", [("47476", 7477, 7483, 7527, "'THE WAR-TOKEN' ([April 1, 1622]); work lines 438-481")], ed, lv, "Printed line numbers ('100') ride at line ends in the copy; the start anchor is copied with its number.", verify_note=vn)
M(w, 2, "VII. The March of Miles Standish, ll. 725-820", [("47476", 7613, 7636, 7727, "the heading also covers an earlier short piece (work lines 482-495) before a * * * * * break; this is the run after it")], ed, lv, "Starts at the opening of chapter VII.", verify_note=vn)
M(w, 3, "IX. The Wedding Day (from line 7 of the chapter to the end of the poem), ll. 934-1020", [("19721", None, 1638, 1720, "The Literary World Seventh Reader; a prose summary precedes; the reader prints the opening (1-41) and other parts of the poem as a running abridgment")], ed, lv, "Ends the poem (see copy_last). Opening 1-41 is also in the Reader but ends in a gap.", verify_note=vn)
# ---- bothie
w = "arthur-hugh-clough/the-bothie-of-tober-na-vuolich"; ed, v = imp(w)
M(w, 1, "III. 'The Bathers', ll. 549-613", [(IA_V, 36524, 36526, 36724, "OCR; heading 'THE BATHERS' under FROM 'THE BOTHIE OF TOBER-NA-VUOLICH'")], ed, W_LEV(v, 3), "Section label from the page transcriptions (labels I.-III. precede).")
M(w, 2, "IX, ll. 1726-1783 (printed in Warner's Library under an editorial heading on keeping within one's proper sphere)", [("34224", None, 15496, 15558, "printed inside Warner's editorial summary of the poem")], ed, W_LEV(v, 3))
M(w, 3, "IX, the closing simile, ll. 1822-1847", [("32262", None, 12669, 12689, "Alden: metrical illustration (hexameters)")], ed, W_LEV(v, 3))
# ---- city
w = "james-thomson/city-of-dreadful-night"; ed, v = imp(w, "james-thomson/the-city-of-dreadful-night")
M(w, 1, "XXI. 'Melencolia', ll. 1040-1123", [(IA_V, 62653, 62657, 62849, "OCR; heading 'MELENCOLIA' under FROM 'THE CITY OF DREADFUL NIGHT'")], ed, W_LEV(v, 3), "Source labels by code: XIX.-XXI. precede; Stedman prints the whole section XXI.")
PARKED += [dict(work_id="james-thomson/city-of-dreadful-night", reason="Proem stanza, ll. 43-49 (section I): 7 lines, quoted by Alden (PG #32262) only as a stanza-form illustration; too short to stand alone.", ev=[("32262", None, 3891, 3897, "metrical illustration, work lines 43-49")]),
 dict(work_id="algernon-charles-swinburne/tristram-of-lyonesse", reason="Only Alden's short metrical illustrations (work lines 261-280 and 3386-3397, PG #32262); no anthology prints a self-contained passage."),
 dict(work_id="matthew-arnold/tristram-and-iseult", reason="Only the tapestry-huntsman passage (work lines 529-563), as a quotation inside a Library of the World's Best Literature vol. 2 essay (PG #12788); no anthology print of a passage.")]
# ---- white horse
w = "g-k-chesterton/the-ballad-of-the-white-horse"; ed, v = imp(w)
M(w, 1, "Book VIII, The Scouring of the Horse (second half, to the end of the poem), ll. 2443-2589", [("53206", 2289, 2292, 2467, "Squire, Selections from Modern Poets (1921): 'FROM THE BALLAD OF THE WHITE HORSE', ends at the end of the poem")], ed, W_LEV(v, 3), "One anthology only; Squire's volume prints the passage as a whole run.")
# ---- angel
w = "coventry-patmore/the-angel-in-the-house"
ed1 = "Quiller-Couch (ed.), The Oxford Book of English Verse 1250-1900 (Oxford: Clarendon Press, 1900; PG #66619 is the impression of 1931), no. 760, DP-credited; the passage is a single lyric, so this anthology text is a possible copy-text for it"
ed2 = "Patmore, The Angel in the House (London: Cassell, 1891), PG #4099, transcribed by David Price; no proofreading credit, no scan-backed alternative found"
M(w, 1, "Canto XII (Husband and Wife), Prelude I, 'The Married Lover', ll. 3573-3604", [("2620", 31597, 31600, 31631, "'THE MARRIED LOVER'; work lines 3573-3604"), ("66619", 34295, 34297, 34328, "'760. The Married Lover'"), (IA_V, 39443, 39445, 39525, "OCR; Stedman prints it with a further stanza group, work lines 3573-3621")], ed1, "1 (DP-credited OBEV text; the copy locator is in PG #66619 and was verified against PG #4099's work lines)", "Section label from PG #4099's headings (Canto XII, Preludes, I).")
M(w, 2, "Canto IV (The Morning Call), Prelude I 'The Rose of the World' and II, ll. 560-632", [("2619", 19710, 19713, 19793, "Home Book of Verse vol. 1: 'III / THE ROSE OF THE WORLD'")], ed2, "0 (no proofreading known; blocked until a proofread witness exists)", "Copy-text is not proofread, so this stays a draft; the HBV text (no DP credit either) is not a substitute.", status="draft")
M(w, 3, "'The Dean' (sections 1-4 as headed in PG #4099), printed by Stedman as 'The Dean's Consent', ll. 932-999", [(IA_V, 39210, 39212, 39323, "OCR; heading 'THE DEAN'S CONSENT' under FROM 'THE ANGEL IN THE HOUSE'")], ed2, "0 (no proofreading known; blocked)", "Same copy-text problem as rank 2.", status="draft")
# ---- mercy
w = "john-masefield/the-everlasting-mercy"
M(w, 1, "'The Scallenge' (the fight), ll. 266-333", [("61286", 611, 614, 674, "Masefield's own Selected Poems prints it as 'THE SCALLENGE' with ten lines omitted")], "Masefield, The Everlasting Mercy (London: Sidgwick & Jackson, MCMXIII new edition), PG #41467, prepared by Al Haines; no proofreading credit", "0 (no proofreading known). Masefield died 1967: public domain in the US only (first publication 1911)", "Masefield's selection omits ten lines of the passage, so DP-credited #61286 cannot supply the whole run; the full passage is only in #41467.", status="draft")
M(w, 2, "Epilogue, ll. 1671-1690", [("61286", 679, 682, 702, "'EPILOGUE'")], "Masefield, Selected Poems (London: William Heinemann, 1922), PG #61286, DP-credited; the lines are the poem's epilogue as printed there (matches PG #41467's work lines)", "1 (DP-credited text). US-only public domain (Masefield d. 1967)", "Copy locator is in #61286 and reproduces the #41467 work lines exactly.")
# ---- gerontius
w = "john-henry-newman/the-dream-of-gerontius"
M(w, 1, "the Fifth Choir of Angelicals (as headed in PG #48927; the hymn 'Praise to the Holiest'), ll. 806-824", [("23673", 7628, 7639, 7672, "St. Gregory Hymnal no. 142 'Praise to the Holiest in the height', work lines 806-824")], "Newman, The Dream of Gerontius, ed. Maurice Francis Egan (New York: Longmans, Green, 1910 impression; copyright 1903), PG #48927; the DP credit is in the superseded file old/48927-0.txt", "1 (DP-credited PG text)", "Only the hymn is anthologized; the poem's part numbering is not printed by the extractor (heads: Fourth/Fifth Choir of Angelicals). The hymnal's text is a hymn adaptation: compare before adopting.")
# ---- earthly paradise
w = "william-morris/the-earthly-paradise"
M(w, 1, "An Apology, the whole of the prefatory poem (Stedman's 'The Singer's Prelude'), 42 lines", [(IA_V, 65697, 65699, 65791, "OCR; heading 'THE SINGER'S PRELUDE' under FROM 'THE EARTHLY PARADISE'; work lines 1-42")], "William Morris, A Selection from the Poems, ed. Francis Hueffer (Leipzig: Bernhard Tauchnitz, 1886), PG #35227, DP Canada credit; the poem itself is from the 1868 Part I", "1 (DP Canada-credited PG text; a first-edition scan not checked)", "PG #35227 can serve as copy-text for this single passage: no whole text of Part I exists as proofread source (Wikisource's 1870 volumes are untranscribed; PG #30332 is Part II). first_line_number = 1 is an assumption (the Apology opens the work), unverified against the 1868 volume.")
DECISIONS = ["Hiawatha, Aurora Leigh, Standish, Angel in the House, Everlasting Mercy, Gerontius and the Earthly Paradise Apology are not imported: each proposal needs the poem imported first (or a passage-only import) and an owner choice of copy-text edition.",
 "Aurora Leigh: accept Wikisource q3 page transcriptions (level 1) for ranks 1 and 3, or wait for validation.",
 "Angel in the House ranks 2-3 and Everlasting Mercy rank 1 have no proofread copy-text; accept the unproofread text at level 0 (cannot ship), or drop them. Rank 1 of each (Married Lover, Epilogue) is clean.",
 "Standish: PG #54414 carries printed line numbers and [Illustration] blocks in the verse; the importer needs a rule for both (the locator is verified only after that stripping).",
 "Masefield is US-only public domain (died 1967): confirm the territorial rule before importing.",
 "Sohrab rank 3 (423 lines) exceeds the 300-line target.",
 "Parked: Tristram of Lyonesse, Tristram and Iseult, City of Dreadful Night proem stanza."]
