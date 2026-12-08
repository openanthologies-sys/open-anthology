"""Canon data from the committed index files (no network)."""

import unittest

from ebook_workshop import canon


class AuthorKeyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.keys = canon.author_keys()

    def test_full_names_stay_apart(self):
        self.assertNotEqual(self.keys["JOHN FLETCHER"], self.keys["JOHN GOULD FLETCHER"])
        self.assertNotEqual(self.keys["EBENEZER JONES"], self.keys["Edward Smyth Jones"])

    def test_initials_join_the_one_full_name(self):
        self.assertEqual(self.keys["W. WORDSWORTH"], self.keys["WILLIAM WORDSWORTH"])
        self.assertEqual(self.keys["SIR P. SIDNEY"], self.keys["SIR PHILIP SIDNEY"])

    def test_initials_choose_by_period(self):
        # Golden Treasury (1861) cannot hold John Gould Fletcher (born 1886)
        self.assertEqual(self.keys["J. FLETCHER"], self.keys["JOHN FLETCHER"])

    def test_keys(self):
        self.assertEqual(canon.full_key("Lowell, Amy"), "amy-lowell")
        self.assertEqual(canon.name_key("SIR P. SIDNEY"), "p-sidney")
        self.assertTrue(canon._initials_only("T. NASH"))
        self.assertFalse(canon._initials_only("THOMAS NASHE"))


class IndexTests(unittest.TestCase):
    """Regressions found while choosing the Core 100 (committed index files, no network)."""

    @staticmethod
    def rows(name):
        return {r["n"]: r for r in canon.read_csv(canon.SIGNALS / f"{name}.csv")}

    def test_obev_anonymous_poems_are_not_given_the_last_author(self):
        obev = self.rows("pg66619-obev")
        self.assertEqual(obev["26"]["author"], "Anonymous")  # under William Dunbar's poems
        self.assertEqual(obev["759"]["author"], "WILLIAM (JOHNSON) CORY")
        self.assertEqual(obev["629"]["author"], "JOHN KEATS")  # "(_Written on May-Day, 1818_)"

    def test_obev_poems_run_past_page_break_blanks(self):
        self.assertTrue(self.rows("pg66619-obev")["121"]["last_line"].startswith("Then live with me"))

    def test_obev_section_headings_are_not_authors(self):
        obev = self.rows("pg66619-obev")
        self.assertEqual(obev["550"]["author"], "SAMUEL TAYLOR COLERIDGE")  # Kubla Khan, after "PART VII"
        self.assertEqual(obev["368"]["author"], "Anonymous")  # Sir Patrick Spens, "BY UNKNOWN AUTHORS"
        self.assertEqual(obev["218"]["author"], "JOHN WEBSTER")  # dates "?-1630?"

    def test_new_indexes(self):
        ballads = self.rows("pg44593-oxford-ballads")
        self.assertEqual(len(ballads), 176)
        self.assertEqual({r["author"] for r in ballads.values()}, {"Anonymous"})
        self.assertGreater(len(self.rows("pg65807-new-poetry")), 300)
        war = [r for r in self.rows("pg8820-war-poetry").values() if r["title"] == "The Soldier"]
        self.assertEqual(war[0]["author"], "RUPERT BROOKE")  # rank "LIEUTENANT" dropped
        hbv = [r for r in self.rows("pg2619-home-book-of-verse").values() if r["title"] == "The Tiger"]
        self.assertEqual((hbv[0]["author"], hbv[0]["author_dates"]), ("William Blake", "1757-1827"))
        for name in canon.INDEXERS:
            for r in self.rows(name).values():
                with self.subTest(index=name, n=r["n"]):
                    self.assertTrue(r["first_line"].strip())
        for r in self.rows("pg8820-war-poetry").values():  # `_Alan Seeger_` under each poem is not verse
            with self.subTest(n=r["n"]):
                self.assertNotEqual(canon.fold(r["last_line"].strip("_")), canon.fold(r["author"]))

    def test_pg_number(self):
        self.assertEqual(canon.pg_number("pg9484-georgian-poetry-1911-12"), "9484")

    def test_first_lines_skip_subtitles_and_dates(self):
        for name in ("pg19221-golden-treasury", "pg11986-negro-poetry"):
            for r in self.rows(name).values():
                with self.subTest(index=name, n=r["n"]):
                    self.assertNotRegex(r["first_line"], r"^_[^_]+_\.?$|^\(|^\d{4}\.?$")


class ChooseTests(unittest.TestCase):
    def test_territory(self):
        from ebook_workshop.choose import territory

        self.assertEqual(territory(1821, 1819, 2026), "both")          # Keats
        self.assertEqual(territory(1936, 1910, 2026), "both")          # Kipling, If— (died 1936)
        self.assertEqual(territory(1963, 1916, 2026), "us-only")       # Frost
        self.assertEqual(territory(1950, 1935, 2026), "life70-only")
        self.assertEqual(territory(1960, 1935, 2026), "")
        self.assertEqual(territory(None, 1765, 2026, anonymous=True), "both")
        self.assertEqual(territory(1821, None, 2026), "life70-only")   # no sourced year: not US

    def test_forms_only_where_checkable(self):
        from ebook_workshop.choose import title_forms

        self.assertEqual(title_forms("Ode on a Grecian Urn"), ["ode"])
        self.assertEqual(title_forms("Elegy Written in a Country Churchyard"), ["elegy"])
        self.assertEqual(title_forms("Sonnet 18"), [])  # a sonnet is counted at import
        self.assertEqual(title_forms("Song"), [])


