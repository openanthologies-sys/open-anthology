import tempfile
import unittest
import zipfile
from pathlib import Path

from ebook_workshop import anthology, check, rights
from ebook_workshop.sources import parse_stanzas

ROOT = Path(__file__).resolve().parent.parent / "anthology"


class RightsTests(unittest.TestCase):
    def test_us_cutoff(self):
        self.assertTrue(rights.us_public_domain(1930, 2026))
        self.assertFalse(rights.us_public_domain(1931, 2026))
        self.assertFalse(rights.us_public_domain(None, 2026))

    def test_life_plus_70(self):
        self.assertTrue(rights.life_plus_70(1955, 2026))
        self.assertFalse(rights.life_plus_70(1956, 2026))


class ParseTests(unittest.TestCase):
    def test_stanzas_and_indent(self):
        stanzas = parse_stanzas("\nOne\n   two\n\n\nThree\n")
        self.assertEqual([[l.text for l in s] for s in stanzas], [["One", "two"], ["Three"]])
        self.assertEqual(stanzas[0][1].indent, 3)

    def test_italics(self):
        self.assertEqual(anthology.inline("from _Songs_ & more"), "from <i>Songs</i> &amp; more")


class BuildTests(unittest.TestCase):
    def build(self, territory):
        anth = anthology.load(ROOT, territory)
        out = Path(tempfile.mkdtemp())
        return anth, anthology.build(anth, out)

    def test_life70_build_is_valid_and_excludes_frost(self):
        anth, epub = self.build("life70")
        self.assertEqual(check.structural_check(epub), [])
        self.assertNotIn("robert-frost", [p.slug for p in anth.poets])
        self.assertIn("robert-frost", [e.poem.poet for e in anth.excluded])

    def test_us_build_includes_frost(self):
        anth, epub = self.build("us")
        self.assertEqual(check.structural_check(epub), [])
        self.assertIn("robert-frost", [p.slug for p in anth.poets])

    def test_chronological_order(self):
        anth, _ = self.build("life70")
        births = [p.born for p in anth.poets]
        self.assertEqual(births, sorted(births))

    def test_mimetype_first(self):
        _, epub = self.build("life70")
        with zipfile.ZipFile(epub) as z:
            self.assertEqual(z.infolist()[0].filename, "mimetype")


if __name__ == "__main__":
    unittest.main()
