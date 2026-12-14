"""Build a poetry anthology EPUB from an ``anthology/`` source folder.

Layout::

    anthology/
      book.toml               title, identifier, periods, as_of year
      poets/<poet>.md         poet headnote + dates
      poems/<poet>/<poem>.txt one poem per file
      style.css               (optional) overrides the packaged stylesheet
"""

from __future__ import annotations

import re
import tomllib
import unicodedata
from dataclasses import dataclass, field
from html import escape
from importlib import resources
from pathlib import Path

from . import rights
from .epub import BookMeta, Item, Landmark, TocEntry, write_epub, xhtml_page
from .sources import Line, Poem, Poet, SourceError, load_poem, load_poet

NL = "\n"
INDENT_EM = 0.5  # rendered width of one leading space in the source
HANG_EM = 2.0  # hanging indent for wrapped long lines


@dataclass
class Period:
    title: str
    until: int | None = None  # poets born before this year belong here
    intro: str = ""
    poets: list[Poet] = field(default_factory=list)


@dataclass
class Excluded:
    poem: Poem
    reason: str


@dataclass
class Anthology:
    root: Path
    config: dict
    periods: list[Period]
    excluded: list[Excluded]

    @property
    def poets(self) -> list[Poet]:
        return [p for period in self.periods for p in period.poets]

    @property
    def poems(self) -> list[Poem]:
        return [poem for poet in self.poets for poem in poet.poems]


def selected(poem: Poem, poet: Poet, sel: dict) -> bool:
    """Selection file filter (plan §2.2): include.tier / forms / themes / poets / works."""
    inc, exc = sel.get("include", {}), sel.get("exclude", {})
    if inc.get("tier") and poem.tier not in inc["tier"]:
        return False
    if inc.get("min_level") and poem.verified < int(inc["min_level"]):
        return False
    if inc.get("forms") and not set(poem.forms) & set(inc["forms"]):
        return False
    if inc.get("themes") and not set(poem.themes) & set(inc["themes"]):
        return False
    if inc.get("poets") and poet.slug not in inc["poets"]:
        return False
    if inc.get("works") and f"{poet.slug}/{poem.slug}" not in inc["works"]:
        return False
    if f"{poet.slug}/{poem.slug}" in exc.get("works", []) or poet.slug in exc.get("poets", []):
        return False
    return True


def load(root: Path, territory: str = "life70", selection: Path | None = None) -> Anthology:
    territory = rights.canonical_territory(territory)
    config = tomllib.loads((root / "book.toml").read_text(encoding="utf-8"))
    sel = tomllib.loads(selection.read_text(encoding="utf-8")) if selection else {}
    # a selection may widen or narrow its filter for one territory (`[territories.life70.include]`)
    sel_t = sel.get("territories", {}).get(territory, {})
    if sel_t.get("include"):
        sel = {**sel, "include": {**sel.get("include", {}), **sel_t["include"]}}
    for key in ("title", "subtitle", "slug", "description"):
        if key in sel:
            config[key] = sel[key]
    as_of = int(config.get("as_of", 2026))
    traps = rights.load_traps(root / "rights_notes.toml")
    edition_cfg = config.get("editions", {}).get(territory, {})
    config = {**config, **edition_cfg, "territory": territory}

    poets: dict[str, Poet] = {}
    for f in sorted((root / "poets").glob("*.md")):
        poet = load_poet(f)
        poets[poet.slug] = poet

    excluded: list[Excluded] = []
    poems_dir = root / "poems"
    for d in sorted(p for p in poems_dir.iterdir() if p.is_dir()) if poems_dir.exists() else []:
        poet = poets.get(d.name)
        if poet is None:
            raise SourceError(d, f"no matching poets/{d.name}.md")
        for f in sorted(d.glob("*.txt")):
            poem = load_poem(f, poet.slug)
            if sel and not selected(poem, poet, sel):
                continue
            work = rights.Work(
                published=poem.published,
                died=poet.died,
                anonymous=poet.anonymous,
                edition=poem.edition,
                edition_year=poem.edition_year,
                basis_published=poem.basis_published,
                basis_editor_died=poem.basis_editor_died,
                poet=poet.slug,
            )
            ok, reason = rights.allowed(territory, poem.published, poet.died, as_of, work=work, traps=traps)
            held = next((h for h in config.get("held_editions", []) if h["match"] in poem.edition), None)
            if ok and held:
                ok, reason = False, f"copy-text edition held by the owner: {held['reason']}"
            if ok and not poem.pub_evidence.strip():
                # a year must come from a source (a Wikidata P577, a title page): owner, 2026-12
                ok, reason = False, "publication year has no pub_evidence"
            if ok:
                poet.poems.append(poem)
            else:
                excluded.append(Excluded(poem, reason))

    for poet in poets.values():
        poet.poems.sort(key=lambda p: (p.order, p.published or 9999, p.title))
        seen: set[str] = set()
        for p in poet.poems:
            if p.anchor in seen:
                raise SourceError(p.path, "duplicate poem slug")
            seen.add(p.anchor)

    periods = [Period(**pc) for pc in config.get("periods", [])] or [Period("Poems")]
    ordered = sorted((p for p in poets.values() if p.poems), key=lambda p: (p.born, p.sort_name))
    for poet in ordered:
        for period in periods:
            if period.until is None or poet.born < period.until:
                period.poets.append(poet)
                break
        else:
            raise SourceError(poet.path, f"born {poet.born} falls after the last period")
    periods = [p for p in periods if p.poets]
    return Anthology(root, config, periods, excluded)


