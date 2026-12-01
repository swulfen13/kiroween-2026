"""Commit-Wächter: entscheidet im Code (nicht im Modell), ob ein Versuch bleibt.

Regeln (docs/design.md):
- keine Änderung            -> no_change, kein Commit
- Wert > bester Wert, oder gleicher Wert und der Ziel-Geist ist weg,
  UND gesammelte Tests >= bisheriges Maximum -> Commit "👻 <msg>"
- sonst                     -> Änderung verwerfen, Fehlversuch am Geist zählen
- 3 Fehlversuche am selben Geist -> unbanishable
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Literal

from .journal import Journal
from .models import Event, Ghost, Health
from .vitality import vitality
from .workspace import commit_all, discard, has_changes

MAX_FAILURES = 3
SeanceFn = Callable[[Path], tuple[Health, list[Ghost]]]


@dataclass
class AttemptResult:
    outcome: Literal["committed", "rejected", "no_change"]
    score: int
    best: int
    sha: str | None = None


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def merge_ghosts(old: list[Ghost], found: list[Ghost]) -> list[Ghost]:
    """Behält Status/Fehlversuche bekannter Geister, ergänzt neue, verbannt verschwundene."""
    found_ids = {g.id for g in found}
    merged: list[Ghost] = []
    for g in old:
        if g.id in found_ids:
            if g.status == "banished":
                g.status = "haunting"
        elif g.status == "haunting":
            g.status = "banished"
        merged.append(g)
    known = {g.id for g in old}
    merged.extend(g for g in found if g.id not in known)
    return merged


def attempt(slug: str, message: str, ghost_id: str | None, home: Path, seance_fn: SeanceFn | None = None) -> AttemptResult:
    if seance_fn is None:
        from .seance import seance as seance_fn
    journal = Journal(home)
    rec = journal.load(slug)
    ws = Path(home) / "workspaces" / slug

    if not has_changes(ws):
        rec.timeline.append(Event(_now(), "no_change", rec.best_score, message))
        journal.save(rec)
        return AttemptResult("no_change", rec.best_score, rec.best_score)

    health, found = seance_fn(ws)
    score = vitality(health)
    target_still_haunts = ghost_id is not None and any(g.id == ghost_id for g in found)
    progress = score > rec.best_score or (score == rec.best_score and not target_still_haunts)
    if progress and health.tests_collected >= rec.best_tests_collected:
        sha = commit_all(ws, f"👻 {message}")
        rec.best_score = score
        rec.best_tests_collected = health.tests_collected
        rec.ghosts = merge_ghosts(rec.ghosts, found)
        rec.timeline.append(Event(_now(), "commit", score, message, sha))
        journal.save(rec)
        return AttemptResult("committed", score, score, sha)

    discard(ws)
    for g in rec.ghosts:
        if g.id == ghost_id:
            g.failures += 1
            if g.failures >= MAX_FAILURES:
                g.status = "unbanishable"
    if health.tests_collected < rec.best_tests_collected:
        reason = "fewer tests collected"
    elif score < rec.best_score:
        reason = f"score {score} < {rec.best_score}"
    else:
        reason = "ghost still haunting, score unchanged"
    rec.timeline.append(Event(_now(), "rejected", score, f"{message} (rejected: {reason})"))
    journal.save(rec)
    return AttemptResult("rejected", score, rec.best_score)
