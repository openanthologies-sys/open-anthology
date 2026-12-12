# Excerpt research, part "late": resume note (updated 2026-12-12)

Worktree: repository checkout (branch claude/core-100-560850). Nothing committed. Run scripts from the repository root with `PYTHONIOENCODING=utf-8 PYTHONPATH=.` and `py`.
Outputs: canon/excerpts/proposals-late.toml (36 [[excerpt]]: 33 proposed, 3 draft; 3 [[parked]]) and proposals-late.md (review table + owner decisions). Regenerate with `py canon/excerpts/work/late-gen.py`.
No poem text typed: evidence first/last lines are printed by code from cached anthologies; copy_first/copy_last from the copy-text. Fetches only through Fetcher (cached, manifest updated).

## Pipeline (all in canon/excerpts/work/)
- late-pass.json: the passages (work_id, rank, w0, w1, spec = numbering text, copy_base = copy locator or pg:N, optional copy_pg / start_text / strip_nums). Edit this to change a span.
- late-in.py builds late-in.json (imported poems take spec + copy_text from anthology/poems/<poet>/<work>.txt); passage.py verifies each span (extract + normalize reproduces exactly the work lines, compared by letters), computes the sub-locator, section labels (source_labels / labels_in / label_after), page qualities, scan pages -> late-out.json.
- late-meta.py: evidence tuples (anthology, heading line, first line, last line; indices into the cached text), passage labels, editions, level estimates, notes, owner decisions. late-gen.py reads late-out.json + late-meta.py and writes the proposals. draft-v0-superseded.py is the old generator (late-meta reads its LAB dict); do not run it, it would overwrite the proposals.
- helpers: ctxe.py (anthology lines around a cluster), ctx.py, gaps.py (which work lines an anthology span matches; shows abridgement gaps), wfind.py (work line by number or text), wsindex.py (Wikisource Index bibliographic fields), credit.py, cat.py, match.py (patched: [Illustration] blocks are dropped from work numbering; m-standish.txt regenerated with that numbering, so earlier Standish line numbers 495-539 / 810-921 / 1-41 are obsolete).
- passage.py edits: key-compare only verse lines; copy_pg (locator in another PG text); strip_nums (drop printed line numbers); start_text (drop-cap starts); numeral labels.

## State per work (ranks as in the toml)
Done, proposed: song-of-myself 1-3; evangeline 1-3; snow-bound 1-3; sohrab-and-rustum 1-3 (1 Combat 448-526, 2 Oxus coda 875-892, 3 Duel 470-892 = 423 lines); a-fable-for-critics 1-3; song-of-hiawatha 1-3 (not imported; held locator, passages avoid scan pages /139 /214); aurora-leigh 1-3 (Wikisource Index:Aurora Leigh a Poem.djvu, Chapman and Hall 1857, revid 13522344; ranks 1 and 3 on q3 pages); courtship-of-miles-standish 1-3 (438-481, 725-820, 934-1020; copy PG #54414, DP credit found in old/54414-0.txt; needs printed-number and [Illustration] stripping); bothie 1-3; city-of-dreadful-night 1; ballad-of-the-white-horse 1; angel-in-the-house 1 (copy locator in OBEV PG #66619, DP); everlasting-mercy 2 (epilogue, copy PG #61286 DP); dream-of-gerontius 1 (hymn only); earthly-paradise "An Apology" (PG #35227 = Hueffer selection, Tauchnitz 1886, DP Canada; serves as copy-text for this one passage; first_line_number = 1 assumed, unverified).
Draft (no proofread copy-text): angel-in-the-house 2, 3 (PG #4099 only, David Price, no DP credit); everlasting-mercy 1 (PG #41467, Al Haines; Masefield's own selection omits 10 lines so DP #61286 cannot substitute).
Parked: city-of-dreadful-night proem stanza (7 lines), tristram-of-lyonesse, tristram-and-iseult.
Nothing found: man-who-died-twice, kasidah, dymer.

## Not done / next
- "leads" (web pages) never searched; all leads = [].
- Evidence for IA Stedman/OBVV is OCR (two-column, wrapped lines); the printed first/last are OCR fragments.
- Section-boundary claims come from source labels by code (labels_in / label_after); Hiawatha first_in_section is unreliable (ignore it).
- Angel numbering counts canto subtitles / prelude titles as lines (note in numbered_in).
- If the owner wants these imported: each proposal needs the poem imported first (or a passage-only import) and the copy-text edition chosen.
- Delete canon/excerpts/work/ before any commit if scratch should not live in the repo.

## Anthologies fetched
As in the earlier note (PG #47476 #11122 #16751 #30559 #34224 #12788 #32262 #3650 #12925 #43223 #16786 #19316 #66619 #2619 #2620 #16436 #1490 #49339 #10811 #19721 #53206 #61286 #23673 #35227; IA victorianantholo00steduoft, americanantholog00steduoft, cu31924013295757). Added this session: PG #57417, #59216 (Standish editions; not used: wrapped lines / text variants).
