"""Public-domain checks by date. These are heuristics for planning, not legal advice."""

from __future__ import annotations


def us_public_domain(published: int | None, as_of: int) -> bool:
    """US: works published in year Y (before 1978, with notice) enter the PD on 1 Jan of Y+96."""
    return published is not None and published + 95 < as_of


def life_plus_70(died: int | None, as_of: int) -> bool:
    """EU/UK and most of the world: PD on 1 Jan after 70 years from the author's death."""
    return died is not None and died + 70 < as_of


def allowed(territory: str, published: int | None, died: int | None, as_of: int) -> tuple[bool, str]:
    """Return (included?, reason-if-excluded) for a poem in a build territory ('us' or 'world')."""
    if not us_public_domain(published, as_of):
        why = "no publication year" if published is None else f"published {published}"
        return False, f"not US public domain ({why})"
    if territory == "world" and not life_plus_70(died, as_of):
        why = "no death year" if died is None else f"author died {died}"
        return False, f"not public domain under life+70 ({why})"
    return True, ""
