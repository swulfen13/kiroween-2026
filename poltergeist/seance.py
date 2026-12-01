"""Séance: installiert, testet und analysiert ein Repo in der Sandbox.

Phasen (docs/design.md, Sandbox-Regeln):
  1. Installation          – mit Netz (nur Paket-Downloads)
  2. Tests + Code-Analyse  – OHNE Netz (hier läuft fremder Code)
  3. Paket-Metadaten       – mit Netz, aber nur Werkzeuge aus /opt/tools lesen Metadaten
                             (pip list/pip-audit --path); Projektcode wird nicht ausgeführt.
"""
from __future__ import annotations

from pathlib import Path

from . import sandbox
from .models import Ghost, Health
from .parsers import parse_audit, parse_compileall, parse_junit, parse_outdated, parse_test_failures, parse_vulture

SITE = ".pg-venv/lib/python3.12/site-packages"
OUTPUTS = [".pg-junit.xml", ".pg-vulture.txt", ".pg-compile.txt", ".pg-list.json", ".pg-outdated.json", ".pg-audit.json"]

ANALYSE = r"""
rm -f .pg-junit.xml .pg-vulture.txt .pg-compile.txt
if [ -x .pg-venv/bin/python ]; then
  .pg-venv/bin/python -m pytest -q -p no:cacheprovider --continue-on-collection-errors -o 'python_files=test*.py *_test.py' --junitxml=.pg-junit.xml > /dev/null 2>&1
fi
/opt/tools/bin/vulture . --exclude .pg-venv --min-confidence 60 > .pg-vulture.txt 2>/dev/null
/opt/tools/bin/python -m compileall -q -x '[/\\]\.pg-venv' . > .pg-compile.txt 2>&1
exit 0
"""

METADATA = rf"""
rm -f .pg-list.json .pg-outdated.json .pg-audit.json
[ -d {SITE} ] || exit 0
/opt/tools/bin/pip list --path {SITE} --format json > .pg-list.json 2>/dev/null
/opt/tools/bin/pip list --path {SITE} --outdated --format json > .pg-outdated.json 2>/dev/null
/opt/tools/bin/pip-audit --path {SITE} -f json > .pg-audit.json 2>/dev/null
exit 0
"""


def _read(ws: Path, name: str) -> str:
    p = ws / name
    return p.read_text(encoding="utf-8-sig", errors="replace") if p.exists() else ""


def seance(ws: Path) -> tuple[Health, list[Ghost]]:
    ws = Path(ws)
    ghosts: list[Ghost] = []

    inst = sandbox.install(ws)
    installable = inst.exit_code == 0
    if not installable:
        tail = "\n".join(inst.output.strip().splitlines()[-40:])
        ghosts.append(Ghost("install_fail", "install_fail", 3, "Project cannot be installed", tail))

    sandbox.run(ws, ANALYSE, network=False)
    sandbox.run(ws, METADATA, network=True)

    junit = _read(ws, ".pg-junit.xml")
    collected, passed = parse_junit(junit)
    total, outdated, outdated_ghosts = parse_outdated(_read(ws, ".pg-list.json") or "[]", _read(ws, ".pg-outdated.json") or "[]")
    vuln_ghosts = parse_audit(_read(ws, ".pg-audit.json"))

    ghosts += parse_compileall(_read(ws, ".pg-compile.txt"))
    ghosts += parse_test_failures(junit)
    if installable and collected == 0:
        ghosts.append(Ghost("no_tests", "no_tests", 1, "No tests found", ""))
    ghosts += vuln_ghosts + outdated_ghosts + parse_vulture(_read(ws, ".pg-vulture.txt"))

    health = Health(installable, collected, passed, total, outdated, len(vuln_ghosts))
    return health, ghosts
