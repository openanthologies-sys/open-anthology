"""EPUB checks: fast built-in structural checks, plus EPUBCheck and Calibre when installed."""

from __future__ import annotations

import os
import posixpath
import shutil
import subprocess
import zipfile
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree as ET

OPF_NS = "{http://www.idpf.org/2007/opf}"
XML_EXT = (".xhtml", ".html", ".opf", ".ncx", ".xml")


def structural_check(epub: Path) -> list[str]:
    """Return a list of problems (empty = OK)."""
    problems: list[str] = []
    with zipfile.ZipFile(epub) as z:
        infos = z.infolist()
        if not infos or infos[0].filename != "mimetype":
            problems.append("'mimetype' must be the first zip entry")
        elif infos[0].compress_type != zipfile.ZIP_STORED:
            problems.append("'mimetype' must be stored uncompressed")
        elif z.read("mimetype") != b"application/epub+zip":
            problems.append("'mimetype' has wrong content")

        names = set(z.namelist())
        trees: dict[str, ET.Element] = {}
        for name in sorted(names):
            if name.endswith(XML_EXT):
                try:
                    trees[name] = ET.fromstring(z.read(name))
                except ET.ParseError as e:
                    problems.append(f"{name}: not well-formed XML ({e})")

        opf = trees.get("OEBPS/content.opf")
        if opf is None:
            problems.append("OEBPS/content.opf missing")
            return problems
        for item in opf.iter(f"{OPF_NS}item"):
            href = "OEBPS/" + item.get("href", "")
            if href not in names:
                problems.append(f"manifest item missing from zip: {href}")

        ids: dict[str, set[str]] = {
            name: {el.get("id") for el in tree.iter() if el.get("id")} for name, tree in trees.items()
        }
        for name, tree in trees.items():
            if not name.endswith((".xhtml", ".ncx")):
                continue
            base = posixpath.dirname(name)
            for el in tree.iter():
                link = el.get("href") if el.tag.endswith("}a") else el.get("src") if el.tag.endswith("}content") else None
                if not link or "://" in link or link.startswith("mailto:"):
                    continue
                file_part, _, frag = link.partition("#")
                target = posixpath.normpath(posixpath.join(base, unquote(file_part))) if file_part else name
                if target not in names:
                    problems.append(f"{name}: broken link {link!r}")
                elif frag and frag not in ids.get(target, set()):
                    problems.append(f"{name}: link {link!r} points to a missing id")
    return problems


def find_epubcheck() -> list[str] | None:
    jar = os.environ.get("EPUBCHECK_JAR")
    if jar and Path(jar).exists() and shutil.which("java"):
        return ["java", "-jar", jar]
    exe = shutil.which("epubcheck")
    return [exe] if exe else None


def run_epubcheck(epub: Path) -> int | None:
    """Run EPUBCheck if available. Returns its exit code, or None if not installed."""
    cmd = find_epubcheck()
    if cmd is None:
        return None
    return subprocess.run([*cmd, str(epub)]).returncode


def find_ebook_convert() -> str | None:
    exe = shutil.which("ebook-convert")
    if exe:
        return exe
    for candidate in (
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Calibre2" / "ebook-convert.exe",
        Path("/Applications/calibre.app/Contents/MacOS/ebook-convert"),
    ):
        if candidate.exists():
            return str(candidate)
    return None


def to_azw3(epub: Path) -> Path | None:
    """Convert to AZW3 (for USB sideloading) with Calibre, if installed."""
    exe = find_ebook_convert()
    if exe is None:
        return None
    out = epub.with_suffix(".azw3")
    subprocess.run([exe, str(epub), str(out)], check=True)
    return out
