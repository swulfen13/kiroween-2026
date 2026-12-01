import subprocess

import pytest

from poltergeist.guard import attempt
from poltergeist.journal import Journal
from poltergeist.models import Ghost, Health, RepoRecord
from poltergeist.workspace import log, summon


class FakeSeance:
    """Liefert vorgegebene Ergebnisse statt Docker laufen zu lassen."""

    def __init__(self, health, ghosts):
        self.health, self.ghosts = health, ghosts

    def __call__(self, ws):
        return self.health, list(self.ghosts)


GHOST = Ghost("test_fail:test_add", "test_fail", 2, "test_add schlägt fehl", "AssertionError")


@pytest.fixture
def setup(tmp_path, python_origin):
    home = tmp_path / "home"
    slug = summon(python_origin, home)
    rec = RepoRecord(slug, python_origin, "2026-11-21T22:00:00", ghosts=[GHOST], best_score=50, best_tests_collected=4)
    Journal(home).save(rec)
    ws = home / "workspaces" / slug
    return home, slug, ws


def _change(ws):
    (ws / "oldlib" / "__init__.py").write_text("def add(a, b):\n    return b + a\n")


def test_commit_when_better(setup):
    home, slug, ws = setup
    _change(ws)
    r = attempt(slug, "Geist ausgetrieben", None, home, seance_fn=FakeSeance(Health(True, 4, 4, 0, 0, 0), []))
    assert r.outcome == "committed" and r.score == 100 and r.best == 100
    assert log(ws)[0] == (r.sha, "👻 Geist ausgetrieben")
    rec = Journal(home).load(slug)
    assert rec.best_score == 100 and rec.timeline[-1].kind == "commit" and rec.timeline[-1].sha == r.sha


def test_commit_when_equal(setup):
    home, slug, ws = setup
    _change(ws)
    # 25 + 20 (2/4 Tests) + 20 + 0 (Lücke) = 65 >= 50
    r = attempt(slug, "gleich", None, home, seance_fn=FakeSeance(Health(True, 4, 2, 0, 0, 1), [GHOST]))
    assert r.outcome == "committed"


def test_reject_when_worse_restores_tree(setup):
    home, slug, ws = setup
    _change(ws)
    r = attempt(slug, "schlechter", "test_fail:test_add", home, seance_fn=FakeSeance(Health(False, 4, 0, 0, 0, 0), [GHOST]))
    assert r.outcome == "rejected" and r.sha is None and r.best == 50
    assert (ws / "oldlib" / "__init__.py").read_text() == "def add(a, b):\n    return a + b\n"
    rec = Journal(home).load(slug)
    assert rec.timeline[-1].kind == "rejected"
    assert rec.timeline[-1].message == "schlechter (rejected: score 35 < 50)"
    assert rec.ghosts[0].failures == 1


def test_reject_when_tests_deleted(setup):
    home, slug, ws = setup
    _change(ws)
    # Wert steigt (alle gesammelten Tests grün), aber nur noch 2 statt 4 Tests
    r = attempt(slug, "Tests gelöscht", None, home, seance_fn=FakeSeance(Health(True, 2, 2, 0, 0, 0), []))
    assert r.outcome == "rejected"
    assert len(log(ws)) == 1


def test_no_change_no_commit(setup):
    home, slug, ws = setup
    called = []
    r = attempt(slug, "nichts", None, home, seance_fn=lambda w: called.append(1))
    assert r.outcome == "no_change" and not called
    assert Journal(home).load(slug).timeline[-1].kind == "no_change"


def test_three_failures_unbanishable(setup):
    home, slug, ws = setup
    bad = FakeSeance(Health(False, 4, 0, 0, 0, 0), [GHOST])
    for _ in range(3):
        _change(ws)
        attempt(slug, "versuch", "test_fail:test_add", home, seance_fn=bad)
    g = Journal(home).load(slug).ghosts[0]
    assert g.failures == 3 and g.status == "unbanishable"


def test_banished_when_ghost_gone(setup):
    home, slug, ws = setup
    _change(ws)
    attempt(slug, "weg", "test_fail:test_add", home, seance_fn=FakeSeance(Health(True, 4, 4, 0, 0, 0), []))
    assert Journal(home).load(slug).ghosts[0].status == "banished"


def test_new_ghosts_are_added(setup):
    home, slug, ws = setup
    _change(ws)
    neu = Ghost("vuln:requests", "vuln", 3, "requests unsicher", "CVE")
    attempt(slug, "neu", None, home, seance_fn=FakeSeance(Health(True, 4, 4, 1, 0, 1), [GHOST, neu]))
    ids = [g.id for g in Journal(home).load(slug).ghosts]
    assert ids == ["test_fail:test_add", "vuln:requests"]


def _set_best(home, slug, score):
    j = Journal(home)
    rec = j.load(slug)
    rec.best_score = score
    j.save(rec)


def test_equal_score_but_target_ghost_still_there_is_rejected(setup):
    # „Banished X“ darf nicht committet werden, wenn X noch spukt und der Wert nicht steigt.
    home, slug, ws = setup
    _set_best(home, slug, 65)  # Health unten ergibt genau 65
    _change(ws)
    r = attempt(slug, "Banished test", "test_fail:test_add", home, seance_fn=FakeSeance(Health(True, 4, 2, 0, 0, 1), [GHOST]))
    assert r.outcome == "rejected"
    rec = Journal(home).load(slug)
    assert "ghost still haunting" in rec.timeline[-1].message
    assert rec.ghosts[0].failures == 1


def test_equal_score_and_target_ghost_gone_is_committed(setup):
    home, slug, ws = setup
    _set_best(home, slug, 65)
    _change(ws)
    r = attempt(slug, "Banished test", "test_fail:test_add", home, seance_fn=FakeSeance(Health(True, 4, 2, 0, 0, 1), []))
    assert r.outcome == "committed"
