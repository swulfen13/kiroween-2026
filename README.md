# 👻 Poltergeist

**A Kiro Crew agent that haunts abandoned Python repos at night and brings them back to life, one reversible commit at a time.**

Built for **Kiroween 2026** · Category: **Resurrection** · Runs as a **Kiro Crew app** · MIT licensed

---

## The problem

GitHub is a graveyard of Python projects nobody maintains any more. They no longer install, still contain Python 2 code, their tests fail and their dependencies have known vulnerabilities. Bringing one back means hours of detective work before you change a single line.

Poltergeist does that grind for you – and does it in a way you can trust.

## How it works

1. **Summon** – paste a GitHub URL into the *Graveyard* dashboard. Poltergeist clones a **copy** and works only on its own branch. The original is never touched, never pushed to.
2. **Séance** – inside a locked-down Docker sandbox it installs the project, runs the tests and analyses the code. Result: a **vitality score (0–100)** and a list of **ghosts** – install failures, Python 2 syntax, failing tests, vulnerable or outdated dependencies, dead code.
3. **Resurrection** – the Poltergeist agent (Kiro Crew, Kiro CLI) picks the worst ghost, reads the evidence and makes one focused change.
4. **The guard** – the séance runs again. The change is kept as a 👻 commit **only** if the vitality score holds or improves **and** no tests disappeared. Otherwise it is rolled back. The decision is made by code, not by the model.
5. **Morning** – the dashboard shows every repo as tomb, ghost or alive, with its vitality curve and a timeline of the night. A static replay site shows real runs to anyone.

| Vitality | Points |
| --- | --- |
| Project installs | 25 |
| Share of passing tests | 40 |
| Dependencies up to date | 20 |
| No known vulnerabilities | 15 |

Below 30 a repo is a 🪦 *tomb*, 30–79 a 👻 *ghost*, 80+ 🌱 *alive*.

## Why you can trust it

| Rule | How it is enforced |
| --- | --- |
| The original repo is never changed | Work happens on a copy, branch `poltergeist/resurrection`, never pushed. A test asserts the origin is untouched. |
| Foreign code never runs on your machine | Install, tests and analysis run in Docker as a non-root user, 2 GB RAM, 2 CPUs, 512 processes, 10-minute timeout. |
| No network for foreign code | Only the install phase has network; tests and analysis run with `--network none`. |
| Every change is reversible | One kept fix = one commit, message starts with 👻. `git revert` undoes any of them. |
| The agent cannot cheat | The guard rejects any change that lowers the score or reduces the number of collected tests – deleting a failing test does not make it green. |
| No endless loops | Max 25 attempts per repo per night; 3 failures on the same ghost mark it *unbanishable*. |
| Only Kiro Crew can drive the backend | Every proxied request must carry Kiro Crew's HMAC signature. |
| Published data is clean | The replay export scrubs local paths and contains real runs only. |

## Built with Kiro

- **Kiro Crew** – Poltergeist *is* a Crew app: `app.json`, the `poltergeist` agent (`agents/`), three skills (`skills/seance`, `skills/resurrect`, `skills/export`), a nightly cron, a React dashboard and a backend behind Crew's signed proxy.
- **Kiro CLI** – the agent's reasoning runs on Kiro CLI through Crew.
- **Specs** – `.kiro/specs/poltergeist/` holds requirements (EARS style), design and the task plan the project was built from.
- **Steering** – `.kiro/steering/product.md` and `tech.md` keep every session on the same rules (copy only, sandbox only, guard decides).
- **Hooks** – `.kiro/hooks/run-tests-on-save.kiro.hook` runs the fast test suite whenever a file in `poltergeist/` is saved.

## Architecture

```
poltergeist/      Python core: workspace copy, Docker sandbox, séance parsers,
                  vitality score, guard, journal, export, CLI (typer)
sandbox/          Dockerfile of the analysis sandbox (pytest, pip-audit, vulture)
agents/ skills/   Kiro Crew agent and skills
backend/          Dashboard API (stdlib only, verifies Crew's HMAC)
ui/               Crew dashboard (React + TypeScript), incl. the ghost guide
replay/           Static replay site (React + Vite)
tests/            75 Python tests (11 need Docker) · ui: 13 Vitest tests
```

## Run it

Requirements: Windows, Docker Desktop, Python 3.12, Node 20+, Kiro Crew.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m poltergeist install-shim     # fixed CLI path for the agent
cd ui; npm install --legacy-peer-deps; npm run build; cd ..
kirocrew app install .                                 # then enable it in the Crew dashboard
```

Open **Graveyard** in Kiro Crew, summon a repo, press **Haunt now**.

Tests: `.\.venv\Scripts\python -m pytest` (add `-m "not docker"` without Docker) · `cd ui; npm test`.

## Limitations

- Python repos only; tested on Windows.
- A séance takes ~100 s because each attempt reinstalls in a fresh container, so 25 attempts take about 40 minutes.
- How far a repo gets depends on the model and on the repo – some ghosts stay *unbanishable* and are reported honestly.

## Tools used

Kiro (Crew, CLI, specs, steering, hooks) for the app and its agent. Claude was used as a coding assistant. No pre-existing code was incorporated; third-party libraries are listed in `pyproject.toml` and the `package.json` files.
