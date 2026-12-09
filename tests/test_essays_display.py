"""Essays book, offline: display titles, joint authors and translators, region floor by authors,
catalogue-record year evidence. No network."""

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ebook_workshop import check, essay_canon, essay_import, essays, prose
from ebook_workshop.essay_titles import display_title, resolve_title
from ebook_workshop.extract import ExtractError
from ebook_workshop.importer import front_matter

FIX = Path(__file__).parent / "fixtures" / "essays"


class DisplayTitleTests(unittest.TestCase):
    def test_cases(self):
        for raw, want in [
            ("CHAPTER XVII.", "Chapter XVII"),
            ("OF CANNIBALS", "Of Cannibals"),
            ("AREOPAGITICA", "Areopagitica"),
            ("_The Ascent of Mount Ventoux._", "The Ascent of Mount Ventoux"),
            ("CONSOLATORY LETTER TO HIS WIFE.", "Consolatory Letter to His Wife"),
            ("CHAPTER XVIII.[1] CONCERNING THE WAY IN WHICH PRINCES SHOULD KEEP FAITH",
             "Chapter XVIII Concerning the Way in Which Princes Should Keep Faith"),
            ("WHAT IS A UNIVERSITY?", "What Is a University?"),
            ("THE DUTY OF MAN'S FRIEND-SHIP", "The Duty of Man's Friend-Ship"),
            ("Of Studies", "Of Studies"),
            ("  Of the *Vanity* of Words.[^3] ", "Of the Vanity of Words"),
        ]:
            with self.subTest(raw=raw):
                self.assertEqual(display_title(raw), want)

    def test_last_word_capitalised_even_if_small(self):
        self.assertEqual(display_title("WHAT TO LOOK AT"), "What to Look At")

    def test_division_heading_takes_the_next_short_heading(self):
        blocks = prose.parse_body("# CHAPTER I.\n\n# Free and Easy Wandering\n\nText.\n")
        self.assertEqual(resolve_title("CHAPTER I.", blocks), "Free and Easy Wandering")
        self.assertEqual(resolve_title("CHAPTER I.", prose.parse_body("# CHAPTER I.\n\nText.\n")), "Chapter I")
        long = "# CHAPTER I.\n\n# " + "X" * 101 + "\n\nText.\n"
        self.assertEqual(resolve_title("CHAPTER I.", prose.parse_body(long)), "Chapter I")
        self.assertEqual(resolve_title("OF CANNIBALS", prose.parse_body("# OF CANNIBALS\n\n# Other\n")), "Of Cannibals")

    def test_headings_that_repeat_the_title_are_not_printed(self):
        def dropped(src, title):
            blocks = prose.parse_body(src)
            w = essays.Work(Path("w/x.txt"), "w", "x", title, 1900, {}, blocks)
            return essays._title_headings([b for b in blocks if b.kind != "note"], w)
        self.assertEqual(dropped("# Chapter 11.  American versus Chinese Civilization\n\nText.\n",
                                 "American versus Chinese Civilization"), 1)
        self.assertEqual(dropped("# CHAPTER I.\n\n# ON THE HINDUS IN GENERAL, AS AN INTRODUCTION.\n\nText.\n",
                                 "On the Hindus in General"), 2)
        self.assertEqual(dropped("I\n\nTHE PATH OF VISION\n\nWEAK and oppressed nations are spiritual.\n",
                                 "The Path of Vision"), 2)
        self.assertEqual(dropped("# CHAPTER XV.\n\nText.\n\n# CHAPTER XVI.\n\nMore.\n", "The Prince, Chapters XV–XVIII"), 0)
        self.assertEqual(dropped("LOVE ONE ANOTHER.―I.\n\nText.\n\nLOVE ONE ANOTHER.―II.\n\nMore.\n", "Love One Another"), 0)

    def test_note_reference_on_a_repeated_heading_moves_to_the_title(self):
        blocks = prose.parse_body("# THE WILL TO BELIEVE.[^1]\n\nText.\n\n[^1]: An address.\n")
        w = essays.Work(Path("w/x.txt"), "w", "x", "The Will to Believe", 1896, {}, blocks)
        self.assertEqual(essays.title_refs(w), "[^1]")
        self.assertIn(f'id="r-{w.anchor}-1"', essays.inline(essays.title_refs(w), w))
        self.assertNotIn("section-head", essays.render_blocks(w.blocks, w))


class JointFixtureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        root = self.tmp / "book"
        (root / "authors").mkdir(parents=True)
        (root / "book.toml").write_text(
            'title = "Fixture Essays"\nslug = "fixture-essays"\nlanguage = "en"\nas_of = 2026\n'
            '[editions.us]\nlabel = "Test edition"\nidentifier = "urn:uuid:00000000-0000-4000-8000-000000000002"\n'
            'rights = "Test."\n',
            encoding="utf-8")
        for slug, name, died in (("bacon", "Francis Bacon", "1626"), ("lamb", "Charles Lamb", "1834"),
                                 ("tr1", "First Translator", "1900"), ("tr2", "Second Translator", "1920"),
                                 ("tr3", "Third Translator", "1960")):
            (root / "authors" / f"{slug}.md").write_text(front_matter({"name": name, "died": died}), encoding="utf-8")
        base = {"pub_evidence": "fixture", "copy_text": "fixture", "verified": "1", "source": "fixture",
                "themes": "art and writing", "strand": "lineage"}
        works = [
            ("bacon", "joint", "bacon-of-studies.pg.txt",
             {**base, "title": "Joint Work", "published": "1597", "coauthors": "lamb"}),
            ("lamb", "joint-translation", "lamb-a-chapter-on-ears.pg.txt",
             {**base, "title": "Two Translators", "published": "1821", "translator": "tr1, tr2",
              "translation_published": "1925", "translation_evidence": "fixture"}),
            ("lamb", "late", "lamb-a-chapter-on-ears.pg.txt",
             {**base, "title": "Late Pair", "published": "1821", "translator": "tr1, tr3",
              "translation_published": "1950", "translation_evidence": "fixture"}),
            ("bacon", "dirty-title", "bacon-of-studies.pg.txt",
             {**base, "title": "OF STUDIES.", "title_source": "source heading", "published": "1598"}),
        ]
        for author, slug, fx, meta in works:
            d = root / "works" / author
            d.mkdir(parents=True, exist_ok=True)
            body = prose.normalize((FIX / fx).read_text(encoding="utf-8"), "pg-text")
            (d / f"{slug}.txt").write_text(front_matter(meta) + body, encoding="utf-8")
        self.root = root

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_joint_authors_and_translators(self):
        book = essays.load(self.root, "us")
        by = {w.slug: w for w in book.works}
        self.assertEqual(set(by), {"joint", "joint-translation", "dirty-title"})
        self.assertEqual([(w.slug, why) for w, why in book.excluded],
                         [("late", "translation published 1950: not US public domain")])
        self.assertEqual(by["joint"].authors, ["bacon", "lamb"])
        self.assertEqual(by["dirty-title"].title, "Of Studies")
        self.assertEqual({a.slug for a in book.authors}, {"bacon", "lamb"})
        line = essays.fact_line(by["joint"], book.people)
        self.assertRegex(line, r"^Francis Bacon \(.*1626\) and Charles Lamb \(.*1834\)\. First published 1597")
        line = essays.fact_line(by["joint-translation"], book.people)
        self.assertRegex(line, r"by First Translator \(.*1900\) and Second Translator \(.*1920\), 1925")
        epub = essays.build(book, self.tmp / "out")
        self.assertEqual(check.structural_check(epub), [])
        import zipfile

        with zipfile.ZipFile(epub) as z:
            page = z.read("OEBPS/w-bacon--joint.xhtml").decode("utf-8")
            trs = z.read("OEBPS/translators.xhtml").decode("utf-8")
            theme = z.read("OEBPS/by-theme.xhtml").decode("utf-8")
        self.assertIn('<p class="essay-author">Francis Bacon and Charles Lamb</p>', page)
        self.assertIn("Francis Bacon and Charles Lamb, 1597", theme)
        self.assertEqual(trs.count("Two Translators"), 2, "listed under each translator")
        self.assertEqual(trs.count("First Translator"), 1)
        if check.find_epubcheck():
            self.assertEqual(check.run_epubcheck(epub), 0)

    def test_unknown_coauthor_or_translator_is_an_error(self):
        (self.root / "authors" / "tr2.md").unlink()
        with self.assertRaises(Exception):
            essays.load(self.root, "us")

    def test_rights_use_latest_death(self):
        book = essays.load(self.root, "us")
        P = book.people
        rw = essays.rights_work(book.works[0], [P["bacon"], P["lamb"]], [P["tr1"], P["tr2"]])
        self.assertEqual((rw.died, rw.translator_died), (1834, 1920))
        self.assertIsNone(essays.rights_work(book.works[0], P["bacon"], [P["tr1"], essays.Person("x", "X")]).translator_died)


