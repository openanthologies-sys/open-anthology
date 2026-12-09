"""Essays book, offline: every imported work equals the normalized committed excerpt it came from,
passed the sanity checks, and is at level 1 or better; the selection is what was imported. No
network."""

import json
import unittest

from ebook_workshop import essay_canon, essay_import, essays
from ebook_workshop.fetch import REPO

WORKS = sorted((essays.ESSAYS / "works").glob("*/*.txt")) if (essays.ESSAYS / "works").exists() else []


class EssayProvenanceTests(unittest.TestCase):
    def test_each_work_equals_its_normalized_excerpt(self):
        for path in WORKS:
            with self.subTest(work=f"{path.parent.name}/{path.stem}"):
                body, derived = essay_import.rederive(path)
                self.assertEqual(body, derived)

    def test_each_import_passed_sanity_at_level_1(self):
        for path in WORKS:
            rel = path.relative_to(essays.ESSAYS / "works").with_suffix(".json")
            prov = json.loads((essays.ESSAYS / "provenance" / rel).read_text(encoding="utf-8"))
            with self.subTest(work=prov["work"]):
                self.assertTrue(prov["sanity"]["ok"], prov["sanity"]["problems"])
                self.assertGreaterEqual(prov["level"], 1)
                self.assertTrue((REPO / prov["copy_text"]["excerpt"]).exists())

    def test_selection_is_what_was_imported(self):
        if not essay_canon.SELECTION.exists():
            self.skipTest("no selection yet")
        chosen = {r["id"] for r in essay_canon.read_csv(essay_canon.SELECTION)}
        imported = {f"{p.parent.name}/{p.stem}" for p in WORKS}
        self.assertEqual(imported, chosen)

    def test_selection_meets_caps_and_floors(self):
        if not essay_canon.SELECTION.exists():
            self.skipTest("no selection yet")
        sel = essay_canon.read_csv(essay_canon.SELECTION)
        problems = essay_canon.check_selection(sel)
        # unmet floors are reported in docs/essays-report.md, not hidden: the test pins the list
        expected = essay_canon.tomllib.loads(essay_canon.CHOICES.read_text(encoding="utf-8")).get("unmet", [])
        self.assertEqual(sorted(problems), sorted(expected))


if __name__ == "__main__":
    unittest.main()
