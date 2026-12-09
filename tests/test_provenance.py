"""Offline provenance test: every published poem is re-derived from its committed raw excerpt.

No network. For each poem file:

- a provenance record and the raw excerpts it names exist;
- the verse equals ``normalize(excerpt)`` with the listed emendations applied;
- normalization changed no letter or digit (typography only);
- the verification level recomputed from the committed excerpts equals the recorded level,
  and the poem file states that level;
- no poem is at level 0, and core-tier poems are at level 2 or better (plan §3.5 gates).
"""

import json
import unittest

from ebook_workshop import importer, normalize
from ebook_workshop.sources import load_poem

POEMS = sorted((importer.ANTHOLOGY / "poems").glob("*/*.txt"))


class ProvenanceTests(unittest.TestCase):
    def test_every_poem_has_provenance(self):
        for path in POEMS:
            with self.subTest(poem=path.stem):
                prov = importer.Paths(path.parent.name, path.stem).provenance
                self.assertTrue(prov.exists(), f"{path} has no provenance record")

    def test_text_equals_normalized_excerpt(self):
        for path in POEMS:
            with self.subTest(poem=f"{path.parent.name}/{path.stem}"):
                body, derived = importer.rederive(path)
                self.assertEqual(body, derived)

    def test_normalization_changes_no_letters(self):
        for path in POEMS:
            prov = json.loads(importer.Paths(path.parent.name, path.stem).provenance.read_text(encoding="utf-8"))
            for rec in [prov["copy_text"], *prov["witnesses"]]:
                with self.subTest(excerpt=rec["excerpt"]):
                    text = (importer.REPO / rec["excerpt"]).read_bytes().decode("utf-8")
                    parsed = normalize.parse(text, rec["format"])
                    self.assertEqual(
                        normalize.word_chars(normalize.render(parsed.stanzas)),
                        normalize.word_chars(normalize.normalize(text, rec["format"])),
                    )

    def test_levels_recompute_offline_and_meet_gates(self):
        for path in POEMS:
            with self.subTest(poem=f"{path.parent.name}/{path.stem}"):
                recorded, recomputed, _ = importer.relevel_offline(path)
                self.assertEqual(recorded, recomputed)
                poem = load_poem(path, path.parent.name)
                self.assertEqual(poem.verified, recorded)
                self.assertGreaterEqual(poem.verified, 1, "level 0 never ships")
                if poem.tier == "core":
                    self.assertGreaterEqual(poem.verified, 2, "core tier needs level 2")

    def test_every_poem_has_publication_evidence(self):
        for path in POEMS:
            with self.subTest(poem=f"{path.parent.name}/{path.stem}"):
                poem = load_poem(path, path.parent.name)
                meta = importer.read_front_matter(path)
                self.assertIsNotNone(poem.published)
                self.assertTrue(meta.get("pub_evidence"), "published needs a source")
                self.assertTrue(poem.edition and poem.edition_year, "copy-text edition and year")


if __name__ == "__main__":
    unittest.main()


class CollatedLevelTests(unittest.TestCase):
    def prov(self, proofread, agrees, independent=True):
        return {"copy_text": {"proofread": proofread, "format": "pg-text"},
                "witnesses": [{"source": "pg:66619", "independent": independent, "agrees": agrees}]}

    def test_unproofread_copy_confirmed_by_independent_witness_is_level_1(self):
        from ebook_workshop.importer import compute_level

        p = self.prov("", True)
        self.assertEqual(compute_level(p)[0], 1)
        self.assertEqual(p["basis"], "collated")
        self.assertEqual(compute_level(self.prov("", False))[0], 0)
        self.assertEqual(compute_level(self.prov("", True, independent=False))[0], 0)
        self.assertEqual(compute_level(self.prov("DP", True))[0], 2)  # unchanged for proofread copy-texts
