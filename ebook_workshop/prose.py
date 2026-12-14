"""Prose: the block model, deterministic normalizers for prose excerpts, and sanity checks.

The essays book (``essays/``) stores each work as front matter plus a body of blocks, one per
paragraph-sized unit, separated by blank lines::

    A paragraph is one line of text.

    # A heading inside the work

    > A paragraph of a block quotation.

    | A line of verse (or another lineated passage: an address, a signature)
    |     an indented line (each space after "| " is half an em)

    - an item of a list

    * * *                       (a thought break)

    [^1]: the text of a footnote (the author's or the translator's), referenced as [^1]

Inline: ``_italics_`` and footnote references ``[^label]``.

The body of every work is exactly ``normalize(excerpt, fmt)``: a test re-derives it from the
committed raw excerpt. Normalization may only remove source markup and page furniture (page
numbers, illustration captions, transcriber's notes, Project Gutenberg boilerplate), unwrap
hard-wrapped lines, move footnotes to the end, and apply the same typography as the poems
(curly quotes, ``--`` to a dash, spaced periods to an ellipsis). It never changes a letter.

Excerpt formats: ``pg-text`` (a span of a Project Gutenberg plain-text file), ``se-xml`` (one
section of a Standard Ebooks XHTML file, with its endnotes appended) and ``ws-html`` (a fragment
of Wikisource's rendered HTML).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

from .normalize import EPUB_NS, XHTML_NS, opening_caps, typography, word_chars

VERSION = "2"

KINDS = ("p", "h", "quote", "verse", "list", "break", "note")


@dataclass
class Block:
    kind: str  # one of KINDS
    text: str = ""  # p, h, quote, list, note
    lines: list[tuple[int, str]] = field(default_factory=list)  # verse: (indent, text)
    label: str = ""  # note

    def render(self) -> str:
        if self.kind == "p":
            return self.text
        if self.kind == "h":
            return "# " + self.text
        if self.kind == "quote":
            return "> " + self.text
        if self.kind == "list":
            return "- " + self.text
        if self.kind == "break":
            return "* * *"
        if self.kind == "note":
            return f"[^{self.label}]: {self.text}"
        if self.kind == "verse":
            return "\n".join(("| " + " " * ind + t).rstrip() for ind, t in self.lines)
        raise ValueError(self.kind)


def render(blocks: list[Block]) -> str:
    return "\n\n".join(b.render() for b in blocks) + "\n"


_NOTE_DEF = re.compile(r"^\[\^([^\]\s]+)\]: (.*)$", re.S)


def parse_body(body: str) -> list[Block]:
    """The inverse of :func:`render`."""
    blocks = []
    for chunk in body.replace("\r\n", "\n").strip("\n").split("\n\n"):
        if not chunk.strip():
            continue
        if chunk.startswith("| ") or chunk == "|" or chunk.startswith("|\n"):
            lines = []
            for l in chunk.split("\n"):
                t = l[2:] if l.startswith("| ") else ""
                ind = len(t) - len(t.lstrip(" "))
                lines.append((ind, t.strip()))
            blocks.append(Block("verse", lines=lines))
        elif chunk.startswith("# "):
            blocks.append(Block("h", chunk[2:]))
        elif chunk.startswith("> "):
            blocks.append(Block("quote", chunk[2:]))
        elif chunk.startswith("- "):
            blocks.append(Block("list", chunk[2:]))
        elif chunk == "* * *":
            blocks.append(Block("break"))
        elif m := _NOTE_DEF.match(chunk):
            blocks.append(Block("note", m.group(2), label=m.group(1)))
        else:
            blocks.append(Block("p", chunk))
    return blocks


def words(text: str) -> int:
    """Running words, as a reader counts them (footnote labels and markup are not words)."""
    text = re.sub(r"\[\^[^\]]+\]", " ", text)
    return len(re.findall(r"[^\W_]+(?:['’.-][^\W_]+)*", text))


def body_words(blocks: list[Block]) -> int:
    n = 0
    for b in blocks:
        if b.kind == "verse":
            n += sum(words(t) for _, t in b.lines)
        elif b.kind == "note":
            n += words(b.text)
        else:
            n += words(b.text)
    return n


# ---------------------------------------------------------------- shared finishing


def _finish(blocks: list[Block]) -> list[Block]:
    """Typography, footnote references, notes moved to the end in order of first reference."""
    notes = [b for b in blocks if b.kind == "note"]
    rest = [b for b in blocks if b.kind != "note"]
    while rest and rest[0].kind == "break":  # a separator between works, not part of either
        rest.pop(0)
    while rest and rest[-1].kind == "break":
        rest.pop()
    out = []
    for b in rest:
        if b.kind == "verse":
            out.append(Block("verse", lines=[(i, typography(t)) for i, t in b.lines]))
        elif b.kind == "break":
            out.append(b)
        else:
            out.append(Block(b.kind, typography(b.text)))
    order = []
    for b in out:
        texts = [t for _, t in b.lines] if b.kind == "verse" else [b.text]
        for t in texts:
            for lab in re.findall(r"\[\^([^\]\s]+)\]", t):
                if lab not in order:
                    order.append(lab)
    by_label = {}
    for n in notes:
        by_label.setdefault(n.label, n)
    tail = [by_label[l] for l in order if l in by_label]
    tail += [n for n in notes if n.label not in order]
    for n in tail:
        out.append(Block("note", typography(n.text), label=n.label))
    return out


# ---------------------------------------------------------------- Project Gutenberg plain text

_PAGE_LINE = re.compile(r"^\s*(?:[\[{]?\s*(?:Pg\.?|Page|p\.)\s*[\divxlc]+\.?\s*[\]}]?|\{\d+\})\s*$", re.I)
_PAGE_INLINE = re.compile(r"\s*(?:[\[{](?:Pg\.?|Page|p\.)\s*[\divxlc]+\.?[\]}]|\{\d+\})\s*", re.I)  # {12}: page numbers
_SIDENOTE_INLINE = re.compile(r"\[Sidenote:[^\[\]]*\]\s*")  # a folio or margin note set inside a line
_SIDENOTE_SPAN = re.compile(r"\s*\[Sidenote:[^\[\]]*\]")
_BOLD = re.compile(r"(?<![\w=])=([A-Z‘“(][^=\n]{0,100}?)=(?![\w=])")  # PG plain text marks bold as =text=
_SUMMARY_LEAD = re.compile(r"^\[(?!Footnote|Illustration|Sidenote|Transcriber)[^\[\]]+\]\s*")
_FURNITURE = re.compile(r"^\[(?:Illustration|Transcriber|Transcriber’s|Transcriber's|Note of transcriber|Sidenote|Blank Page)\b", re.I)
# "[Footnote: 4: text]", a PG slip for "[Footnote 4: text]", is read as note 4 (digits only).
_FOOTNOTE_OPEN = re.compile(r"^\[?(?:Footnote|FOOTNOTE|Note)(?:\s+|:\s*(?=[0-9]{1,3}\s*:))([0-9A-Za-z*†‡§]{1,4})\s*:\s*", re.S)
# note labels: 1, A, *, or page:note (Iqbal's "[47:1]", the first note on page 47)
_LABEL = r"[0-9]{1,3}(?::[0-9]{1,2})?|[A-Z]{1,3}|[*†‡§]"
_NOTE_BRACKET = re.compile(r"^\[(" + _LABEL + r")\]\s+(?=\S)")
_THOUGHT_BREAK = re.compile(r"^[\s*.·]+$")


def _is_heading_text(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and not any(c.islower() for c in letters) and len(text) <= 120


def _is_title_line(text: str) -> bool:
    """A short line in title case with no closing punctuation: "Of Studies", "The American Scholar"."""
    if len(text) > 70 or re.search(r"[.,;:!?\"'”’)\]-]$", text) or not re.match(r"^[\W_]*[A-Z0-9]", text):
        return False
    ws = re.findall(r"[^\W\d_]+", text)
    return bool(ws) and all(w[0].isupper() for w in ws if len(w) > 3)


def _unwrap(lines: list[str]) -> str:
    out = ""
    for l in lines:
        l = l.strip()
        if not l:
            continue
        if not out:
            out = l
        elif re.search(r"(?:\w-|--|—)$", out) and not out.endswith(" --"):
            out += l  # a dash or a hyphenated compound broken at the line end
        else:
            out += " " + l
    return out


def _strip_page_inline(line: str) -> str:
    def repl(m):
        s = m.group(0)
        return " " if s[:1].isspace() and s[-1:].isspace() else ""

    return _SIDENOTE_INLINE.sub("", _PAGE_INLINE.sub(repl, line))


def parse_pg_prose(excerpt: str, drop_refs: bool = False, drop_summaries: bool = False) -> list[Block]:
    """``drop_summaries``: a translator's bracketed marginal summaries ("[First reason: ...]"), set as
    paragraphs of their own or run in at a paragraph's start, are left out (opted into per work)."""
    raw = []
    for l in excerpt.replace("\r\n", "\n").split("\n"):
        l = l.expandtabs(8).rstrip()
        if _PAGE_LINE.match(l):
            continue
        raw.append(_BOLD.sub(r"_\1_", _strip_page_inline(l)).rstrip())
    groups: list[list[str]] = []
    cur: list[str] = []
    depth = 0  # inside a bracketed note or illustration that spans blank lines
    for l in raw:
        if not l.strip() and not depth:
            if cur:
                groups.append(cur)
                cur = []
            continue
        cur.append(l)
        if cur and (cur[0].lstrip().startswith("[")):
            joined = "\n".join(cur)
            depth = joined.count("[") - joined.count("]")
            depth = max(depth, 0)
    if cur:
        groups.append(cur)

    nonblank = [l for g in groups for l in g if l.strip()]
    base = min((len(l) - len(l.lstrip(" ")) for l in nonblank), default=0)
    flat = [l for l in nonblank if len(l) - len(l.lstrip(" ")) == base]
    width = max((len(l) for l in flat), default=70)

    blocks: list[Block] = []
    for gi, g in enumerate(groups):
        g = [l for l in g if l.strip()]
        if not g:
            continue
        text = "\n".join(x.strip() for x in g)
        first = g[0].strip()
        if gi == 0 and len(g) == 1 and len(first) <= 100 and not first.startswith("["):
            blocks.append(Block("h", first))  # the excerpt starts at its heading line
            continue
        if _FURNITURE.match(first):
            continue
        if drop_summaries and not _FOOTNOTE_OPEN.match(first) and _SUMMARY_LEAD.match(text):
            rest = _SUMMARY_LEAD.sub("", " ".join(x.strip() for x in g), count=1)
            if not rest.strip():
                continue  # a summary paragraph
            lead = _SUMMARY_LEAD.match(" ".join(x.strip() for x in g)).group(0)
            g = [l for l in g]
            # the summary run in before the paragraph's first words, possibly over several lines
            k, left = 0, len(lead)
            while k < len(g) and left > 0:
                s = g[k].strip()
                if len(s) + 1 <= left:
                    left -= len(s) + 1
                    g[k] = ""
                else:
                    g[k] = " " * (len(g[k]) - len(g[k].lstrip(" "))) + s[left:]
                    left = 0
                k += 1
            g = [l for l in g if l.strip()]
            text = "\n".join(x.strip() for x in g)
            first = g[0].strip()
        m = _FOOTNOTE_OPEN.match(first)
        if m and first.startswith("["):
            body = _unwrap([x.strip() for x in g])
            body = _FOOTNOTE_OPEN.sub("", body, count=1)
            if body.endswith("]"):
                body = body[:-1]
            blocks.append(Block("note", body.strip(), label=m.group(1)))
            continue
        if _THOUGHT_BREAK.match(text) and text.count("*") >= 3:
            blocks.append(Block("break"))
            continue
        ind = [len(x) - len(x.lstrip(" ")) - base for x in g]
        if all(i == 0 for i in ind) or (ind[0] > 0 and len(g) > 1 and all(i == 0 for i in ind[1:])):
            if (len(g) <= 3 and all(_is_heading_text(x.strip()) for x in g)) or (len(g) == 1 and _is_title_line(first)):
                blocks.append(Block("h", " ".join(x.strip() for x in g)))
            else:
                blocks.append(Block("p", _unwrap(g)))
            continue
        # indented block
        if len(g) == 1 and _is_heading_text(first):
            blocks.append(Block("h", first))
            continue
        low = min(ind)
        wrapped = len(g) >= 2 and all(i == low for i in ind[1:]) and any(len(x) >= width - 12 for x in g[:-1])
        if wrapped and ind[0] >= low:
            blocks.append(Block("quote", _unwrap(g)))
        else:
            blocks.append(Block("verse", lines=[(i - low, x.strip()) for i, x in zip(ind, g)]))
    # footnotes written as "[1] text" paragraphs, when the text has matching [1] markers
    labels_in_text = set()
    for b in blocks:
        if b.kind in ("p", "quote", "verse", "h", "list"):
            t = b.text if b.kind != "verse" else " ".join(x for _, x in b.lines)
            labels_in_text |= set(re.findall(r"\[(" + _LABEL + r")\]", t))
    for i, b in enumerate(blocks):
        if b.kind in ("p", "quote", "verse"):
            text = b.text if b.kind != "verse" else " ".join(x for _, x in b.lines)
            m = _NOTE_BRACKET.match(text)
            if m and m.group(1) in labels_in_text and _first_ref_before(blocks, i, m.group(1)):
                blocks[i] = Block("note", text[m.end():], label=m.group(1))
    # a sidenote broken over two lines is whole only once the paragraph is joined
    blocks = [Block(b.kind, _SIDENOTE_SPAN.sub("", b.text).strip(), label=b.label)
              if b.kind in ("p", "quote", "h") and "[Sidenote:" in b.text else b for b in blocks]
    blocks = _renumber_restarting_notes(blocks)
    note_labels = {b.label for b in blocks if b.kind == "note"}
    blocks = [_mark_refs(b, note_labels) for b in blocks]
    blocks = _inline_footnotes(blocks)
    if drop_refs:
        # the edition's own note references whose notes are elsewhere in the book (an editor's
        # apparatus, not the author's): page furniture for this excerpt
        blocks = [_drop_refs(b) for b in blocks]
    return _finish(blocks)


