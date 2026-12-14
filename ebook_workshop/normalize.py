"""Deterministic normalization of raw excerpts into the project's poem-text format.

The published text of every poem is exactly ``normalize(excerpt)`` with its listed emendations
applied (expansion plan §3.3). Normalization may only:

- remove source markup and turn italics into ``_text_``;
- convert straight quotes to curly ones, ``--`` to an em dash and spaced periods to an ellipsis;
- turn the source's indentation into indent units (one unit = one leading space in the poem
  file, rendered as 0.5em) relative to the poem's left edge;
- drop line numbers and page furniture.

It never changes a letter or digit: :func:`word_chars` of the input and output are equal, and
the tests check this for every poem.

Excerpt formats:

``pg-text``       plain text from a Project Gutenberg file (``_italics_``, space indentation)
``ws-text``       not used; Wikisource excerpts are HTML (``ws-html``)
``ws-html``       a fragment of Wikisource's rendered HTML
``se-xml``        one ``<article>`` (or ``<section>``) from a Standard Ebooks XHTML file
``poetrydb-json`` a PoetryDB record (witness only)
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

VERSION = "3"

XHTML_NS = "http://www.w3.org/1999/xhtml"
EPUB_NS = "http://www.idpf.org/2007/ops"

# Words that begin with an elided letter; a leading straight apostrophe before them is an
# apostrophe (’), not an opening quotation mark (‘).
ELISIONS = {
    "tis", "twas", "twere", "twill", "twould", "twixt", "tween", "em", "gainst", "neath", "mid",
    "midst", "mongst", "scape", "til", "cause", "bout", "pon", "nough",
}


@dataclass
class VLine:
    text: str
    indent: int = 0  # in units of 0.5em


@dataclass
class Parsed:
    """A poem as stanzas of lines, before typography."""

    stanzas: list[list[VLine]] = field(default_factory=list)
    meta: dict = field(default_factory=dict)  # e.g. page qualities found in a Wikisource excerpt


def word_chars(text: str) -> str:
    """The letters and digits of a text, in order. Normalization must preserve this exactly."""
    # ʻ ʼ are modifier letters to Unicode but apostrophes in these texts (typography maps them to ')
    return "".join(c for c in unicodedata.normalize("NFC", text) if c.isalnum() and c not in "ʻʼ")


# ---------------------------------------------------------------- typography

_DQ_OPEN_AFTER = set(" \t([{—–-‘\n") | {""}
_LETTER = re.compile(r"\w", re.UNICODE)


def _curl_line(s: str) -> str:
    out: list[str] = []
    n = len(s)
    open_dq = 0  # double quotes opened and not yet closed
    for i, c in enumerate(s):
        prev = s[i - 1] if i else ""
        nxt = s[i + 1] if i + 1 < n else ""
        if c == '"':
            before = s[:i].rstrip()
            if (prev == " " and nxt in (" ", "\n", "") and before and before[-1] not in "([{—–-‘“"
                    and (open_dq > 0 or nxt != " ")):
                # a quote set apart by spaces after words, as some editions print it
                # ("pomp! " cries she): it closes at a line's end, or when a quotation is open;
                # otherwise it opens (we read that " he held …)
                q = "”"
            elif prev == " " and nxt == " " and open_dq == 0:
                q = "“"
            else:
                q = "“" if prev in _DQ_OPEN_AFTER or prev == "“" else "”"
            open_dq = open_dq + 1 if q == "“" else max(0, open_dq - 1)
            out.append(q)
        elif c == "'":
            if prev and (prev.isalnum()) and nxt and nxt.isalnum():
                out.append("’")  # inside a word: o'er, e'en, water'd
            elif prev == "_" and i > 1 and s[i - 2].isalnum():
                out.append("’")  # after closing italics: _Næra_'s
            elif prev and not prev.isspace() and prev not in "([{—“‘_":
                out.append("’")  # after a word or closing punctuation: closing quote or elision
            else:
                word = re.match(r"[A-Za-z]+", s[i + 1:])
                if word and word.group().lower() in ELISIONS:
                    out.append("’")
                elif nxt.isdigit():
                    out.append("’")  # '45
                else:
                    out.append("‘")
        else:
            out.append(c)
    return "".join(out)


def typography(text: str) -> str:
    text = re.sub(r"[⁠﻿​]", "", text)  # invisible formatting characters
    text = re.sub(r"[ʻʼ]", "'", text)  # modifier-letter apostrophes typed for an apostrophe: thoʻ
    text = text.replace("--", "—")
    text = re.sub(r"\.(?: \.){2,}", "…", text)
    text = re.sub(r"\.\.\.", "…", text)
    text = _curl_line(text)
    # quotation marks set apart by a space close up to their words: “ Keep … pomp! ” → “Keep … pomp!”
    text = re.sub(r"(?m)(^|[\s(\[—])“ +(?=\w)", r"\1“", text)
    return re.sub(r"(?<=[\w.,;:!?…’])[ \t]+”", "”", text)


# ---------------------------------------------------------------- formats

_LINE_NUMBER = re.compile(r"\s{4,}[_(]?\d{1,4}[_)]?(?: ?[a-d])?\s*$")  # margin numbers: "   _70", "   (180)", "   252 b"
_LINE_NUMBER_NEAR = re.compile(r"(?<=\S)\s{2,3}(\d{1,4})\s*$")  # "council,  100": only a multiple of five
_FOLIO = re.compile(r"\s{4,}Fol\.\s*\d+\s*[ab]?\s*$")  # Jamieson's manuscript folios: "   Fol. 123 b"
_TRIPLET_BRACE = re.compile(r"\s+\}\s*$")  # the brace that marks a triplet (Pope): "display  }"
_STANZA_NUMBER = re.compile(r"^(\s*)\d{1,4}\.\s+(?=[^\d\s])")  # Skeat's Troilus: "22. But though ..."
_PG_CROSSREF = re.compile(r"^\s*\[\d+:\s*T\.\s*[\d\-–]+\.?\]\s*$")  # Skeat's "[32: T. 1067-1103.]"
_PG_PAGE = re.compile(r"^\s*(?:\{?\[?(?:Pg|Page|p\.)\s*\d+\]?\}?|\{\d{1,4}\})\s*$", re.I)  # also Wright's "{2}"
# Skeat's apparatus of manuscript readings, set as a block at each page's foot:
# "HEADING. _From_ E.   1. E. hise; _rest_ his.   8. Hl. halfe; ..."
_SIGLUM = re.compile(r"(?<!\w)(?:E|Hn|Hl|Cm|Cp|Pt|Ln)\.(?=\s)")
# a block opens with a line number (or HEADING.) and a siglum: "958. Hn. Cp. Hl. trusted; ..."
_APPARATUS_START = re.compile(r"^\s*(?:\d{1,4}[.:]|HEADING[.;])\s+(?:_[^_\n]+_\s+)?(?:E|Hn|Hl|Cm|Cp|Pt|Ln)\.\s")
_SIDENOTE_END = re.compile(r"\s{4,}=[^=\n]{1,40}=\s*$")  # Skeat's bold side-notes: "   =Knight.="


def _drop_apparatus(text: str) -> str:
    """Remove Skeat's variant-reading blocks with the blank line before them, so the verse on either
    side of a page's foot joins up again."""
    blocks = re.split(r"(\n[ \t]*\n)", text)
    out, skip_sep = [], False
    for blk in blocks:
        if skip_sep and not blk.strip():
            out.append("\n")  # the blank line after it: keep only the line break
            skip_sep = False
            continue
        skip_sep = False
        cont = (_SIGLUM.search(blk) and re.search(r"\b\d{3,5}(?:, \d{1,2})?[.,:]\s", blk)
                and re.search(r"\w\]\s|_rest[_ ]|_om\.|_All_|_only\._|Tyrwhitt", blk)
                and blk.strip().count("\n") < 6)  # "a] E. Pt. the. 4079. E. o; _rest om._ \u2026"
        if (_APPARATUS_START.match(blk.lstrip("\n")) and _SIGLUM.search(blk)) or cont:
            if out and not out[-1].strip():
                out.pop()  # the blank line before it
            skip_sep = True
            continue
        out.append(blk)
    return "".join(out)
