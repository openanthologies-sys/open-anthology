"""A small, dependency-free EPUB 3 writer.

Writes an EPUB 3 package with an EPUB 3 navigation document plus an EPUB 2 NCX,
which older Kindle firmware and some converters still read.
"""

from __future__ import annotations

import datetime
import os
import zipfile
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

XHTML = "application/xhtml+xml"
# Vocabulary prefixes used in epub:type values (z3998:poem etc.) must be declared.
EPUB_PREFIXES = "z3998: http://www.daisy.org/z3998/2012/vocab/structure/#"


@dataclass
class Item:
    id: str  # must be an XML NCName (start with a letter)
    href: str  # relative to OEBPS/
    data: bytes
    media_type: str = XHTML
    spine: bool = True
    properties: str = ""


@dataclass
class TocEntry:
    title: str
    href: str
    children: list["TocEntry"] = field(default_factory=list)


@dataclass
class Landmark:
    type: str  # epub:type, e.g. "toc", "bodymatter", "index"
    title: str
    href: str


@dataclass
class BookMeta:
    identifier: str
    title: str
    language: str = "en"
    editors: list[str] = field(default_factory=list)
    authors: list[str] = field(default_factory=list)
    publisher: str = ""
    date: str = ""
    rights: str = ""
    description: str = ""
    subjects: list[str] = field(default_factory=list)
    cover_id: str = ""  # manifest id of the cover image, for the EPUB 2 <meta name="cover"/> fallback


def xhtml_page(title: str, body: str, lang: str = "en", css: str = "style.css") -> bytes:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<!DOCTYPE html>\n"
        f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
        f'epub:prefix="{EPUB_PREFIXES}" xml:lang="{lang}" lang="{lang}">\n'
        f"<head>\n<meta charset=\"UTF-8\"/>\n<title>{escape(title)}</title>\n"
        f'<link rel="stylesheet" type="text/css" href="{css}"/>\n</head>\n'
        f"<body>\n{body}\n</body>\n</html>\n"
    ).encode("utf-8")


