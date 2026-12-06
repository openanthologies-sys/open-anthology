"""Drafted adjudications (expansion plan §3.4): categories, and nothing accepted without a person."""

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

    def test_drafts_are_never_accepted_by_the_agent(self):
        for f in sorted((ANTHOLOGY / "poems").glob("*/*.txt")):
            prov = json.loads(Paths(f.parent.name, f.stem).provenance.read_text(encoding="utf-8"))
            for a in prov.get("adjudications", []):
                with self.subTest(poem=f"{f.parent.name}/{f.stem}", key=a["difference"]):
                    if a.get("drafted_by") == A.DRAFTER and a.get("accepted"):
                        self.assertTrue(a.get("accepted_by") and a["accepted_by"] != A.DRAFTER)
                    if a.get("category") in ("version", "check-scan"):
                        self.assertIsNone(a.get("proposal"))


if __name__ == "__main__":
    unittest.main()