# one gloss or several on a line: "drumlie] miry." and OBEV's "_23._ makeles] matchless. ches] chose."
_PG_GLOSS = re.compile(r"^\s*(?:_\d{1,4}\._\s+)?[^\s\[\]][^\[\]]{0,40}\] \S[^\[]*$")
# a footnote body set as its own paragraph: "[A] \u201cThe North American Indians bury their dead\u2026"
_PG_FOOTNOTE_BODY = re.compile(r"^\s*\[(?:[A-Z]|\d{1,3})\]\s+\S")
# Skeat's right-margin reference to Tyrwhitt's numbering: "\u2026hir weye.        [T. 12902." / "[T. _om._"
_TYRWHITT = re.compile(r"\s{2,}\[T\.\s*(?:_om\._|\d[\d\-\u2013]*\.?)\]?\s*$")
# footnote anchors: key-stane[107], brig;^1, and Coleridge/Prothero's Byron: men;[hf], bell;[3.B.], and
# well[hi] at a line's end (an editor's supplied letters, mod[er], stand inside the line)
_PG_NOTE_MARK = re.compile(r"\[[A-Z]?\d{1,4}\]|(?<=\S)\[[A-Z]\](?=[\s,.;:!?\u2019\u201d)]|$)|\^\d{1,3}(?!\d)|(?<=[^\w\s])\[[a-z]{1,3}\]|(?<=\w)\[[a-z]{2,3}\](?=\s*$)|\[\d{1,2}\.[A-Z]\.\]")


