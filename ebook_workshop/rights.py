"""Public-domain checks by date. These are heuristics for planning, not legal advice.

Two build territories:

- ``us``: the poem (and the edition its text follows) was published long enough ago to be
  public domain in the United States.
- ``life70``: additionally public domain where the term is the author's life plus 70 years
  (EU, UK, Canada, Australia and others; not every country: Mexico, Colombia and Spain are
  longer for some authors). ``world`` is the deprecated old name for this territory.

Anonymous and traditional works have no death year. For the ``life70`` edition they need an
explicit basis: the publication year of the collected text and the death year of its editor.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

TERRITORIES = ("life70", "us")
ALIASES = {"world": "life70"}


def canonical_territory(territory: str) -> str:
    """Map deprecated names to current ones; reject unknown territories."""
    territory = ALIASES.get(territory, territory)
    if territory not in TERRITORIES:
        raise ValueError(f"unknown territory {territory!r} (expected one of {', '.join(TERRITORIES)})")
    return territory


def us_public_domain(published: int | None, as_of: int) -> bool:
    """US: works published in year Y (before 1978, with notice) enter the PD on 1 Jan of Y+96."""
    return published is not None and published + 95 < as_of


def life_plus_70(died: int | None, as_of: int) -> bool:
    """EU/UK and many others: PD on 1 Jan after 70 years from the author's death."""
    return died is not None and died + 70 < as_of


@dataclass
class Trap:
    """A known way for an old poem to arrive in a text that is not public domain."""

    poet: str
    reject_editions: list[str] = field(default_factory=list)
    reason: str = ""
    evidence: list[str] = field(default_factory=list)

    def matches(self, edition: str) -> str | None:
        low = edition.casefold()
        for pattern in self.reject_editions:
            if pattern.casefold() in low:
                return pattern
        return None


def load_traps(path: Path) -> list[Trap]:
    if not path.exists():
        return []
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return [
        Trap(
            poet=t["poet"],
            reject_editions=list(t.get("reject_editions", [])),
            reason=t.get("reason", ""),
            evidence=list(t.get("evidence", [])),
        )
        for t in data.get("trap", [])
    ]


@dataclass
class Work:
    """The rights-relevant facts about one poem."""

    published: int | None
    died: int | None = None  # poet's death year; None for living or anonymous
    anonymous: bool = False
    edition: str = ""  # citation of the print edition the text follows
    edition_year: int | None = None
    basis_published: int | None = None  # anonymous works: year the collected text was published
    basis_editor_died: int | None = None  # anonymous works: that collection's editor's death year
    poet: str = ""
    # translations (essays book): the translation must pass the US rule as well as the original
    translated: bool = False
    translator_died: int | None = None
    translation_published: int | None = None


def allowed(
    territory: str,
    published: int | None,
    died: int | None,
    as_of: int,
    *,
    work: Work | None = None,
    traps: list[Trap] | None = None,
) -> tuple[bool, str]:
    """Return (included?, reason-if-excluded) for a poem in a build territory.

    ``published`` and ``died`` are kept as positional arguments for the simple case; ``work``
    carries the stricter fields (edition, anonymous basis) when the caller has them.
    """
    territory = canonical_territory(territory)
    w = work or Work(published=published, died=died)
    if not us_public_domain(w.published, as_of):
        why = "no publication year" if w.published is None else f"published {w.published}"
        return False, f"not US public domain ({why})"
    if w.edition_year is not None and not us_public_domain(w.edition_year, as_of):
        return False, f"copy-text edition ({w.edition_year}) is not US public domain"
    if w.translated:
        if w.translation_published is None:
            return False, "translation has no sourced publication year"
        if not us_public_domain(w.translation_published, as_of):
            return False, f"translation published {w.translation_published}: not US public domain"
    for trap in traps or []:
        if trap.poet == w.poet and w.edition:
            hit = trap.matches(w.edition)
            if hit:
                return False, f"edition matches known trap {hit!r} for {trap.poet}: {trap.reason}"
    if territory == "life70":
        if w.anonymous:
            if w.basis_published is None or w.basis_editor_died is None:
                return False, "anonymous work needs basis_published and basis_editor_died for life+70"
            if not life_plus_70(w.basis_editor_died, as_of):
                return False, f"basis editor died {w.basis_editor_died}: not life+70"
            if w.basis_published + 70 >= as_of:
                return False, f"basis text published {w.basis_published}: under 70 years"
        elif not life_plus_70(w.died, as_of):
            why = "no death year" if w.died is None else f"author died {w.died}"
            return False, f"not public domain under life+70 ({why})"
        if w.translated and not life_plus_70(w.translator_died, as_of):
            why = "no death year for the translator" if w.translator_died is None else f"translator died {w.translator_died}"
            return False, f"translation not public domain under life+70 ({why})"
    return True, ""
