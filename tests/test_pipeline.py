"""Tests for the text pipeline: fetch, extract, normalize, import, collate (WP2-WP5)."""

import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ebook_workshop import collate, extract, fetch, importer, normalize

FIX = Path(__file__).resolve().parent / "fixtures"


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def fixture_urls() -> dict[str, Path]:
    keats = "https://raw.githubusercontent.com/standardebooks/john-keats_poetry/master/src/epub/"
    return {
        keats + "toc.xhtml": FIX / "se-toc.xhtml",
        keats + "content.opf": FIX / "se-content.opf",
        keats + "text/poetry.xhtml": FIX / "se-poetry.xhtml",
        fetch.pg_dir(66619): FIX / "pg-listing.html",
        fetch.pg_dir(66619) + "66619-0.txt": FIX / "pg-66619-0.txt",
        fetch.wikisource_api({"action": "parse", "oldid": "16427527", "prop": "text|revid|displaytitle|templates"}):
            FIX / "ws-tyger-parse.json",
        "https://poetrydb.org/author/William%20Blake/title,author,lines.json": FIX / "poetrydb-blake.json",
    }


def fake_fetcher(tmp: Path, calls: list | None = None) -> fetch.Fetcher:
    urls = fixture_urls()

    def opener(req):
        if calls is not None:
            calls.append(req.full_url)
        path = urls.get(req.full_url)
        if path is None:
            raise AssertionError(f"unexpected request {req.full_url}")
        return FakeResponse(path.read_bytes())

    return fetch.Fetcher(tmp / "cache", tmp / "manifest.json", opener=opener, delay=0)


TYGER = ("wikisource:Songs of Innocence and of Experience (1826)/Songs of Experience/The Tyger@16427527"
         "#start=Tyger%20Tyger%2C%20burning%20bright%2C&end=Dare%20frame%20thy%20fearful%20symmetry%3F")
OBEV_TIGER = ("gutenberg:66619#start=Tiger%2C%20tiger%2C%20burning%20bright"
              "&end=Dare%20frame%20thy%20fearful%20symmetry%3F&occurrence=1")


class FetchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_second_fetch_makes_no_request(self):
        calls = []
        f = fake_fetcher(self.tmp, calls)
        url = fetch.pg_dir(66619)
        a = f.get(url)
        b = f.get(url)
        self.assertEqual(a, b)
        self.assertEqual(len(calls), 1)
        # a new Fetcher on the same cache also makes no request
        f2 = fake_fetcher(self.tmp, calls)
        f2.get(url)
        self.assertEqual(len(calls), 1)
        manifest = json.loads((self.tmp / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest[url]["sha256"], hashlib.sha256(a).hexdigest())

    def test_polite_delay_per_host(self):
        now = [0.0]
        slept = []
        urls = list(fixture_urls())[:2]  # same host
        f = fake_fetcher(self.tmp)
        f.delay, f.clock = 2.0, (lambda: now[0])
        f.sleep = lambda s: (slept.append(s), now.__setitem__(0, now[0] + s))
        f.get(urls[0])
        now[0] += 0.5
        f.get(urls[1])
        self.assertEqual(slept, [1.5])

    def test_cut_off_download_is_retried_then_a_fetch_error(self):
        import http.client

        tries = []

        def opener(req):
            tries.append(1)
            if len(tries) < 3:
                raise http.client.IncompleteRead(b"part")
            return FakeResponse(b"whole")

        f = fetch.Fetcher(self.tmp / "c", self.tmp / "m.json", opener=opener, delay=0)
        f.sleep = lambda s: None
        self.assertEqual(f.get("https://example.org/a"), b"whole")

        def always(req):
            raise http.client.IncompleteRead(b"part")

        f = fetch.Fetcher(self.tmp / "c2", self.tmp / "m2.json", opener=always, delay=0)
        f.sleep = lambda s: None
        with self.assertRaises(fetch.FetchError):
            f.get("https://example.org/b")

    def test_offline_refuses_network(self):
        f = fetch.Fetcher(self.tmp / "c", self.tmp / "m.json", offline=True)
        with self.assertRaises(fetch.FetchError):
            f.get("https://example.org/x")

    def test_user_agent_has_no_personal_details(self):
        self.assertNotIn("@", fetch.USER_AGENT)

    def test_locator_round_trip(self):
        for s in (TYGER, OBEV_TIGER, "se:john-keats_poetry#to-autumn", "poetrydb:William Blake|Tyger Tyger"):
            self.assertEqual(str(fetch.parse_locator(s)), s)
        with self.assertRaises(fetch.LocatorError):
            fetch.parse_locator("gutenberg:66619#start=x")  # no end anchor


class ExtractTests(unittest.TestCase):
    def setUp(self):
        self.f = fake_fetcher(Path(tempfile.mkdtemp()))

    def test_se(self):
        ex = extract.extract("se:john-keats_poetry#to-autumn", self.f)
        self.assertEqual(ex.title, "To Autumn")
        body = normalize.normalize(ex.text, ex.fmt)
        lines, starts = collate.verse_lines(body)
        self.assertEqual((len(lines), starts), (33, [0, 11, 22]))
        self.assertTrue(body.startswith("Season of mists and mellow fruitfulness,\n  Close bosom-friend"))

    def test_pg_anchors(self):
        ex = extract.extract(OBEV_TIGER, self.f)
        self.assertEqual(len(collate.verse_lines(normalize.normalize(ex.text, ex.fmt))[0]), 24)

    def test_pg_anchor_missing_or_ambiguous(self):
        with self.assertRaises(extract.ExtractError):
            extract.extract("gutenberg:66619#start=No%20such%20line&end=x", self.f)
        # the refrain repeats the first line: without occurrence the anchor is ambiguous
        with self.assertRaises(extract.ExtractError):
            extract.extract("gutenberg:66619#start=Tiger%2C%20tiger%2C%20burning%20bright&end=x", self.f)

    def test_pg_start_inside_the_poem_is_reported(self):
        # pipeline-limitations A1: a refrain repeats the first line, and occurrence=2 starts in
        # the last stanza; the lines above it are recorded as verse outside the span
        loc = OBEV_TIGER.replace("occurrence=1", "occurrence=2")
        ex = extract.extract(loc, self.f)
        self.assertEqual(len(ex.meta["outside"]["before"]), 20)
        self.assertEqual(ex.meta["outside"]["after"], [])
        self.assertEqual(extract.extract(OBEV_TIGER, self.f).meta["outside"], {"before": [], "after": []})
        # the extractor proposes anchors for the whole run of verse: here, the correct locator
        self.assertEqual(ex.meta["suggested_locator"], OBEV_TIGER)

    def test_repeated_end_anchor_needs_end_occurrence(self):
        # pipeline-limitations A2: the end line recurs in the poem; the first match is a refrain
        loc = ("gutenberg:66619#start=Tiger%2C%20tiger%2C%20burning%20bright"
               "&end=In%20the%20forests%20of%20the%20night%2C&occurrence=1")
        with self.assertRaises(extract.ExtractError):
            extract.extract(loc, self.f)
        ex = extract.extract(loc + "&end_occurrence=1", self.f)  # stated: accepted, and the cut is visible
        self.assertEqual(len(ex.meta["outside"]["after"]), 22)  # across the two-blank-line page break

    def test_wikisource_start_inside_the_poem_is_reported(self):
        loc = TYGER.replace("start=Tyger%20Tyger%2C", "start=Tyger%2C%20Tyger") + "&title=The%20Tyger."
        ex = extract.extract(loc.replace("&title=The%20Tyger.", ""), self.f)
        self.assertEqual(len(ex.meta["outside"]["before"]), 20)
        self.assertEqual(extract.extract(TYGER, self.f).meta["outside"], {"before": [], "after": []})

    def test_verse_like(self):
        for line in ("In the forests of the night,", "And water'd heaven with their tears:"):
            self.assertTrue(extract.verse_like(line), line)
        for line in ("THE TYGER.", "XXI", "Ben Jonson [1573?-1637]", "[Illustration: a tiger]", "12.", "Anon."):
            self.assertFalse(extract.verse_like(line), line)

    def test_wikisource_quality(self):
        ex = extract.extract(TYGER, self.f)
        self.assertEqual(ex.meta["page_qualities"], [3])
        self.assertTrue(ex.meta["scan_pages"][0].startswith("Page:Songs of Innocence"))
        body = normalize.normalize(ex.text, ex.fmt)
        self.assertIn("What the hand dare sieze the fire?", body)  # the source's own spelling

    def test_poetrydb_by_first_line_not_title(self):
        ex = extract.extract("poetrydb:William Blake|Tyger Tyger, burning bright,", self.f)
        self.assertEqual(ex.title, "The Tyger")
        with self.assertRaises(extract.ExtractError):
            extract.extract("poetrydb:William Blake|The Tyger", self.f)  # a title is not a first line


class NormalizeTests(unittest.TestCase):
    def test_quotes(self):
        t = normalize.typography
        self.assertEqual(t('"Alas!" quoth He'), "“Alas!” quoth He")
        self.assertEqual(t("water'd heaven"), "water’d heaven")
        self.assertEqual(t("'Tis the voice"), "’Tis the voice")
        self.assertEqual(t("'twas brillig"), "’twas brillig")
        self.assertEqual(t("o'er the hill"), "o’er the hill")
        self.assertEqual(t("she said 'go'"), "she said ‘go’")
        self.assertEqual(t("the lovers' vows"), "the lovers’ vows")

    def test_dashes_and_ellipses(self):
        self.assertEqual(normalize.typography("joy--impatient"), "joy—impatient")
        self.assertEqual(normalize.typography("and so . . . on"), "and so … on")

    def test_indentation_relative_to_left_edge(self):
        body = normalize.normalize("    One\n      two\n\n    Three\n", "pg-text")
        self.assertEqual(body, "One\n  two\n\nThree\n")

    def test_line_numbers_and_section_numbers_dropped(self):
        body = normalize.normalize("    I.\n    A line of verse here          10\n", "pg-text")
        self.assertEqual(body, "A line of verse here\n")

    def test_section_number_starts_a_stanza(self):
        self.assertEqual(normalize.normalize("    I\n    One\n    II\n    Two\n", "pg-text"), "One\n\nTwo\n")

    def test_plate_caption_dropped(self):
        html = ('<p>So Maggie runs,<br />Wi\' monie an eldritch skreech.</p>'
                '<figure><img src="x.png" /></figure><div><p>"<i>So Maggie runs</i>,<br />'
                '<i>Wi\' monie an eldritch skreech</i>."—Page 99.</p></div><p>Now, do thy speedy utmost!</p>')
        body = normalize.normalize(html, "ws-html")
        self.assertNotIn("Page 99", body)
        self.assertEqual(body.count("So Maggie runs"), 1)

    def test_template_markup_stripped(self):
        html = "<p>{{block center|First test line,<br />Sec__ond test line. }}</p>"
        self.assertEqual(normalize.normalize(html, "ws-html"), "First test line,\nSecond test line.\n")

    def test_signature_after_gap_dropped(self):
        html = ('<p>First test line,<br />Last test line!<span class="wst-gap __gap" '
                'style="display:inline-block; inline-size:4em"></span>F. H.</p>')
        self.assertEqual(normalize.normalize(html, "ws-html"), "First test line,\nLast test line!\n")

    def test_editorial_blocks_dropped(self):
        text = ("First test line,\n[Footnote 1: A note that runs\nover two lines [see p. 3].]\nSecond test line.\n\n"
                "[Illustration: A caption]\n\nThird test line.\n")
        self.assertEqual(normalize.normalize(text, "pg-text"),
                         "First test line,\nSecond test line.\n\nThird test line.\n")

    def test_line_note_anchors_dropped(self):
        # Child's ballads (PG #38037) anchor line notes as [L17]
        text = "First test line,[L17]\nLast test line.\n"
        self.assertEqual(normalize.normalize(text, "pg-text"), "First test line,\nLast test line.\n")

    def test_gap_between_words_is_a_space(self):
        gap = '<span class="wst-gap __gap" style="display:inline-block; inline-size:1em"></span>'
        html = f"<p>First test line,<br />Echo{gap}echo{gap}echo</p>"
        self.assertEqual(normalize.normalize(html, "ws-html"), "First test line,\nEcho echo echo\n")

    def test_drop_initial_image_joins_its_word(self):
        # the drop initial joins its word, set in small capitals; the opening word reads "For"
        html = ('<p><span><img alt="F" src="f.png" /></span>OR test words here,<br />'
                'Last test line.</p>')
        self.assertEqual(normalize.normalize(html, "ws-html"), "For test words here,\nLast test line.\n")

    def test_italic_margin_line_numbers_dropped(self):
        text = "First test line,\nLast test line?                           _70\n"
        self.assertEqual(normalize.normalize(text, "pg-text"), "First test line,\nLast test line?\n")

    def test_note_marks_dropped_from_titles(self):
        self.assertEqual(normalize.clean_title("CASABIANCA.*[1]"), "Casabianca")

    def test_spaced_quotes_close_up(self):
        # a quote set apart by spaces after words closes; one before words opens
        self.assertEqual(normalize.typography('" Keep, he said " and went'), "“Keep, he said” and went")
        self.assertEqual(normalize.typography('beside the door! "'), "beside the door!”")

    def test_edition_furniture_dropped(self):
        # Skeat's line numbers in parentheses, stanza numbers and cross-references; Jamieson's folios;
        # Pope's triplet braces; Longfellow's numbers two spaces off; Byron's lettered note anchors.
        # An editor's supplied letters or words in brackets stay.
        raw = ("  22. But though that Grekes hem of Troye shetten,\n"
               "  For with the rose colour stroof hir hewe,                  (180)\n"
               "  [32: T. 1067-1103.]\n"
               "  Rycht suth it is, a martyr was Wallace,                     Fol. 123 b\n"
               "  These sparks with awkward vanity display  }\n"
               "  What the fine gentleman wore yesterday;   }                     330\n"
               "  Meanwhile the choleric Captain strode away to the council,  100\n"
               "  The lamps shone o'er fair women and brave men;[hf]\n"
               "  And all went merry as a marriage bell;[3.B.]\n"
               "  His heart more truly knew that peal too well[hi]\n"
               "  O my swete mod[er], before all other\n"
               "  And fair Venus [goddesse] also,\n")
        self.assertEqual(normalize.normalize(raw, "pg-text").split("\n")[:11], [
            "But though that Grekes hem of Troye shetten,", "For with the rose colour stroof hir hewe,",
            "Rycht suth it is, a martyr was Wallace,", "These sparks with awkward vanity display",
            "What the fine gentleman wore yesterday;", "Meanwhile the choleric Captain strode away to the council,",
            "The lamps shone o’er fair women and brave men;", "And all went merry as a marriage bell;",
            "His heart more truly knew that peal too well", "O my swete mod[er], before all other",
            "And fair Venus [goddesse] also,"])

    def test_skeat_apparatus_and_side_notes_dropped(self):
        # Skeat's variant readings at a page's foot go, with the blank line before them, so the
        # verse joins up; his bold side-notes and lettered line numbers go; Wright's {2} goes.
        raw = ("  The holy blisful martir for to seke,\n"
               "  That hem hath holpen, whan that they were seke.\n\n"
               "    HEADING. _From_ E.   1. E. hise; _rest_ his.   8. Hl. halfe; _rest_\n"
               "    half.   9. Hl. fowles; Pt. Ln. foules; E. Hn. foweles.\n\n"
               "  A KNIGHT ther was, and that a worthy man,             =Knight.=\n"
               "  [And yaf a certeyn ferme for the graunt;                   252 b\n\n"
               "    958. Hn. Cp. Hl. trusted; Cm. trostid; E. triste.   959. Cm. preyede;\n"
               "    Hl. prayed; Hn. preyed; E. preyde.\n\n"
               "  {2}\n"
               "  It sweyed so murye.\n")
        self.assertEqual(normalize.normalize(raw, "pg-text"),
                         "The holy blisful martir for to seke,\nThat hem hath holpen, whan that they were seke.\n"
                         "A KNIGHT ther was, and that a worthy man,\n[And yaf a certeyn ferme for the graunt;\n"
                         "It sweyed so murye.\n")

    def test_footnote_anchors_and_glosses_dropped(self):
        body = normalize.normalize("    And win the key-stane[107] of the brig;^1\n      That nipt my flower sae early!\n"
                                   "     drumlie] miry.\n", "pg-text")
        self.assertEqual(body, "And win the key-stane of the brig;\n  That nipt my flower sae early!\n")

    def test_modifier_apostrophe_and_apostrophe_after_italics(self):
        self.assertEqual(normalize.typography("thoʻ my heart"), "tho’ my heart")
        self.assertEqual(normalize.typography("the tangles of _Næra_'s hair"), "the tangles of _Næra_’s hair")
        self.assertEqual(normalize.typography("she said '_go_'"), "she said ‘_go_’")

    def test_never_changes_a_letter(self):
        samples = [
            ("    'Tis --- o'er \"the\" . . . _hill_ 1066\n", "pg-text"),
            ((FIX / "pg-66619-0.txt").read_text(encoding="utf-8").split("***")[2], "pg-text"),
        ]
        for text, fmt in samples:
            out = normalize.normalize(text, fmt)
            src = normalize.word_chars(text.replace("I.\n", ""))
            self.assertEqual(normalize.word_chars(out), normalize.word_chars(normalize.render(normalize.parse(text, fmt).stanzas)))
            self.assertTrue(set(normalize.word_chars(out)) <= set(src))

    def test_emendation_needs_evidence(self):
        with self.assertRaises(normalize.EmendationError):
            normalize.apply_emendations("a b\n", [{"line": 1, "before": "a", "after": "x"}])
        out = normalize.apply_emendations("a b\n", [{"line": 1, "before": "a", "after": "x", "reason": "r", "evidence": "u"}])
        self.assertEqual(out, "x b\n")

    def test_one_line_paragraphs_are_lines(self):
        # pipeline-limitations D: a scan page with every verse line in its own <p> and stanza
        # breaks as empty paragraphs (placeholder words, not a poem)
        lines = [f"<p>line {w} of the stanza here</p>" for w in ("one", "two", "three", "four")]
        html = "".join(lines) + "<p><br /></p>" + "".join(lines) + "<p><br /></p>" + "".join(lines)
        stanzas = normalize.parse_ws_html(html).stanzas
        self.assertEqual([len(st) for st in stanzas], [4, 4, 4])
        # a page with ordinary stanza paragraphs (<br> inside) is left alone
        html = "<p>a line of verse<br />another line</p><p>third line here<br />fourth line</p>"
        self.assertEqual([len(st) for st in normalize.parse_ws_html(html).stanzas], [2, 2])

    def test_clean_title(self):
        self.assertEqual(normalize.clean_title("_489._ _The Tiger_"), "The Tiger")
        self.assertEqual(normalize.clean_title("ODE ON A GRECIAN URN."), "Ode on a Grecian Urn")
        # pipeline-limitations C3: section numbers stay in capitals; elided articles
        self.assertEqual(normalize.clean_title("III. THE DEAD"), "III. The Dead")
        self.assertEqual(normalize.clean_title("L'ALLEGRO"), "L’Allegro")
        self.assertEqual(normalize.clean_title("MORTE D'ARTHUR"), "Morte d’Arthur")

    def first_lines(self, text: str, fmt: str = "pg-text") -> list[str]:
        return [s.split("\n")[0] for s in normalize.normalize(text, fmt).strip().split("\n\n")]

    def test_opening_capitals(self):
        # drop capital and small capitals in the opening word (Herbert 1633, Dickinson 1890)
        for raw, want in [("SWeet day, so cool", "Sweet day, so cool"), ("THE grass so little", "The grass so little"),
                          ("I MUST not think of thee", "I must not think of thee"), ("A SINGLE flow'r", "A single flow’r"),
                          ("OLD Man, or Lad's-love", "Old Man, or Lad’s-love"), ("O Rose thou art sick", "O Rose thou art sick")]:
            self.assertEqual(self.first_lines(raw + "\nsecond line\n")[0], want)
        # only the poem's first line
        self.assertEqual(self.first_lines("A line\nmore\n\nTHE other\nmore\n")[1], "THE other")

    def test_stanza_numbers_only_when_they_count(self):
        self.assertEqual(self.first_lines("1 Amazing grace\nx\n\n2 Through many\ny\n\n3 The Lord\nz\n"),
                         ["Amazing grace", "Through many", "The Lord"])
        self.assertEqual(self.first_lines("i. With blackest moss\nx\n\nii. About a stone\ny\n"),
                         ["With blackest moss", "About a stone"])
        # a pronoun is not a numeral, nor are numbers that do not count up
        self.assertEqual(self.first_lines("I wander thro\nx\n\nI saw\ny\n"), ["I wander thro", "I saw"])
        self.assertEqual(self.first_lines("2 roads\nx\n\n5 men\ny\n"), ["2 roads", "5 men"])

    def test_margin_marks_and_speaker(self):
        body = normalize.normalize("A fiery Soul, which working out its way, }\n   }He is not now\n315And save his good broad-sword\n"
                                   "Have ye e'er heard\n", "pg-text")
        self.assertEqual(body.split("\n")[:3], ["A fiery Soul, which working out its way,", "He is not now",
                                                "And save his good broad-sword"])
        self.assertEqual(self.first_lines("_Ami._ Under the greenwood tree\nWho loves\n")[0], "Under the greenwood tree")

    def test_pg_footnotes_glosses_and_apparatus(self):
        text = ("Ah! Judie Twitchet![A] though dead,\nline two\n\n[A] A note about\nher life.\n\n"
                " _23._ makeles] matchless. ches] chose.\n\n"
                "Anon they kiste, and riden forth hir weye.            [T. 12902.\n\n"
                "  3743, 4. E. weel, deel; Ln. wele, dele; _rest_ wel, del.\n\nThe last line\n")
        self.assertEqual(normalize.normalize(text, "pg-text"),
                         "Ah! Judie Twitchet! though dead,\nline two\n\nAnon they kiste, and riden forth hir weye.\nThe last line\n")
        self.assertEqual(normalize.normalize("So hath your beautè\nPitee\n\n   II. _Rejection._\n\nSin I fro Love\nx\n", "pg-text"),
                         "So hath your beautè\nPitee\n\nSin I fro Love\nx\n")


class CollateTests(unittest.TestCase):
    """Regression tests for the findings of research §1.7, plus planted changes."""

    POEM = "Tyger Tyger, burning bright,\nIn the forests of the night;\n\nAnd water'd heaven with their tears:\nWhat dread hand? & what dread feet?\n"

    def test_punctuation_and_capitals_are_accidental(self):
        w = "Tyger! tyger burning bright\nIn the Forests of the Night,\n\nAnd water'd heaven with their tears.\nWhat dread hand, & what dread feet!\n"
        c = collate.collate(self.POEM, w)
        self.assertEqual(c.substantive, [])
        self.assertEqual(c.accidental, 4)

    def test_ampersand_elision_dash_and_quotes_are_accidental(self):
        w = "Tyger Tyger, burning bright,\nIn the forests of the night;\n\nAnd watered heaven with their tears:\nWhat dread hand?—and what “dread” feet?\n"
        self.assertEqual(collate.collate(self.POEM, w).substantive, [])

    def test_planted_word_change_is_substantive(self):
        w = self.POEM.replace("forests", "forest")
        c = collate.collate(self.POEM, w)
        self.assertEqual(len(c.substantive), 1)
        self.assertEqual((c.substantive[0].copy_line, c.substantive[0].copy_words, c.substantive[0].witness_words),
                         (2, "forests", "forest"))

    def test_missing_line_is_substantive(self):
        w = "\n".join(l for l in self.POEM.split("\n") if "forests" not in l)
        self.assertEqual(len(collate.collate(self.POEM, w).substantive), 1)

    def test_stanza_spacing_is_accidental(self):
        c = collate.collate(self.POEM, self.POEM.replace("\n\n", "\n"))
        self.assertEqual(c.substantive, [])
        self.assertTrue(c.stanza_breaks_differ)

    def test_attribution_and_trailer_lines_are_not_verse(self):
        for tail in ("Unknown", "Edna St. Vincent Millay [1892-", "Published 1845."):
            self.assertEqual(collate.collate(self.POEM, self.POEM + tail + "\n").substantive, [], tail)

    def test_hyphenation_is_accidental(self):
        self.assertEqual(collate.collate("Close bosom-friend of the sun\n", "Close bosom friend of the sun\n").substantive, [])


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.f = fake_fetcher(self.tmp)
        self.patches = [
            mock.patch.object(importer, "ANTHOLOGY", self.tmp / "anthology"),
            mock.patch.object(importer, "EXCERPTS", self.tmp / "sources" / "excerpts"),
            mock.patch.object(importer, "REPO", self.tmp),
        ]
        for p in self.patches:
            p.start()
        self.editions = {
            "ws:Songs of Innocence and of Experience, copy Z, 1826 (Library of Congress).pdf":
                {"edition": "Songs (1826)", "edition_year": 1826, "family": "ws:blake"},
            "pg:66619": {"edition": "OBEV", "family": "pg:66619"},
        }

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def run_import(self, witnesses):
        return importer.import_poem(TYGER, "william-blake", self.f, witnesses=witnesses, slug="the-tyger",
                                    editions=self.editions)

    def test_import_is_byte_identical_and_levels(self):
        paths = self.run_import(["gutenberg:66619", "poetrydb:William Blake|Tyger Tyger, burning bright,"])
        first = {p: p.read_bytes() for p in self.tmp.rglob("*") if p.is_file() and "cache" not in p.parts}
        self.run_import(["gutenberg:66619", "poetrydb:William Blake|Tyger Tyger, burning bright,"])
        second = {p: p.read_bytes() for p in self.tmp.rglob("*") if p.is_file() and "cache" not in p.parts}
        first.pop(self.tmp / "manifest.json", None), second.pop(self.tmp / "manifest.json", None)
        self.assertEqual(first, second)
        prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
        self.assertEqual(prov["level"], 2)
        self.assertEqual(prov["witnesses"][0]["locator"], OBEV_TIGER)
        self.assertFalse(prov["witnesses"][1]["independent"])  # PoetryDB never counts
        body, derived = importer.rederive(paths.poem)
        self.assertEqual(body, derived)

    def test_span_that_cuts_the_poem_is_refused(self):
        cut = TYGER.replace("start=Tyger%20Tyger%2C", "start=Tyger%2C%20Tyger")
        with self.assertRaises(importer.ImportError_):
            importer.import_poem(cut, "william-blake", self.f, slug="the-tyger", editions=self.editions)
        paths = importer.import_poem(cut, "william-blake", self.f, slug="the-tyger", editions=self.editions,
                                     extra_meta={"excerpt_of": "The Tyger"})
        prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
        self.assertEqual(prov["copy_text"]["outside_span"], {"before": 20, "after": 0})

    def test_cut_witness_does_not_agree(self):
        # pipeline-limitations A3: a witness cut by its own anchors cannot confirm the copy-text
        cut = OBEV_TIGER.replace("occurrence=1", "occurrence=2")
        paths = self.run_import([cut])
        prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
        self.assertEqual(prov["witnesses"][0]["span_cut"], {"before": 20})
        self.assertFalse(prov["witnesses"][0]["agrees"])
        self.assertEqual(prov["level"], 1)

    def test_same_family_witness_does_not_give_level_2(self):
        self.editions["pg:66619"]["family"] = "ws:blake"
        paths = self.run_import(["gutenberg:66619"])
        self.assertEqual(json.loads(paths.provenance.read_text(encoding="utf-8"))["level"], 1)


if __name__ == "__main__":
    unittest.main()