def build_epoch() -> int:
    """Timestamp for a reproducible build: SOURCE_DATE_EPOCH, else the last commit's time."""
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        return int(epoch)
    try:
        import subprocess

        out = subprocess.run(["git", "log", "-1", "--format=%ct"], capture_output=True, text=True,
                             cwd=os.path.dirname(__file__), timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            return int(out.stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return 1767225600  # 2026-01-01T00:00:00Z


def _modified() -> str:
    now = datetime.datetime.fromtimestamp(build_epoch(), datetime.timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%SZ")


def _opf(meta: BookMeta, items: list[Item]) -> str:
    md = [
        f'<dc:identifier id="bookid">{escape(meta.identifier)}</dc:identifier>',
        f"<dc:title>{escape(meta.title)}</dc:title>",
        f"<dc:language>{escape(meta.language)}</dc:language>",
    ]
    for i, name in enumerate(meta.authors, 1):
        md.append(f'<dc:creator id="aut{i}">{escape(name)}</dc:creator>')
        md.append(f'<meta refines="#aut{i}" property="role" scheme="marc:relators">aut</meta>')
    for i, name in enumerate(meta.editors, 1):
        md.append(f'<dc:creator id="edt{i}">{escape(name)}</dc:creator>')
        md.append(f'<meta refines="#edt{i}" property="role" scheme="marc:relators">edt</meta>')
    for tag, value in (
        ("publisher", meta.publisher),
        ("date", meta.date),
        ("rights", meta.rights),
        ("description", meta.description),
    ):
        if value:
            md.append(f"<dc:{tag}>{escape(value)}</dc:{tag}>")
    md += [f"<dc:subject>{escape(s)}</dc:subject>" for s in meta.subjects]
    md.append(f'<meta property="dcterms:modified">{_modified()}</meta>')
    if meta.cover_id:
        md.append(f'<meta name="cover" content="{escape(meta.cover_id)}"/>')  # Kindle, Calibre

    manifest = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
    ]
    for it in items:
        props = f' properties="{it.properties}"' if it.properties else ""
        manifest.append(
            f'<item id="{it.id}" href="{escape(it.href)}" media-type="{it.media_type}"{props}/>'
        )
    spine = [f'<itemref idref="{it.id}"/>' for it in items if it.spine]

    nl = "\n    "
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" '
        f'unique-identifier="bookid" xml:lang="{meta.language}">\n'
        '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f"    {nl.join(md)}\n  </metadata>\n"
        f"  <manifest>\n    {nl.join(manifest)}\n  </manifest>\n"
        f'  <spine toc="ncx">\n    {nl.join(spine)}\n  </spine>\n'
        "</package>\n"
    )


def _nav_list(entries: list[TocEntry], depth: int = 0) -> str:
    pad = "  " * (depth + 1)
    out = [f"{pad}<ol>"]
    for e in entries:
        link = f'<a href="{escape(e.href)}">{escape(e.title)}</a>'
        if e.children:
            out.append(f"{pad}  <li>{link}\n{_nav_list(e.children, depth + 2)}\n{pad}  </li>")
        else:
            out.append(f"{pad}  <li>{link}</li>")
    out.append(f"{pad}</ol>")
    return "\n".join(out)


def _nav(meta: BookMeta, toc: list[TocEntry], landmarks: list[Landmark]) -> bytes:
    marks = "\n".join(
        f'      <li><a epub:type="{m.type}" href="{escape(m.href)}">{escape(m.title)}</a></li>'
        for m in landmarks
    )
    body = (
        '<nav epub:type="toc" id="toc">\n  <h1>Contents</h1>\n'
        f"{_nav_list(toc)}\n</nav>\n"
        '<nav epub:type="landmarks" id="landmarks" hidden="hidden">\n  <h2>Landmarks</h2>\n'
        f"    <ol>\n{marks}\n    </ol>\n</nav>"
    )
    return xhtml_page("Contents", body, meta.language)


def _ncx(meta: BookMeta, toc: list[TocEntry]) -> str:
    counter = 0
    order_by_src: dict[str, int] = {}

    def depth(entries: list[TocEntry]) -> int:
        return 1 + max((depth(e.children) for e in entries if e.children), default=0)

    def points(entries: list[TocEntry], level: int) -> list[str]:
        nonlocal counter
        out = []
        for e in entries:
            if e.href not in order_by_src:
                order_by_src[e.href] = len(order_by_src) + 1
            counter += 1
            pad = "  " * level
            out.append(
                f'{pad}<navPoint id="np{counter}" playOrder="{order_by_src[e.href]}">'
                f"<navLabel><text>{escape(e.title)}</text></navLabel>"
                f'<content src="{escape(e.href)}"/>'
            )
            out += points(e.children, level + 1)
            out.append(f"{pad}</navPoint>")
        return out

    nav_points = "\n".join(points(toc, 2))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="{meta.language}">\n'
        "  <head>\n"
        f'    <meta name="dtb:uid" content="{escape(meta.identifier)}"/>\n'
        f'    <meta name="dtb:depth" content="{depth(toc) if toc else 1}"/>\n'
        '    <meta name="dtb:totalPageCount" content="0"/>\n'
        '    <meta name="dtb:maxPageNumber" content="0"/>\n'
        "  </head>\n"
        f"  <docTitle><text>{escape(meta.title)}</text></docTitle>\n"
        f"  <navMap>\n{nav_points}\n  </navMap>\n"
        "</ncx>\n"
    )


CONTAINER = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
    '  <rootfiles>\n'
    '    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>\n'
    "  </rootfiles>\n"
    "</container>\n"
)


def write_epub(
    path: Path,
    meta: BookMeta,
    items: list[Item],
    toc: list[TocEntry],
    landmarks: list[Landmark],
) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Reproducible: fixed timestamp and permissions on every entry, fixed order.
    stamp = datetime.datetime.fromtimestamp(max(build_epoch(), 315532800), datetime.timezone.utc).timetuple()[:6]

    def entry(name: str, data, method: int) -> tuple[zipfile.ZipInfo, bytes]:
        info = zipfile.ZipInfo(name, date_time=stamp)
        info.compress_type = method
        info.external_attr = 0o644 << 16
        info.create_system = 0
        return info, data.encode("utf-8") if isinstance(data, str) else data

    with zipfile.ZipFile(path, "w") as z:
        # The mimetype entry must come first and be stored uncompressed.
        z.writestr(*entry("mimetype", b"application/epub+zip", zipfile.ZIP_STORED))
        deflate = zipfile.ZIP_DEFLATED
        z.writestr(*entry("META-INF/container.xml", CONTAINER, deflate))
        z.writestr(*entry("OEBPS/content.opf", _opf(meta, items), deflate))
        z.writestr(*entry("OEBPS/nav.xhtml", _nav(meta, toc, landmarks), deflate))
        z.writestr(*entry("OEBPS/toc.ncx", _ncx(meta, toc), deflate))
        for it in items:
            # images are already compressed: store them byte for byte
            method = zipfile.ZIP_STORED if it.media_type.startswith("image/") else deflate
            z.writestr(*entry(f"OEBPS/{it.href}", it.data, method))
    return path