_BRACKET_REF = re.compile(r"\[(" + _LABEL + r")\]")


def _renumber_restarting_notes(blocks: list[Block]) -> list[Block]:
    """Notes numbered afresh in each chapter ([1], [2] … then [1] again), each printed after the
    text that refers to it: give every note and its references one running number. Excerpts whose
    note labels are all different are returned unchanged."""
    seen = set()
    kept = []
    for b in blocks:  # a note printed twice, word for word (PG #41707 repeats note 80:2)
        if b.kind == "note":
            if (b.label, b.text) in seen:
                continue
            seen.add((b.label, b.text))
        kept.append(b)
    blocks = kept
    labels = [b.label for b in blocks if b.kind == "note"]
    if len(labels) == len(set(labels)) and not any(":" in l for l in labels):
        return blocks  # page:note labels (47:1) are given running numbers too
    known = set(labels)
    n = 0
    open_: dict[str, str] = {}  # source label -> running label, until its note is seen

    def new(lab: str) -> str:
        nonlocal n
        if lab not in open_:
            n += 1
            open_[lab] = str(n)
        return open_[lab]

    def sub(t: str) -> str:
        return _BRACKET_REF.sub(lambda m: f"[{new(m.group(1))}]" if m.group(1) in known else m.group(0), t)

    out = []
    for b in blocks:
        if b.kind == "note":
            out.append(Block("note", b.text, label=new(b.label)))
            open_.pop(b.label, None)
        elif b.kind == "verse":
            out.append(Block("verse", lines=[(i, sub(t)) for i, t in b.lines]))
        elif b.kind in ("p", "quote", "h", "list"):
            out.append(Block(b.kind, sub(b.text), label=b.label))
        else:
            out.append(b)
    return out