class NameTests(unittest.TestCase):
    def test_variants(self):
        self.assertIn("Walter de la Mare", canon._name_variants("WALTER DE LA MARE"))
        self.assertEqual(canon._name_variants("SIR HENRY NEWBOLT"), ["Henry Newbolt"])

    def test_mul_label(self):
        from ebook_workshop import wikidata as W

        self.assertEqual(W.label({"labels": {"mul": {"value": "Rudyard Kipling"}}}), "Rudyard Kipling")
        self.assertEqual(W.label({"labels": {"en": {"value": "A"}, "mul": {"value": "B"}}}), "A")


class CoverageTests(unittest.TestCase):
    def test_coverage_runs_on_the_anthology(self):
        c = canon.coverage("anthology")
        self.assertGreater(c["total"]["works"], 0)
        self.assertEqual(sum(c["period"].values()), c["total"]["works"])


if __name__ == "__main__":
    unittest.main()


class OverridesTests(unittest.TestCase):
    def test_overrides_file_and_extends(self):
        import tempfile
        from pathlib import Path

        from ebook_workshop.choose import read_overrides

        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "base.csv"
            base.write_text("work_id,chosen_for\na/one,score\na/two,excluded\n", encoding="utf-8")
            ov = Path(d) / "ov.toml"
            ov.write_text(f'extends = "{base.as_posix()}"\n[[include]]\nwork = "a/three"\nwhy = "x"\n'
                          '[[exclude]]\nwork = "a/four"\nwhy = "y"\n', encoding="utf-8")
            got = read_overrides(ov)
        self.assertEqual(got["include"], ["a/one", "a/three"])  # the base's excluded row is not included
        self.assertEqual(got["exclude"], {"a/four"})
        self.assertEqual(read_overrides(None), {"include": [], "exclude": set()})

    def test_core_overrides_hold_every_csv_override(self):
        import csv

        from ebook_workshop.choose import OUT, OVERRIDES, read_overrides

        ov = read_overrides(OVERRIDES)
        for r in csv.DictReader(open(OUT, encoding="utf-8")):
            if r["override"] == "include":
                self.assertIn(r["work_id"], ov["include"])
            elif r["override"] == "exclude":
                self.assertIn(r["work_id"], ov["exclude"])


class LocateTests(unittest.TestCase):
    def test_title_proposal(self):
        from ebook_workshop.locate import _numeral_heading, title_proposal

        obev = {canon.first_line_key("O wild West Wind, thou breath")[:30]: {"title": "Ode to the West Wind", "n": "610"}}
        t, ev = title_proposal({"first_line": "O wild West Wind, thou breath"}, obev, {})
        self.assertEqual(t, "Ode to the West Wind")
        self.assertIn("no. 610", ev)
        self.assertEqual(title_proposal({"first_line": "x", "wikidata": "Q1"}, {}, {"Q1": "A Label"}),
                         ("A Label", "Wikidata Q1 label"))
        self.assertIsNone(title_proposal({"first_line": "x"}, {}, {}))
        for h in ("I.", "XVIII", "Sonnet XVIII.", "1.", "_II._"):
            self.assertTrue(_numeral_heading(h), h)
        for h in ("ODE TO THE WEST WIND", "Mid-Day"):
            self.assertFalse(_numeral_heading(h), h)

    def test_index_and_excerpt_lines_are_not_headings(self):
        from ebook_workshop.locate import _title_hits

        L = ["GENERAL INDEX OF TITLES", "FROM THE MAY QUEEN", "<Notes>", "MEETING AT NIGHT"]
        self.assertEqual(_title_hits(L, "Meeting at Night"), [3])

    def test_span_stops_at_asterisks(self):
        from ebook_workshop.locate import _span

        L = ["Test line one,", "Test line two.", "", "***", "", "NEXT POEM", "", "Other line."]
        self.assertEqual(_span(L, 0), (1, False))

    def test_poet_books_title_is_not_a_forename(self):
        from ebook_workshop.locate import poet_books

        cat = [{"Language": "en", "Type": "Text", "Text#": "1", "Title": "Poems",
                "Authors": "Byron, George Gordon Byron, Baron, 1788-1824"},
               {"Language": "en", "Type": "Text", "Text#": "2", "Title": "Poems",
                "Authors": "Byron, Henry James, 1835-1884"}]
        self.assertEqual([r["Text#"] for r in poet_books(cat, "Lord Byron", "1788", "1824")], ["1"])
        self.assertEqual(poet_books(cat, "George Byron", "1788", "1824")[0]["Text#"], "1")
