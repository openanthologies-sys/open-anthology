"""Discovery helpers for people and agents writing locators: show a source around a line.

Output from here is for choosing anchors only. Anchors must be copied from this output (which
is the source's own text) into a locator; the extractor then checks them against the source.
"""

from __future__ import annotations

from .extract import pg_body, pg_find_first_line, ws_lines_with_offsets
from .fetch import Fetcher, pg_text, wikisource_api
from .normalize import word_chars


def find(fetcher: Fetcher, source: str, text: str, context: int = 12) -> int:
    kind, _, ref = source.partition(":")
    if kind == "pg":
        _, t = pg_text(fetcher, ref)
        lines = pg_body(t)
        hits = pg_find_first_line(lines, text, 0.75)
        for r, i in hits[:6]:
            print(f"--- PG #{ref} line {i} (match {r:.2f})")
            for k in range(max(0, i - 4), min(len(lines), i + context)):
                print(f"{k:6d}| {lines[k]}")
        return 0 if hits else 1
    if kind == "ws":
        d = fetcher.get_json(wikisource_api({"action": "query", "titles": ref, "prop": "revisions",
                                             "rvprop": "ids", "redirects": "1"}))
        page = d["query"]["pages"][0]
        rev = str(page["revisions"][0]["revid"])
        html = fetcher.get_json(wikisource_api({"action": "parse", "oldid": rev,
                                                "prop": "text|revid|displaytitle|templates"}))["parse"]["text"]
        chunks = ws_lines_with_offsets(html)
        key = word_chars(text).casefold()
        print(f"page {page['title']!r} revid {rev}")
        for n, (c, _, _) in enumerate(chunks):
            if key and key[:30] in word_chars(c).casefold():
                for k in range(max(0, n - 3), min(len(chunks), n + context)):
                    print(f"{k:5d}| {chunks[k][0]}")
                print("---")
        return 0
    print("source must be pg:<n> or ws:<title>")
    return 2


def ws_index_entry(fetcher: Fetcher, index: str) -> str:
    """A sources/editions.toml stanza for a Wikisource scan index, built from the Index page's fields."""
    import re

    title = "Index:" + index
    d = fetcher.get_json(wikisource_api({"action": "query", "titles": title, "prop": "revisions",
                                         "rvprop": "ids|content", "rvslots": "main"}))
    page = d["query"]["pages"][0]
    rev = page["revisions"][0]["revid"]
    text = page["revisions"][0]["slots"]["main"]["content"]
    fields = {}
    for k in ("Title", "Author", "Editor", "Publisher", "Address", "Year", "Volume"):
        m = re.search(r"^\|\s*" + k + r"\s*=(.*)$", text, re.M)
        v = m.group(1).strip() if m else ""
        v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v)
        v = re.sub(r"''+", "", v)
        fields[k] = re.sub(r"\{\{[^}]*\}\}", "", v).strip()
        fields[k] = " ".join(fields[k].split())
    fields["Volume"] = re.sub(r"(?i)^(vol(ume)?\.?\s*)+", "", fields["Volume"])
    bits = [fields["Author"], fields["Title"]]
    if fields["Volume"]:
        bits.append(f"vol. {fields['Volume']}")
    if fields["Editor"]:
        bits.append(f"ed. {fields['Editor']}")
    imprint = ", ".join(x for x in (fields["Address"], fields["Publisher"], fields["Year"]) if x)
    edition = ", ".join(b for b in bits if b) + (f" ({imprint})" if imprint else "")
    year = re.search(r"\d{4}", fields["Year"])
    url = f"https://en.wikisource.org/w/index.php?title={title.replace(' ', '_')}&oldid={rev}"
    out = [f'[source."ws:{index}"]', f'edition = "{edition}"']
    if year:
        out.append(f"edition_year = {year.group()}")
    out.append(f'evidence = "{url} (Index page fields; scan of the title page linked there)"')
    out.append(f'family = "ws:{index}"')
    return "\n".join(out) + "\n"