_INLINE_FN = re.compile(r"\s*\[Footnote:\s*((?:[^\[\]]|\[[^\]]*\])+?)\]")


def _inline_footnotes(blocks: list[Block]) -> list[Block]:
    """PG's unnumbered "[Footnote: text]" set inside a paragraph: a numbered note at that point."""
    n = max((int(b.label) for b in blocks if b.kind == "note" and b.label.isdigit()), default=0)
    out: list[Block] = []
    found: list[Block] = []
    for b in blocks:
        if b.kind in ("p", "quote") and "[Footnote:" in b.text:
            def sub(m: re.Match) -> str:
                nonlocal n
                n += 1
                found.append(Block("note", " ".join(m.group(1).split()), label=str(n)))
                return f"[^{n}]"
            b = Block(b.kind, _INLINE_FN.sub(sub, b.text), label=b.label)
        out.append(b)
    return out + found


_EDITOR_REF = re.compile(r"\[(?:[0-9]{1,4}|[A-Z]{1,3})\]")


def _drop_refs(b: Block) -> Block:
    if b.kind == "verse":
        return Block("verse", lines=[(i, _EDITOR_REF.sub("", t)) for i, t in b.lines])
    if b.kind in ("note", "break"):
        return b
    return Block(b.kind, _EDITOR_REF.sub("", b.text), label=b.label)


