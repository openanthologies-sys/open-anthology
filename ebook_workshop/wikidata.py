"""Wikidata and Wikimedia reads (all through the polite, cached Fetcher).

Dates: an item can carry several values for one property with different ranks and precisions
(John Donne's birth has 1572-00-00, 1572-01-01 and 1572-01-22). :func:`year` uses only the
best rank present (preferred, else normal; never deprecated) and only values with at least
year precision. If those values disagree on the year it returns None with the reason.
"""

from __future__ import annotations

import urllib.parse
from dataclasses import dataclass, field

from .fetch import Fetcher

API = "https://www.wikidata.org/w/api.php?"
RANK = {"preferred": 2, "normal": 1, "deprecated": 0}


def entities(fetcher: Fetcher, ids: list[str], props: str = "labels|descriptions|claims|sitelinks",
             languages: str = "en") -> dict:
    """Fetch entities in sorted batches of 50 (sorting keeps the cache keys stable).

    Items whose name is kept only as a multilingual ("mul") label, with no English one (Wikidata
    has moved many people's names there: Longfellow, Kipling), get that label in a second,
    small request, so :func:`label` finds a name.
    """
    out: dict = {}
    ids = sorted(set(ids), key=lambda q: int(q[1:]))
    for i in range(0, len(ids), 50):
        batch = ids[i: i + 50]
        url = API + urllib.parse.urlencode({
            "action": "wbgetentities", "ids": "|".join(batch), "props": props,
            "languages": languages, "format": "json",
        })
        out.update(fetcher.get_json(url)["entities"])
    if "labels" in props and languages == "en":
        bare = [q for q, e in out.items() if "en" not in e.get("labels", {}) and "missing" not in e]
        if bare:
            for q, e in entities(fetcher, bare, "labels", "mul").items():
                if "mul" in e.get("labels", {}) and q in out:
                    out[q].setdefault("labels", {})["mul"] = e["labels"]["mul"]
    return out


def search(fetcher: Fetcher, text: str, limit: int = 7) -> list[dict]:
    url = API + urllib.parse.urlencode({"action": "wbsearchentities", "search": text, "language": "en",
                                        "limit": str(limit), "format": "json"})
    return fetcher.get_json(url).get("search", [])


def search_people(fetcher: Fetcher, text: str, occupation: str = "Q49757", limit: int = 10) -> list[str]:
    """QIDs of humans with this occupation (default: poet) whose names match, via CirrusSearch."""
    url = API + urllib.parse.urlencode({
        "action": "query", "list": "search", "format": "json", "srlimit": str(limit), "srprop": "",
        "srsearch": f"{text} haswbstatement:P31=Q5 haswbstatement:P106={occupation}",
    })
    return [r["title"] for r in fetcher.get_json(url).get("query", {}).get("search", [])]


def statements(entity: dict, prop: str) -> list[dict]:
    claims = [c for c in entity.get("claims", {}).get(prop, []) if c.get("rank") != "deprecated"]
    if not claims:
        return []
    best = max(RANK[c["rank"]] for c in claims)
    return [c for c in claims if RANK[c["rank"]] == best and c["mainsnak"].get("snaktype") == "value"]


@dataclass
class Year:
    value: int | None
    circa: bool = False
    note: str = ""
    candidates: list[int] = field(default_factory=list)


def year(entity: dict, prop: str) -> Year:
    vals = []
    coarse = []
    for c in statements(entity, prop):
        v = c["mainsnak"]["datavalue"]["value"]
        t = v["time"]  # "+1572-01-22T00:00:00Z"
        y = int(t[: t.index("-", 1)])
        if v["precision"] >= 9:
            vals.append(y)
        else:
            coarse.append((y, v["precision"]))
    if vals:
        ys = sorted(set(vals))
        if len(ys) > 1:
            return Year(None, note=f"{prop}: conflicting years {ys} at the same rank", candidates=ys)
        sourcing = any(c.get("qualifiers", {}).get("P1480") for c in statements(entity, prop))  # sourcing circumstances
        return Year(ys[0], circa=sourcing)
    if coarse:
        return Year(None, note=f"{prop}: only coarse precision {coarse}")
    return Year(None, note=f"{prop}: no value")


def item_values(entity: dict, prop: str) -> list[str]:
    return [c["mainsnak"]["datavalue"]["value"]["id"] for c in statements(entity, prop)
            if c["mainsnak"]["datavalue"]["type"] == "wikibase-entityid"]


def string_values(entity: dict, prop: str) -> list[str]:
    return [c["mainsnak"]["datavalue"]["value"] for c in statements(entity, prop)
            if c["mainsnak"]["datavalue"]["type"] == "string"]


def label(entity: dict) -> str:
    labels = entity.get("labels", {})
    return (labels.get("en") or labels.get("mul") or {}).get("value", "")


def description(entity: dict) -> str:
    return entity.get("descriptions", {}).get("en", {}).get("value", "")


def sitelink(entity: dict, site: str) -> str:
    return entity.get("sitelinks", {}).get(site, {}).get("title", "")


def sitelink_count(entity: dict) -> int:
    return sum(1 for s in entity.get("sitelinks", {}) if s.endswith("wiki") and s not in ("commonswiki", "specieswiki", "metawiki", "wikidatawiki"))


def pageviews(fetcher: Fetcher, article: str, start: str = "2025010100", end: str = "2025123100") -> int | None:
    """Total user pageviews of an English Wikipedia article over a fixed 12-month window."""
    title = urllib.parse.quote(article.replace(" ", "_"), safe="")
    url = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
           f"{title}/monthly/{start}/{end}")
    try:
        data = fetcher.get_json(url)
    except Exception:
        return None
    return sum(i["views"] for i in data.get("items", []))