# ---------------------------------------------------------------- rendering

_ITALIC = re.compile(r"(?<![\w_])_(?=\S)(.+?)(?<=\S)_(?![\w_])")


def inline(text: str) -> str:
    return _ITALIC.sub(r"<i>\1</i>", escape(text, quote=False))


def _indent_class(line: Line) -> str:
    return f"line i{line.indent}" if line.indent else "line"


def render_poem(poem: Poem) -> str:
    out = [
        f'<section class="poem" id="{poem.anchor}" epub:type="z3998:poem">',
        f'<h3 class="poem-title">{inline(poem.display_title)}</h3>',
    ]
    if poem.excerpt_of and (poem.excerpt_of == poem.title or poem.labelled_excerpt):  # title names the work
        out.append('<p class="excerpt-of">an excerpt</p>')
    elif poem.excerpt_of:
        out.append(f'<p class="excerpt-of">from <i>{inline(poem.excerpt_of)}</i></p>')
    n = poem.first_line_number
    for stanza in poem.stanzas:
        out.append('<div class="stanza">')
        for l in stanza:
            num = ""
            if n is not None:
                if n % 10 == 0:
                    num = f'<span class="lineno" aria-hidden="true">{n}</span>'
                n += 1
            out.append(f'<p class="{_indent_class(l)}">{inline(l.text)}{num}</p>')
        out.append("</div>")
    if poem.published and poem.published_exact:
        out.append(f'<p class="pub-date">{poem.published}</p>')
    out.append("</section>")
    return "\n".join(out)


def render_poet(poet: Poet) -> str:
    from .notes import fact_line

    head = [] if poet.anonymous else [f'<p class="fact-line">{escape(fact_line(poet.meta | {"name": poet.name}))}</p>']
    if poet.bio:
        quote = NL.join(f"<p>{inline(p)}</p>" for p in poet.bio)
        head.append(f'<blockquote class="period-note">{NL}{quote}{NL}'
                    f'<p class="attribution">— {escape(poet.note_author)}, {escape(poet.note_year)}</p>{NL}</blockquote>')
    links = []
    if poet.enwiki:
        links.append(f'<a href="https://en.wikipedia.org/wiki/{quote_url(poet.enwiki)}">Wikipedia</a>')
    if poet.wikisource:
        links.append(f'<a href="https://en.wikisource.org/wiki/{quote_url(poet.wikisource)}">Wikisource</a>')
    if poet.wikidata:
        links.append(f'<a href="https://www.wikidata.org/wiki/{poet.wikidata}">Wikidata</a>')
    if links:
        head.append(f'<p class="poet-links">{" · ".join(links)}</p>')
    poems = (NL + NL).join(render_poem(p) for p in poet.poems)
    dates = f'<p class="poet-dates">{escape(poet.dates)}</p>{NL}' if poet.dates else ""
    return (
        f'<section class="poet" id="poet-{poet.slug}" epub:type="chapter">{NL}'
        f'<h2 class="poet-name">{escape(poet.name)}</h2>{NL}{dates}'
        f'<div class="headnote">{NL}' + NL.join(head) + f'{NL}</div>{NL}{NL}{poems}{NL}</section>'
    )


def quote_url(title: str) -> str:
    from urllib.parse import quote

    return escape(quote(title.replace(" ", "_")))


