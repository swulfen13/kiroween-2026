"""Übersetzt Ausgaben von pytest, pip, pip-audit, vulture und compileall in Zahlen und Geister."""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET

from .models import Ghost

TOOLING = {"pip", "setuptools", "wheel"}
MAX_GHOSTS = 10


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _path(p: str) -> str:
    return p.replace("\\", "/").lstrip("./")


def _suites(xml: str):
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return []
    return [root] if root.tag == "testsuite" else list(root.iter("testsuite"))


def parse_junit(xml: str) -> tuple[int, int]:
    collected = passed = 0
    for s in _suites(xml):
        n = int(s.get("tests", 0))
        bad = sum(int(s.get(k, 0)) for k in ("failures", "errors", "skipped"))
        collected += n
        passed += n - bad
    return collected, passed


def parse_test_failures(xml: str) -> list[Ghost]:
    ghosts: list[Ghost] = []
    for s in _suites(xml):
        for case in s.iter("testcase"):
            problem = case.find("failure")
            if problem is None:
                problem = case.find("error")
            if problem is None:
                continue
            cls, name = case.get("classname", ""), case.get("name", "")
            full = f"{cls}.{name}" if cls else name
            evidence = (problem.get("message", "") + "\n" + (problem.text or ""))[-1500:]
            ghosts.append(Ghost(f"test_fail:{full}", "test_fail", 2, f"{full} schlägt fehl", evidence.strip()))
            if len(ghosts) >= MAX_GHOSTS:
                return ghosts
    return ghosts


def _load(text: str):
    text = text.strip().lstrip("﻿")
    return json.loads(text) if text else None


def parse_outdated(list_json: str, outdated_json: str) -> tuple[int, int, list[Ghost]]:
    installed = [p for p in (_load(list_json) or []) if _norm(p["name"]) not in TOOLING]
    old = [p for p in (_load(outdated_json) or []) if _norm(p["name"]) not in TOOLING]
    ghosts = [
        Ghost(f"outdated_dep:{_norm(p['name'])}", "outdated_dep", 1, f"{p['name']} {p['version']} → {p['latest_version']}", "")
        for p in old
    ]
    return len(installed), len(old), ghosts


def parse_audit(text: str) -> list[Ghost]:
    data = _load(text) or {}
    ghosts: list[Ghost] = []
    for dep in data.get("dependencies", []):
        if _norm(dep["name"]) in TOOLING or not dep.get("vulns"):
            continue
        ids = list(dict.fromkeys(v["id"] for v in dep["vulns"]))
        fixes = sorted({f for v in dep["vulns"] for f in v.get("fix_versions", [])})
        evidence = ", ".join(ids) + (f" – behoben in: {', '.join(fixes)}" if fixes else "")
        ghosts.append(Ghost(f"vuln:{_norm(dep['name'])}", "vuln", 3, f"{dep['name']} {dep['version']}: {len(ids)} bekannte Sicherheitslücken", evidence))
    return ghosts


_VULTURE = re.compile(r"^(.+?):(\d+): (.+) \((\d+)% confidence\)\s*$")


def parse_vulture(text: str, min_confidence: int = 80) -> list[Ghost]:
    ghosts: list[Ghost] = []
    for line in text.lstrip("﻿").splitlines():
        m = _VULTURE.match(line.strip())
        if not m or int(m.group(4)) < min_confidence:
            continue
        loc = f"{_path(m.group(1))}:{m.group(2)}"
        ghosts.append(Ghost(f"dead_code:{loc}", "dead_code", 1, f"Toter Code: {m.group(3)}", loc))
        if len(ghosts) >= MAX_GHOSTS:
            break
    return ghosts


_COMPILE = re.compile(r'File "(.+?)", line (\d+)\n(.*?)\n\s*(?:\^+\s*\n)?\s*(SyntaxError: .+)', re.S)


def parse_compileall(text: str) -> list[Ghost]:
    ghosts: list[Ghost] = []
    for m in _COMPILE.finditer(text.lstrip("﻿")):
        loc = f"{_path(m.group(1))}:{m.group(2)}"
        code = m.group(3).strip()
        ghosts.append(Ghost(f"py2_syntax:{loc}", "py2_syntax", 3, f"Syntaxfehler (vermutlich Python 2) in {loc}", f"{code}\n{m.group(4).strip()}"))
    return ghosts[:MAX_GHOSTS]
