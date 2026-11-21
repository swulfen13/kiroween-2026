import shutil
from pathlib import Path

import pytest

from poltergeist import sandbox
from poltergeist.seance import seance
from poltergeist.vitality import vitality

pytestmark = pytest.mark.docker
FIX = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module", autouse=True)
def image():
    sandbox.build_image()


def test_seance_on_dead_fixture(tmp_path):
    ws = tmp_path / "dead"
    shutil.copytree(FIX / "dead_repo", ws)
    health, ghosts = seance(ws)
    kinds = {g.kind for g in ghosts}
    assert "py2_syntax" in kinds and "test_fail" in kinds
    assert "vuln" in kinds and "outdated_dep" in kinds
    assert "py2_syntax:oldlib/__init__.py:9" in {g.id for g in ghosts}
    assert vitality(health) < 80


def test_seance_on_healthy_project(tmp_path):
    (tmp_path / "setup.py").write_text("from setuptools import setup\nsetup(name='mini', version='0.1', py_modules=['mini'])\n")
    (tmp_path / "mini.py").write_text("def inc(x):\n    return x + 1\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_mini.py").write_text("from mini import inc\n\ndef test_inc():\n    assert inc(1) == 2\n")
    health, ghosts = seance(tmp_path)
    assert (health.installable, health.tests_collected, health.tests_passed, health.vulns) == (True, 1, 1, 0)
    assert vitality(health) == 100 and ghosts == []


def test_seance_no_tests_ghost(tmp_path):
    (tmp_path / "setup.py").write_text("from setuptools import setup\nsetup(name='mini', version='0.1', py_modules=['mini'])\n")
    (tmp_path / "mini.py").write_text("def inc(x):\n    return x + 1\n")
    health, ghosts = seance(tmp_path)
    assert health.tests_collected == 0
    assert [g.id for g in ghosts] == ["no_tests"]