def indent_css(poems: list[Poem]) -> str:
    used = sorted({l.indent for p in poems for s in p.stanzas for l in s if l.indent})
    return "\n".join(
        f"p.line.i{n} {{ padding-left: {HANG_EM + n * INDENT_EM:g}em; }}" for n in used
    )


def _sort_key(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"^[^\w]+", "", text)
    return text.casefold()


def _index_page(title: str, entries: list[tuple[str, str, str]], lang: str) -> bytes:
    """entries: (label, detail, href). Grouped under initial letters."""
    entries = sorted(entries, key=lambda e: (_sort_key(e[0]), e[1]))
    out = [f'<section class="index" epub:type="index">', f"<h2>{escape(title)}</h2>"]
    letter = None
    for label, detail, href in entries:
        initial = (_sort_key(label)[:1] or "#").upper()
        if initial != letter:
            letter = initial
            out.append(f'<h4 class="index-letter">{escape(letter)}</h4>')
        out.append(
            f'<p class="index-entry"><a href="{escape(href)}">{inline(label)}</a>'
            f'<span class="index-detail"> — {escape(detail)}</span></p>'
        )
    out.append("</section>")
    return xhtml_page(title, "\n".join(out), lang)


def build(anth: Anthology, out_dir: Path) -> Path:
    cfg = anth.config
    lang = cfg.get("language", "en")
    title = cfg["title"]
    subtitle = cfg.get("subtitle", "")

    items: list[Item] = []
    toc: list[TocEntry] = []
    poems = anth.poems

    # Stylesheet
    css_path = anth.root / "style.css"
    css = (
        css_path.read_text(encoding="utf-8")
        if css_path.exists()
        else resources.files("ebook_workshop").joinpath("style.css").read_text(encoding="utf-8")
    )
    css += "\n/* generated indentation levels */\n" + indent_css(poems) + "\n"
    items.append(Item("css", "style.css", css.encode("utf-8"), "text/css", spine=False))

    # Cover (optional): the image as given, never re-encoded, and a first page that shows it
    cover_id = ""
    if cfg.get("cover"):
        cover_path = anth.root / cfg["cover"]
        media = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}.get(cover_path.suffix.lower())
        if media is None:
            raise ValueError(f"cover must be a JPEG or PNG: {cover_path}")
        cover_id = "cover-image"
        href = "images/cover" + cover_path.suffix.lower()
        items.append(Item(cover_id, href, cover_path.read_bytes(), media, spine=False, properties="cover-image"))
        cover_body = (
            '<section class="cover" epub:type="cover">' + NL
            + f'<img class="cover" src="{href}" alt="{escape(title)}"/>' + NL + "</section>"
        )
        items.append(Item("cover", "cover.xhtml", xhtml_page("Cover", cover_body, lang)))

    # Title page
    editor = cfg.get("editor", "")
    title_body = (
        '<section class="titlepage" epub:type="titlepage">\n'
        f'<h1 class="book-title">{escape(title)}</h1>\n'
        + (f'<p class="book-subtitle">{escape(subtitle)}</p>\n' if subtitle else "")
        + (f'<p class="book-editor">Edited by {escape(editor)}</p>\n' if editor else "")
        + (f'<p class="book-edition">{escape(cfg["label"])}</p>\n' if cfg.get("label") else "")
        + f'<p class="book-count">{len(poems)} poems by {len(anth.poets)} poets</p>\n'
        "</section>"
    )
    items.append(Item("titlepage", "titlepage.xhtml", xhtml_page(title, title_body, lang)))

    # Contents (HTML, in the reading order: Kindle shows it as the "Contents" landmark)
    contents = ['<section class="contents" epub:type="toc">', "<h2>Contents</h2>"]
    for n, period in enumerate(anth.periods, 1):
        contents.append(f'<p class="toc-period"><a href="part-{n}.xhtml">{escape(period.title)}</a></p>')
        for poet in period.poets:
            contents.append(
                f'<p class="toc-poet"><a href="{poet.file}">{escape(poet.name)}</a> '
                f'<span class="toc-dates">({escape(poet.dates)})</span></p>'
            )
    contents.append('<p class="toc-period"><a href="index-first-lines.xhtml">Index of First Lines</a></p>')
    contents.append('<p class="toc-period"><a href="index-titles.xhtml">Index of Titles</a></p>')
    contents.append('<p class="toc-period"><a href="index-poets.xhtml">Index of Poets</a></p>')
    contents.append('<p class="toc-period"><a href="sources.xhtml">Sources and Rights</a></p>')
    contents.append("</section>")
    items.append(Item("contents", "contents.xhtml", xhtml_page("Contents", "\n".join(contents), lang)))
    toc.append(TocEntry("Contents", "contents.xhtml"))

    # Periods and poets
    for n, period in enumerate(anth.periods, 1):
        part_href = f"part-{n}.xhtml"
        intro = "\n".join(f"<p>{inline(p.strip())}</p>" for p in period.intro.split("\n\n") if p.strip())
        part_body = (
            f'<section class="part" epub:type="part">\n<h1 class="part-title">{escape(period.title)}</h1>\n'
            f"{intro}\n</section>"
        )
        items.append(Item(f"part{n}", part_href, xhtml_page(period.title, part_body, lang)))
        part_entry = TocEntry(period.title, part_href)
        for poet in period.poets:
            items.append(Item(f"poet-{poet.slug}", poet.file, xhtml_page(poet.name, render_poet(poet), lang)))
            part_entry.children.append(
                TocEntry(
                    poet.name,
                    poet.file,
                    [TocEntry(p.display_title.replace("_", ""), f"{poet.file}#{p.anchor}") for p in poet.poems],
                )
            )
        toc.append(part_entry)

    # Indexes
    first_lines = [(p.first_line, poet.name, f"{poet.file}#{p.anchor}") for poet in anth.poets for p in poet.poems]
    titles = [(p.display_title, poet.name, f"{poet.file}#{p.anchor}") for poet in anth.poets for p in poet.poems]
    poet_idx = [(poet.sort_name, poet.dates, poet.file) for poet in anth.poets]
    for ident, href, label, entries in (
        ("idx-first", "index-first-lines.xhtml", "Index of First Lines", first_lines),
        ("idx-titles", "index-titles.xhtml", "Index of Titles", titles),
        ("idx-poets", "index-poets.xhtml", "Index of Poets", poet_idx),
    ):
        items.append(Item(ident, href, _index_page(label, entries, lang)))
        toc.append(TocEntry(label, href))

    # Sources and rights
    src = [
        '<section class="sources" epub:type="appendix">',
        "<h2>Sources and Rights</h2>",
        f"<p>{inline(cfg.get('rights', ''))}</p>",
    ]
    src.append("<p>Each entry gives the edition the text follows and its verification level: "
               "1, taken from a proofread transcription; 2, also agrees word for word with an independent "
               "transcription; 3, also checked against a scan of the named edition.</p>")
    for poet in anth.poets:
        src.append(f'<h4>{escape(poet.name)}</h4>')
        for p in poet.poems:
            bits = [f"<i>{inline(p.display_title)}</i>"]
            if p.edition or p.source:
                bits.append(inline(p.edition or p.source))
            bits.append(f"Level {p.verified}" if p.verified else '<span class="unverified">[text not yet verified]</span>')
            src.append(f'<p class="source-entry">{". ".join(bits)}.</p>')
    src.append("<p>Transcriptions come from Project Gutenberg and Distributed Proofreaders, Standard Ebooks, "
               "Wikisource and Literature in Context; facts about poets from Wikidata. Quotations in poet notes "
               "are from J. W. Cousin, <i>A Short Biographical Dictionary of English Literature</i> (1910).</p>")
    src.append("</section>")
    items.append(Item("sources", "sources.xhtml", xhtml_page("Sources and Rights", "\n".join(src), lang)))
    toc.append(TocEntry("Sources and Rights", "sources.xhtml"))

    first_poet = anth.poets[0].file if anth.poets else "contents.xhtml"
    landmarks = [Landmark("cover", "Cover", "cover.xhtml")] if cover_id else []
    landmarks += [
        Landmark("toc", "Contents", "contents.xhtml"),
        Landmark("bodymatter", "Start of Content", first_poet),
        Landmark("index", "Index of First Lines", "index-first-lines.xhtml"),
    ]
    meta = BookMeta(
        identifier=cfg["identifier"],
        title=title if not subtitle else f"{title}: {subtitle}",
        language=lang,
        editors=[editor] if editor else [],
        publisher=cfg.get("publisher", ""),
        date=str(cfg.get("date", "")),
        rights=cfg.get("rights", ""),
        description=cfg.get("description", ""),
        subjects=list(cfg.get("subjects", [])),
        cover_id=cover_id,
    )
    name = f"{cfg.get('slug', 'anthology')}-{cfg['territory']}.epub"
    return write_epub(out_dir / name, meta, items, toc, landmarks)
