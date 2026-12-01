import subprocess

import pytest

from poltergeist import workspace as ws_mod
from poltergeist.workspace import SummonError, commit_all, discard, has_changes, log, summon
from tests.conftest import make_origin


def _branch(path):
    return subprocess.run(["git", "branch", "--show-current"], cwd=path, capture_output=True, text=True).stdout.strip()


def test_summon_creates_branch(tmp_path, python_origin):
    home = tmp_path / "home"
    slug = summon(python_origin, home)
    assert slug == "octo-oldlib"
    ws = home / "workspaces" / slug
    assert (ws / "oldlib" / "__init__.py").exists()
    assert _branch(ws) == "poltergeist/resurrection"


def test_summon_excludes_poltergeist_files(tmp_path, python_origin):
    home = tmp_path / "home"
    ws = home / "workspaces" / summon(python_origin, home)
    (ws / ".pg-venv").mkdir()
    (ws / ".pg-venv" / "x").write_text("x")
    (ws / ".pg-junit.xml").write_text("x")
    assert has_changes(ws) is False


def test_summon_rejects_non_python(tmp_path):
    url = make_origin(tmp_path, {"index.js": "console.log(1)\n"}, name="jsthing")
    home = tmp_path / "home"
    with pytest.raises(SummonError):
        summon(url, home)
    assert not (home / "workspaces" / "octo-jsthing").exists()


def test_summon_bad_url_cleans_up(tmp_path):
    home = tmp_path / "home"
    with pytest.raises(SummonError):
        summon((tmp_path / "octo" / "missing.git").as_uri(), home)
    assert not (home / "workspaces" / "octo-missing").exists()


def test_summon_twice_fails(tmp_path, python_origin):
    home = tmp_path / "home"
    summon(python_origin, home)
    with pytest.raises(SummonError):
        summon(python_origin, home)


def test_commit_all_returns_none_without_changes(tmp_path, python_origin):
    home = tmp_path / "home"
    ws = home / "workspaces" / summon(python_origin, home)
    assert commit_all(ws, "👻 nichts") is None


def test_commit_all_commits_and_logs(tmp_path, python_origin):
    home = tmp_path / "home"
    ws = home / "workspaces" / summon(python_origin, home)
    (ws / "oldlib" / "new.py").write_text("x = 1\n")
    sha = commit_all(ws, "👻 Geist #1 ausgetrieben")
    assert sha and len(sha) == 40
    assert log(ws)[0] == (sha, "👻 Geist #1 ausgetrieben")
    assert has_changes(ws) is False


def test_discard_restores_and_removes_new_files(tmp_path, python_origin):
    home = tmp_path / "home"
    ws = home / "workspaces" / summon(python_origin, home)
    (ws / "oldlib" / "__init__.py").write_text("kaputt\n")
    (ws / "oldlib" / "neu.py").write_text("x\n")
    discard(ws)
    assert (ws / "oldlib" / "__init__.py").read_text() == "def add(a, b):\n    return a + b\n"
    assert not (ws / "oldlib" / "neu.py").exists()
    assert has_changes(ws) is False


def test_original_untouched(tmp_path, python_origin):
    bare = ws_mod._uri_to_path(python_origin)
    before = subprocess.run(["git", "rev-parse", "main"], cwd=bare, capture_output=True, text=True).stdout
    home = tmp_path / "home"
    ws = home / "workspaces" / summon(python_origin, home)
    (ws / "x.py").write_text("y = 2\n")
    commit_all(ws, "👻 test")
    after = subprocess.run(["git", "rev-parse", "main"], cwd=bare, capture_output=True, text=True).stdout
    branches = subprocess.run(["git", "branch"], cwd=bare, capture_output=True, text=True).stdout
    assert before == after
    assert "poltergeist" not in branches


def test_slug_from_github_url():
    assert ws_mod.slug_for("https://github.com/Octo-Org/Old_Lib.git") == "octo-org-old_lib"
    assert ws_mod.slug_for("https://github.com/octo/oldlib/") == "octo-oldlib"


def test_build_leftovers_are_not_changes(tmp_path, python_origin):
    # Installation/Tests im Container erzeugen Build-Reste – die gehören nie in einen 👻-Commit.
    home = tmp_path / "home"
    ws = home / "workspaces" / summon(python_origin, home)
    (ws / "oldlib" / "__pycache__").mkdir()
    (ws / "oldlib" / "__pycache__" / "x.cpython-312.pyc").write_bytes(b"\0")
    (ws / "oldlib.egg-info").mkdir()
    (ws / "oldlib.egg-info" / "PKG-INFO").write_text("x")
    (ws / ".pytest_cache").mkdir()
    (ws / ".pytest_cache" / "v").write_text("x")
    assert has_changes(ws) is False


def test_summon_reuses_empty_leftover_folder(tmp_path, python_origin):
    # Ein abgebrochenes Beschwören kann einen leeren Ordner hinterlassen (unter Windows oft noch gesperrt).
    slug = ws_mod.slug_for(python_origin)
    (tmp_path / "workspaces" / slug).mkdir(parents=True)
    assert summon(python_origin, tmp_path) == slug
    assert (tmp_path / "workspaces" / slug / ".git").exists()