_PG_EDITORIAL = re.compile(r"\[(?:Footnote|Illustration|Sidenote|Transcriber['’]s Note)\b", re.I)


def _drop_editorial_blocks(text: str) -> str:
    """Remove PG's bracketed editorial blocks ([Footnote 1: ...], [Illustration: ...], [Sidenote: ...]),
    which may run over several lines and hold brackets of their own. A block that stood on lines of
    its own leaves no blank line behind, so a stanza is not split where a note sat inside it."""
    out, i = [], 0
    while (m := _PG_EDITORIAL.search(text, i)):
        depth, j = 0, m.start()
        while j < len(text):
            depth += {"[": 1, "]": -1}.get(text[j], 0)
            j += 1
            if depth == 0:
                break
        before = text[i:m.start()]
        if before.endswith("\n") or not before.strip(" "):
            # the block began a line: drop its own line ending too
            if text[j:j + 1] == "\n":
                j += 1
            before = before.rstrip(" ")
        out.append(before)
        i = j
    out.append(text[i:])
    return "".join(out)


def _drop_footnote_bodies(text: str) -> str:
    """A paragraph that opens with a footnote key ("[A] ...", "[12] ...") is the note's text, not verse."""
    blocks = re.split(r"(\n[ \t]*\n)", text)
    out, skip_sep = [], False
    for blk in blocks:
        if skip_sep and not blk.strip():
            skip_sep = False
            continue
        skip_sep = False
        if _PG_FOOTNOTE_BODY.match(blk.lstrip("\n")):
            skip_sep = True
            continue
        out.append(blk)
    return "".join(out)


def parse_pg_text(excerpt: str) -> Parsed:
    stanzas: list[list[VLine]] = []
    cur: list[VLine] = []
    raw_lines = []
    excerpt = _drop_apparatus(_drop_editorial_blocks(excerpt.replace("\r\n", "\n")))
    excerpt = _drop_footnote_bodies(excerpt)
    for raw in excerpt.split("\n"):
        raw = raw.expandtabs(8).rstrip()
        if _PG_PAGE.match(raw) or _PG_GLOSS.match(raw) or _PG_CROSSREF.match(raw):
            continue  # page furniture; a footnote gloss (OBEV: "drumlie] miry."); a cross-reference
        raw = _LINE_NUMBER.sub("", _FOLIO.sub("", _SIDENOTE_END.sub("", _TYRWHITT.sub("", raw))))
        raw = _LINE_NUMBER_NEAR.sub(lambda m: "" if int(m.group(1)) % 5 == 0 else m.group(0), raw)
        raw = _STANZA_NUMBER.sub(r"\1", _TRIPLET_BRACE.sub("", raw))
        raw = _PG_NOTE_MARK.sub("", raw).rstrip()
        raw_lines.append(raw)
    nonblank = [l for l in raw_lines if l.strip()]
    base = min((len(l) - len(l.lstrip(" ")) for l in nonblank), default=0)
    for raw in raw_lines:
        if not raw.strip():
            if cur:
                stanzas.append(cur)
                cur = []
            continue
        ind = len(raw) - len(raw.lstrip(" ")) - base
        cur.append(VLine(" ".join(raw.split()), ind))
    if cur:
        stanzas.append(cur)
    return Parsed(stanzas)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _epub_type(el: ET.Element) -> str:
    return el.get(f"{{{EPUB_NS}}}type", "")


