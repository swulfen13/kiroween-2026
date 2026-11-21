"""Journal: ein JSON-Dokument pro Repo unter <home>/journal/<slug>.json."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .models import Event, Ghost, RepoRecord


class Journal:
    def __init__(self, home: Path):
        self.dir = Path(home) / "journal"

    def _path(self, slug: str) -> Path:
        return self.dir / f"{slug}.json"

    def save(self, rec: RepoRecord) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        tmp = self._path(rec.slug).with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(rec), ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self._path(rec.slug))

    def load(self, slug: str) -> RepoRecord:
        data = json.loads(self._path(slug).read_text(encoding="utf-8"))
        data["ghosts"] = [Ghost(**g) for g in data["ghosts"]]
        data["timeline"] = [Event(**e) for e in data["timeline"]]
        return RepoRecord(**data)

    def list(self) -> list[RepoRecord]:
        if not self.dir.exists():
            return []
        return [self.load(p.stem) for p in sorted(self.dir.glob("*.json"))]
