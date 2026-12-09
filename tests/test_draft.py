"""Discovery helpers that pick anchors for draft locators (no network)."""

import unittest

from ebook_workshop import draft

# Placeholder lines, not verse: the helpers only compare strings.
CHUNKS = ["xxi", "A HEADING", "alpha one", "beta two", "refrain line", "gamma three", "refrain line",
          "closing words here", "Sir A. Author", "xxii", "ANOTHER HEADING", "delta four"]


class DraftTests(unittest.TestCase):
    def test_span_ends_at_break_matching_last_line(self):
        self.assertEqual(draft._span(CHUNKS, "alpha one", "closing words", "Author"), (2, 7, False))

    def test_span_needs_first_line(self):
        self.assertIsNone(draft._span(CHUNKS, "omega", "closing words here", "Author"))

    def test_anchors_refuse_recurring_end(self):
        self.assertIsNone(draft._anchors(CHUNKS, 2, 6))
        self.assertEqual(draft._anchors(CHUNKS, 2, 7), {"start": "alpha one", "end": "closing words here"})

    def test_anchors_number_a_repeated_start(self):
        self.assertEqual(draft._anchors(CHUNKS, 6, 7)["occurrence"], "2")

    def test_span_starts_at_first_of_equal_openings(self):
        # an opening line that returns as a refrain: the poem starts at the first
        self.assertEqual(draft._span(CHUNKS, "refrain line", "closing words", "Author")[0], 4)

    def test_span_skips_layout_furniture(self):
        chunks = ["alpha one", "beta two", "gamma three", "closing words here", "Layout 2", "NEXT HEADING", "x"]
        self.assertEqual(draft._span(chunks, "alpha one", "closing words here", "Author"), (0, 3, False))

    def test_phrase_folds_hyphens(self):
        self.assertEqual(draft._phrase("Hog-Butcher for the World,"), '"Hog Butcher for the World"')

    def test_index_pages_are_not_texts(self):
        for t in ("The Golden Treasury/Index of First Lines", "Poems (Blake)/Contents", "Versions of The Tyger"):
            self.assertTrue(draft._NOT_A_TEXT.search(t), t)
        self.assertFalse(draft._NOT_A_TEXT.search("The Tyger (Blake)"))

    def test_se_author_alias(self):
        repos = {"alfred-lord-tennyson": ["alfred-lord-tennyson_poetry"], "john-keats": ["john-keats_poetry"]}
        self.assertEqual(draft._se_for(repos, "alfred-tennyson"), ["alfred-lord-tennyson_poetry"])
        self.assertEqual(draft._se_for(repos, "john-keats"), ["john-keats_poetry"])
        self.assertEqual(draft._se_for(repos, "thomas-gray"), [])


class LocatorTests(unittest.TestCase):
    def test_wspages_round_trip(self):
        from ebook_workshop.fetch import parse_locator

        text = "wspages:Some Book.djvu@30-31#start=a%20b&end=c%21"
        loc = parse_locator(text)
        self.assertEqual((loc.kind, loc.source, loc.place), ("wspages", "Some Book.djvu", "30-31"))
        self.assertEqual(str(loc), text)

    def test_lic_round_trip(self):
        from ebook_workshop.fetch import parse_locator

        text = "lic:ShelleyP/shelley-ozymandias.xml|I met a traveller"
        self.assertEqual(str(parse_locator(text)), text)


if __name__ == "__main__":
    unittest.main()