def parse_se_xml(excerpt: str) -> Parsed:
    root = ET.fromstring(
        f'<root xmlns="{XHTML_NS}" xmlns:epub="{EPUB_NS}">{excerpt}</root>'
    )
    stanzas: list[list[VLine]] = []

    def text_of(el: ET.Element, top: bool = True) -> str:
        parts = []
        if el.text:
            parts.append(el.text)
        for ch in el:
            tag = _local(ch.tag)
            et = _epub_type(ch)
            if "noteref" in et:
                pass  # footnote reference: page furniture
            elif tag in ("i", "em"):
                inner = text_of(ch, False)
                parts.append(f"_{inner}_" if inner.strip() else inner)
            elif tag == "br":
                parts.append("\n")
            else:
                parts.append(text_of(ch, False))
            if ch.tail:
                parts.append(ch.tail)
        return "".join(parts)

    def walk(el: ET.Element) -> None:
        for ch in el:
            tag = _local(ch.tag)
            et = _epub_type(ch)
            if tag in ("header", "hgroup", "h1", "h2", "h3", "h4", "h5", "h6") or "title" in et.split():
                continue
            if tag in ("footer",) or "z3998:signature" in et or "bridgehead" in et:
                continue
            if tag == "p":
                lines: list[VLine] = []
                spans = [c for c in ch if _local(c.tag) == "span"]
                if spans:
                    for sp in spans:
                        cls = sp.get("class", "")
                        m = re.search(r"\bi(\d+)\b", cls)
                        text = " ".join(text_of(sp).split())
                        if text:
                            lines.append(VLine(text, 2 * int(m.group(1)) if m else 0))
                else:
                    for part in text_of(ch).split("\n"):
                        if part.strip():
                            lines.append(VLine(" ".join(part.split()), 0))
                if lines:
                    stanzas.append(lines)
            else:
                walk(ch)

    articles = list(root)
    walk(root if len(articles) != 1 else articles[0])
    return Parsed(stanzas)


_SKIP_CLASSES = (
    "pagenum", "ws-noexport", "wst-header", "licenseContainer", "mw-references-wrap",
    "reference", "mw-editsection", "noprint", "wst-sidenote", "ws-sidenote", "printfooter",
    "wst-pline",  # {{pline}}: the printed line number in the margin
)
_BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "dd", "dt", "blockquote",
          "center", "tr", "table", "ul", "ol", "dl", "section", "pre"}
_VOID = {"br", "img", "hr", "meta", "link", "input", "wbr", "col", "source"}


