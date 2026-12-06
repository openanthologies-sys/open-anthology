"""Discovery: summarize a Wikisource page for choosing a copy-text (scan backing, quality, lines)."""

from __future__ import annotations

import re
import sys

from .extract import ws_current_revid, ws_lines_with_offsets, ws_parse
from .fetch import Fetcher
from .normalize import parse_ws_html


def probe(f: Fetcher, title: str, show: int = 6) -> dict:
    t, rev = ws_current_revid(f, title)
    html = ws_parse(f, t, rev)["text"]
    q = [int(x) for x in re.findall(r'data-page-quality="(\d)"', html)]
    idx = sorted(set(re.findall(r'data-page-name="Page:([^"]+?)/\d+"', html)))
    chunks = [c[0] for c in ws_lines_with_offsets(html)]
    return {"title": t, "revid": rev, "qualities": q, "index": idx, "lines": chunks}


if __name__ == "__main__":
    f = Fetcher()
    for title in sys.argv[1:]:
        d = probe(f, title)
        print(f"== {d['title']} @{d['revid']} q={d['qualities']} index={d['index']}")
        for c in d["lines"][:60]:
            print("   |", c)