def _first_ref_before(blocks: list[Block], i: int, label: str) -> bool:
    pat = "[" + label + "]"
    for b in blocks[:i]:
        t = b.text if b.kind != "verse" else " ".join(x for _, x in b.lines)
        if pat in t:  # a note may cite another note (Kant's [A] cites [B])
            return True
    return False


def _mark_refs(b: Block, labels: set[str]) -> Block:
    if not labels or b.kind in ("break",):
        return b

    def sub(t: str) -> str:
        t = re.sub(r"\[(?:Footnote\s+)?([0-9A-Za-z*†‡§]{1,4}|[0-9]{1,3}:[0-9]{1,2})\]",
                   lambda m: f"[^{m.group(1)}]" if m.group(1) in labels else m.group(0), t)
        # Reeve's Tocqueville marks notes "*a" in the running text
        t = re.sub(r"(?<!\S)\*([a-z])(?=\s)", lambda m: f"[^{m.group(1)}]" if m.group(1) in labels else m.group(0), t)
        return t

    if b.kind == "verse":
        return Block("verse", lines=[(i, sub(t)) for i, t in b.lines])
    return Block(b.kind, sub(b.text), label=b.label)


# ---------------------------------------------------------------- Standard Ebooks XHTML


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _etype(el: ET.Element) -> str:
    return el.get(f"{{{EPUB_NS}}}type", "")


