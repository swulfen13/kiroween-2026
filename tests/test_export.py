import json

from poltergeist.export import export
from poltergeist.journal import Journal
from poltergeist.models import Event, Ghost, RepoRecord


def _rec(slug, timeline):
    return RepoRecord(slug, f"https://github.com/octo/{slug}", "2026-11-21T22:00:00",
                      ghosts=[Ghost("py2_syntax:a.py:3", "py2_syntax", 3, "x", r"C:\Users\Admin\.poltergeist\workspaces\a.py:3")],
                      timeline=timeline, best_score=80)


def test_export_writes_index_and_repos(tmp_path):
    home = tmp_path / "home"
    j = Journal(home)
    j.save(_rec("octo-alive", [Event("t", "summoned", 10, "b"), Event("t", "commit", 80, "fix", "a" * 40)]))
    out = tmp_path / "out"
    export(home, out, github_user="pfriepes")
    index = json.loads((out / "index.json").read_text(encoding="utf-8"))
    assert index == [{"slug": "octo-alive", "url": "https://github.com/octo/octo-alive", "score": 80, "state": "alive", "ghosts_open": 1, "commits": 1}]
    repo = json.loads((out / "repos" / "octo-alive.json").read_text(encoding="utf-8"))
    commit = [e for e in repo["timeline"] if e["kind"] == "commit"][0]
    assert commit["link"] == "https://github.com/pfriepes/octo-alive/commit/" + "a" * 40


def test_export_skips_repos_without_run(tmp_path):
    home = tmp_path / "home"
    Journal(home).save(_rec("octo-new", [Event("t", "summoned", 10, "b"), Event("t", "seance", 10, "s")]))
    export(home, tmp_path / "out")
    assert json.loads((tmp_path / "out" / "index.json").read_text(encoding="utf-8")) == []


def test_export_has_no_local_paths(tmp_path):
    home = tmp_path / "home"
    Journal(home).save(_rec("octo-alive", [Event("t", "commit", 80, r"fix in C:\Users\Admin\x", "b" * 40)]))
    export(home, tmp_path / "out")
    text = (tmp_path / "out" / "repos" / "octo-alive.json").read_text(encoding="utf-8")
    assert "C:\\\\Users" not in text and "C:\\Users" not in text and "/Users/" not in text and "/home/" not in text
