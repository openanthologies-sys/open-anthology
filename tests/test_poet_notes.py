"""Poet files contain no prose of the project's own (expansion plan WP7).

A poet file's body is either empty or exactly the note re-derived from a committed excerpt of
a public-domain reference work, named by locator, with its author and year for attribution.
Front matter facts come from Wikidata, so every poet with a birth or death year has a QID.
"""

import unittest

from ebook_workshop import importer, notes
from ebook_workshop.fetch import REPO, parse_locator
from ebook_workshop.sources import split_front_matter

POETS = sorted((importer.ANTHOLOGY / "poets").glob("*.md"))


class PoetNoteTests(unittest.TestCase):
    def test_body_is_empty_or_rederived_note(self):
        for path in POETS:
            with self.subTest(poet=path.stem):
                meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
                if not body.strip():
                    continue
                for key in ("note_locator", "note_excerpt", "note_author", "note_year"):
                    self.assertTrue(meta.get(key), f"{path.name}: body without {key}")
                parse_locator(meta["note_locator"])
                excerpt = (REPO / meta["note_excerpt"]).read_bytes().decode("utf-8")
                self.assertEqual(body.strip(), notes.note_text(excerpt))

    def test_facts_have_a_source(self):
        for path in POETS:
            with self.subTest(poet=path.stem):
                meta, _ = split_front_matter(path.read_text(encoding="utf-8"), path)
                if meta.get("born") or meta.get("died"):
                    self.assertRegex(meta.get("wikidata", ""), r"^Q\d+$", f"{path.name}: dates without a QID")


class NoteTextTests(unittest.TestCase):
    ENTRY = ("SMITH, JOHN (1700-1760).--Poet, _b._ at Oxf., was ed. at St. Paul's. He wrote verse. "
             "His chief work is _The Field_ (1740). He d. in London.")

    def test_cuts_after_heading_and_keeps_abbreviations(self):
        self.assertEqual(notes.note_text(self.ENTRY),
                         "Poet, _b._ at Oxf., was ed. at St. Paul’s. He wrote verse. His chief work is "
                         "_The Field_ (1740). He d. in London.")

    def test_word_limit_keeps_whole_sentences(self):
        long = "SMITH, JOHN (1700-1760).--" + " ".join(["One two three four five six seven eight nine ten."] * 12)
        out = notes.note_text(long)
        self.assertLessEqual(len(out.split()), notes.MAX_WORDS)
        self.assertTrue(out.endswith("ten."))

    def test_rejects_non_entry(self):
        with self.assertRaises(ValueError):
            notes.note_text("No heading here.")


if __name__ == "__main__":
    unittest.main()
