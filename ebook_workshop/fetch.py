"""Polite fetching with a permanent cache, and locator parsing.

Every network read in the project goes through :class:`Fetcher`:

- requests are serial, at least ``delay`` seconds apart per host;
- a descriptive User-Agent, with no personal details;
- every response body is cached forever under ``sources/cache/`` (git-ignored) and recorded
  in ``sources/manifest.json`` (committed): url -> file, sha256, bytes, date fetched;
- a second request for the same URL never touches the network.

Locators (expansion plan §3.1) name a source and a place in it::

    se:<repo>#<article-id>                    Standard Ebooks
    gutenberg:<ebook-id>#start=…&end=…        a span in a Project Gutenberg text, by anchor lines
                                              (prose: ``stop=`` instead of ``end=`` ends the span
                                              before the next heading, exclusive)
    wikisource:<page title>@<revid>           a Wikisource page at a fixed revision
    poetrydb:<author>|<first line>            PoetryDB lookup (witness only)
    lic:<Author>/<file>.xml|<first line>      Literature in Context TEI (independent witness family)
    wspages:<index file>@<from>-<to>          proofread Wikisource scan pages not transcluded into any
                                              main-namespace page, rendered with <pages/>
"""

from __future__ import annotations

import datetime
import hashlib
import http.client
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parent.parent
CACHE_DIR = REPO / "sources" / "cache"
MANIFEST = REPO / "sources" / "manifest.json"
USER_AGENT = (
    "ebook-workshop/0.2 (open public-domain poetry anthology builder; "
    "serial cached requests, 2 s apart per host)"
)
PG_MIRROR = "https://gutenberg.pglaf.org"
PG_CATALOG = "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv"


class FetchError(RuntimeError):
    pass


class LocatorError(ValueError):
    pass


def _pid_alive(pid: int) -> bool:
    """Whether a process exists (a lock whose holder is gone is stale)."""
    if pid == os.getpid():
        return True
    if os.name == "nt":
        import ctypes

        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class FileLock:
    """A lock shared between processes: a file created exclusively, removed on release.

    Several importers may run at once (background jobs, subagents). Per-host politeness and the
    manifest are shared state, so both are guarded by one of these.
    """

    def __init__(self, path: Path, stale: float = 600.0):
        self.path = path
        self.stale = stale

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, str(os.getpid()).encode())
                os.close(fd)
                return self
            except FileExistsError:
                try:
                    holder = self.path.read_text().strip()
                    dead = holder.isdigit() and not _pid_alive(int(holder))
                    if dead or time.time() - self.path.stat().st_mtime > self.stale:
                        self.path.unlink()  # left behind by a killed process
                        continue
                except FileNotFoundError:
                    continue
                except PermissionError:
                    pass  # Windows: another process has the lock file open this moment
                time.sleep(0.2)

    def __exit__(self, *exc):
        # on Windows the unlink fails while another process is reading the holder's pid
        for _ in range(100):
            try:
                self.path.unlink()
                return
            except FileNotFoundError:
                return
            except PermissionError:
                time.sleep(0.1)
        self.path.unlink()


def _today() -> str:
    return datetime.date.today().isoformat()


