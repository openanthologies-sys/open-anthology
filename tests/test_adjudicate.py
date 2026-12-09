"""Drafted adjudications (expansion plan §3.4): categories, and nothing accepted without a person
or a named rule (only `supported` and `spelling` may be accepted by rule)."""

import json
import unittest

from ebook_workshop import adjudicate as A
from ebook_workshop.importer import ANTHOLOGY, Paths


class AdjudicateTests(unittest.TestCase):
    def test_spelling_only(self):
        self.assertTrue(A._spelling_only("som", "some"))
        self.assertTrue(A._spelling_only("chaunt,", "chant,"))
        self.assertFalse(A._spelling_only("sidelong", "sideways"))
        self.assertFalse(A._spelling_only("show us", "still"))
        self.assertTrue(A._spelling_only("Langour", "Languor"))
        self.assertTrue(A._spelling_only("lov’d", "loved"))
        # grammatical forms and different words are variants, not spellings
        for a, b in (("shall", "shalt"), ("hath", "has"), ("the", "thy"), ("his", "has"),
                     ("sing", "sang"), ("on", "one"), ("cheeks", "cheek")):
            self.assertFalse(A._spelling_only(a, b), (a, b))

    def test_drafts_are_never_accepted_by_the_agent(self):
        for f in sorted((ANTHOLOGY / "poems").glob("*/*.txt")):
            prov = json.loads(Paths(f.parent.name, f.stem).provenance.read_text(encoding="utf-8"))
            for a in prov.get("adjudications", []):
                with self.subTest(poem=f"{f.parent.name}/{f.stem}", key=a["difference"]):
                    if a.get("drafted_by") == A.DRAFTER and a.get("accepted"):
                        self.assertTrue(a.get("accepted_by") and a["accepted_by"] != A.DRAFTER)
                        self.assertTrue(a.get("accepted_on"))
                        if a["accepted_by"] == "rule":
                            if a.get("rule") == A.COPY_STANDS:  # plan §3.4 rules 2 and 4
                                self.assertIn(a.get("category"), ("variant", "version", "check-scan"))
                                self.assertIn(a.get("rung"), tuple(A.RUNG_ORDER))
                                if a["category"] == "check-scan":
                                    self.assertTrue(a.get("scan_checked"))
                            else:
                                self.assertEqual(a.get("rule"), A.RULES.get(a.get("category")))
                    if a.get("category") in ("version", "check-scan"):
                        self.assertIsNone(a.get("proposal"))


if __name__ == "__main__":
    unittest.main()
