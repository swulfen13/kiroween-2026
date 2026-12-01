import json

import pytest
from typer.testing import CliRunner

from poltergeist import cli
from poltergeist.journal import Journal
from poltergeist.models import Event, Ghost, Health

runner = CliRunner()
G1 = Ghost("py2_syntax:a.py:3", "py2_syntax", 3, "print-Anweisung (Python 2)", "a.py:3")
G2 = Ghost("no_tests", "no_tests", 1, "Keine Tests gefunden", "")


@pytest.fixture
def env(tmp_path, monkeypatch):
    home = tmp_path / "home"
    monkeypatch.setenv("POLTERGEIST_HOME", str(home))
    monkeypatch.setattr(cli, "run_seance", lambda ws: (Health(False, 0, 0, 2, 2, 1), [G2, G1]))
    return home


def test_summon_records_first_seance(env, python_origin):
    r = runner.invoke(cli.app, ["summon", python_origin])
    assert r.exit_code == 0, r.output
    assert "octo-oldlib" in r.output
    rec = Journal(env).load("octo-oldlib")
    assert [e.kind for e in rec.timeline] == ["summoned", "seance"]
    assert rec.best_score == 0 and len(rec.ghosts) == 2


def test_summon_bad_url_exit_1(env, tmp_path):
    r = runner.invoke(cli.app, ["summon", (tmp_path / "octo" / "nope.git").as_uri()])
    assert r.exit_code == 1
    assert "Clone failed" in r.output


def test_seance_report_sorted_by_severity(env, python_origin):
    runner.invoke(cli.app, ["summon", python_origin])
    r = runner.invoke(cli.app, ["seance", "octo-oldlib"])
    assert r.exit_code == 0
    assert "Vitality: 0/100 (tomb)" in r.output
    assert r.output.index("py2_syntax:a.py:3") < r.output.index("no_tests")


def test_attempt_prints_json(env, python_origin, monkeypatch):
    runner.invoke(cli.app, ["summon", python_origin])
    r = runner.invoke(cli.app, ["attempt", "octo-oldlib", "-m", "nix"])
    assert r.exit_code == 0
    assert json.loads(r.output)["outcome"] == "no_change"


def test_status_lists_repos(env, python_origin):
    runner.invoke(cli.app, ["summon", python_origin])
    r = runner.invoke(cli.app, ["status"])
    assert "octo-oldlib" in r.output and "tomb" in r.output


def test_should_stop_continue(env, python_origin):
    runner.invoke(cli.app, ["summon", python_origin])
    r = runner.invoke(cli.app, ["should-stop", "octo-oldlib", "--max-attempts", "3"])
    assert r.exit_code == 0


def test_should_stop_after_max_attempts(env, python_origin):
    runner.invoke(cli.app, ["summon", python_origin])
    for _ in range(3):
        runner.invoke(cli.app, ["attempt", "octo-oldlib", "-m", "nix"])
    r = runner.invoke(cli.app, ["should-stop", "octo-oldlib", "--max-attempts", "3"])
    assert r.exit_code == 1 and "attempts" in r.output
    assert Journal(env).load("octo-oldlib").timeline[-1].kind == "stopped"


def test_should_stop_when_no_haunting_ghosts(env, python_origin):
    runner.invoke(cli.app, ["summon", python_origin])
    j = Journal(env)
    rec = j.load("octo-oldlib")
    for g in rec.ghosts:
        g.status = "unbanishable"
    j.save(rec)
    r = runner.invoke(cli.app, ["should-stop", "octo-oldlib"])
    assert r.exit_code == 1


def test_attempts_counted_since_last_stop(env, python_origin):
    runner.invoke(cli.app, ["summon", python_origin])
    for _ in range(3):
        runner.invoke(cli.app, ["attempt", "octo-oldlib", "-m", "nix"])
    runner.invoke(cli.app, ["should-stop", "octo-oldlib", "--max-attempts", "3"])  # schreibt stopped
    r = runner.invoke(cli.app, ["should-stop", "octo-oldlib", "--max-attempts", "3"])
    assert r.exit_code == 0  # neue Nacht, neuer Zähler


def test_install_shim_writes_cmd(env, tmp_path, monkeypatch):
    monkeypatch.setenv("USERPROFILE", str(tmp_path / "user"))
    r = runner.invoke(cli.app, ["install-shim"])
    assert r.exit_code == 0, r.output
    shim = env / "bin" / "poltergeist.cmd"
    text = shim.read_text(encoding="utf-8")
    assert "-m poltergeist" in text and "%*" in text


def test_summon_without_docker_fails_cleanly(env, python_origin, monkeypatch):
    from poltergeist.sandbox import SandboxUnavailable

    def boom(ws):
        raise SandboxUnavailable("Docker is not running – start Docker Desktop and try again.")

    monkeypatch.setattr(cli, "run_seance", boom)
    r = runner.invoke(cli.app, ["summon", python_origin])
    assert r.exit_code == 1 and "Docker is not running" in r.output
    assert not (env / "workspaces" / "octo-oldlib").exists()
    assert not (env / "journal" / "octo-oldlib.json").exists()


def test_should_stop_ignores_no_tests_ghost(env, python_origin):
    # „Keine Tests“ kann der Agent nicht austreiben (er schreibt keine Tests) – darf den Lauf nicht offen halten.
    runner.invoke(cli.app, ["summon", python_origin])
    j = Journal(env)
    rec = j.load("octo-oldlib")
    for g in rec.ghosts:
        g.status = "banished" if g.kind != "no_tests" else "haunting"
    j.save(rec)
    r = runner.invoke(cli.app, ["should-stop", "octo-oldlib"])
    assert r.exit_code == 1 and "No banishable ghosts" in r.output
