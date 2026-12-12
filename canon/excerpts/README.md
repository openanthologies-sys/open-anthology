# Excerpts for long works (resumed 2026-12-12; awaiting the owner's choices)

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