class _WSParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stanzas: list[list[VLine]] = []
        self.cur: list[VLine] = []
        self.buf = ""
        self.pending_indent = 0.0
        self.skip_depth = 0
        self.stack: list[tuple[str, bool]] = []
        self.qualities: list[int] = []
        self.pages: list[str] = []
        self.blank_run = 0
        self.initial = ""

    # line and stanza management
    def end_line(self, hard_break: bool) -> None:
        text = self.buf
        if text.strip():
            leading = text[: len(text) - len(text.lstrip("     "))]
            # ordinary spaces collapse in HTML; only non-breaking and fixed-width spaces indent
            lead = sum({" ": 2, " ": 1}.get(c, 1) for c in leading if c != " ")
            indent = round(self.pending_indent * 2) + lead
            self.cur.append(VLine(" ".join(text.replace(" ", " ").split()), indent))
            self.blank_run = 0
        elif hard_break:
            self.blank_run += 1
            if self.blank_run >= 1 and self.cur:
                self.end_stanza()
        self.buf = ""
        self.pending_indent = 0.0

    def end_stanza(self) -> None:
        if self.buf.strip():
            self.end_line(False)
        if self.cur:
            self.stanzas.append(self.cur)
            self.cur = []
        self.buf = ""
        self.pending_indent = 0.0

    @staticmethod
    def _em(style: str) -> float:
        total = 0.0
        for prop in ("margin-left", "padding-left", "margin-inline-start", "inline-size", "width"):
            m = re.search(prop + r"\s*:\s*([\d.]+)\s*em", style)
            if m:
                total += float(m.group(1))
        return total

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "data-page-quality" in a:
            try:
                self.qualities.append(int(a["data-page-quality"]))
            except ValueError:
                pass
            if a.get("data-page-name"):
                self.pages.append(a["data-page-name"])
        cls = a.get("class") or ""
        skip = (
            tag in ("style", "script", "figure", "sup", "noscript")
            or any(c in cls for c in _SKIP_CLASSES)
            or a.get("id") in ("headertemplate", "toc")
            or "display:none" in (a.get("style") or "").replace(" ", "")
        )
        if tag == "img" and re.fullmatch(r"[A-Z]", a.get("alt") or ""):
            # a drop initial set as an image (in a skipped figure): its alt text is the letter, and it
            # begins the next word ("F" + "OR three years")
            self.initial = a["alt"]
        if tag in _VOID:
            if tag == "br" and not self.skip_depth:
                self.end_line(True)
            return
        if self.skip_depth or skip:
            self.skip_depth += 1
            self.stack.append((tag, True))
            return
        self.stack.append((tag, False))
        if tag in _BLOCK:
            self.end_stanza()
        if tag in ("i", "em"):
            self.buf += "_"
        if tag == "span" and not self.buf.strip():
            self.pending_indent += self._em(a.get("style") or "")
        elif tag == "span" and "wst-gap" in cls and re.search(r"\w\W*$", self.buf):
            # {{gap}} inside a line separates words ("Shantih   shantih   shantih")
            self.buf += " "

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in _VOID:
            return
        # pop to the matching tag (tolerate unbalanced fragments)
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                _, skipped = self.stack[i]
                del self.stack[i:]
                break
        else:
            return
        if skipped:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if tag in ("i", "em"):
            if self.buf.endswith("_"):
                self.buf = self.buf[:-1]  # empty italics
            else:
                # move trailing spaces outside the closing marker
                stripped = self.buf.rstrip(" ")
                self.buf = stripped + "_" + self.buf[len(stripped):]
        if tag in _BLOCK:
            self.end_stanza()

    def handle_data(self, data):
        if self.skip_depth:
            return
        data = data.replace("\n", " ").replace("​", "")
        if self.initial and data.strip():
            stripped = data.lstrip()
            data = data[: len(data) - len(stripped)] + self.initial + stripped
            self.initial = ""
        self.buf += data

    def close(self):
        super().close()
        self.end_stanza()


_WS_EMPTY_P = re.compile(r"<p\b[^>]*>\s*(?:<br\s*/?>\s*)+</p>")
_WS_P = re.compile(r"<p\b[^>]*>(.*?)</p>", re.S)


def _ws_line_paragraphs(excerpt: str) -> str:
    """Some scan pages set each verse line as its own <p> and mark a stanza break with an empty
    <p><br /></p> (The Hunting of the Snark, 1876). Where a page does that throughout (empty
    paragraphs present, and nearly every other paragraph a single line), a one-line paragraph is a
    line and only the empty paragraph is a stanza break. Other pages are left as they are."""
    paras = [m.group(1) for m in _WS_P.finditer(excerpt)]
    empty = len(_WS_EMPTY_P.findall(excerpt))
    full = [x for x in paras if re.sub(r"<[^>]+>|\s", "", x)]
    single = [x for x in full if not re.search(r"<br\b", x)]
    if not empty or len(full) < 8 or len(single) < 0.9 * len(full) or len(full) < 2 * empty:
        return excerpt
    excerpt = _WS_EMPTY_P.sub("<br /><br />", excerpt)
    return _WS_P.sub(lambda m: m.group(1) + ("<br />" if re.sub(r"<[^>]+>|\s", "", m.group(1)) else ""), excerpt)


