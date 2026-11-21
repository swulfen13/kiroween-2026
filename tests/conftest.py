import subprocess
from pathlib import Path

import pytest


def _git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def make_origin(tmp_path: Path, files: dict[str, str], name: str = "oldlib") -> str:
    """Legt ein Bare-Repo mit den Dateien an und gibt eine file://-URL zurück."""
    src = tmp_path / f"{name}-src"
    src.mkdir()
    for rel, content in files.items():
        p = src / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    _git(src, "init", "-q", "-b", "main")
    _git(src, "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
    _git(src, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init")
    bare = tmp_path / "octo" / f"{name}.git"
    bare.parent.mkdir(parents=True, exist_ok=True)
    _git(tmp_path, "clone", "-q", "--bare", str(src), str(bare))
    return bare.as_uri()


@pytest.fixture
def python_origin(tmp_path):
    return make_origin(tmp_path, {"oldlib/__init__.py": "def add(a, b):\n    return a + b\n", "README.md": "old\n"})
