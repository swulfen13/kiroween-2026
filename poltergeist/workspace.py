"""Arbeitskopie eines Repos: klonen, Branch anlegen, committen, verwerfen.

Das Original wird nie verändert: geklont wird nach <home>/workspaces/<slug>,
gearbeitet nur auf dem Branch poltergeist/resurrection, es wird nie gepusht.
"""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import url2pathname

BRANCH = "poltergeist/resurrection"
AUTHOR = ["-c", "user.name=Poltergeist", "-c", "user.email=poltergeist@users.noreply.github.com"]
EXCLUDES = [".pg-venv/", ".pg-*", "__pycache__/", "*.pyc", "*.egg-info/", ".pytest_cache/", "build/"]
SKIP_DIRS = {".git", ".pg-venv", "node_modules", ".venv", "venv"}


class SummonError(Exception):
    pass


def _git(ws: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ws, check=check, capture_output=True, text=True, encoding="utf-8")


def _uri_to_path(uri: str) -> Path:
    p = urlparse(uri)
    return Path(url2pathname(unquote(p.netloc + p.path) if os.name == "nt" and p.netloc else unquote(p.path)))


def slug_for(url: str) -> str:
    parts = [x for x in urlparse(url).path.strip("/").split("/") if x]
    owner, repo = parts[-2], parts[-1]
    if repo.endswith(".git"):
        repo = repo[:-4]
    return f"{owner}-{repo}".lower()


def _rmtree(path: Path) -> None:
    def _onerror(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    if path.exists():
        shutil.rmtree(path, onexc=_onerror)


def _has_python(ws: Path) -> bool:
    for root, dirs, files in os.walk(ws):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if any(f.endswith(".py") for f in files):
            return True
    return False


def summon(url: str, home: Path) -> str:
    slug = slug_for(url)
    ws = Path(home) / "workspaces" / slug
    if ws.exists() and any(ws.iterdir()):  # leerer Rest eines abgebrochenen Laufs darf wiederverwendet werden
        raise SummonError(f"'{slug}' is already summoned.")
    ws.parent.mkdir(parents=True, exist_ok=True)
    clone = subprocess.run(["git", "clone", "-q", "--depth", "1", url, str(ws)], capture_output=True, text=True, encoding="utf-8")
    if clone.returncode != 0:
        _rmtree(ws)
        raise SummonError(f"Clone failed: {clone.stderr.strip()[-300:]}")
    if not _has_python(ws):
        _rmtree(ws)
        raise SummonError("No Python code found – Poltergeist only haunts Python repos.")
    _git(ws, "checkout", "-q", "-b", BRANCH)
    exclude = ws / ".git" / "info" / "exclude"
    exclude.parent.mkdir(parents=True, exist_ok=True)
    with exclude.open("a", encoding="utf-8") as f:
        f.write("\n" + "\n".join(EXCLUDES) + "\n")
    return slug


def has_changes(ws: Path) -> bool:
    return bool(_git(ws, "status", "--porcelain").stdout.strip())


def commit_all(ws: Path, message: str) -> str | None:
    if not has_changes(ws):
        return None
    _git(ws, "add", "-A")
    _git(ws, *AUTHOR, "commit", "-q", "-m", message)
    return _git(ws, "rev-parse", "HEAD").stdout.strip()


def discard(ws: Path) -> None:
    _git(ws, "reset", "-q", "--hard", "HEAD")
    _git(ws, "clean", "-q", "-fd")


def log(ws: Path) -> list[tuple[str, str]]:
    out = _git(ws, "log", "--format=%H%x1f%s").stdout
    return [tuple(line.split("\x1f", 1)) for line in out.splitlines() if line]
