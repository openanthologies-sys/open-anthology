"""The adjudication page's decisions, on a copy of one poem in a temporary repo."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ebook_workshop import adjudicate as A
from ebook_workshop import importer, review_ui

POEM = "john-milton/lycidas"
# a snapshot of the poem with its "contagian" rows still open (the live files change as the owner decides)
FIXTURE = Path(__file__).parent / "fixtures" / "review_ui"


class ReviewUITests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        poet, slug = POEM.split("/")
        for sub, pat in (("anthology/poems", f"{slug}.txt"), ("anthology/provenance", f"{slug}.json"),
                         ("sources/excerpts", f"{slug}.*")):
            (self.tmp / sub / poet).mkdir(parents=True)
            for f in (FIXTURE / sub / poet).glob(pat):
                shutil.copy(f, self.tmp / sub / poet / f.name)
        anth = self.tmp / "anthology"
        self.patches = [
            mock.patch.object(importer, "ANTHOLOGY", anth),
            mock.patch.object(importer, "EXCERPTS", self.tmp / "sources" / "excerpts"),
            mock.patch.object(importer, "REPO", self.tmp),
            mock.patch.object(A, "ANTHOLOGY", anth),
            mock.patch.object(A, "REPO", self.tmp),
            mock.patch.object(A, "review_sheet", lambda *a, **k: 0),
            mock.patch.object(review_ui, "ANTHOLOGY", anth),
            mock.patch.object(review_ui, "FIRSTPASS", self.tmp / "none.json"),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def prov(self):
        return json.loads(importer.Paths(*POEM.split("/")).provenance.read_text(encoding="utf-8"))

    def group(self, copy):
        return next(g for g in review_ui.items() if g["copy"] == copy)

    def test_items_group_witnesses(self):
        g = self.group("contagian")
        self.assertEqual(len(g["readings"]), 1)
        self.assertEqual(len(g["readings"][0]["rows"]), 2)  # both witnesses read "contagion"

    def test_copy_decision_accepts_without_proposal(self):
        g = self.group("contagian")
        out = review_ui.decide(g["id"], "copy", "Owner", today="2026-12-07")
        self.assertEqual(out["accepted"], 2)
        rows = [a for a in self.prov()["adjudications"] if a.get("copy") == "contagian"]
        self.assertTrue(all(a["accepted"] and a["decision"] == "copy" and a["accepted_by"] == "Owner" for a in rows))
        self.assertTrue(all(a.get("proposal") is None for a in rows))

    def test_witness_decision_is_an_emendation_copied_from_the_witness(self):
        g = self.group("contagian")
        review_ui.decide(g["id"], g["readings"][0]["reading"], "Owner", today="2026-12-07")
        prov = self.prov()
        em = prov["emendations"][-1]
        self.assertEqual((em["before"], em["after"]), ("contagian", "contagion"))
        self.assertTrue(em["evidence"].startswith("https://en.wikisource.org/wiki/Page"))
        path = importer.ANTHOLOGY / "poems" / "john-milton" / "lycidas.txt"
        body, derived = importer.rederive(path)
        self.assertEqual(body, derived)
        self.assertIn("foul contagion spread", body)
        self.assertNotIn("contagian", body)

    def test_emendation_keeps_the_copy_texts_punctuation(self):
        self.assertEqual(review_ui._punct_split("mom."), ("", "mom", "."))
        self.assertEqual(review_ui._punct_split("(the"), ("(", "the", ""))

    def test_emendation_matches_whole_words(self):
        from ebook_workshop.normalize import apply_emendations, word_occurrences
        line = "When I he tangled in her hair"
        self.assertEqual(len(word_occurrences(line, "he")), 1)  # not the "he" inside "her"
        em = {"line": 1, "before": "he", "after": "lie", "reason": "r", "evidence": "e"}
        self.assertEqual(apply_emendations(line, [em]), "When I lie tangled in her hair")

    def test_standard_tier_poems_are_not_offered(self):
        path = importer.ANTHOLOGY / "poems" / "john-milton" / "lycidas.txt"
        path.write_text(path.read_text(encoding="utf-8").replace("tier: core-pending", "tier: standard"),
                        encoding="utf-8", newline="\n")
        self.assertEqual(review_ui.items(), [])

    def test_reading_must_be_a_witness_reading_and_name_needed(self):
        g = self.group("contagian")
        with self.assertRaises(review_ui.DecisionError):
            review_ui.decide(g["id"], "contagium", "Owner")
        with self.assertRaises(review_ui.DecisionError):
            review_ui.decide(g["id"], "copy", "")


if __name__ == "__main__":
    unittest.main()
