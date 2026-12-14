import shutil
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

    def test_held_edition_is_out_of_every_edition(self):
        # owner, 2026-12-14: the Oxford Book's 1931 impression waits for a check against a 1900
        # printing. Until 2027 the US rule excludes it too; the hold keeps it out after that.
        for territory, as_of in (("life70", None), ("us", None), ("us", "2027")):
            root = ROOT
            if as_of:
                root = Path(tempfile.mkdtemp()) / "anthology"
                shutil.copytree(ROOT, root)
                book = root / "book.toml"
                book.write_text(book.read_text(encoding="utf-8").replace("as_of = 2026", "as_of = 2027"), encoding="utf-8")
            anth = anthology.load(root, territory)
            printed = [p for po in anth.poets for p in po.poems]
            self.assertFalse([p for p in printed if "impression of 1931" in p.edition])
            if as_of:
                self.assertIn("copy-text edition held by the owner", " ".join(e.reason for e in anth.excluded))

    def test_chronological_order(self):
        anth, _ = self.build("life70")
        births = [p.born for p in anth.poets]
        self.assertEqual(births, sorted(births))

    def test_mimetype_first(self):
        _, epub = self.build("life70")
        with zipfile.ZipFile(epub) as z:
            self.assertEqual(z.infolist()[0].filename, "mimetype")



class ReproducibleTests(unittest.TestCase):
    def test_two_builds_same_hash(self):
        import hashlib
        import os

        os.environ["SOURCE_DATE_EPOCH"] = "1767225600"
        try:
            hashes = []
            for _ in range(2):
                anth = anthology.load(ROOT, "us")
                epub = anthology.build(anth, Path(tempfile.mkdtemp()))
                hashes.append(hashlib.sha256(epub.read_bytes()).hexdigest())
        finally:
            del os.environ["SOURCE_DATE_EPOCH"]
        self.assertEqual(hashes[0], hashes[1])

    def test_selection_builds_subset(self):
        sel = Path(tempfile.mkdtemp()) / "sel.toml"
        sel.write_text('title = "Subset"\nslug = "subset"\ninclude.poets = ["william-blake"]\n', encoding="utf-8")
        anth = anthology.load(ROOT, "us", sel)
        self.assertEqual([p.slug for p in anth.poets], ["william-blake"])
        epub = anthology.build(anth, Path(tempfile.mkdtemp()))
        self.assertEqual(check.structural_check(epub), [])
        self.assertTrue(epub.name.startswith("subset-"))


class CoverTests(unittest.TestCase):
    def test_cover_is_one_manifest_item_and_in_zip(self):
        import re

        anth = anthology.load(ROOT, "life70")
        self.assertTrue(anth.config.get("cover"), "book.toml names no cover")
        epub = anthology.build(anth, Path(tempfile.mkdtemp()))
        with zipfile.ZipFile(epub) as z:
            opf = z.read("OEBPS/content.opf").decode("utf-8")
            items = [i for i in re.findall(r"<item\s[^>]*>", opf) if 'properties="cover-image"' in i]
            self.assertEqual(len(items), 1)
            href = re.search(r'href="([^"]+)"', items[0]).group(1)
            ident = re.search(r'id="([^"]+)"', items[0]).group(1)
            data = z.read("OEBPS/" + href)
            self.assertEqual(data, (ROOT / anth.config["cover"]).read_bytes())  # not re-encoded
            self.assertIn(f'<meta name="cover" content="{ident}"/>', opf)
            spine = re.findall(r'<itemref idref="([^"]+)"', opf)
            self.assertEqual(spine[0], "cover")
            self.assertIn('epub:type="cover" href="cover.xhtml"', z.read("OEBPS/nav.xhtml").decode("utf-8"))

    def test_build_without_cover(self):
        anth = anthology.load(ROOT, "life70")
        anth.config.pop("cover", None)
        epub = anthology.build(anth, Path(tempfile.mkdtemp()))
        self.assertEqual(check.structural_check(epub), [])
        with zipfile.ZipFile(epub) as z:
            self.assertNotIn("cover-image", z.read("OEBPS/content.opf").decode("utf-8"))


if __name__ == "__main__":
    unittest.main()


class ExcerptTests(unittest.TestCase):
    def test_excerpt_label_and_original_line_numbers(self):
        from ebook_workshop.sources import Line, Poem

        stanzas = [[Line(f"Test line {i}.", 0) for i in range(8, 13)], [Line("Test line 13.", 0)]]
        poem = Poem(slug="x", poet="p", title="Book One", stanzas=stanzas, excerpt_of="A Long Test Work",
                    first_line_number=8)
        html = anthology.render_poem(poem)
        self.assertIn('<p class="excerpt-of">from <i>A Long Test Work</i></p>', html)
        self.assertIn('Test line 10.<span class="lineno" aria-hidden="true">10</span>', html)
        self.assertEqual(html.count('class="lineno"'), 1)
        whole = anthology.render_poem(Poem(slug="y", poet="p", title="Whole", stanzas=stanzas))
        self.assertNotIn("lineno", whole)
        self.assertNotIn("excerpt-of", whole)
        same = anthology.render_poem(Poem(slug="z", poet="p", title="A Long Test Work", stanzas=stanzas,
                                          excerpt_of="A Long Test Work"))
        self.assertIn('<p class="excerpt-of">an excerpt</p>', same)
