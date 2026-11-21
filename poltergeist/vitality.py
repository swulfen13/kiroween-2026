"""Lebendigkeits-Wert (0–100) und Zustand."""
from __future__ import annotations

from typing import Literal

from .models import Health

State = Literal["tomb", "ghost", "alive"]


def vitality(h: Health) -> int:
    score = 25 if h.installable else 0
    if h.tests_collected > 0:
        score += 40 * h.tests_passed // h.tests_collected
    if h.deps_total == 0:
        score += 20
    else:
        score += 20 * (h.deps_total - h.deps_outdated) // h.deps_total
    if h.vulns == 0:
        score += 15
    return score


def state(score: int) -> State:
    if score < 30:
        return "tomb"
    if score < 80:
        return "ghost"
    return "alive"