class CoverageAuthorsTests(unittest.TestCase):
    def row(self, author, region="asia", coauthors=""):
        return {"author": author, "coauthors": coauthors, "region": region, "themes": "", "strand": "", "translated": "",
                "woman": "", "period": "", "words": "1000", "id": f"{author}/x"}

    def test_region_floor_counts_authors_and_caps_works(self):
        rows = [self.row("a"), self.row("a"), self.row("b"), self.row("c", coauthors="b"), self.row("d", "europe")]
        cov = {n: c for n, c, lo, hi in essay_canon.coverage(rows)}
        self.assertEqual(cov["outside-europe-and-north-america"], 3)
        probs = essay_canon.check_selection(rows)
        self.assertFalse(any("a has" in p for p in probs))
        probs = essay_canon.check_selection(rows + [self.row("a")])
        self.assertTrue(any("outside-europe-and-north-america: a has 3 works (cap 2 per author)" in p for p in probs), probs)

    def test_short_pieces_count_half(self):
        rows = [self.row("a"), self.row("b"), dict(self.row("c"), id="c/short"), dict(self.row("a"), id="a/short")]
        cov = {n: c for n, c, lo, hi in essay_canon.coverage(rows, {"c/short", "a/short"})}
        self.assertEqual(cov["outside-europe-and-north-america"], 2.5)  # a and b whole, c only short
        probs = essay_canon.check_selection(rows, {"c/short", "a/short"})
        self.assertTrue(any(p.startswith("2 essays (and 2 short pieces)") for p in probs), probs)

    def test_traditions_capped_first_tag_counts_and_living_need_lineage(self):
        spec = {"max_works": 2, "list": ["liberal", "jewish", "hindu"], "living": ["jewish", "hindu"]}
        t = lambda i, strand, tags: dict(self.row(i), id=f"{i}/x", strand=strand, lineage_of=tags)
        rows = [t("a", "lineage", "liberal, jewish"), t("b", "branch", "liberal"), t("c", "lineage", "liberal"),
                t("d", "branch", "hindu"), t("e", "lineage", "taoist")]
        with mock.patch.object(essay_canon, "traditions_spec", return_value=spec):
            counts = essay_canon.tradition_counts(rows)
            self.assertEqual(counts["liberal"], {"works": 3, "lineage": 2, "branch": 1})
            self.assertNotIn("jewish", counts)  # a second tag does not count
            probs = essay_canon.check_traditions(rows)
        self.assertIn("tradition liberal: 3 works (cap 2)", probs)
        self.assertIn("tradition jewish: no lineage work (a living tradition needs one)", probs)
        self.assertIn("tradition hindu: no lineage work (a living tradition needs one)", probs)
        self.assertIn("e/x: tradition 'taoist' is not in the fixed list", probs)

    def test_argument_pairs_ship_together(self):
        rows = [self.row("a", "europe"), self.row("b", "europe")]
        with mock.patch.object(essay_canon, "pairs", return_value=[{"ids": ["a/x", "z/x"]}, {"ids": ["a/x", "b/x"]}]):
            probs = essay_canon.check_selection(rows)
        self.assertIn("pair a/x + z/x: z/x not in the selection", probs)
        self.assertFalse(any("a/x + b/x" in p for p in probs))

    def test_per_author_cap_counts_joint_works_for_each_author(self):
        rows = [self.row("a", "europe"), self.row("b", "europe", "a"), self.row("c", "europe", "a"), self.row("d", "europe", "a")]
        self.assertTrue(any("a has 4 works (cap 3)" in p for p in essay_canon.check_selection(rows)))

    def test_longlist_rows_woman_and_coauthors(self):
        entries = [{"id": "a/x", "author": "a", "coauthors": ["b"], "status": "no-source", "reason": "r"}]
        people = {"a": {"gender": "Q6581097"}, "b": {"gender": "Q6581072"}}
        with mock.patch.object(essay_canon, "read_csv", return_value=[]):
            row = essay_canon.longlist_rows(entries, {}, people)[0]
        self.assertEqual((row["woman"], row["coauthors"]), ("yes", "b"))
        self.assertIn("coauthors", essay_canon.LONGLIST_HEADER)


class CatalogueEvidenceTests(unittest.TestCase):
    class Fake:
        def get_text(self, url):
            return ("<html><script>var x = 1841;</script><table><tr><th>Title</th><td>An Essay</td></tr>"
                    "<tr><th>Date</th><td>London, 1841 &amp; 1842</td></tr></table></html>")

    def test_url_source_and_evidence(self):
        url, lines = essay_import.source_lines("url:https://example.org/rec/1", self.Fake())
        self.assertEqual(url, "https://example.org/rec/1")
        self.assertIn("Date London, 1841 & 1842", lines)
        out = essay_import.check_year({"year": 1841, "source": "url:https://example.org/rec/1", "line": "London, 1841",
                                       "what": "imprint"}, self.Fake())
        self.assertTrue(out["evidence"].startswith("catalogue record https://example.org/rec/1 line "))
        with self.assertRaises(ExtractError):
            essay_import.check_year({"year": 1842, "source": "url:https://example.org/rec/1", "line": "London, 1841"}, self.Fake())

    def test_death_basis_with_several_people(self):
        deaths = {"Q1": 1900, "Q2": 1910}
        with mock.patch("ebook_workshop.wikidata.entities", side_effect=lambda f, qs: {q: q for q in qs}), \
                mock.patch.object(essay_import, "_death_year", side_effect=lambda e: deaths[e]):
            out = essay_import.check_year({"year": 1910, "basis": "author-death"}, None, ["Q1", "Q2"])
            self.assertEqual(out["evidence"], "wikidata:Q1, Q2 P570 (made by the last author's death)")
            with self.assertRaises(ExtractError) as cm:
                essay_import.check_year({"year": 1900, "basis": "translator-death"}, None, ["Q1", "Q2"])
            self.assertIn("Q1 P570 gives 1900", str(cm.exception))
            self.assertIn("Q2 P570 gives 1910", str(cm.exception))
            single = essay_import.check_year({"year": 1900, "basis": "author-death"}, None, "Q1")
            self.assertEqual(single["evidence"], "wikidata:Q1 P570 (made by the author's death)")


if __name__ == "__main__":
    unittest.main()