def _inline_text(el: ET.Element, notes: dict) -> str:
    parts = [el.text or ""]
    for ch in el:
        tag, et = _local(ch.tag), _etype(ch)
        if "noteref" in et:
            href = ch.get("href", "")
            parts.append(f"[^{href.rsplit('-', 1)[-1]}]")
        elif "backlink" in et:
            pass
        elif tag in ("i", "em"):
            inner = _inline_text(ch, notes)
            parts.append(f"_{inner}_" if inner.strip() else inner)
        elif tag == "br":
            parts.append("\n")
        else:
            parts.append(_inline_text(ch, notes))
        parts.append(ch.tail or "")
    return "".join(parts)


def _clean(t: str) -> str:
    return " ".join(t.split())


def parse_se_prose(excerpt: str) -> list[Block]:
    root = ET.fromstring(f'<root xmlns="{XHTML_NS}" xmlns:epub="{EPUB_NS}">{excerpt}</root>')
    blocks: list[Block] = []
    notes: dict = {}

    def verse_of(el: ET.Element) -> list[Block]:
        out = []
        for p in el.iter(f"{{{XHTML_NS}}}p"):
            lines = []
            spans = [c for c in p if _local(c.tag) == "span"]
            if spans:
                for sp in spans:
                    m = re.search(r"\bi(\d+)\b", sp.get("class", ""))
                    t = _clean(_inline_text(sp, notes))
                    if t:
                        lines.append((2 * int(m.group(1)) if m else 0, t))
            else:
                for part in _inline_text(p, notes).split("\n"):
                    if part.strip():
                        lines.append((0, _clean(part)))
            if lines:
                out.append(Block("verse", lines=lines))
        return out

    def walk(el: ET.Element, quote: bool = False) -> None:
        for ch in el:
            tag, et = _local(ch.tag), _etype(ch)
            if "endnotes" in et or ch.get("data-endnotes") is not None:
                for li in ch.iter(f"{{{XHTML_NS}}}li"):
                    label = (li.get("id") or "").rsplit("-", 1)[-1]
                    paras = [_clean(_inline_text(p, notes)) for p in li if _local(p.tag) == "p"]
                    text = " ".join(p for p in paras if p)
                    blocks.append(Block("note", text, label=label))
                continue
            if "z3998:poem" in et or "z3998:verse" in et or "z3998:song" in et or "z3998:hymn" in et:
                blocks.extend(verse_of(ch))
                continue
            if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
                blocks.append(Block("h", _clean(_inline_text(ch, notes))))
            elif tag == "header":
                walk(ch, quote)
            elif tag == "hgroup":
                parts = [_clean(_inline_text(c, notes)) for c in ch if _clean(_inline_text(c, notes))]
                if parts:
                    blocks.append(Block("h", " ".join(parts)))
            elif tag == "hr":
                blocks.append(Block("break"))
            elif tag == "blockquote":
                walk(ch, True)
            elif tag == "p":
                spans = [c for c in ch if _local(c.tag) == "span"]
                raw = _inline_text(ch, notes)
                if "\n" in raw and spans:
                    blocks.extend(verse_of_p(ch))
                elif "\n" in raw:
                    blocks.append(Block("verse", lines=[(0, _clean(x)) for x in raw.split("\n") if x.strip()]))
                elif _clean(raw):
                    blocks.append(Block("quote" if quote else "p", _clean(raw)))
            elif tag in ("ol", "ul"):
                for li in ch:
                    if _local(li.tag) == "li":
                        t = _clean(_inline_text(li, notes))
                        if t:
                            blocks.append(Block("list", t))
            elif tag in ("table",):
                continue
            else:
                walk(ch, quote)

    def verse_of_p(p: ET.Element) -> list[Block]:
        wrap = ET.Element("x")
        wrap.append(p)
        return verse_of(wrap)

    walk(root)
    return _finish(blocks)


