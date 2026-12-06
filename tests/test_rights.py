import datetime
import tomllib
import unittest
from pathlib import Path

from ebook_workshop import rights

ROOT = Path(__file__).resolve().parent.parent / "anthology"
TRAPS = rights.load_traps(ROOT / "rights_notes.toml")


def check(territory, **kw):
    work = rights.Work(**kw)
    return rights.allowed(territory, work.published, work.died, 2026, work=work, traps=TRAPS)


class StricterRightsTests(unittest.TestCase):
    def test_modern_edition_of_old_poem_rejected(self):
        ok, why = check("us", published=1633, died=1631, edition="Some modern edition", edition_year=1965)
        self.assertFalse(ok)
        self.assertIn("edition", why)

    def test_old_edition_of_old_poem_allowed(self):
        self.assertTrue(check("life70", published=1633, died=1631, edition="Poems (1633)", edition_year=1633)[0])

    def test_dickinson_johnson_rejected(self):
        ok, why = check(
            "us",
            published=1890,
            died=1886,
            poet="emily-dickinson",
            edition="The Poems of Emily Dickinson, ed. Thomas H. Johnson",
            edition_year=1890,  # even a wrong year cannot get it past the trap
        )
        self.assertFalse(ok)
        self.assertIn("Johnson", why)

    def test_dickinson_1890_series_allowed(self):
        ok, _ = check(
            "life70",
            published=1890,
            died=1886,
            poet="emily-dickinson",
            edition="Poems by Emily Dickinson, ed. Mabel Loomis Todd and T. W. Higginson",
            edition_year=1890,
        )
        self.assertTrue(ok)

    def test_anonymous_ballad_needs_basis_for_life70(self):
        base = dict(published=1765, anonymous=True, edition="Percy, Reliques", edition_year=1765)
        self.assertTrue(check("us", **base)[0])
        ok, why = check("life70", **base)
        self.assertFalse(ok)
        self.assertIn("basis", why)
        ok, _ = check("life70", **base, basis_published=1882, basis_editor_died=1896)
        self.assertTrue(ok)
        ok, why = check("life70", **base, basis_published=1882, basis_editor_died=1960)
        self.assertFalse(ok)

    def test_world_is_alias_for_life70(self):
        self.assertEqual(rights.canonical_territory("world"), "life70")
        with self.assertRaises(ValueError):
            rights.canonical_territory("mars")

    def test_life70_excludes_late_death(self):
        ok, why = check("life70", published=1916, died=1963)
        self.assertFalse(ok)
        self.assertTrue(check("us", published=1916, died=1963)[0])


class ConfigTests(unittest.TestCase):
    config = tomllib.loads((ROOT / "book.toml").read_text(encoding="utf-8"))

    def test_as_of_is_not_stale(self):
        """Fails from 1 January each year until book.toml's as_of is bumped (plan §3.7)."""
        self.assertGreaterEqual(self.config["as_of"], datetime.date.today().year)

    def test_editions_have_distinct_identifiers(self):
        eds = self.config["editions"]
        self.assertEqual(set(eds), set(rights.TERRITORIES))
        ids = [eds[t]["identifier"] for t in rights.TERRITORIES]
        self.assertEqual(len(set(ids)), len(ids))

    def test_traps_have_reason(self):
        self.assertTrue(TRAPS)
        for t in TRAPS:
            self.assertTrue(t.reason and t.reject_editions, t.poet)


if __name__ == "__main__":
    unittest.main()
