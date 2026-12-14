"""Source-file formats for poets and poems.

Both are UTF-8 text files with a small front-matter block::

    ---
    key: value
    ---
    body

Poet files (``anthology/poets/<slug>.md``): front matter generated from Wikidata
(``ebook poets sync``); the body is empty or holds a quotation extracted by locator from a
public-domain reference work (``note_locator``, ``note_author``, ``note_year``). The project
writes no prose about poets.

Poem files (``anthology/poems/<poet-slug>/<poem-slug>.txt``): the body is the verse.
One verse line per text line; a blank line separates stanzas; leading spaces are kept
as indentation (each space renders as 0.5em); ``_words_`` renders as italics.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TRUE_WORDS = {"yes", "true", "y", "1"}


class SourceError(ValueError):
    def __init__(self, path: Path, message: str):
        super().__init__(f"{path}: {message}")
        self.path = path


def split_front_matter(text: str, path: Path) -> tuple[dict[str, str], str]:
    text = text.lstrip("﻿").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise SourceError(path, "missing front matter (file must start with '---')")
    end = text.find("\n---\n", 3)
    if end == -1:
        raise SourceError(path, "front matter is not closed with '---'")
    meta: dict[str, str] = {}
    for line in text[4:end].split("\n"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise SourceError(path, f"bad front-matter line {line!r} (expected 'key: value')")
        meta[key.strip()] = value.strip()
    return meta, text[end + len("\n---\n"):]


def _line_number(value: str | None, path: Path) -> int | None:
    if not value:
        return None
    if not str(value).strip().isdigit() or int(value) < 1:
        raise SourceError(path, f"first_line_number: expected a positive whole number, got {value!r}")
    return int(value)


def _year(value: str | None, path: Path, key: str) -> int | None:
    if not value:
        return None
    match = re.search(r"-?\d{3,4}", value)
    if not match:
        raise SourceError(path, f"{key}: expected a year, got {value!r}")
    return int(match.group())


def _slug(path: Path) -> str:
    slug = path.stem
    if not SLUG_RE.match(slug):
        raise SourceError(path, "file name must be a lowercase-hyphenated slug")
    return slug


@dataclass
class Line:
    text: str
    indent: int = 0  # number of leading spaces in the source


def _list(value: str | None) -> list[str]:
    return [v.strip() for v in (value or "").split(",") if v.strip()]


def _level(value: str | None, path: Path) -> int:
    value = (value or "").strip().lower()
    if not value or value in {"no", "false", "n", "0"}:
        return 0
    if value in TRUE_WORDS - {"1"}:
        return 1
    if value in {"1", "2", "3"}:
        return int(value)
    raise SourceError(path, f"verified: expected a level 0-3, got {value!r}")


@dataclass
class Poem:
    slug: str
    poet: str
    title: str
    stanzas: list[list[Line]]
    published: int | None = None
    first_line: str = ""
    order: int = 0
    collection: str = ""
    source: str = ""
    source_url: str = ""
    verified: int = 0  # verification level 0-3 (expansion plan §3.5)
    copy_text: str = ""  # locator of the copy-text
    edition: str = ""  # citation of the print edition the text follows
    edition_year: int | None = None
    wikidata: str = ""
    forms: list[str] = field(default_factory=list)
    themes: list[str] = field(default_factory=list)
    tier: str = ""
    published_exact: bool = False  # True when `published` comes from a cited source, not an upper bound
    pub_evidence: str = ""  # the source of `published` (wikidata:Q.. P577, a title-page URL, ...)
    basis_published: int | None = None
    basis_editor_died: int | None = None
    # an excerpt (plan §1.6): the whole work's title, and the line number in the whole work of the
    # excerpt's first line (computed by code from the copy-text), shown in the margin every ten lines
    excerpt_of: str = ""
    first_line_number: int | None = None
    path: Path | None = None

    @property
    def anchor(self) -> str:
        return f"poem-{self.slug}"

    @property
    def labelled_excerpt(self) -> bool:
        """An excerpt whose own title is only a section label ("Book I", "Canto III", "XXI")."""
        return bool(self.excerpt_of) and self.title != self.excerpt_of and is_section_label(self.title)

    @property
    def display_title(self) -> str:
        """The title readers see: a bare section label is joined to the work it comes from."""
        return f"{self.excerpt_of}, {self.title}" if self.labelled_excerpt else self.title


_SECTION_WORDS = r"(?:book|buke|part|canto|epistle|section|sestiad|chapter|fytte|fitt|stave|duan|lesson|eclogue)"
_ROMAN = r"(?:(?=[ivxlc])c{0,3}(?:xc|xl|l?x{0,3})(?:ix|iv|v?i{0,3}))"
_ORDINAL = rf"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|eleuenth|{_ROMAN}|\d+)"
_SECTION_LABEL = re.compile(
    rf"^(?:{_SECTION_WORDS}\.?\s+(?:the\s+)?{_ORDINAL}|{_ORDINAL}\s+{_SECTION_WORDS}|{_ROMAN}|\d+)\.?"
    rf"(?:\s*[,.:]\s*(?:{_ORDINAL}|{_SECTION_WORDS}\s+{_ORDINAL}))?$", re.I)


def is_section_label(title: str) -> bool:
    """True for titles that only number a part of a longer work: "Book I", "Part the First, V", "XXI"."""
    return bool(_SECTION_LABEL.match(" ".join(title.replace("_", "").split())))


@dataclass
class Poet:
    slug: str
    name: str
    sort_name: str
    born: int
    died: int | None
    dates: str
    bio: list[str]  # extracted quotation paragraphs (may be empty)
    poems: list[Poem] = field(default_factory=list)
    path: Path | None = None
    wikidata: str = ""
    description: str = ""
    birthplace: str = ""
    deathplace: str = ""
    anonymous: bool = False
    note_author: str = ""
    note_year: str = ""
    note_locator: str = ""
    enwiki: str = ""
    wikisource: str = ""
    meta: dict[str, str] = field(default_factory=dict)

    @property
    def file(self) -> str:
        return f"poet-{self.slug}.xhtml"


def parse_stanzas(body: str) -> list[list[Line]]:
    stanzas: list[list[Line]] = []
    current: list[Line] = []
    for raw in body.split("\n"):
        raw = raw.rstrip().expandtabs(4)
        if not raw.strip():
            if current:
                stanzas.append(current)
                current = []
            continue
        stripped = raw.lstrip(" ")
        current.append(Line(stripped, len(raw) - len(stripped)))
    if current:
        stanzas.append(current)
    return stanzas


def load_poet(path: Path) -> Poet:
    meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    name = meta.get("name") or ""
    if not name:
        raise SourceError(path, "'name' is required")
    born = _year(meta.get("born") or meta.get("sort_year"), path, "born")
    if born is None:
        raise SourceError(path, "'born' (or 'sort_year' for anonymous work) is required for ordering")
    died = _year(meta.get("died"), path, "died")
    parts = name.rsplit(" ", 1)
    default_sort = f"{parts[1]}, {parts[0]}" if len(parts) == 2 else name
    anonymous = meta.get("anonymous", "").lower() in TRUE_WORDS
    dates = meta.get("dates") or ("" if anonymous else f"{born}–{died if died is not None else ''}")
    bio = [" ".join(p.split()) for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
    return Poet(
        slug=_slug(path),
        name=name,
        sort_name=meta.get("sort_name") or default_sort,
        born=born,
        died=died,
        dates=dates,
        bio=bio,
        path=path,
        wikidata=meta.get("wikidata", ""),
        description=meta.get("description", ""),
        birthplace=meta.get("birthplace", ""),
        deathplace=meta.get("deathplace", ""),
        anonymous=anonymous,
        note_author=meta.get("note_author", ""),
        note_year=meta.get("note_year", ""),
        note_locator=meta.get("note_locator", ""),
        enwiki=meta.get("enwiki", ""),
        wikisource=meta.get("wikisource", ""),
        meta=meta,
    )


def load_poem(path: Path, poet_slug: str) -> Poem:
    meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    stanzas = parse_stanzas(body)
    if not stanzas:
        raise SourceError(path, "poem has no text")
    title = meta.get("title") or ""
    if not title:
        raise SourceError(path, "'title' is required")
    return Poem(
        slug=_slug(path),
        poet=poet_slug,
        title=title,
        stanzas=stanzas,
        published=_year(meta.get("published"), path, "published"),
        first_line=meta.get("first_line") or stanzas[0][0].text.replace("_", ""),
        order=int(meta.get("order") or 0),
        collection=meta.get("collection", ""),
        source=meta.get("source", ""),
        source_url=meta.get("source_url", ""),
        verified=_level(meta.get("verified"), path),
        copy_text=meta.get("copy_text", ""),
        edition=meta.get("edition", ""),
        edition_year=_year(meta.get("edition_year"), path, "edition_year"),
        wikidata=meta.get("wikidata", ""),
        forms=_list(meta.get("forms")),
        themes=_list(meta.get("themes")),
        tier=meta.get("tier", ""),
        published_exact=meta.get("pub_evidence", "").startswith("wikidata:"),
        pub_evidence=meta.get("pub_evidence", ""),
        basis_published=_year(meta.get("basis_published"), path, "basis_published"),
        basis_editor_died=_year(meta.get("basis_editor_died"), path, "basis_editor_died"),
        excerpt_of=meta.get("excerpt_of", ""),
        first_line_number=_line_number(meta.get("first_line_number"), path),
        path=path,
    )