def parse_ws_html(excerpt: str) -> Parsed:
    excerpt = _ws_line_paragraphs(excerpt)
    # a signature set off by a gap at the end of the last line ("…faithful heart!{{gap}}F. H.") is not verse
    excerpt = re.sub(r'<span class="wst-gap[^"]*"[^>]*></span>\s*(?:[A-Z]\.\s*){1,3}(?=\s*(?:<|$))', "", excerpt)
    p = _WSParser()
    p.feed(excerpt)
    p.close()
    stanzas = []
    for st in p.stanzas:
        lines = []
        for l in st:
            # a template split across two scan pages is left unrendered when they are joined:
            # "{{block center|Not like the brazen giant…" … "}}" is markup, not verse
            t = re.sub(r"^\{\{[A-Za-z][\w -]*\|", "", l.text)
            t = re.sub(r"\s*\}\}$", "", t)
            t = re.sub(r"(?<=\w)__(?=\w)", "", t)  # adjacent italic runs
            t = re.sub(r"(^|\s)_\s+", r"\1_", t)  # opening marker before a space
            lines.append(VLine(t.strip(), l.indent))
        stanzas.append([l for l in lines if l.text])
    # An illustration plate's caption quotes the poem and points back to its page
    # ("…and hollow."—Page 99.): it is not part of the text.
    stanzas = [s for s in stanzas if s and not re.search(r"[—–-]\s*Page\s+\d+\.?$", s[-1].text)]
    base = min((l.indent for s in stanzas for l in s), default=0)
    for s in stanzas:
        for l in s:
            l.indent -= base
    return Parsed(stanzas, {"qualities": p.qualities, "pages": p.pages})


def parse_poetrydb(excerpt: str) -> Parsed:
    rec = json.loads(excerpt)
    stanzas: list[list[VLine]] = []
    cur: list[VLine] = []
    for raw in rec["lines"]:
        if not raw.strip():
            if cur:
                stanzas.append(cur)
                cur = []
            continue
        cur.append(VLine(" ".join(raw.split()), len(raw) - len(raw.lstrip(" "))))
    if cur:
        stanzas.append(cur)
    return Parsed(stanzas)


PARSERS = {
    "pg-text": parse_pg_text,
    "se-xml": parse_se_xml,
    "ws-html": parse_ws_html,
    "poetrydb-json": parse_poetrydb,
}


def parse(excerpt: str, fmt: str) -> Parsed:
    if fmt == "lic-xml":
        from .lic import parse_lic_xml  # lic imports this module

        return _structure(parse_lic_xml(excerpt))
    try:
        parser = PARSERS[fmt]
    except KeyError:
        raise ValueError(f"unknown excerpt format {fmt!r}") from None
    return _structure(parser(excerpt))


def _structure(p: Parsed) -> Parsed:
    """What is verse and what is the page's apparatus (section and stanza numbers, margin marks,
    a speaker's label), and how an opening word set in capitals reads: decided here, before
    typography, which never changes a letter."""
    p = _drop_section_numbers(p)
    p.stanzas = _first_line_caps(_stanza_numerals(_margin_marks(p.stanzas)))
    return p


_SECTION_NUMBER = re.compile(r"^_?(?:[IVXLC]+|\d{1,3})\.?_?(?:\s+_[A-Z][^_]{0,30}_\.?)?$")


def _drop_section_numbers(p: Parsed) -> Parsed:
    """Section numbers on a line of their own ("II.", "3") are headings, not verse; a section
    begins a new stanza even where the source has no blank line before its number."""
    st: list[list[VLine]] = []
    for s in p.stanzas:
        cur: list[VLine] = []
        for l in s:
            if _SECTION_NUMBER.match(l.text):
                st.append(cur)
                cur = []
            else:
                cur.append(l)
        st.append(cur)
    p.stanzas = [s for s in st if s]
    return p


def render(stanzas: list[list[VLine]]) -> str:
    return "\n\n".join("\n".join(" " * l.indent + l.text for l in s) for s in stanzas) + "\n"


