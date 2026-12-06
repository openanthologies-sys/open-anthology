"""Command line: ``python -m ebook_workshop <command>`` (or ``uv run ebook <command>``)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import anthology, check


def cmd_build(args: argparse.Namespace) -> int:
    anth = anthology.load(args.source, args.territory)
    epub = anthology.build(anth, args.out)
    poems = anth.poems
    unverified = sum(not p.verified for p in poems)
    print(f"Built {epub}  ({len(poems)} poems, {len(anth.poets)} poets, territory={args.territory})")
    if unverified:
        print(f"  {unverified} poem(s) not yet verified against a source edition")
    for ex in anth.excluded:
        print(f"  excluded {ex.poem.poet}/{ex.poem.slug}: {ex.reason}")
    if args.check:
        return _check(epub)
    return 0


def _check(epub: Path) -> int:
    problems = check.structural_check(epub)
    for p in problems:
        print(f"  ERROR {p}")
    print(f"Structural check: {'OK' if not problems else f'{len(problems)} problem(s)'}")
    code = check.run_epubcheck(epub)
    if code is None:
        print("EPUBCheck: not installed (set EPUBCHECK_JAR or put epubcheck on PATH) - skipped")
    else:
        print(f"EPUBCheck: {'OK' if code == 0 else f'failed (exit {code})'}")
    return 1 if problems or code else 0


def cmd_check(args: argparse.Namespace) -> int:
    return _check(args.epub)


def cmd_kindle(args: argparse.Namespace) -> int:
    out = check.to_azw3(args.epub)
    if out is None:
        print(
            "Calibre's ebook-convert was not found.\n"
            "Install Calibre for AZW3 sideloading, or send the EPUB itself with Send to Kindle\n"
            "(Amazon converts EPUB on its side)."
        )
        return 1
    print(f"Wrote {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(prog="ebook", description="Build and check Kindle-ready EPUBs.")
    sub = ap.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="build the anthology EPUB")
    b.add_argument("source", nargs="?", type=Path, default=Path("anthology"))
    b.add_argument("-o", "--out", type=Path, default=Path("build"))
    b.add_argument(
        "--territory",
        choices=["life70", "us", "world"],
        default="life70",
        help="life70 = PD in the US and under life+70; us = PD in the US only; world = old name for life70",
    )
    b.add_argument("--check", action="store_true", help="run checks after building")
    b.set_defaults(func=cmd_build)

    c = sub.add_parser("check", help="structural check + EPUBCheck (if installed)")
    c.add_argument("epub", type=Path)
    c.set_defaults(func=cmd_check)

    k = sub.add_parser("kindle", help="convert an EPUB to AZW3 with Calibre")
    k.add_argument("epub", type=Path)
    k.set_defaults(func=cmd_kindle)

    args = ap.parse_args(argv)
    return args.func(args)
