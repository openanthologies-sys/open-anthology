"""Essays book: prose normalizer on fixtures cut from real sources, sanity checks, rights for
translations, and a two-essay fixture book that builds and passes the structural check (and
EPUBCheck where installed). No network."""

import shutil
import tempfile
import unittest
from pathlib import Path

from ebook_workshop import check, essays, prose, rights
from ebook_workshop.importer import front_matter

FIX = Path(__file__).parent / "fixtures" / "essays"


def fixture(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


class ProseNormalizerTests(unittest.TestCase):
    CASES = [
        ("bacon-of-studies.pg.txt", "pg-text"),
        ("lamb-a-chapter-on-ears.pg.txt", "pg-text"),
        ("emerson-circles.se.xml", "se-xml"),
        ("ws-sample.ws.html", "ws-html"),
    ]

    def cases(self):
        for name, fmt in self.CASES:
            if (FIX / name).exists():
                yield name, fmt, fixture(name)

    def test_round_trip_and_sanity(self):
        for name, fmt, ex in self.cases():
            with self.subTest(fixture=name):
                body = prose.normalize(ex, fmt)
                self.assertEqual(prose.render(prose.parse_body(body)), body)
                self.assertEqual(prose.normalize(ex, fmt), body, "deterministic")
                s = prose.sanity(ex, fmt, body)
                self.assertEqual(s.problems, [])
                self.assertEqual(s.words, s.source_words)

    def test_pg_unwraps_and_keeps_structure(self):
        body = prose.normalize(fixture("lamb-a-chapter-on-ears.pg.txt"), "pg-text")
        blocks = prose.parse_body(body)
        self.assertEqual(blocks[0].kind, "h")
        self.assertTrue(any(b.kind == "verse" and len(b.lines) == 2 for b in blocks))
        notes = [b for b in blocks if b.kind == "note"]
        self.assertEqual([n.label for n in notes], ["1"])
        self.assertIs(blocks[-1], notes[-1], "notes go to the end")
        self.assertIn("[^1]", body)
        self.assertNotIn("\n\n\n", body)
        # hard-wrapped lines are joined; a dash at a line end joins without a space
        self.assertFalse(any("\n" in b.text for b in blocks if b.kind == "p"))
        self.assertIn("sweet sounds", body)

    def test_ws_notes_keep_their_numbers(self):
        # ws-sample.ws.html: Wikisource "The Essays of Francis Bacon/L Of Studies", revision 6092070,
        # the parse API's HTML as fetched. Note 7 holds a block quotation inside its list item.
        blocks = prose.parse_body(prose.normalize(fixture("ws-sample.ws.html"), "ws-html"))
        notes = [b for b in blocks if b.kind == "note"]
        self.assertEqual([n.label for n in notes], [str(i) for i in range(1, 13)])
        self.assertIn("Sive abeunt studia", notes[6].text)
        self.assertEqual(blocks[0].kind, "p")
        self.assertTrue(blocks[0].text.startswith("L. Of Studies"))

    def test_notes_numbered_per_chapter_are_renumbered(self):
        # The Prince XV-XVIII (PG #1232) numbers notes afresh in each chapter.
        path = Path(__file__).parent.parent / "sources/excerpts/essays/niccolo-machiavelli/the-prince-xv-xviii.1.pg.txt"
        if not path.exists():
            self.skipTest("excerpt not imported")
        ex = path.read_text(encoding="utf-8")
        blocks = prose.parse_body(prose.normalize(ex, "pg-text"))
        self.assertEqual([n.label for n in blocks if n.kind == "note"], [str(i) for i in range(1, 8)])
        self.assertEqual(prose.sanity(ex, "pg-text", prose.normalize(ex, "pg-text")).problems, [])

    def test_page_note_labels_become_running_notes(self):
        # Iqbal (PG #41707) labels notes by page and number, [47:1], and prints one note twice.
        ex = ("CHAP. III.\n\nThe playground of various forces--Manichaeism[47:1]--which furnished\n"
              "food for thought; and the thinkers[47:2], gradually drifted on.\n\n"
              "    [47:1] During the Period there were many who secretly\n"
              "    held Manichaean opinions.\n\n"
              "    [47:2] The Mu'tazilas belonged to various nationalities.\n\n"
              "    [47:2] The Mu'tazilas belonged to various nationalities.\n")
        body = prose.normalize(ex, "pg-text")
        blocks = prose.parse_body(body)
        self.assertEqual([n.label for n in blocks if n.kind == "note"], ["1", "2"])
        self.assertNotIn("47:", body)

    def test_free_standing_quote_opens_when_none_is_open(self):
        from ebook_workshop.normalize import typography

        self.assertEqual(typography('we read that " he held no office."'), "we read that “he held no office.”")

    def test_title_line_heading(self):
        blocks = prose.parse_body(prose.normalize(fixture("bacon-of-studies.pg.txt"), "pg-text"))
        self.assertEqual((blocks[0].kind, blocks[0].text), ("h", "Of Studies"))
        self.assertEqual([b.kind for b in blocks[1:]], ["p"])

    def test_se_epigraph_is_verse(self):
        blocks = prose.parse_body(prose.normalize(fixture("emerson-circles.se.xml"), "se-xml"))
        self.assertEqual(blocks[0].kind, "h")
        self.assertEqual(blocks[1].kind, "verse")
        self.assertEqual(len(blocks[1].lines), 6)

    def test_normalization_changes_no_letters_of_kept_text(self):
        # only the opening word's capitals are read in sentence case (the edition's "STUDIES serve")
        ex = fixture("bacon-of-studies.pg.txt")
        body = prose.normalize(ex, "pg-text")
        self.assertEqual(prose.word_chars(ex).replace("STUDIESserve", "Studiesserve", 1), prose.word_chars(body))

    def test_opening_capitals_and_superscripts(self):
        more = " and so the sentence runs on, long enough to be a paragraph and not a heading.\n\nAnother paragraph follows here.\n"

        def first(text):
            return prose.normalize(text + more, "pg-text").split(" and so")[0]
        self.assertEqual(first("THE chief advantage that would result"), "The chief advantage that would result")
        # a speaker label in capitals is kept as printed (Hind Swaraj)
        self.assertEqual(first("READER: Now you will have to explain"), "READER: Now you will have to explain")
        self.assertEqual(first("In the 8{th} century, II{me} Partie"), "In the 8th century, IIme Partie")

    def test_sanity_catches_extraction_faults(self):
        ex = fixture("bacon-of-studies.pg.txt")
        body = prose.normalize(ex, "pg-text")
        self.assertTrue(prose.sanity(ex, "pg-text", body + "\nA stray [^9] marker.\n").problems)
        self.assertTrue(prose.sanity(ex, "pg-text", body + "\n[Pg 12]\n").problems)
        cut = body[: len(body) // 2]
        self.assertTrue(any("word count" in p for p in prose.sanity(ex, "pg-text", cut).problems))
        self.assertTrue(prose.sanity(ex, "pg-text", body.replace("delight", "de- light", 1)).problems)

    def test_pg_furniture_dropped(self):
        ex = "TITLE\n\nSome text that\nwraps here.[1]\n\n{Pg 12}\n\n[Illustration: a picture]\n\n[Footnote 1: A note\nthat wraps.]\n"
        blocks = prose.parse_body(prose.normalize(ex, "pg-text"))
        self.assertEqual([b.kind for b in blocks], ["h", "p", "note"])
        self.assertEqual(blocks[1].text, "Some text that wraps here.[^1]")
        self.assertEqual(blocks[2].text, "A note that wraps.")

    def test_pg_page_marks_sidenotes_bold_and_long_refs(self):
        ex = ("TITLE\n\n[Page 9.]\n\n=Foreword.=—Text with a [Page 10.] mark and a long\nref.[1912] Then"
              " a [Sidenote: Fol.\n291.] split sidenote and [Sidenote: Fol. 292.] one more.\n")
        body = prose.normalize(ex, "pg-text", drop_refs=True)
        self.assertEqual(prose.parse_body(body)[1].text,
                         "_Foreword._—Text with a mark and a long ref. Then a split sidenote and one more.")
        self.assertFalse(prose.sanity(ex, "pg-text", body, drop_refs=True).problems)

    def test_pg_footnote_with_stray_colon_keeps_its_number(self):
        # PG #10732 (Schopenhauer) prints "[Footnote: 4: ...]" for "[Footnote 4: ...]".
        ex = "TITLE\n\nText.[4]\n\n[Footnote: 4: _De admirandis_; dial L.]\n\nMore.\n"
        body = prose.normalize(ex, "pg-text")
        notes = [b for b in prose.parse_body(body) if b.kind == "note"]
        self.assertEqual([(n.label, n.text) for n in notes], [("4", "_De admirandis_; dial L.")])
        self.assertFalse(prose.sanity(ex, "pg-text", body).problems)

    def test_pg_translator_summaries_dropped_on_request(self):
        ex = ("TITLE\n\n[First reason: the language and its\nparticular nature.]\n\nFirst, they differ.\n\n"
              "[Personal relations of the author.] Now such is the\nstate of things.\n")
        kept = prose.parse_body(prose.normalize(ex, "pg-text"))
        self.assertEqual(len([b for b in kept if b.kind == "p"]), 3)
        body = prose.normalize(ex, "pg-text", drop_summaries=True)
        self.assertEqual([b.text for b in prose.parse_body(body)[1:]],
                         ["First, they differ.", "Now such is the state of things."])
        self.assertFalse(prose.sanity(ex, "pg-text", body, drop_summaries=True).problems)


class TranslationRightsTests(unittest.TestCase):
    def test_pd_original_with_post_1930_translation_refused(self):
        w = rights.Work(published=-399, died=-347, translated=True, translation_published=1950)
        ok, why = rights.allowed("us", w.published, w.died, 2026, work=w)
        self.assertFalse(ok)
        self.assertIn("translation published 1950", why)

    def test_missing_translation_year_refused(self):
        w = rights.Work(published=1580, died=1592, translated=True)
        ok, why = rights.allowed("us", w.published, w.died, 2026, work=w)
        self.assertFalse(ok)
        self.assertIn("no sourced publication year", why)

    def test_pd_translation_allowed(self):
        w = rights.Work(published=1580, died=1592, translated=True, translation_published=1685, translator_died=1687)
        self.assertEqual(rights.allowed("us", 1580, 1592, 2026, work=w), (True, ""))
        self.assertEqual(rights.allowed("life70", 1580, 1592, 2026, work=w), (True, ""))

    def test_translator_life70_recorded_separately(self):
        w = rights.Work(published=1000, died=1025, translated=True, translation_published=1928, translator_died=1966)
        self.assertTrue(rights.allowed("us", 1000, 1025, 2026, work=w)[0])
        self.assertFalse(rights.allowed("life70", 1000, 1025, 2026, work=w)[0])

    def test_untranslated_poem_rules_unchanged(self):
        self.assertEqual(rights.allowed("us", 1820, 1821, 2026), (True, ""))
        self.assertFalse(rights.allowed("us", 1931, 1950, 2026)[0])


class FixtureBookTests(unittest.TestCase):
    """EW1: a two-essay book built from fixture excerpts."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        root = self.tmp / "book"
        (root / "authors").mkdir(parents=True)
        (root / "book.toml").write_text(
            'title = "Fixture Essays"\nslug = "fixture-essays"\nlanguage = "en"\nas_of = 2026\n'
            '[editions.us]\nlabel = "Test edition"\nidentifier = "urn:uuid:00000000-0000-4000-8000-000000000001"\n'
            'rights = "Test."\n[[parts]]\ntitle = "Before 1700"\nuntil = 1700\n[[parts]]\ntitle = "Later"\n',
            encoding="utf-8")
        for slug, name in (("bacon", "Bacon"), ("lamb", "Lamb"), ("tr", "A Translator")):
            (root / "authors" / f"{slug}.md").write_text(front_matter({"name": name}), encoding="utf-8")
        works = [
            ("bacon", "of-studies", "bacon-of-studies.pg.txt", "pg-text",
             {"title": "Of Studies", "published": "1597", "pub_evidence": "fixture", "copy_text": "fixture",
              "verified": "1", "strand": "lineage", "themes": "knowledge and science", "source": "fixture"}),
            ("lamb", "a-chapter-on-ears", "lamb-a-chapter-on-ears.pg.txt", "pg-text",
             {"title": "A Chapter on Ears", "published": "1821", "pub_evidence": "fixture", "copy_text": "fixture",
              "verified": "1", "strand": "branch", "themes": "art and writing", "source": "fixture",
              "translator": "tr", "translation_published": "1900", "translation_evidence": "fixture"}),
            ("lamb", "late-translation", "lamb-a-chapter-on-ears.pg.txt", "pg-text",
             {"title": "Refused", "published": "1821", "pub_evidence": "fixture", "copy_text": "fixture",
              "verified": "1", "source": "fixture", "translator": "tr", "translation_published": "1950",
              "translation_evidence": "fixture"}),
        ]
        for author, slug, fx, fmt, meta in works:
            d = root / "works" / author
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{slug}.txt").write_text(front_matter(meta) + prose.normalize(fixture(fx), fmt), encoding="utf-8")
        self.root = root

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_builds_and_checks(self):
        book = essays.load(self.root, "us")
        self.assertEqual([w.slug for w in book.works], ["of-studies", "a-chapter-on-ears"])
        self.assertEqual([(w.slug, why) for w, why in book.excluded],
                         [("late-translation", "translation published 1950: not US public domain")])
        epub = essays.build(book, self.tmp / "out")
        self.assertEqual(check.structural_check(epub), [])
        import zipfile

        with zipfile.ZipFile(epub) as z:
            page = z.read("OEBPS/w-lamb--a-chapter-on-ears.xhtml").decode("utf-8")
        self.assertIn('epub:type="noteref"', page)
        self.assertIn('epub:type="endnote"', page)
        self.assertIn("Translated by A Translator, 1900", page)
        self.assertEqual(page.count("A CHAPTER ON EARS"), 0, "a heading repeating the title is not printed")
        if check.find_epubcheck():
            self.assertEqual(check.run_epubcheck(epub), 0)

    def test_life70_edition_refused_when_not_configured(self):
        with self.assertRaises(ValueError):
            essays.load(self.root, "life70")


if __name__ == "__main__":
    unittest.main()