def normalize(excerpt: str, fmt: str) -> str:
    """Raw excerpt -> poem body text (without front matter)."""
    parsed = parse(excerpt, fmt)
    stanzas = [[VLine(typography(l.text), l.indent) for l in s] for s in parsed.stanzas]
    return render(stanzas)


# A brace that marks a triplet, left at a line's end or start: "way, }", "   }He is not now".
_BRACE_END = re.compile(r"\s*\}\s*$")
_BRACE_START = re.compile(r"^\}\s*")
# A margin line number run into the line it numbers ("315And save", "20Walk upon"): a multiple of five.
_GLUED_NUMBER = re.compile(r"^(\d{1,4})(?=[A-Z\u201c\u2018(])")


def _margin_marks(stanzas: list[list[VLine]]) -> list[list[VLine]]:
    for s in stanzas:
        for l in s:
            t = _BRACE_END.sub("", l.text)
            if _BRACE_START.match(t):
                t, l.indent = _BRACE_START.sub("", t), 0  # the indent placed the brace, not the line
            m = _GLUED_NUMBER.match(t)
            if m and int(m.group(1)) % 5 == 0:
                t = t[m.end():]
            l.text = t
    return [s for s in stanzas if any(l.text for l in s)]


_NUMERAL_HEAD = re.compile(r"^(\d{1,3}|[ivxl]{1,6}|[IVXL]{1,6})(\.?)\s+(?=\S)")
_ROMAN_VALUES = {"i": 1, "v": 5, "x": 10, "l": 50}


def _numeral_value(s: str) -> int | None:
    if s.isdigit():
        return int(s)
    s = s.lower()
    total = 0
    for a, b in zip(s, s[1:] + " "):
        v = _ROMAN_VALUES[a]
        total += -v if _ROMAN_VALUES.get(b, 0) > v else v
    return total


def _stanza_numerals(stanzas: list[list[VLine]]) -> list[list[VLine]]:
    """Stanza numbers printed at the head of each stanza's first line ("1 Happy the man",
    "i. With blackest moss", "2 Amazing grace") are numbering, not verse. Only a run that counts
    up by one from stanza to stanza, over most of the poem's stanzas, is taken for numbering."""
    if len(stanzas) < 2:
        return stanzas
    heads = [_NUMERAL_HEAD.match(s[0].text) for s in stanzas]
    vals = [(i, _numeral_value(m.group(1))) for i, m in enumerate(heads) if m]
    if len(vals) < 2 or len(vals) < 0.6 * len(stanzas):
        return stanzas
    if any(b[1] != a[1] + 1 for a, b in zip(vals, vals[1:])):
        return stanzas
    if all(not heads[i].group(2) for i, _ in vals) and any(not heads[i].group(1).isdigit() for i, _ in vals):
        return stanzas  # roman without a full stop: "I wander", "I saw": not numbers
    for i, _ in vals:
        stanzas[i][0].text = stanzas[i][0].text[heads[i].end():]
    return stanzas


# A first word set in capitals or small capitals, with or without a drop capital: "SWeet day",
# "UPON the Forest-side", "RAZORS pain you;", "A SINGLE flow\u2019r". The source prints the opening
# word that way as typography; the word itself is capitalised only at its first letter.
_DROP_CAP = re.compile(r"^(\W*)([A-Z])([A-Z]+)(?=[a-z])")
_CAPS_WORD = re.compile(r"^(\W*)([A-Z])([A-Z\u2019'\-]+)(?=[,;:.!?\u2019\u201d'\x22]*\s+(?:[a-z(\u2018\u201c'\x22]|[A-Z][a-z]))")
# a speaker's name set before a song taken from a play: "_Ami._ Under the greenwood tree", "[_Clo_.] O mistress"
_SPEAKER = re.compile(r"^(?:\[_[A-Z][a-z]{1,8}_\.\]|_[A-Z][a-z]{1,8}\._)\s+(?=\S)")
_CAPS_SECOND = re.compile(r"^(\W*[AI]\s+)([A-Z])([A-Z\u2019'\-]+)(?=[,;:.!?\u2019\u201d]*\s+[a-z(\u2018\u201c])")


def _first_line_caps(stanzas: list[list[VLine]]) -> list[list[VLine]]:
    if not stanzas or not stanzas[0]:
        return stanzas
    l = stanzas[0][0]
    l.text = opening_caps(_SPEAKER.sub("", l.text))
    return stanzas


