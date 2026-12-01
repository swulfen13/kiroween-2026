import subprocess

import pytest

from poltergeist import sandbox
from tests.conftest import make_origin

pytestmark = pytest.mark.docker


@pytest.fixture(scope="session", autouse=True)
def image():
    sandbox.build_image()


def test_run_echo(tmp_path):
    r = sandbox.run(tmp_path, "echo spuk", network=False)
    assert r.exit_code == 0 and "spuk" in r.output and not r.timed_out


def test_run_sees_workspace(tmp_path):
    (tmp_path / "hallo.txt").write_text("boo")
    r = sandbox.run(tmp_path, "cat hallo.txt", network=False)
    assert r.output.strip() == "boo"


def test_run_no_network(tmp_path):
    r = sandbox.run(tmp_path, "python -c \"import urllib.request; urllib.request.urlopen('https://pypi.org', timeout=5)\"", network=False)
    assert r.exit_code != 0


def test_run_timeout_kills_container(tmp_path):
    r = sandbox.run(tmp_path, "sleep 60", network=False, timeout=3)
    assert r.timed_out
    ps = subprocess.run([sandbox.docker_bin(), "ps", "-q", "--filter", "label=poltergeist"], capture_output=True, text=True).stdout
    assert ps.strip() == ""


def test_install_simple_package(tmp_path):
    (tmp_path / "setup.py").write_text("from setuptools import setup\nsetup(name='mini', version='0.1', py_modules=['mini'])\n")
    (tmp_path / "mini.py").write_text("X = 1\n")
    r = sandbox.install(tmp_path)
    assert r.exit_code == 0, r.output
    check = sandbox.run(tmp_path, ".pg-venv/bin/python -c 'import mini, pytest; print(mini.X)'", network=False)
    assert check.output.strip().endswith("1")


def test_install_failure_reported(tmp_path):
    (tmp_path / "requirements.txt").write_text("dieses-paket-gibt-es-garantiert-nicht==9.9.9\n")
    r = sandbox.install(tmp_path)
    assert r.exit_code != 0



def test_docker_env_adds_docker_dir_to_path(monkeypatch):
    # Crew-Prozesse, die vor der Docker-Installation gestartet wurden, kennen Dockers Ordner nicht;
    # ohne ihn findet docker beim Image-Download sein Anmelde-Hilfsprogramm nicht.
    import os
    monkeypatch.setenv("PATH", r"C:\Windows\System32")
    path = sandbox.docker_env()["PATH"].split(os.pathsep)
    assert str(sandbox._WIN_DOCKER.parent) in path or os.path.dirname(sandbox.docker_bin()) in path


def test_install_leaves_no_undeletable_symlink(tmp_path):
    (tmp_path / "setup.py").write_text("from setuptools import setup\nsetup(name='mini', version='0.1', py_modules=['mini'])\n")
    (tmp_path / "mini.py").write_text("X = 1\n")
    assert sandbox.install(tmp_path).exit_code == 0
    assert not (tmp_path / ".pg-venv" / "lib64").exists() and not (tmp_path / ".pg-venv" / "lib64").is_symlink()


def test_unreachable_docker_raises_instead_of_fake_ghost(tmp_path, monkeypatch):
    # Ohne laufendes Docker darf keine Séance einen falschen „install_fail“-Geist melden.
    import subprocess as sp

    def fake_run(args, **kw):
        return sp.CompletedProcess(args, 1, "", "failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine")

    monkeypatch.setattr(sandbox.subprocess, "run", fake_run)
    with pytest.raises(sandbox.SandboxUnavailable):
        sandbox.run(tmp_path, "echo hi", network=False)
