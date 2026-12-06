"""Offline tests for the Literature in Context witness extractor. No verse is typed here:
first lines are read out of the fixture (cut by code from fetched TEI files) at test time."""

import re
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from ebook_workshop import extract, fetch, lic
from ebook_workshop.normalize import PARSERS, normalize, render, word_chars

FIX = Path(__file__).resolve().parent / "fixtures" / "lic-sample.xml"
PATH = "ShelleyP/shelley-ozymandias.xml"
URL = lic.LIC_RAW + "data/" + PATH
TREE = {"tree": [{"path": "data/" + PATH}, {"path": "data/x/readme.md"}, {"path": "build.xml"}]}


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def read(self):
        return self.data


def fake_fetcher(tmp: Path) -> fetch.Fetcher:
    import json
    urls = {URL: FIX.read_bytes(), lic.LIC_TREE: json.dumps(TREE).encode()}

    def opener(req):
        if req.full_url not in urls:
            raise AssertionError(f"unexpected request {req.full_url}")
        return FakeResponse(urls[req.full_url])

    return fetch.Fetcher(tmp / "cache", tmp / "manifest.json", opener=opener, delay=0)


class LicTests(unittest.TestCase):
    def setUp(self):
        self.f = fake_fetcher(Path(tempfile.mkdtemp()))
        self.raw = FIX.read_text(encoding="utf-8")
        self.spans = lic.poem_spans(self.raw)
        self.firsts = [lic._first_line(self.raw[a:b]) for a, b in self.spans]

    def test_fixture_has_two_poems(self):
        self.assertEqual(len(self.spans), 2)
        self.assertTrue(all(self.firsts))

    def test_tree_lists_data_xml_only(self):
        self.assertEqual(lic.lic_tree(self.f), ["data/" + PATH])

    def test_extract_by_first_line_is_exact_substring(self):
        for i, first in enumerate(self.firsts):
            # a fuzzy key: other case, no punctuation
            key = re.sub(r"[^\w\s]", "", first).upper()
            ex = lic.extract_lic(fetch.Locator("lic", PATH, key), self.f)
            a, b = self.spans[i]
            self.assertEqual(ex.text, self.raw[a:b])
            self.assertEqual(ex.fmt, "lic-xml")
            self.assertEqual(ex.url, URL)
            self.assertEqual(ex.sha256, self.f.sha256(URL))
            self.assertIn("path", ex.meta)
            self.assertTrue(ex.meta["source_strings"]["title"])
            self.assertNotIn("source_desc", ex.meta)  # LiC prose is not copied
            self.assertTrue(ex.title)

    def test_page_breaks_and_source_strings_recorded(self):
        ex = lic.extract_lic(fetch.Locator("lic", PATH, self.firsts[0]), self.f)
        self.assertTrue(ex.meta["pb_facs"])
        self.assertEqual(len(ex.meta["pb_facs"]), len(ex.meta["pb_urls"]))
        self.assertTrue(all(u.startswith(lic.LIC_RAW + "data/ShelleyP/") for u in ex.meta["pb_urls"]))
        self.assertIn("date_when", ex.meta["source_strings"])

    def test_missing_or_ambiguous_first_line(self):
        with self.assertRaises(extract.ExtractError):
            lic.extract_lic(fetch.Locator("lic", PATH, "zzzz qqqq xxxx"), self.f)
        with self.assertRaises(extract.ExtractError):  # two poems and no first line
            lic.extract_lic(fetch.Locator("lic", PATH, ""), self.f)
        # a file whose two poems begin alike is ambiguous
        dup = self.raw[self.spans[0][0]: self.spans[0][1]]
        raw2 = self.raw[: self.spans[1][0]] + dup + self.raw[self.spans[1][1]:]
        self.assertEqual(len(lic.poem_spans(raw2)), 2)
        self.f.get = lambda url: raw2.encode()
        self.f.get_text = lambda url: raw2
        with self.assertRaises(extract.ExtractError):
            lic.extract_lic(fetch.Locator("lic", PATH, self.firsts[0]), self.f)

    def test_parse_lines_and_stanzas(self):
        for a, b in self.spans:
            frag = self.raw[a:b]
            p = lic.parse_lic_xml(frag)
            root = ET.fromstring(f'<r xmlns="{lic.TEI_NS}">{frag}</r>')
            ns = {"t": lic.TEI_NS}
            self.assertEqual(sum(len(s) for s in p.stanzas), len(root.findall(".//t:l", ns)))
            self.assertEqual(len(p.stanzas), len(root.findall(".//t:lg", ns)) or 1)

    def test_letters_preserved(self):
        for a, b in self.spans:
            frag = self.raw[a:b]
            p = lic.parse_lic_xml(frag)
            root = ET.fromstring(f'<r xmlns="{lic.TEI_NS}">{frag}</r>')
            want = "".join(word_chars(lic._plain(l)) for l in root.iter(f"{{{lic.TEI_NS}}}l"))
            self.assertEqual(word_chars(render(p.stanzas)), want)
            if "lic-xml" in PARSERS:  # once the normalize hook is wired
                self.assertEqual(word_chars(normalize(frag, "lic-xml")), want)

    def test_markup_handling(self):
        p = lic.parse_lic_xml(
            '<div type="poem"><lg><l rend="indent2">a <hi rend="italic">b</hi> c<note>zzz</note><pb facs="x"/></l>'
            '<l style="margin-left:1.5em">d<lb/>e</l></lg><lg><l>f</l></lg></div>'
        )
        self.assertEqual([[(l.text, l.indent) for l in s] for s in p.stanzas],
                         [[("a _b_ c", 4), ("d e", 3)], [("f", 0)]])

    def test_index_rows_and_csv(self):
        rows = lic.index_lic(self.f)
        self.assertEqual([r["first_line"] for r in rows], self.firsts)
        self.assertEqual({r["author_dir"] for r in rows}, {"ShelleyP"})
        out = Path(tempfile.mkdtemp()) / "sub" / "idx.csv"
        self.assertEqual(lic.write_index(self.f, out), 2)
        data = out.read_bytes()
        self.assertTrue(data.startswith(b"path,author_dir,title,first_line,n_lines,source_date_when\n"))
        self.assertNotIn(b"\r", data)


if __name__ == "__main__":
    unittest.main()