class Fetcher:
    def __init__(
        self,
        cache_dir: Path = CACHE_DIR,
        manifest: Path = MANIFEST,
        *,
        opener: Callable | None = None,
        delay: float = 2.0,
        offline: bool = False,
        clock: Callable[[], float] = time.time,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.cache_dir = cache_dir
        self.manifest_path = manifest
        self.opener = opener or (lambda req: urllib.request.urlopen(req, timeout=60))
        self.delay = delay
        self.offline = offline
        self.clock = clock
        self.sleep = sleep
        self.requests = 0
        self._last: dict[str, float] = {}
        self.manifest: dict[str, dict] = self._read_manifest(manifest)

    @staticmethod
    def _read_manifest(path: Path) -> dict:
        for attempt in range(50):
            try:
                return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
            except PermissionError:  # Windows: the file is being replaced by another process
                time.sleep(0.1)
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def cache_name(url: str) -> str:
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:24]
        tail = urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1]
        ext = re.sub(r"[^A-Za-z0-9.]", "", Path(tail).suffix)[:8]
        return digest + (ext or ".bin")

    def cached(self, url: str) -> bytes | None:
        entry = self.manifest.get(url)
        path = self.cache_dir / (entry["file"] if entry else self.cache_name(url))
        if path.exists():
            data = path.read_bytes()
            if entry and hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise FetchError(f"cache file for {url} does not match its manifest hash")
            return data
        return None

    def sha256(self, url: str) -> str:
        return self.manifest[url]["sha256"]

    def get(self, url: str) -> bytes:
        data = self.cached(url)
        if data is not None:
            if url not in self.manifest:
                self._record(url, data)
            return data
        if self.offline:
            raise FetchError(f"offline and not cached: {url}")
        host = urllib.parse.urlsplit(url).netloc
        locks = self.cache_dir / ".locks"
        # Serial per host across processes: hold the host's lock for the whole request, and
        # keep the time of the last request to that host in a file every process reads.
        with FileLock(locks / f"{host}.lock"):
            stamp = locks / f"{host}.last"
            try:
                last = float(stamp.read_text())
            except (FileNotFoundError, ValueError):
                last = self._last.get(host)
            if last is not None:
                wait = self.delay - (self.clock() - last)
                if wait > 0:
                    self.sleep(wait)
            data = self._request(url, host)
            stamp.write_text(repr(self.clock()))
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        (self.cache_dir / self.cache_name(url)).write_bytes(data)
        self._record(url, data)
        return data

    def _request(self, url: str, host: str) -> bytes:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "identity"})
        for attempt in range(4):
            self.requests += 1
            try:
                with self.opener(req) as resp:
                    return resp.read()
            except urllib.error.HTTPError as e:
                if e.code in (429, 502, 503, 504) and attempt < 3:
                    # back off as the server asks (Retry-After), or 30 s, 60 s, 120 s
                    retry = e.headers.get("Retry-After", "") if e.headers else ""
                    self.sleep(float(retry) if retry.isdigit() else 30.0 * 2**attempt)
                    continue
                raise FetchError(f"HTTP {e.code} for {url}") from e
            except urllib.error.URLError as e:
                raise FetchError(f"{e.reason} for {url}") from e
            except http.client.HTTPException as e:
                # a download cut off part way (IncompleteRead): retry after a pause, then give up
                if attempt < 3:
                    self.sleep(10.0 * 2**attempt)
                    continue
                raise FetchError(f"{type(e).__name__} for {url}") from e
            except (TimeoutError, OSError) as e:
                raise FetchError(f"{type(e).__name__} for {url}") from e
            finally:
                self._last[host] = self.clock()
        raise FetchError(f"gave up on {url}")

    def get_text(self, url: str) -> str:
        return self.get(url).decode("utf-8")

    def get_json(self, url: str):
        return json.loads(self.get(url).decode("utf-8"))

    def _record(self, url: str, data: bytes) -> None:
        self.manifest[url] = {
            "file": self.cache_name(url),
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "fetched": _today(),
        }
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        # merge with what other processes recorded since we loaded, then replace atomically
        with FileLock(self.manifest_path.with_suffix(".lock")):
            if self.manifest_path.exists():
                disk = self._read_manifest(self.manifest_path)
                disk.update(self.manifest)
                self.manifest = disk
            text = json.dumps(dict(sorted(self.manifest.items())), indent=1, ensure_ascii=False)
            tmp = self.manifest_path.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_text(text + "\n", encoding="utf-8", newline="\n")
            for wait in (0.5,) * 60:  # Windows: a reader may hold the file open for a moment
                try:
                    os.replace(tmp, self.manifest_path)
                    break
                except PermissionError:
                    time.sleep(wait)
            else:
                os.replace(tmp, self.manifest_path)


# ---------------------------------------------------------------- locators


@dataclass
class Locator:
    kind: str  # se | gutenberg | wikisource | poetrydb
    source: str  # repo, ebook id, page title, or author
    place: str = ""  # article id, revid, or first line
    params: dict[str, str] = field(default_factory=dict)

    def __str__(self) -> str:
        if self.kind == "gutenberg":
            return f"gutenberg:{self.source}#" + urllib.parse.urlencode(self.params, quote_via=urllib.parse.quote)
        if self.kind == "se":
            base = f"se:{self.source}#{self.place}"
            return base + ("?" + urllib.parse.urlencode(self.params) if self.params else "")
        if self.kind == "wikisource":
            base = f"wikisource:{self.source}@{self.place}"
            return base + ("#" + urllib.parse.urlencode(self.params, quote_via=urllib.parse.quote) if self.params else "")
        if self.kind == "poetrydb":
            return f"poetrydb:{self.source}|{self.place}"
        if self.kind == "lic":
            return f"lic:{self.source}|{self.place}"
        if self.kind == "wspages":
            base = f"wspages:{self.source}@{self.place}"
            return base + ("#" + urllib.parse.urlencode(self.params, quote_via=urllib.parse.quote) if self.params else "")
        raise LocatorError(self.kind)


