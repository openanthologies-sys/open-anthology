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


class CoverageTests(unittest.TestCase):
    def test_coverage_runs_on_the_anthology(self):
        c = canon.coverage("anthology")
        self.assertGreater(c["total"]["works"], 0)
        self.assertEqual(sum(c["period"].values()), c["total"]["works"])


if __name__ == "__main__":
    unittest.main()
