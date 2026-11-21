"""Export echter Läufe als statische JSON-Daten für die Replay-Seite."""
from __future__ import annotations

import json
import re
from dataclasses import asdict
from pathlib import Path

from .journal import Journal
from .vitality import state

RUN_KINDS = {"commit", "rejected", "no_change"}
_LOCAL_PATH = re.compile(r"([A-Za-z]:\\[^\s\"']+|/(?:Users|home|root|tmp|sessions)/[^\s\"']+)")


def _scrub(value):
    if isinstance(value, str):
        return _LOCAL_PATH.sub(lambda m: "…/" + re.split(r"[\\/]", m.group(0))[-1], value)
    if isinstance(value, list):
        return [_scrub(v) for v in value]
    if isinstance(value, dict):
        return {k: _scrub(v) for k, v in value.items()}
    return value


def export(home: Path, out: Path, github_user: str | None = None) -> None:
    out = Path(out)
    (out / "repos").mkdir(parents=True, exist_ok=True)
    index = []
    for rec in Journal(home).list():
        if not any(e.kind in RUN_KINDS for e in rec.timeline):
            continue
        data = _scrub(asdict(rec))
        for e in data["timeline"]:
            if e["kind"] == "commit" and e["sha"] and github_user:
                e["link"] = f"https://github.com/{github_user}/{rec.slug}/commit/{e['sha']}"
        (out / "repos" / f"{rec.slug}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        index.append({
            "slug": rec.slug,
            "url": rec.url,
            "score": rec.best_score,
            "state": state(rec.best_score),
            "ghosts_open": sum(g.status == "haunting" for g in rec.ghosts),
            "commits": sum(e.kind == "commit" for e in rec.timeline),
        })
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
