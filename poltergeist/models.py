"""Datenmodelle für Poltergeist."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

GhostKind = Literal["install_fail", "test_fail", "no_tests", "outdated_dep", "vuln", "dead_code", "py2_syntax"]
GhostStatus = Literal["haunting", "banished", "unbanishable"]
EventKind = Literal["summoned", "seance", "commit", "rejected", "no_change", "stopped"]


@dataclass
class Ghost:
    id: str
    kind: GhostKind
    severity: int  # 1..3, 3 = am schlimmsten
    title: str
    evidence: str
    status: GhostStatus = "haunting"
    failures: int = 0


@dataclass
class Health:
    installable: bool
    tests_collected: int
    tests_passed: int
    deps_total: int
    deps_outdated: int
    vulns: int


@dataclass
class Event:
    ts: str
    kind: EventKind
    score: int
    message: str
    sha: str | None = None


@dataclass
class RepoRecord:
    slug: str
    url: str
    created: str
    ghosts: list[Ghost] = field(default_factory=list)
    timeline: list[Event] = field(default_factory=list)
    best_score: int = 0
    best_tests_collected: int = 0
