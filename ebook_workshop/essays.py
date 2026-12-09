"""Build the essays book (``essays/``): prose works in the block format of :mod:`prose`.

Layout::

    essays/
      book.toml                        title, identifier, parts by era, as_of year
      authors/<slug>.md                front matter generated from Wikidata (authors and translators)
      works/<author>/<slug>.txt        front matter + normalize(excerpt) (see prose.py)
      provenance/<author>/<slug>.json  machine-written record of the import
      canon/                           longlist, locators, signals, selection, coverage targets

Everything printed about a work is generated from data: title, author, a fact line (author's
dates and Wikidata description, first publication, translator, source) and the text. The back
matter (contents by theme and by strand, sources and rights, translators) is generated too.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from html import escape
from importlib import resources
from pathlib import Path

from . import rights
from .essay_titles import display_title, letters as _title_letters, is_division, resolve_title
from .epub import BookMeta, Item, Landmark, TocEntry, write_epub, xhtml_page
from .prose import Block, body_words, parse_body
from .sources import SourceError, split_front_matter

NL = "\n"
REPO = Path(__file__).resolve().parent.parent
ESSAYS = REPO / "essays"

THEMES = [
    "self and conduct", "knowledge and science", "politics and liberty", "justice and equality",
    "economy and work", "religion and doubt", "art and writing", "nature and place", "death and time",
    "technology and the future",
]
FORMS = ["essay", "speech", "letter", "dialogue", "lecture", "pamphlet", "chapter"]
STRANDS = ["lineage", "branch"]


@dataclass
class Person:
    slug: str
    name: str
    born: int | None = None
    died: int | None = None
    born_circa: bool = False
    died_circa: bool = False
    wikidata: str = ""
    description: str = ""
    sort_name: str = ""
    meta: dict = field(default_factory=dict)

    @property
    def dates(self) -> str:
        def y(v, c):
            if v is None:
                return "?"
            s = f"{-v} BCE" if v < 0 else str(v)
            return ("c. " + s) if c else s

        if self.born is None and self.died is None:
            return ""
        return f"{y(self.born, self.born_circa)}–{y(self.died, self.died_circa)}"


def year_text(y) -> str:
    y = int(y)
    return f"{-y} BCE" if y < 0 else str(y)


def _int(v: str | None) -> int | None:
    if not v:
        return None
    m = re.search(r"-?\d{1,4}", v)
    return int(m.group()) if m else None


def load_person(path: Path) -> Person:
    meta, _ = split_front_matter(path.read_text(encoding="utf-8"), path)
    if not meta.get("name"):
        raise SourceError(path, "author file needs a name")
    return Person(
        slug=path.stem, name=meta["name"], born=_int(meta.get("born")), died=_int(meta.get("died")),
        born_circa=meta.get("born_circa", "") == "yes", died_circa=meta.get("died_circa", "") == "yes",
        wikidata=meta.get("wikidata", ""), description=meta.get("description", ""),
        sort_name=meta.get("sort_name", meta["name"]), meta=meta,
    )


@dataclass
class Work:
    path: Path
    author: str
    slug: str
    title: str
    published: int | None
    meta: dict
    blocks: list[Block]

    @property
    def anchor(self) -> str:
        return f"{self.author}--{self.slug}"

    @property
    def file(self) -> str:
        return f"w-{self.author}--{self.slug}.xhtml"

    def get(self, key: str, default: str = "") -> str:
        return self.meta.get(key, default)

    def list(self, key: str) -> list[str]:
        return [v.strip() for v in self.meta.get(key, "").split(",") if v.strip()]

    @property
    def coauthors(self) -> list[str]:
        return self.list("coauthors")

    @property
    def authors(self) -> list[str]:
        """Slugs of every author: the folder owner first, then the coauthors."""
        return [self.author] + self.coauthors

    @property
    def translators(self) -> list[str]:
        return self.list("translator")

    @property
    def verified(self) -> int:
        return int(self.meta.get("verified", "0") or 0)

    @property
    def words(self) -> int:
        return body_words(self.blocks)


def load_work(path: Path) -> Work:
    meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    for key in ("title", "published", "pub_evidence", "copy_text"):
        if not meta.get(key):
            raise SourceError(path, f"work needs {key}")
    blocks = parse_body(body)
    title = meta["title"]
    if meta.get("title_source") == "source heading":
        title = resolve_title(title, blocks)  # imported before display titles: clean it on load
    return Work(path, path.parent.name, path.stem, title, _int(meta["published"]), meta, blocks)


@dataclass
class Part:
    title: str
    until: int | None
    works: list[Work] = field(default_factory=list)


@dataclass
class EssayBook:
    root: Path
    config: dict
    people: dict[str, Person]
    parts: list[Part]
    excluded: list[tuple[Work, str]]

    @property
    def works(self) -> list[Work]:
        return [w for p in self.parts for w in p.works]

    @property
    def authors(self) -> list[Person]:
        seen = []
        for w in self.works:
            for a in w.authors:
                if a not in seen:
                    seen.append(a)
        return [self.people[s] for s in seen]


def _latest_death(people: "Person | list[Person] | None") -> int | None:
    """The latest death year among one or several people; None if there are none or any is unknown."""
    if people is None:
        return None
    people = [people] if isinstance(people, Person) else list(people)
    deaths = [p.died for p in people]
    return None if not deaths or any(d is None for d in deaths) else max(deaths)


def author_names(w: Work, people: dict[str, Person]) -> str:
    return _join([people[a].name for a in w.authors])


def rights_work(w: Work, author: "Person | list[Person]", translator: "Person | list[Person] | None") -> rights.Work:
    return rights.Work(
        published=w.published,
        died=_latest_death(author),
        edition=w.get("edition"),
        edition_year=_int(w.get("edition_year")),
        poet=w.author,
        translated=bool(w.get("translator")),
        translator_died=_latest_death(translator),
        translation_published=_int(w.get("translation_published")),
    )


def load(root: Path = ESSAYS, territory: str = "us", selection: Path | None = None) -> EssayBook:
    territory = rights.canonical_territory(territory)
    config = tomllib.loads((root / "book.toml").read_text(encoding="utf-8"))
    if territory not in config.get("editions", {}):
        raise ValueError(f"{root}/book.toml has no {territory!r} edition (this book is built for: "
                         f"{', '.join(config.get('editions', {}))})")
    config = {**config, **config["editions"][territory], "territory": territory}
    as_of = int(config.get("as_of", 2026))
    sel = tomllib.loads(selection.read_text(encoding="utf-8")) if selection else {}
    only = set(sel.get("include", {}).get("works", []))

    people = {p.stem: load_person(p) for p in sorted((root / "authors").glob("*.md"))}
    # an early printing that names no translator (its date is sourced from the printing itself)
    people.setdefault("anonymous", Person("anonymous", "an anonymous translator", sort_name="anonymous"))
    works: list[Work] = []
    excluded: list[tuple[Work, str]] = []
    for d in sorted(x for x in (root / "works").iterdir() if x.is_dir()) if (root / "works").exists() else []:
        if d.name not in people:
            raise SourceError(d, f"no matching authors/{d.name}.md")
        for f in sorted(d.glob("*.txt")):
            w = load_work(f)
            if only and f"{w.author}/{w.slug}" not in only:
                continue
            for a in w.coauthors:
                if a not in people:
                    raise SourceError(f, f"coauthor {a!r} has no authors/{a}.md")
            trs = w.translators
            for t in trs:
                if t not in people:
                    raise SourceError(f, f"translator {t!r} has no authors/{t}.md")
            auth = [people[a] for a in w.authors]
            ok, why = rights.allowed(territory, w.published, _latest_death(auth), as_of,
                                     work=rights_work(w, auth, [people[t] for t in trs] if trs else None))
            if ok and trs and not w.get("translation_evidence"):
                ok, why = False, "translation year has no translation_evidence"
            if ok and not w.get("pub_evidence"):
                ok, why = False, "publication year has no pub_evidence"
            if ok and w.verified < 1:
                ok, why = False, "level 0 never ships"
            (works.append(w) if ok else excluded.append((w, why)))

    parts = [Part(pc["title"], pc.get("until")) for pc in config.get("parts", [])] or [Part("Essays", None)]
    for w in sorted(works, key=lambda w: (w.published, people[w.author].born or 0, w.title)):
        for part in parts:
            if part.until is None or w.published < part.until:
                part.works.append(w)
                break
        else:
            raise SourceError(w.path, f"published {w.published} falls after the last part")
    return EssayBook(root, config, people, [p for p in parts if p.works], excluded)


# ---------------------------------------------------------------- rendering

_ITALIC = re.compile(r"(?<![\w_])_(?=\S)(.+?)(?<=\S)_(?![\w_])")
_REF = re.compile(r"\[\^([^\]\s]+)\]")


def _id(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", s)


def inline(text: str, w: Work | None = None) -> str:
    out = _ITALIC.sub(r"<i>\1</i>", escape(text, quote=False))
    if w is not None:
        out = _REF.sub(lambda m: (f'<a class="noteref" epub:type="noteref" id="r-{w.anchor}-{_id(m.group(1))}" '
                                  f'href="#n-{w.anchor}-{_id(m.group(1))}">{escape(m.group(1))}</a>'), out)
    return out


def _join(parts: list[str]) -> str:
    """"A", "A and B", "A, B and C"."""
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1] if parts else ""


def fact_line(w: Work, people: dict[str, Person]) -> str:
    auth = [people[x] for x in w.authors]
    bits = [_join([a.name + (f" ({a.dates})" if a.dates else "") for a in auth])]
    if len(auth) == 1 and auth[0].description:
        bits[0] += ", " + auth[0].description
    if "author's death" in w.get("pub_evidence", ""):
        pub = f"Written by {year_text(w.published)}"
    elif w.get("published_exact", "yes") != "no":
        pub = f"First published {year_text(w.published)}"
    else:
        pub = f"Published by {year_text(w.published)}"
    if w.get("original_title"):
        pub += f" as {w.get('original_title')}"
    bits.append(pub)
    trs = [people[t] for t in w.translators]
    if trs:
        lang = w.get("language_name")
        when = w.get("translation_published")
        when = f"in print by {when}" if w.get("translation_exact") == "no" else when
        bits.append(f"Translated{' from the ' + lang if lang else ''} by "
                    + _join([t.name + (f" ({t.dates})" if t.dates else "") for t in trs]) + f", {when}")
    if w.get("excerpt_of"):
        bits.append(f"From {w.get('excerpt_of')}")
    bits.append(f"Text: {w.get('source')}")
    return ". ".join(b.rstrip(".") for b in bits) + "."


_DIV_PREFIX = re.compile(r"^(?:§\s*\d+\.?\s+|(?:chapter|chap|book|lecture|section|part|letter|essay|sermon|"
                         r"discourse|article|no)\.?\s+(?:[IVXLCDM]+|\d+)\s*[.:—-]?\s+)(?=\S)", re.I)


def _division_word(text: str) -> str:
    """The label of a division heading ("chapter" for "CHAPTER XV."), or "" for a bare numeral."""
    m = re.match(r"\s*([A-Za-z]+)\.?\s+(?:[IVXLCDM]+|\d+)\b", text)
    return m.group(1).lower() if m else ""


def _repeats_title(text: str, title: str) -> bool:
    """A heading that is the title, part of it, or the title and more ("On the Hindus in General, as an
    Introduction..."), once a leading division label ("Chapter 11.") is set aside."""
    got, want = _letters(display_title(_DIV_PREFIX.sub("", text.strip()))), _letters(title)
    return bool(got) and (got == want or (len(got) >= 4 and len(want) >= 4 and (got in want or want in got)))


def _title_headings(body: list[Block], w: Work) -> int:
    """How many leading blocks only repeat the title, which is printed above them (they are not printed
    twice): at most two of a bare division heading ("CHAPTER I.", "BOOK VIII", also as a lone short
    paragraph) and a heading that repeats the title. A division is kept when later headings carry the
    same label (The Prince's chapters), so the sequence stays whole."""
    def head(x: Block) -> bool:  # a heading, or a short line in capitals (or a division) set as a paragraph
        if x.kind == "h":
            return True
        return x.kind == "p" and len(x.text) <= 120 and (
            not any(c.islower() for c in _REF.sub("", x.text).replace("_", ""))
            or (len(x.text) <= 20 and is_division(x.text)))

    n = 0
    while n < min(2, len(body)):
        b = body[n]
        if not head(b):
            break
        later = [x for x in body[n + 1:] if head(x)]
        if is_division(b.text):
            word = _division_word(b.text)
            if any(is_division(x.text) and _division_word(x.text) == word for x in later):
                break
            n += 1
            continue
        if _repeats_title(b.text, w.title) and not any(_repeats_title(x.text, w.title) for x in later):
            n += 1
        break
    return n


def title_refs(w: Work) -> str:
    """The note references of the headings left out as repeats of the title, moved onto the title."""
    body = [b for b in w.blocks if b.kind != "note"]
    return "".join(m.group(0) for b in body[:_title_headings(body, w)] for m in _REF.finditer(b.text))


def render_blocks(blocks: list[Block], w: Work) -> str:
    out = []
    body = [b for b in blocks if b.kind != "note"]
    notes = [b for b in blocks if b.kind == "note"]
    body = body[_title_headings(body, w):]
    i = 0
    while i < len(body):
        b = body[i]
        if b.kind == "p":
            out.append(f"<p>{inline(b.text, w)}</p>")
        elif b.kind == "h":
            out.append(f'<h3 class="section-head">{inline(b.text, w)}</h3>')
        elif b.kind == "break":
            out.append('<hr class="break"/>')
        elif b.kind in ("quote", "list"):
            run = []
            while i < len(body) and body[i].kind == b.kind:
                run.append(body[i])
                i += 1
            if b.kind == "quote":
                out.append("<blockquote>" + "".join(f"<p>{inline(x.text, w)}</p>" for x in run) + "</blockquote>")
            else:
                out.append("<ul>" + "".join(f"<li>{inline(x.text, w)}</li>" for x in run) + "</ul>")
            continue
        elif b.kind == "verse":
            run = []
            while i < len(body) and body[i].kind == "verse":
                run.append(body[i])
                i += 1
            stanzas = []
            for v in run:
                ls = "".join(f'<p class="line{" i" + str(ind) if ind else ""}">{inline(t, w)}</p>' for ind, t in v.lines if t)
                stanzas.append(f'<div class="stanza">{ls}</div>')
            out.append('<blockquote class="verse">' + "".join(stanzas) + "</blockquote>")
            continue
        i += 1
    if notes:
        out.append('<section class="endnotes" epub:type="endnotes"><h4>Notes</h4><ol>')
        for n in notes:
            nid = f"n-{w.anchor}-{_id(n.label)}"
            out.append(f'<li id="{nid}" epub:type="endnote"><p><span class="note-label">{escape(n.label)}.</span> '
                       f'{inline(n.text, w)} <a class="backlink" href="#r-{w.anchor}-{_id(n.label)}">↩</a></p></li>')
        out.append("</ol></section>")
    return NL.join(out)


_letters = _title_letters


def render_work(w: Work, people: dict[str, Person]) -> str:
    return (
        f'<section class="essay" id="{w.anchor}" epub:type="chapter">{NL}'
        f'<h2 class="essay-title">{inline(w.title)}{inline(title_refs(w), w)}</h2>{NL}'
        f'<p class="essay-author">{escape(author_names(w, people))}</p>{NL}'
        f'<p class="fact-line">{inline(fact_line(w, people))}</p>{NL}'
        f'<div class="essay-text">{NL}{render_blocks(w.blocks, w)}{NL}</div>{NL}</section>'
    )


ESSAY_CSS = """
/* essays */
h2.essay-title { font-size: 1.4em; margin: 1.5em 0 0.2em 0; text-align: left; }
p.essay-author { font-variant: small-caps; margin: 0 0 0.4em 0; text-indent: 0; }
p.fact-line { font-size: 0.85em; font-style: italic; margin: 0 0 1.6em 0; text-indent: 0; }
div.essay-text p { text-indent: 1.2em; margin: 0; text-align: justify; }
div.essay-text h3.section-head + p, div.essay-text hr + p, div.essay-text blockquote + p, div.essay-text > p:first-child { text-indent: 0; }
h3.section-head { font-size: 1em; font-weight: bold; text-align: center; margin: 1.4em 0 0.8em 0; }
div.essay-text blockquote { margin: 0.8em 1.5em; font-size: 0.95em; }
div.essay-text blockquote p { text-indent: 0; margin: 0 0 0.4em 0; }
blockquote.verse div.stanza { margin: 0 0 0.6em 0; }
blockquote.verse p.line { text-indent: -1.5em; padding-left: 1.5em; margin: 0; text-align: left; }
hr.break { border: none; text-align: center; margin: 1em 0; }
hr.break::after { content: "* * *"; }
section.endnotes { font-size: 0.85em; margin-top: 2em; }
section.endnotes ol { list-style: none; padding-left: 0; }
section.endnotes p { text-indent: 0; margin: 0 0 0.4em 0; }
a.noteref { vertical-align: super; font-size: 0.75em; text-decoration: none; }
p.index-entry, p.source-entry { text-indent: -1.5em; padding-left: 1.5em; margin: 0 0 0.3em 0; }
table.sources { border-collapse: collapse; font-size: 0.8em; }
table.sources td, table.sources th { border-bottom: 1px solid #999; padding: 0.2em 0.3em; vertical-align: top; text-align: left; }
"""


def _indent_css(works: list[Work]) -> str:
    used = sorted({i for w in works for b in w.blocks if b.kind == "verse" for i, _ in b.lines if i})
    return NL.join(f"blockquote.verse p.line.i{n} {{ padding-left: {1.5 + n * 0.5:g}em; }}" for n in used)


def _page(title: str, body: str, lang: str) -> bytes:
    return xhtml_page(title, body, lang)


def build(book: EssayBook, out_dir: Path) -> Path:
    cfg = book.config
    lang = cfg.get("language", "en")
    title = cfg["title"]
    subtitle = cfg.get("subtitle", "")
    works = book.works
    people = book.people
    items: list[Item] = []
    toc: list[TocEntry] = []

    css = resources.files("ebook_workshop").joinpath("style.css").read_text(encoding="utf-8")
    css += ESSAY_CSS + "\n" + _indent_css(works) + "\n"
    items.append(Item("css", "style.css", css.encode("utf-8"), "text/css", spine=False))

    cover_id = ""
    if cfg.get("cover") and (book.root / cfg["cover"]).exists():
        cover_path = book.root / cfg["cover"]
        media = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}[cover_path.suffix.lower()]
        cover_id = "cover-image"
        href = "images/cover" + cover_path.suffix.lower()
        items.append(Item(cover_id, href, cover_path.read_bytes(), media, spine=False, properties="cover-image"))
        items.append(Item("cover", "cover.xhtml", _page("Cover", f'<section class="cover" epub:type="cover">{NL}'
                                                         f'<img class="cover" src="{href}" alt="{escape(title)}"/>{NL}</section>', lang)))

    n_words = sum(w.words for w in works)
    title_body = (
        '<section class="titlepage" epub:type="titlepage">\n'
        f'<h1 class="book-title">{escape(title)}</h1>\n'
        + (f'<p class="book-subtitle">{escape(subtitle)}</p>\n' if subtitle else "")
        + (f'<p class="book-edition">{escape(cfg["label"])}</p>\n' if cfg.get("label") else "")
        + f'<p class="book-count">{len(works)} works by {len(book.authors)} authors; {n_words:,} words</p>\n'
        "</section>"
    )
    items.append(Item("titlepage", "titlepage.xhtml", _page(title, title_body, lang)))

    back = [("by-theme.xhtml", "Contents by Theme"), ("by-strand.xhtml", "Contents by Strand"),
            ("translators.xhtml", "Translators"), ("sources.xhtml", "Sources and Rights")]
    contents = ['<section class="contents" epub:type="toc">', "<h2>Contents</h2>"]
    for n, part in enumerate(book.parts, 1):
        contents.append(f'<p class="toc-period"><a href="part-{n}.xhtml">{escape(part.title)}</a></p>')
        for w in part.works:
            contents.append(f'<p class="toc-poet"><a href="{w.file}">{inline(w.title)}</a> '
                            f'<span class="toc-dates">({escape(author_names(w, people))}, {w.published if w.published >= 0 else str(-w.published) + " BCE"})</span></p>')
    for href, label in back:
        contents.append(f'<p class="toc-period"><a href="{href}">{label}</a></p>')
    contents.append("</section>")
    items.append(Item("contents", "contents.xhtml", _page("Contents", NL.join(contents), lang)))
    toc.append(TocEntry("Contents", "contents.xhtml"))

    for n, part in enumerate(book.parts, 1):
        href = f"part-{n}.xhtml"
        items.append(Item(f"part{n}", href, _page(part.title, f'<section class="part" epub:type="part">{NL}'
                                                   f'<h1 class="part-title">{escape(part.title)}</h1>{NL}</section>', lang)))
        entry = TocEntry(part.title, href)
        for w in part.works:
            items.append(Item(_id("w-" + w.anchor), w.file, _page(w.title.replace("_", ""), render_work(w, people), lang)))
            entry.children.append(TocEntry(f"{w.title.replace('_', '')} ({author_names(w, people)})", w.file))
        toc.append(entry)

    def listing(w: Work) -> str:
        return (f'<p class="index-entry"><a href="{w.file}">{inline(w.title)}</a>'
                f'<span class="index-detail"> — {escape(author_names(w, people))}, {w.published if w.published >= 0 else str(-w.published) + " BCE"}</span></p>')

    theme_body = ['<section class="index" epub:type="index">', "<h2>Contents by Theme</h2>"]
    for th in THEMES:
        ws = [w for w in works if th in w.list("themes")]
        if ws:
            theme_body.append(f'<h4 class="index-letter">{escape(th.capitalize())}</h4>')
            theme_body += [listing(w) for w in ws]
    theme_body.append("</section>")
    strand_body = ['<section class="index" epub:type="index">', "<h2>Contents by Strand</h2>"]
    for st, label in (("lineage", "Lineage"), ("branch", "Branch")):
        ws = [w for w in works if w.get("strand") == st]
        if ws:
            strand_body.append(f'<h4 class="index-letter">{label}</h4>')
            strand_body += [listing(w) for w in ws]
    strand_body.append("</section>")
    tr_body = ['<section class="index" epub:type="index">', "<h2>Translators</h2>"]
    trs = sorted({t for w in works for t in w.translators}, key=lambda s: people[s].sort_name.casefold())
    for t in trs:
        p = people[t]
        tr_body.append(f'<h4 class="index-letter">{escape(p.name)}{" (" + escape(p.dates) + ")" if p.dates else ""}</h4>')
        tr_body += [listing(w) for w in works if t in w.translators]
    tr_body.append("</section>")

    src = ['<section class="sources" epub:type="appendix">', "<h2>Sources and Rights</h2>",
           f"<p>{inline(cfg.get('rights', ''))}</p>",
           "<p>Level 1: the text is taken from a proofread transcription. Level 2: an independent transcription "
           "of the same edition was also compared and agrees word for word, or the differences are counted in the project's records.</p>"]
    for w in works:
        bits = [f"<i>{inline(w.title)}</i>", escape(author_names(w, people)), f"published {year_text(w.published)}"
                + (f" ({escape(w.get('pub_evidence'))})" if w.get("pub_evidence") else "")]
        if w.translators:
            bits.append(f"translation by {escape(_join([people[t].name for t in w.translators]))}, {w.get('translation_published')} ({escape(w.get('translation_evidence'))})")
        bits.append(f"text: {escape(w.get('source'))}")
        bits.append(f"level {w.verified}")
        src.append(f'<p class="source-entry">{"; ".join(bits)}.</p>')
    src.append("<p>Transcriptions come from Project Gutenberg and Distributed Proofreaders, Standard Ebooks and "
               "Wikisource; facts about authors and translators from Wikidata.</p></section>")

    for (href, label), body in zip(back, (theme_body, strand_body, tr_body, src)):
        items.append(Item(_id(href[:-6]), href, _page(label, NL.join(body), lang)))
        toc.append(TocEntry(label, href))

    landmarks = [Landmark("cover", "Cover", "cover.xhtml")] if cover_id else []
    landmarks += [Landmark("toc", "Contents", "contents.xhtml"),
                  Landmark("bodymatter", "Start of Content", works[0].file if works else "contents.xhtml")]
    meta = BookMeta(
        identifier=cfg["identifier"], title=title if not subtitle else f"{title}: {subtitle}", language=lang,
        editors=[cfg["editor"]] if cfg.get("editor") else [], date=str(cfg.get("date", "")),
        rights=cfg.get("rights", ""), description=cfg.get("description", ""),
        subjects=list(cfg.get("subjects", [])), cover_id=cover_id,
    )
    return write_epub(out_dir / f"{cfg.get('slug', 'essays')}-{cfg['territory']}.epub", meta, items, toc, landmarks)