# ---------------------------------------------------------------- Wikisource rendered HTML

_WS_SKIP = ("pagenum", "ws-noexport", "wst-header", "mw-editsection", "noprint", "wst-sidenote",
            "ws-sidenote", "printfooter", "mw-cite-backlink", "licenseContainer")


def _ws_skipped(tag: str, a: dict) -> bool:
    cls = a.get("class") or ""
    return (tag in ("style", "script", "noscript") or any(c in cls.split() or c in cls for c in _WS_SKIP)
            or a.get("id") in ("headertemplate", "toc") or "display:none" in (a.get("style") or "").replace(" ", "")
            or (tag == "sup" and "reference" in cls.split()))


class _WSText(HTMLParser):
    """The text of a Wikisource page outside skipped elements, for the word-count check."""
    VOID = {"br", "img", "hr", "meta", "link", "input", "wbr", "col", "source"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.stack: list[tuple[str, bool]] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        self.out.append(" ")
        if tag in self.VOID:
            return
        sk = bool(self.skip) or _ws_skipped(tag, dict(attrs))
        self.skip += sk
        self.stack.append((tag, sk))

    def handle_endtag(self, tag):
        self.out.append(" ")
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                self.skip -= sum(1 for _, sk in self.stack[i:] if sk)
                del self.stack[i:]
                break

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


class _WSProse(HTMLParser):
    BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "dd", "dt", "blockquote", "center",
             "table", "tr", "td", "ul", "ol", "dl", "section", "pre"}
    VOID = {"br", "img", "hr", "meta", "link", "input", "wbr", "col", "source"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[Block] = []
        self.buf = ""
        self.lines: list[str] = []
        self.stack: list[tuple[str, bool, str]] = []
        self.skip = 0
        self.in_refs = 0
        self.note_label = ""
        self.ref_n = 0
        self.note_n = 0
        self.qualities: list[int] = []
        self.pages: list[str] = []

    def _context(self) -> str:
        kinds = [k for _, _, k in self.stack]
        for k in reversed(kinds):
            if k:
                return k
        return ""

    def flush(self) -> None:
        text_lines = [*self.lines, self.buf]
        self.buf, self.lines = "", []
        parts = [" ".join(t.split()) for t in text_lines]
        parts = [re.sub(r"(?<=\w)__(?=\w)", "", t) for t in parts]
        parts = [t for t in parts if t]
        if not parts:
            return
        ctx = self._context()
        if ctx == "note":
            last = self.blocks[-1] if self.blocks else None
            if last is not None and last.kind == "note" and last.label == self.note_label:
                # a note whose list item holds block elements stays one note
                self.blocks[-1] = Block("note", last.text + " " + " ".join(parts), label=self.note_label)
            else:
                self.blocks.append(Block("note", " ".join(parts), label=self.note_label))
        elif ctx == "verse" or len(parts) > 1:
            self.blocks.append(Block("verse", lines=[(0, t) for t in parts]))
        elif ctx.startswith("h"):
            self.blocks.append(Block("h", parts[0]))
        elif ctx == "quote":
            self.blocks.append(Block("quote", parts[0]))
        elif ctx == "list":
            self.blocks.append(Block("list", parts[0]))
        else:
            self.blocks.append(Block("p", parts[0]))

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
        if tag in self.VOID:
            if self.skip:
                return
            if tag == "br":
                self.lines.append(self.buf)
                self.buf = ""
            elif tag == "hr":
                self.flush()
                self.blocks.append(Block("break"))
            return
        skip = (tag in ("style", "script", "noscript") or any(c in cls.split() or c in cls for c in _WS_SKIP)
                or a.get("id") in ("headertemplate", "toc") or "display:none" in (a.get("style") or "").replace(" ", ""))
        if self.skip or skip:
            self.skip += 1
            self.stack.append((tag, True, ""))
            return
        kind = ""
        if tag == "sup" and "reference" in cls.split():
            self.ref_n += 1
            self.buf += f"[^{self.ref_n}]"
            self.skip += 1
            self.stack.append((tag, True, ""))
            return
        if tag == "ol" and "references" in cls.split():
            self.flush()
            kind = "refs"
        elif tag == "li" and self._context() == "refs":
            self.flush()
            self.note_n += 1
            self.note_label = str(self.note_n)
            kind = "note"
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            kind = tag
        elif tag == "div" and "poem" in cls.split():
            kind = "verse"
        elif tag == "blockquote":
            kind = "quote"
        elif tag == "li":
            kind = "list"
        if tag in self.BLOCK:
            self.flush()
        self.stack.append((tag, False, kind))
        if tag in ("i", "em"):
            self.buf += "_"

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                _, skipped, _ = self.stack[i]
                break
        else:
            return
        if skipped:
            del self.stack[i:]
            self.skip = max(0, self.skip - 1)
            return
        if tag in ("i", "em"):
            if self.buf.endswith("_"):
                self.buf = self.buf[:-1]
            else:
                s = self.buf.rstrip(" ")
                self.buf = s + "_" + self.buf[len(s):]
        if tag in self.BLOCK:
            self.flush()
        del self.stack[i:]

    def handle_data(self, data):
        if self.skip:
            return
        self.buf += data.replace("\n", " ").replace("​", "")

    def close(self):
        super().close()
        self.flush()


def parse_ws_prose(excerpt: str) -> list[Block]:
    p = _WSProse()
    p.feed(excerpt)
    p.close()
    blocks = []
    for b in p.blocks:
        if b.kind == "verse":
            b = Block("verse", lines=[(i, re.sub(r"(^|\s)_\s+", r"\1_", t).strip()) for i, t in b.lines])
        elif b.kind != "break":
            b = Block(b.kind, re.sub(r"(^|\s)_\s+", r"\1_", b.text).strip(), label=b.label)
        blocks.append(b)
    return _finish(blocks)


def ws_page_info(excerpt: str) -> tuple[list[int], list[str]]:
    p = _WSProse()
    p.feed(excerpt)
    p.close()
    return p.qualities, p.pages


PARSERS = {"pg-text": parse_pg_prose, "se-xml": parse_se_prose, "ws-html": parse_ws_prose}


def parse(excerpt: str, fmt: str, **options) -> list[Block]:
    """``options``: ``drop_refs`` (pg-text) removes note references whose notes are not in the excerpt."""
    if fmt not in PARSERS:
        raise ValueError(f"unknown prose excerpt format {fmt!r}")
    blocks = parse_pg_prose(excerpt, **options) if fmt == "pg-text" else PARSERS[fmt](excerpt)
    return _whole_work(blocks)


# Project Gutenberg sets a superscript in braces: "the 8{th} century", "II{me} Partie"
_SUPERSCRIPT = re.compile(r"(?<=[0-9IVXLCivxlc])\{(th|st|nd|rd|d|me|er|e|re|o|a)\}")


def _whole_work(blocks: list[Block]) -> list[Block]:
    """Passes over the whole work: superscript braces dropped, and the first paragraph's opening
    word read in sentence case when the edition sets it in capitals (Bacon's "STUDIES serve")."""
    for b in blocks:
        b.text = _SUPERSCRIPT.sub(r"\1", b.text)
        b.lines = [(ind, _SUPERSCRIPT.sub(r"\1", t)) for ind, t in b.lines]
    first = next((b for b in blocks if b.kind not in ("h", "note", "break")), None)
    # a speaker set in capitals ("READER: Now you will...", Hind Swaraj) is a label, kept as printed
    if first is not None and first.kind == "p" and not re.match(r"\W*[A-Z][A-Z\-]+:", first.text):
        first.text = opening_caps(first.text)
    return blocks


def normalize(excerpt: str, fmt: str, **options) -> str:
    """Raw excerpt -> work body text."""
    return render(parse(excerpt, fmt, **options))


# ---------------------------------------------------------------- sanity checks (these gate)


def source_words(excerpt: str, fmt: str, drop_summaries: bool = False, drop_refs: bool = False, **_options) -> int:
    """Words in the raw source span, markup and page furniture aside, for the 2% check. With
    ``drop_summaries`` the translator's bracketed summaries are not counted either."""
    if fmt == "pg-text":
        if drop_summaries:
            excerpt = re.sub(r"\[(?!Footnote|Illustration|Sidenote|Transcriber|Page|Pg)[^\[\]]{12,}\]", " ", excerpt)
        kept = []
        for l in excerpt.split("\n"):
            if _PAGE_LINE.match(l):
                continue
            kept.append(_strip_page_inline(l))
        text = "\n".join(kept)
        text = re.sub(r"\[(?:Illustration|Transcriber|Sidenote)[^\]]*\]", " ", text, flags=re.I)
        text = re.sub(r"\[Footnote(?:\s+[^:\]]+|:\s*[0-9]{1,3}\s*):", " ", text)
        text = re.sub(r"\[(?:" + _LABEL + r")\]", " ", text)
        if drop_refs:  # an edition's apparatus may number its notes into the thousands
            text = re.sub(r"\[[0-9]{4}\]", " ", text)
        return words(text.replace("_", " ").replace("--", " — "))
    if fmt == "se-xml":
        text = re.sub(r'<a[^>]*epub:type="[^"]*(?:noteref|backlink)[^"]*"[^>]*>.*?</a>', " ", excerpt, flags=re.S)
    else:
        # Wikisource: all text outside the elements the parser skips (header template, page
        # numbers, backlinks, reference marks), counted by a separate tag walk
        t = _WSText()
        t.feed(excerpt)
        t.close()
        return words("".join(t.out).replace("_", " "))
    from html import unescape

    text = unescape(re.sub(r"<[^>]+>", " ", text))
    return words(text.replace("_", " "))


_LEFTOVERS = [
    (re.compile(r"[\[{](?:Pg|Page)\s*\d+\.?[\]}]", re.I), "page marker"),
    (re.compile(r"\[Sidenote", re.I), "sidenote"),
    (re.compile(r"(?<![\w=])=[A-Z][^=\n]{0,100}=(?![\w=])"), "bold markup"),
    (re.compile(r"Project Gutenberg|PROJECT GUTENBERG|gutenberg\.org", re.I), "Gutenberg boilerplate"),
    (re.compile(r"\[(?:Illustration|Transcriber|Footnote)", re.I), "furniture or unparsed footnote"),
    (re.compile(r"[a-z]- [a-z]"), "line-wrap hyphen left in a word"),
    (re.compile(r"­"), "soft hyphen"),
    (re.compile(r"(?<!\^)\[(?:[0-9]{1,3}(?::[0-9]{1,2})?|[A-Z]{1,3})\](?!:)"), "note reference without a note"),
]


@dataclass
class Sanity:
    source_words: int
    words: int
    problems: list[str]
    first_sentence: str
    last_sentence: str

    @property
    def ok(self) -> bool:
        return not self.problems


def _sentence(text: str, last: bool = False) -> str:
    parts = re.split(r"(?<=[.!?”])\s+(?=[“‘(]?[A-Z])", text)
    s = parts[-1] if last else parts[0]
    if len(s) <= 300:
        return s
    return "… " + s[-300:] if last else s[:300] + " …"


def sanity(excerpt: str, fmt: str, body: str, allow: list[str] | None = None, tolerance: float = 0.02,
           **options) -> Sanity:
    """The checks that gate (plan §6): they catch extraction faults, not variant readings."""
    allow = allow or []
    blocks = parse_body(body)
    problems = []
    sw = source_words(excerpt, fmt, **options)
    bw = body_words(blocks)
    if sw and abs(sw - bw) > tolerance * sw:
        problems.append(f"word count {bw} differs from the source span ({sw}) by more than {tolerance:.0%}")
    for pat, what in _LEFTOVERS:
        for m in pat.finditer(body):
            ctx = body[max(0, m.start() - 20): m.end() + 20]
            if not any(a in ctx for a in allow):
                problems.append(f"{what}: …{ctx.strip()}…")
                break
    refs: list[str] = []
    for b in blocks:  # a note may cite another note
        t = " ".join(x for _, x in b.lines) if b.kind == "verse" else b.text
        refs += re.findall(r"\[\^([^\]\s]+)\]", t)
    notes = [b.label for b in blocks if b.kind == "note"]
    for lab in sorted(set(refs) - set(notes)):
        problems.append(f"footnote marker [^{lab}] has no note")
    for lab in sorted(set(notes) - set(refs)):
        problems.append(f"note {lab} is never referenced")
    if len(notes) != len(set(notes)):
        problems.append("duplicate footnote labels")
    text_blocks = [b for b in blocks if b.kind in ("p", "quote")]
    if not text_blocks:
        problems.append("no paragraphs")
    first = _sentence(text_blocks[0].text) if text_blocks else ""
    last = _sentence(text_blocks[-1].text, True) if text_blocks else ""
    if word_chars(body) == "":
        problems.append("empty body")
    return Sanity(sw, bw, problems, first, last)
