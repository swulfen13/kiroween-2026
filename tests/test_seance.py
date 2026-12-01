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


def test_one_broken_test_module_does_not_hide_the_others(tmp_path):
    # Ein Modul mit Python-2-Syntax darf pytest nicht abbrechen lassen:
    # sonst sieht eine ehrliche Reparatur wie „weniger Tests“ aus und der Wächter verwirft sie.
    (tmp_path / "setup.py").write_text("from setuptools import setup\nsetup(name='mini', version='0.1', py_modules=['mini'])\n")
    (tmp_path / "mini.py").write_text("def inc(x):\n    return x + 1\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_ok.py").write_text("from mini import inc\n\ndef test_a():\n    assert inc(1) == 2\n\ndef test_b():\n    assert inc(2) == 3\n")
    (tmp_path / "tests" / "test_broken.py").write_text("def test_c():\n    print 'old'\n")
    health, ghosts = seance(tmp_path)
    assert health.tests_collected == 3  # 2 echte Tests + 1 Modul, das nicht geladen werden kann
    assert health.tests_passed == 2


def test_old_style_test_py_is_found(tmp_path):
    # Viele alte Projekte legen ihre Tests in tests/test.py – pytest sucht standardmäßig nur test_*.py.
    (tmp_path / "setup.py").write_text("from setuptools import setup\nsetup(name='mini', version='0.1', py_modules=['mini'])\n")
    (tmp_path / "mini.py").write_text("def inc(x):\n    return x + 1\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test.py").write_text("import unittest\nfrom mini import inc\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(inc(1), 2)\n    def test_b(self):\n        self.assertEqual(inc(2), 3)\n")
    health, ghosts = seance(tmp_path)
    assert (health.tests_collected, health.tests_passed) == (2, 2)