def opening_caps(t: str) -> str:
    """An opening word set in capitals or with a drop capital ("SWeet", "THE grass", "I MUST"),
    read in sentence case. The essays book applies it to a work's first paragraph."""
    t = _DROP_CAP.sub(lambda m: m.group(1) + m.group(2) + m.group(3).lower(), t)
    t = _CAPS_WORD.sub(lambda m: m.group(1) + m.group(2) + m.group(3).lower(), t)
    return _CAPS_SECOND.sub(lambda m: m.group(1) + m.group(2).lower() + m.group(3).lower(), t)


# ---------------------------------------------------------------- emendations


class EmendationError(ValueError):
    pass


def word_occurrences(line: str, words: str) -> list[tuple[int, int]]:
    """Spans of `words` in `line` as whole words: "he" is not found inside "her" or "the"."""
    pat = re.escape(words)
    if words[:1].isalnum():
        pat = r"(?<!\w)" + pat
    if words[-1:].isalnum():
        pat += r"(?!\w)"
    return [m.span() for m in re.finditer(pat, line)]


def apply_emendations(body: str, emendations: list[dict]) -> str:
    """Apply listed changes. Each: line (1-based, counting verse lines only), before, after."""
    lines = body.split("\n")
    verse_idx = [i for i, l in enumerate(lines) if l.strip()]
    for em in emendations:
        n = int(em["line"])
        if not 1 <= n <= len(verse_idx):
            raise EmendationError(f"emendation line {n} out of range")
        i = verse_idx[n - 1]
        found = word_occurrences(lines[i], em["before"])
        if len(found) != 1:
            raise EmendationError(f"line {n}: {em['before']!r} must occur exactly once in {lines[i]!r}")
        if not em.get("reason") or not em.get("evidence"):
            raise EmendationError(f"line {n}: an emendation needs a reason and evidence")
        a, b = found[0]
        lines[i] = lines[i][:a] + em["after"] + lines[i][b:]
    return "\n".join(lines)


# ---------------------------------------------------------------- titles

_SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "nor", "o", "of",
          "on", "or", "the", "to", "upon", "with", "o'er", "’er"}
_ROMAN = re.compile(r"^(?=[MDCLXVI])M*(C[MD]|D?C{0,3})(X[CL]|L?X{0,3})(I[XV]|V?I{0,3})\.?$")


def clean_title(raw: str) -> str:
    """Turn a source heading into a title: drop markup and numbering, fix all-caps headings."""
    t = raw.replace("_", " ").strip()
    t = re.sub(r"^\d+\.\s*", "", t)  # "1. Cuckoo Song" (anthology numbering)
    t = re.sub(r"\[\d+(?::\d+)?\]", "", t)  # note references: "LOVE[330:1]", "THE SCHOLAR-GIPSY[16]"
    t = re.sub(r"[*†‡]+", "", t)  # note marks: "CASABIANCA.*"
    t = " ".join(t.split()).rstrip(".,;:").strip()
    if t.isupper() and not _ROMAN.match(t):
        words = t.split(" ")
        out = []
        for i, w in enumerate(words):
            after_stop = i and out[-1].endswith((".", ":", "?", "!"))
            if _ROMAN.match(w.strip("().,;:")):  # "III. THE DEAD": a section number stays in capitals
                out.append(w)
                continue
            w = w.lower()
            if i and w in _SMALL and not after_stop:
                out.append(w)
                continue
            w = re.sub(r"^([^\w]*)(\w)", lambda m: m.group(1) + m.group(2).upper(), w)
            # an elided article: "L'ALLEGRO" -> "L'Allegro", "MORTE D'ARTHUR" -> "Morte d'Arthur"
            m = re.match(r"^([^\w]*)([LlDd])(['’])(\w)(\w+)", w)
            if m:
                art = m.group(2).upper() if (i == 0 or m.group(2) in "Ll") else m.group(2).lower()
                w = m.group(1) + art + m.group(3) + m.group(4).upper() + w[m.end(4):]
            out.append(w)
        t = " ".join(out)
    return typography(t)
