"""Command line: ``python -m ebook_workshop <command>`` (or ``uv run ebook <command>``)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import anthology, check


def cmd_build(args: argparse.Namespace) -> int:
    anth = anthology.load(args.source, args.territory, args.selection)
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


def cmd_import(args: argparse.Namespace) -> int:
    from . import importer
    from .fetch import Fetcher

    f = Fetcher(offline=args.offline)
    if args.batch:
        return importer.import_batch(args.batch, f, only=args.only)
    if not args.locator or not args.poet:
        print("give a locator and --poet, or --batch FILE")
        return 2
    meta = {k: v for k, v in (kv.split("=", 1) for kv in args.meta)}
    paths = importer.import_poem(
        args.locator, args.poet, f, witnesses=args.witness, slug=args.slug, title=args.title,
        title_from=args.title_from, extra_meta=meta,
    )
    print(f"wrote {paths.poem}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    from . import report
    from .fetch import Fetcher

    return report.verify_all(Fetcher(offline=args.offline), args.poems, args.out)


def cmd_adjudicate(args: argparse.Namespace) -> int:
    from . import adjudicate as A
    from .importer import ANTHOLOGY

    def poems(ids):
        if ids:
            return [ANTHOLOGY / "poems" / f"{i}.txt" for i in ids]
        return sorted((ANTHOLOGY / "poems").glob("*/*.txt"))

    if args.action == "draft":
        n = 0
        for p in poems(args.poems):
            got = A.draft_poem(p)
            if got:
                cats = {}
                for a in got:
                    cats[a["category"]] = cats.get(a["category"], 0) + 1
                print(f"{p.parent.name}/{p.stem}: {len(got)} drafted ({', '.join(f'{k} {v}' for k, v in sorted(cats.items()))})")
            n += len(got)
        print(f"{n} drafted; {A.review_sheet()} awaiting review in {A.REVIEW.relative_to(A.REPO)}")
    elif args.action == "ui":
        from . import review_ui

        review_ui.serve(args.by or review_ui.default_by())
    elif args.action == "accept":
        if not args.by or not args.poems:
            print("accept needs poem ids and --by NAME (the person accepting)")
            return 2
        for p in poems(args.poems):
            n, level = A.accept(p, args.by, args.category or None, args.key or None)
            print(f"{p.parent.name}/{p.stem}: {n} accepted; level {level}")
        A.review_sheet()
    else:
        print(f"{A.review_sheet()} drafted adjudications awaiting review in {A.REVIEW.relative_to(A.REPO)}")
    return 0


def cmd_find(args: argparse.Namespace) -> int:
    from . import discover
    from .fetch import Fetcher

    return discover.find(Fetcher(), args.source, args.text, args.context)


def cmd_canon(args: argparse.Namespace) -> int:
    from . import canon
    from .fetch import Fetcher

    f = Fetcher(offline=args.offline)
    if args.action == "index":
        for name, n in canon.run_indexers(f).items():
            print(f"{name}: {n} entries")
        print(f"wikidata-poems: {len(canon.wikidata_poems(f))} poems")
    elif args.action == "works":
        print(f"{len(canon.build_works())} works")
    elif args.action == "present":
        print(canon.match_present(f, with_pageviews=not args.no_pageviews))
    elif args.action == "score":
        rows = canon.score()
        print(f"{len(rows)} works scored; suggested core: {sum(r['suggested_tier'] == 'core' for r in rows)}")
    elif args.action == "coverage":
        return canon.coverage_report(args.selection)
    elif args.action == "choose":
        from . import choose

        out = Path(args.out) if args.out else choose.OUT
        rows = choose.choose(args.n, args.per_poet, out=out, present_reserve=args.present_reserve,
                             require_located=args.require_located,
                             overrides=Path(args.overrides) if args.overrides else None)
        print(f"{len(rows)} rows in {out}")
        return canon.coverage_report(str(out))
    return 0


def cmd_draft(args: argparse.Namespace) -> int:
    from . import draft
    from .canon import read_csv
    from .fetch import Fetcher

    ids = list(args.works)
    if args.from_csv:
        ids += [r["work_id"] for r in read_csv(args.from_csv)]
    draft.draft(Fetcher(offline=args.offline), ids, args.out, tier=args.tier)
    return 0


def cmd_locate(args: argparse.Namespace) -> int:
    from . import locate
    from .canon import read_csv
    from .fetch import Fetcher

    ids = list(args.works)
    if args.from_csv:
        ids += [r["work_id"] for r in read_csv(args.from_csv) if r.get("chosen_for") != "excluded"]
    print(locate.write_batch(Fetcher(offline=args.offline), ids, args.out, tier=args.tier))
    return 0


def cmd_poets(args: argparse.Namespace) -> int:
    from . import canon
    from .fetch import Fetcher

    rows = canon.sync_poets(Fetcher(offline=args.offline))
    print(f"{len(rows)} poets; {sum(1 for r in rows if r['wikidata'])} with a Wikidata item")
    if args.write_files:
        from . import notes

        notes.write_poet_files(Fetcher(offline=args.offline))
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
    b.add_argument("--selection", type=Path, help="selection file, e.g. selections/core.toml")
    b.set_defaults(func=cmd_build)

    c = sub.add_parser("check", help="structural check + EPUBCheck (if installed)")
    c.add_argument("epub", type=Path)
    c.set_defaults(func=cmd_check)

    k = sub.add_parser("kindle", help="convert an EPUB to AZW3 with Calibre")
    k.add_argument("epub", type=Path)
    k.set_defaults(func=cmd_kindle)

    i = sub.add_parser("import", help="import a poem from a locator (or a batch file of them)")
    i.add_argument("locator", nargs="?")
    i.add_argument("--poet")
    i.add_argument("--witness", action="append", default=[])
    i.add_argument("--slug")
    i.add_argument("--title", help="editorial title, recorded as such (default: the source's heading)")
    i.add_argument("--title-from", default="source", choices=["source", "first-line"])
    i.add_argument("--meta", action="append", default=[], help="extra front matter key=value")
    i.add_argument("--batch", type=Path, help="TOML file of [[poem]] entries")
    i.add_argument("--only", action="append", default=[], help="with --batch: only these poet/slug ids")
    i.add_argument("--offline", action="store_true")
    i.set_defaults(func=cmd_import)

    v = sub.add_parser("verify", help="re-extract, collate against witnesses, set levels, write report")
    v.add_argument("poems", nargs="*", help="poet/slug ids (default: all)")
    v.add_argument("-o", "--out", type=Path, default=Path("build"))
    v.add_argument("--offline", action="store_true", help="use only cached sources")
    v.set_defaults(func=cmd_verify)

    fd = sub.add_parser("find", help="discovery: show where a line occurs in a source (for writing locators)")
    fd.add_argument("source", help="pg:<n>, se:<repo>, or ws:<page title>")
    fd.add_argument("text")
    fd.add_argument("--context", type=int, default=12)
    fd.set_defaults(func=cmd_find)

    cn = sub.add_parser("canon", help="selection data: index, works, present, score, coverage")
    cn.add_argument("action", choices=["index", "works", "present", "score", "coverage", "choose"])
    cn.add_argument("-n", type=int, default=100, help="choose: how many works")
    cn.add_argument("--per-poet", type=int, default=3, help="choose: at most this many works per poet")
    cn.add_argument("--offline", action="store_true")
    cn.add_argument("--present-reserve", type=int, default=40, help="choose: places for the best present-day works")
    cn.add_argument("--require-located", action="store_true", help="choose: only works with a located copy-text")
    cn.add_argument("--no-pageviews", action="store_true")
    cn.add_argument("--out", default="", help="choose: selection CSV to write (default canon/core-selection.csv)")
    cn.add_argument("--overrides", default="", help="choose: overrides TOML (default canon/core-overrides.toml for the core)")
    cn.add_argument("--selection", default="anthology", help="coverage of: 'anthology' (imported poems), 'core', or a CSV of work_ids")
    cn.set_defaults(func=cmd_canon)

    dr = sub.add_parser("draft", help="discovery: draft copy-text and witness locators for works (review before import)")
    dr.add_argument("works", nargs="*", help="work ids from canon/works.csv")
    dr.add_argument("--from", dest="from_csv", type=Path, help="a CSV with a work_id column")
    dr.add_argument("-o", "--out", type=Path, required=True, help="batch TOML to write")
    dr.add_argument("--offline", action="store_true")
    dr.add_argument("--tier", default="", help="tier to write on every entry (core, standard)")
    dr.set_defaults(func=cmd_draft)

    lo = sub.add_parser("locate", help="discovery: point copy-texts in poets' Project Gutenberg books (review before import)")
    lo.add_argument("works", nargs="*", help="work ids from canon/works.csv")
    lo.add_argument("--from", dest="from_csv", type=Path, help="a CSV with a work_id column (a selection)")
    lo.add_argument("-o", "--out", type=Path, required=True, help="batch TOML to write (editions and review files beside it)")
    lo.add_argument("--offline", action="store_true")
    lo.add_argument("--tier", default="", help="tier to write on every entry")
    lo.set_defaults(func=cmd_locate)

    ad = sub.add_parser("adjudicate", help="draft adjudications for witness differences; a person accepts them")
    ad.add_argument("action", choices=["draft", "accept", "review", "ui"])
    ad.add_argument("poems", nargs="*", help="poet/slug ids (default: every poem)")
    ad.add_argument("--by", help="accept: the person accepting (recorded)")
    ad.add_argument("--category", action="append", default=[], help="accept: only these categories")
    ad.add_argument("--key", action="append", default=[], help="accept: only these difference keys")
    ad.set_defaults(func=cmd_adjudicate)

    ps = sub.add_parser("poets", help="poets sync: canon/poets.csv from Wikidata by QID")
    ps.add_argument("action", choices=["sync"])
    ps.add_argument("--offline", action="store_true")
    ps.add_argument("--write-files", action="store_true", help="also regenerate anthology/poets/*.md")
    ps.set_defaults(func=cmd_poets)

    args = ap.parse_args(argv)
    return args.func(args)
