"""Docker-Sandbox: fremder Code läuft nur hier, nie direkt auf dem Rechner."""
from __future__ import annotations

import os
import shutil
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path

IMAGE = "poltergeist-sandbox"
LIMITS = ["--memory", "2g", "--cpus", "2", "--pids-limit", "512"]
DEFAULT_TIMEOUT = 600
_WIN_DOCKER = Path(r"C:\Program Files\Docker\Docker\resources\bin\docker.exe")

INSTALL_SCRIPT = r"""
python -m venv .pg-venv || exit 1
# lib64-Verweis ist unnötig und unter Windows nicht löschbar
rm -f .pg-venv/lib64
P=.pg-venv/bin/pip
$P install -q --disable-pip-version-check pytest || exit 1
rc=0
if [ -f pyproject.toml ] || [ -f setup.py ]; then $P install -q --disable-pip-version-check -e . || rc=1; fi
for f in requirements*.txt; do
  [ -f "$f" ] && { $P install -q --disable-pip-version-check -r "$f" || rc=1; }
done
exit $rc
"""


class SandboxUnavailable(RuntimeError):
    """Docker läuft nicht – dann gibt es kein Séance-Ergebnis, statt eines falschen Geists."""


_DOCKER_DOWN = ("failed to connect to the docker api", "cannot connect to the docker daemon", "error during connect")


@dataclass
class RunResult:
    exit_code: int
    output: str
    timed_out: bool = False


def docker_bin() -> str:
    found = shutil.which("docker")
    if found:
        return found
    if _WIN_DOCKER.exists():
        return str(_WIN_DOCKER)
    raise SandboxUnavailable("Docker not found – is Docker Desktop installed?")


def docker_env() -> dict[str, str]:
    """Umgebung mit Dockers Ordner im PATH (für docker-credential-desktop beim Image-Download)."""
    env = dict(os.environ)
    dirs = [os.path.dirname(docker_bin())]
    if _WIN_DOCKER.exists():
        dirs.append(str(_WIN_DOCKER.parent))
    env["PATH"] = os.pathsep.join(dict.fromkeys(dirs + env.get("PATH", "").split(os.pathsep)))
    return env


def build_image() -> None:
    root = Path(__file__).resolve().parent.parent / "sandbox"
    subprocess.run([docker_bin(), "build", "-q", "-t", IMAGE, str(root)], check=True, capture_output=True, env=docker_env())


def run(ws: Path, cmd: str, network: bool, timeout: int = DEFAULT_TIMEOUT) -> RunResult:
    name = f"pg-{uuid.uuid4().hex[:12]}"
    args = [docker_bin(), "run", "--rm", "--name", name, "--label", "poltergeist", *LIMITS]
    if not network:
        args += ["--network", "none"]
    args += ["-v", f"{Path(ws).resolve()}:/work", "-w", "/work", IMAGE, "sh", "-c", cmd]
    try:
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=docker_env())
        out = (p.stdout or "") + (p.stderr or "")
        if p.returncode != 0 and any(m in out.lower() for m in _DOCKER_DOWN):
            raise SandboxUnavailable("Docker is not running – start Docker Desktop and try again.")
        return RunResult(p.returncode, out)
    except subprocess.TimeoutExpired as e:
        subprocess.run([docker_bin(), "kill", name], capture_output=True, env=docker_env())
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return RunResult(-1, out + f"\n[Poltergeist] Timed out after {timeout}s – container killed.", True)


def install(ws: Path, timeout: int = DEFAULT_TIMEOUT) -> RunResult:
    return run(ws, INSTALL_SCRIPT, network=True, timeout=timeout)
