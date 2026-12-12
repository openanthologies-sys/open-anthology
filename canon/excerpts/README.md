# Excerpts for long works

Research into which passages of long works to print as excerpts (plan §1.6). Paused by the owner
on 2026-12-08 and resumed on 2026-12-12: early part 91 records (85 proposed, 6 draft), late part
36 records (33 proposed, 3 draft) plus 3 parked. Still not started: Hudibras, Paradise Regained,
Essay on Man II-IV, Wroth, Lanier, Poly-Olbion; web leads not searched.

- `proposals-early.toml` / `.md`: Chaucer, Gower, Langland, Layamon, Wallace, Henryson, Lydgate
  and Amoretti, Milton, Pope, Dryden, Cowper, Byron, Scott, Marlowe, Young, Blair. `status = "proposed"` entries have a locator
  checked by `ebook_workshop.extract`; `"draft"` entries do not.
- `proposals-late.toml` / `.md`: Victorian and American long poems; spans trimmed to the
  anthologies' bounds, locators checked by `work/passage.py` (regenerate with `work/late-gen.py`).
- `work/`: the research scripts and match outputs, kept so the work can resume. They are scratch
  code, not part of the builder.

Resume notes with per-work state and next steps: `work/excerpt-research-early.md`
and `work/excerpt-research-late.md`. Nothing here is
imported; excerpts need the owner's choice before import (front matter `excerpt_of`,
`first_line_number`, `excerpt_evidence`).

## Imported (2026-12-12)

On the owner's instruction, the rank-1 proposals with a proofread copy-text and at most 300 lines
were imported: `canon/imports/first-500-excerpts.toml` (25 passages, tier first-500). Left out:
over 300 lines (see below), unproofread copy-texts (Gower, Dryden, Cowper, Marmion), no dated edition (Blair, The
Earthly Paradise), Layamon (Hall's extract numbering and interleaved Otho text). The whole-poem records these passages replace
are commented out as SUPERSEDED in their batch files.

Later the same day the owner asked for works modestly over the limits:
`canon/imports/first-500-excerpts-long.toml` adds the General Prologue 1-308, the Wife of Bath's
Tale whole (408), the Prologue of Piers Plowman (459), Paradise Lost I 1-330 (Wikisource scan of
the 1890 Donohue & Henneberry edition, PG #26 as witness) and the Rape of the Lock whole (794).
The Knight's Tale, held at first, came in once the normalizer dropped Skeat's apparatus. Three works
already imported whole and parked as "standard" move to the first 500 whole: Mazeppa (869 lines,
Wikisource, level 1), Tristram and Iseult (828, level 2) and The Grave (767, level 2).
