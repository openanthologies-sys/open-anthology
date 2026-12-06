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

    def test_first_lines_skip_subtitles_and_dates(self):
        for name in ("pg19221-golden-treasury", "pg11986-negro-poetry"):
            for r in self.rows(name).values():
                with self.subTest(index=name, n=r["n"]):
                    self.assertNotRegex(r["first_line"], r"^_[^_]+_\.?$|^\(|^\d{4}\.?$")


class CoverageTests(unittest.TestCase):
    def test_coverage_runs_on_the_anthology(self):
        c = canon.coverage("anthology")
        self.assertGreater(c["total"]["works"], 0)
        self.assertEqual(sum(c["period"].values()), c["total"]["works"])


if __name__ == "__main__":
    unittest.main()