def parse_locator(text: str) -> Locator:
    kind, sep, rest = text.partition(":")
    if not sep:
        raise LocatorError(f"locator needs a kind prefix: {text!r}")
    if kind == "se":
        repo, sep, art = rest.partition("#")
        art, _, query = art.partition("?")
        if not sep or not repo or not art:
            raise LocatorError(f"expected se:<repo>#<article-id>, got {text!r}")
        return Locator("se", repo, art, dict(urllib.parse.parse_qsl(query)))
    if kind == "gutenberg":
        num, _, frag = rest.partition("#")
        if not num.isdigit():
            raise LocatorError(f"expected gutenberg:<number>#start=…&end=…, got {text!r}")
        params = dict(urllib.parse.parse_qsl(frag, keep_blank_values=True))
        if "start" not in params or ("end" not in params and "stop" not in params):
            raise LocatorError(f"gutenberg locator needs start and end anchors: {text!r}")
        return Locator("gutenberg", num, "", params)
    if kind == "wikisource":
        body, _, frag = rest.partition("#")
        title, sep, rev = body.rpartition("@")
        if not sep or not rev.isdigit():
            raise LocatorError(f"expected wikisource:<title>@<revid>, got {text!r}")
        return Locator("wikisource", title, rev, dict(urllib.parse.parse_qsl(frag)))
    if kind == "poetrydb":
        author, sep, line = rest.partition("|")
        if not sep:
            raise LocatorError(f"expected poetrydb:<author>|<first line>, got {text!r}")
        return Locator("poetrydb", author, line)
    if kind == "wspages":
        body, _, frag = rest.partition("#")
        index, sep, rng = body.rpartition("@")
        if not sep or not re.fullmatch(r"\d+(-\d+)?", rng):
            raise LocatorError(f"expected wspages:<index file>@<from>-<to>, got {text!r}")
        return Locator("wspages", index, rng, dict(urllib.parse.parse_qsl(frag)))
    if kind == "lic":
        path, sep, line = rest.partition("|")
        if not sep or not path.endswith(".xml"):
            raise LocatorError(f"expected lic:<Author>/<file>.xml|<first line>, got {text!r}")
        return Locator("lic", path, line)
    raise LocatorError(f"unknown locator kind {kind!r}")


# ---------------------------------------------------------------- source URLs


def se_raw(repo: str, path: str) -> str:
    return f"https://raw.githubusercontent.com/standardebooks/{repo}/master/{path}"


def pg_dir(num: str | int) -> str:
    s = str(num)
    parts = list(s[:-1]) if len(s) > 1 else ["0"]
    return f"{PG_MIRROR}/{'/'.join(parts)}/{s}/"


def pg_text_url(fetcher: Fetcher, num: str | int) -> str:
    """Find the UTF-8 (or else plain) text file for an ebook from the mirror's directory listing."""
    listing = fetcher.get(pg_dir(num)).decode("utf-8", "replace")
    names = set(re.findall(r'href="([^"?/]+)"', listing))
    for cand in (f"{num}-0.txt", f"{num}-8.txt", f"{num}.txt"):
        if cand in names:
            return pg_dir(num) + cand
    raise FetchError(f"no text file for PG #{num} in mirror listing ({sorted(names)[:10]})")


def pg_text(fetcher: Fetcher, num: str | int) -> tuple[str, str]:
    """(url, decoded text) of a PG ebook's plain-text file from the mirror."""
    url = pg_text_url(fetcher, num)
    data = fetcher.get(url)
    try:
        return url, data.decode("utf-8")
    except UnicodeDecodeError:
        head = data[:5000].decode("ascii", "replace")
        m = re.search(r"Character set encoding:\s*([\w-]+)", head)
        enc = (m.group(1) if m else "latin-1").lower()
        if enc in ("iso-8859-1", "iso-latin-1", "latin-1", "latin1", "iso"):  # "ISO Latin-1" reads as "iso"
            enc = "cp1252"  # a superset in practice: PG "Latin-1" files sometimes use cp1252 quotes
        try:
            return url, data.decode(enc)
        except (UnicodeDecodeError, LookupError):
            # the header is wrong (an "ASCII" file with a pound sign): cp1252, then latin-1
            try:
                return url, data.decode("cp1252")
            except UnicodeDecodeError:
                return url, data.decode("latin-1")


def wikisource_api(params: dict[str, str]) -> str:
    q = {"format": "json", "formatversion": "2", **params}
    return "https://en.wikisource.org/w/api.php?" + urllib.parse.urlencode(sorted(q.items()))
