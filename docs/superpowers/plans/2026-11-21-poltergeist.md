# Poltergeist Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Eine Kiro-Crew-App, die verlassene Python-Repos als Kopie klont, im Docker-Container analysiert (Séance) und autonom wiederbelebt – jede Änderung ein Git-Commit – plus Dashboard und statische Replay-Seite.

**Architecture:** Alles Deterministische (Klonen, Sandbox, Analyse, Lebendigkeits-Wert, Commit-Wächter, Export) steckt in einem getesteten Python-Paket `poltergeist` mit CLI. Der Crew-Agent ist nur der „Kopf“: Er liest den Séance-Bericht, ändert Code und ruft `poltergeist attempt` auf; der Wächter im Code (nicht das Modell) entscheidet, ob committet oder verworfen wird. Ein FastAPI-Backend liefert die Daten an das React-Dashboard; der Export erzeugt JSON für die statische Replay-Seite.

**Tech Stack:** Python 3.12, typer, FastAPI, pytest; Docker (Image `poltergeist-sandbox` auf python:3.12-slim mit pytest, pip-audit, vulture); React + TypeScript + Vite (Crew-UI, Library-Mode); Vite-SPA für Replay; Kiro Crew 0.13 auf Windows nativ.

**Spec:** `docs/design.md`

## Global Constraints

- Repo-Root = `claude projekts/hackathon/kiroween-2026`, öffentlich auf GitHub, Lizenz MIT, `/.kiro` im Root und NICHT in `.gitignore`.
- Das Original-Repo wird nie verändert oder gepusht; gearbeitet wird nur in `$POLTERGEIST_HOME/workspaces/<slug>` (Default `~/.poltergeist`) auf Branch `poltergeist/resurrection`.
- Fremder Code läuft ausschließlich im Container: Install-Phase mit Netzwerk, Test-/Analyse-Phase mit `--network none`; Limits `--memory 2g --cpus 2 --pids-limit 512`, Timeout 600 s pro Phase; gemountet nur der Workspace.
- Jede behaltene Änderung = genau ein Commit, Nachricht beginnt mit `👻 `. Verschlechterung ⇒ `git reset --hard HEAD`, kein Commit.
- Lebendigkeit 0–100: installierbar 25, Anteil grüner Tests 40, Abhängigkeiten aktuell 20, keine bekannten Sicherheitslücken 15. Zustand: `tomb` < 30, `ghost` 30–79, `alive` ≥ 80.
- Stopp: Wert 100 oder keine Geister, `max_attempts` (Default 25), 3 Fehlversuche am selben Geist ⇒ Geist `unbanishable`.
- Nur Python-Repos. Agent-Standardmodell: günstiges Modell (Qwen3 Coder Next); Replay zeigt nur echte Läufe.
- Deadline 4.12.2026 23:00 MEZ; ab 2.12. nur Video/Write-up/Einreichung.

## Review Focus

1. Repo ohne Tests ⇒ Testanteil zählt 0 von 40, Lauf bricht nicht ab; Geist `no_tests` wird gemeldet. (Test in Task 2)
2. Installation hängt oder Container läuft über Timeout ⇒ Phase gilt als fehlgeschlagen, Container wird gekillt, Lauf geht weiter. (Test in Task 4)
3. Agent ruft `attempt` ohne Änderung auf ⇒ kein leerer Commit, Ergebnis `no_change`. (Test in Task 6)
4. Ungültige/private/nicht-Python-URL beim Beschwören ⇒ klare Fehlermeldung, kein halber Workspace bleibt liegen. (Test in Task 3)
5. Agent ändert Tests, um sie grün zu machen (Tests löschen) ⇒ Wächter verwirft Versuche, bei denen die Zahl gesammelter Tests sinkt. (Test in Task 6)

---

### Task 1: Gerüst und Umgebungs-Check (Spike, bleibt als Skelett)

**Files:**
- Create: `app.json`, `agents/poltergeist.json`, `skills/seance/SKILL.md` (Platzhalter), `ui/` (Vite-Library-Gerüst mit `src/App.tsx` „Hallo Friedhof“), `LICENSE` (MIT), `.gitignore`, `.kiro/steering/product.md`, `.kiro/steering/tech.md`, `pyproject.toml`, `docs/notes/env-check.md`

- [ ] **Step 1:** `git init`, Branch `main`, MIT-Lizenz (Paul Friepes, 2026), `.gitignore` (node_modules, dist, .venv, __pycache__ – nicht `.kiro`).
- [ ] **Step 2:** Steering-Dateien aus `docs/design.md` (product.md: Zweck, Ziele, Anti-Ziele; tech.md: Stack + Global Constraints).
- [ ] **Step 2b:** Kiro-Spec anlegen: `.kiro/specs/poltergeist/requirements.md`, `design.md`, `tasks.md` (im Kiro-Spec-Format, Inhalt aus `docs/design.md` und diesem Plan); Paul öffnet den Ordner einmal in Kiro, damit Kiro die Spec erkennt. Dazu ein Agent-Hook `.kiro/hooks/` „bei Speichern von `poltergeist/*.py` ⇒ `pytest -q -m 'not docker'`“. (Das Write-up muss Specs, Hooks und Steering zeigen.)
- [ ] **Step 3:** Minimales `app.json` (`name: "poltergeist"`, Agent, Skill, UI-Seite `/apps/poltergeist` Label „Friedhof“, Icon `Ghost`), UI bauen (`npm install && npm run build` ⇒ `ui/dist/index.mjs`).
- [ ] **Step 4:** Installieren: `POST http://localhost:5476/api/apps/install` mit `{"source": "<repo-pfad>"}`, dann `POST /api/apps/poltergeist/enable`.
Expected: Seite „Friedhof“ erscheint in der Crew-Sidebar.
- [ ] **Step 5:** Im Chat mit dem Agenten `python --version` und `docker run --rm hello-world` ausführen lassen.
Expected: Agent kann Shell-Befehle ausführen und Docker erreichen. Ergebnisse (inkl. Abweichungen von der Doku, Windows-Pfade, wie der Agent Shell aufruft, Backend-HMAC-Paketname) in `docs/notes/env-check.md` festhalten. **Wenn der Agent keine Shell hat: stoppen und Paul fragen.**
- [ ] **Step 6:** Commit `chore: Crew-App-Gerüst und Kiro-Steering`.

### Task 2: Kernmodelle, Lebendigkeit, Journal

**Files:** Create `poltergeist/models.py`, `poltergeist/vitality.py`, `poltergeist/journal.py`; Test `tests/test_vitality.py`, `tests/test_journal.py`

**Interfaces – Produces:**
- `@dataclass Ghost(id: str, kind: Literal["install_fail","test_fail","no_tests","outdated_dep","vuln","dead_code","py2_syntax"], severity: int  # 1..3, title: str, evidence: str, status: Literal["haunting","banished","unbanishable"]="haunting", failures: int=0)`
- `@dataclass Health(installable: bool, tests_collected: int, tests_passed: int, deps_total: int, deps_outdated: int, vulns: int)`
- `vitality(h: Health) -> int`, `state(score: int) -> Literal["tomb","ghost","alive"]`
- `Journal(home: Path)`: `load(slug) -> RepoRecord`, `save(rec: RepoRecord)`, `list() -> list[RepoRecord]`; `RepoRecord(slug, url, created, ghosts: list[Ghost], timeline: list[Event], best_score: int, best_tests_collected: int)`; `Event(ts, kind: Literal["summoned","seance","commit","rejected","no_change","stopped"], score: int, message: str, sha: str|None)`; gespeichert als `$HOME/journal/<slug>.json`.

- [ ] **Step 1: Failing tests**
```python
def test_vitality_full(): assert vitality(Health(True, 10, 10, 5, 0, 0)) == 100
def test_vitality_dead(): assert vitality(Health(False, 0, 0, 5, 5, 3)) == 0
def test_vitality_no_tests(): assert vitality(Health(True, 0, 0, 4, 2, 0)) == 25 + 0 + 10 + 15
def test_vitality_partial(): assert vitality(Health(True, 10, 5, 0, 0, 1)) == 25 + 20 + 20 + 0
def test_states(): assert [state(29), state(30), state(79), state(80)] == ["tomb","ghost","ghost","alive"]
def test_journal_roundtrip(tmp_path): ...  # save → load ergibt gleiches RepoRecord inkl. Ghost-Status
```
(Keine Abhängigkeiten ⇒ volle 20; Sicherheitslücken: 0 ⇒ 15, sonst 0; Testanteil = 40 × passed/collected, abgerundet.)
- [ ] **Step 2:** `pytest tests/test_vitality.py tests/test_journal.py -v` ⇒ FAIL (Import).
- [ ] **Step 3:** Implementieren.
- [ ] **Step 4:** Tests ⇒ PASS.
- [ ] **Step 5:** Commit `feat: Lebendigkeits-Wert und Journal`.

### Task 3: Workspace (Kopie + Git)

**Files:** Create `poltergeist/workspace.py`; Test `tests/test_workspace.py`

**Interfaces – Produces:**
- `summon(url: str, home: Path) -> str` (slug = `owner-repo` klein) – klont flach nach `workspaces/<slug>`, legt Branch `poltergeist/resurrection` an, prüft Python-Repo (`*.py` vorhanden), sonst `SummonError` und Ordner wird entfernt.
- `commit_all(ws: Path, message: str) -> str|None` (SHA; None wenn nichts geändert), `discard(ws: Path) -> None` (reset --hard + clean -fd), `has_changes(ws) -> bool`, `log(ws) -> list[tuple[sha, msg]]`.
- Git-Autor im Workspace: `Poltergeist <poltergeist@users.noreply.github.com>`.

- [ ] **Step 1: Failing tests** mit lokalem Bare-Repo als „URL“ (`file://`): `test_summon_creates_branch`, `test_summon_rejects_non_python` (Ordner existiert danach nicht), `test_summon_bad_url_cleans_up`, `test_commit_all_returns_none_without_changes`, `test_discard_restores_and_removes_new_files`, `test_original_untouched` (Bare-Repo-HEAD unverändert nach Commit im Workspace).
- [ ] **Step 2:** FAIL. **Step 3:** Implementieren (subprocess `git`). **Step 4:** PASS. **Step 5:** Commit `feat: Workspace-Kopie mit Git-Helfern`.

### Task 4: Sandbox

**Files:** Create `sandbox/Dockerfile`, `poltergeist/sandbox.py`; Test `tests/test_sandbox.py` (Marker `docker`)

**Interfaces – Produces:**
- `build_image() -> None` (Tag `poltergeist-sandbox`)
- `run(ws: Path, cmd: str, network: bool, timeout: int = 600) -> RunResult(exit_code: int, output: str, timed_out: bool)` – `docker run --rm` mit Limits aus Global Constraints, Mount `ws:/work`, `-w /work`; bei Timeout Container per Name killen.
- `install(ws) -> RunResult` (Netz an): venv `/work/.pg-venv`, `pip install -e .` bzw. `-r requirements*.txt`, dann pytest/pip-audit ins venv.
- `.pg-venv` und `.pg-*`-Dateien werden per `.git/info/exclude` aus Commits herausgehalten (in `summon` setzen).

- [ ] **Step 1: Failing tests:** `test_run_echo` (exit 0, Output enthält Text), `test_run_no_network` (`pip download requests` mit network=False schlägt fehl), `test_run_timeout` (`sleep 30`, timeout=3 ⇒ timed_out True, kein Container mehr in `docker ps`), `test_install_simple_package` (Fixture-Projekt mit setup.py).
- [ ] **Step 2–4:** FAIL → implementieren → PASS (`pytest -m docker -v`).
- [ ] **Step 5:** Commit `feat: Docker-Sandbox`.

### Task 5: Séance (Analyse → Health + Geister)

**Files:** Create `poltergeist/seance.py`, `poltergeist/parsers.py`; Test `tests/test_parsers.py` (mit Fixture-Ausgaben in `tests/fixtures/`), `tests/test_seance.py` (Marker `docker`)

**Interfaces – Consumes:** `sandbox.install/run`, `Ghost`, `Health`. **Produces:**
- Parser: `parse_junit(xml: str) -> tuple[int,int]` (collected, passed), `parse_outdated(json: str) -> tuple[int,int]` (total, outdated) aus `pip list --outdated --format json` + `pip list --format json`, `parse_audit(json: str) -> list[Ghost]` (pip-audit `-f json`), `parse_vulture(text: str) -> list[Ghost]` (nur Konfidenz ≥ 80, max. 10), `parse_compileall(text: str) -> list[Ghost]` (SyntaxError ⇒ `py2_syntax`).
- `seance(ws: Path) -> tuple[Health, list[Ghost]]` – Install (Netz) dann Analyse mit `--network none`; pytest mit `--junitxml=.pg-junit.xml -q`; Install-Fehler ⇒ Ghost `install_fail` (severity 3, evidence = letzte 40 Zeilen); 0 Tests ⇒ Ghost `no_tests` (severity 1); fehlgeschlagene Tests ⇒ je ein `test_fail` (max. 10).
- Ghost-IDs stabil: `f"{kind}:{schlüssel}"` (Paketname, Testname, Datei:Zeile), damit Fehlversuche über Läufe zählbar bleiben.

- [ ] **Step 1:** Fixtures erzeugen (echte Tool-Ausgaben einmal im Container aufnehmen) und Parser-Tests mit konkreten Erwartungswerten schreiben.
- [ ] **Step 2–4:** FAIL → implementieren → PASS.
- [ ] **Step 5:** `test_seance_on_dead_fixture`: Fixture-Repo `tests/fixtures/dead_repo` (Python-2-`print`, veraltetes Paket gepinnt, ein kaputter Test) ⇒ Geister enthalten `py2_syntax` und `test_fail`, Wert < 80.
- [ ] **Step 6:** Commit `feat: Séance-Analyse`.

### Task 6: Wächter (Versuch annehmen oder verwerfen)

**Files:** Create `poltergeist/guard.py`; Test `tests/test_guard.py` (Séance gemockt)

**Interfaces – Produces:** `attempt(slug: str, message: str, ghost_id: str|None, home: Path, seance_fn=seance) -> AttemptResult(outcome: Literal["committed","rejected","no_change"], score: int, best: int, sha: str|None)`

Regeln: keine Änderung ⇒ `no_change`; neuer Wert ≥ `best_score` UND `tests_collected` ≥ `best_tests_collected` ⇒ Commit mit `"👻 " + message`, best-Werte aktualisieren, Geist `banished` wenn er in der neuen Séance fehlt; sonst `discard`, `rejected`, `failures += 1` am Geist, ab 3 ⇒ `unbanishable`. Jeder Ausgang ⇒ Journal-Event.

- [ ] **Step 1: Failing tests:** `test_commit_when_better`, `test_commit_when_equal`, `test_reject_when_worse_restores_tree`, `test_reject_when_tests_deleted` (Wert höher, aber collected sinkt), `test_no_change_no_commit`, `test_three_failures_unbanishable`, `test_banished_when_ghost_gone`.
- [ ] **Step 2–4:** FAIL → implementieren → PASS. **Step 5:** Commit `feat: Commit-Wächter`.

### Task 7: CLI

**Files:** Create `poltergeist/cli.py` (typer, Entry-Point `poltergeist` in `pyproject.toml`); Test `tests/test_cli.py` (CliRunner, Kernfunktionen gemockt)

**Commands:** `summon <url>` (summon + erste Séance, Event `summoned`+`seance`), `seance <slug>` (druckt Bericht als Markdown: Wert, Zustand, Geister nach Schwere), `attempt <slug> -m <msg> [--ghost <id>]` (druckt Ergebnis als JSON), `status [<slug>]`, `should-stop <slug> --max-attempts 25` (Exit 0 = weitermachen, 1 = stoppen, mit Grund; schreibt `stopped`-Event), `export --out <dir>`.

- [ ] Steps: Tests je Befehl (Exit-Code + Kernausgabe) → FAIL → implementieren → PASS → Commit `feat: CLI`.

### Task 8: Agent, Skills, Nachtlauf

**Files:** Modify `agents/poltergeist.json`, `app.json` (Skills, `crons`), Create `skills/seance/SKILL.md`, `skills/resurrect/SKILL.md`, `skills/export/SKILL.md`; `setup.onInstall`: `pip install -e . && poltergeist build-image` (Befehl `build-image` in CLI ergänzen)

- Agent: `model` = günstiges Modell (laut env-check exakte Modell-ID), Prompt: Persona „Poltergeist“, harte Regeln aus Global Constraints (nur im Workspace arbeiten, niemals Tests löschen/abschwächen, jede Änderung über `poltergeist attempt`, nie selbst `git` committen).
- `resurrect`-Skill: Schleife – `poltergeist seance` lesen → schwersten `haunting`-Geist wählen → Code im Workspace ändern → `poltergeist attempt <slug> -m "<Geist ausgetrieben: …>" --ghost <id>` → `poltergeist should-stop` → weiter oder Abschlussbericht.
- Cron `nightly-haunt`, `cron_expr: "0 1 * * *"`, Nachricht: „Wiederbelebe alle Repos im Friedhof, die nicht alive sind.“
- [ ] **Step 1:** Ende-zu-Ende auf `tests/fixtures/dead_repo` (als lokales Git-Repo beschworen) per Chat starten.
Expected: ≥ 1 Commit mit `👻`, Journal zeigt steigenden Wert, Original-Fixture unverändert.
- [ ] **Step 2:** Credit-Verbrauch des Laufs in `docs/notes/env-check.md` notieren; `max_attempts` ggf. anpassen.
- [ ] **Step 3:** Commit `feat: Poltergeist-Agent und Nachtlauf`.

### Task 9: Backend + Dashboard

**Files:** Create `backend/main.py` (FastAPI), `ui/src/App.tsx`, `ui/src/pages/Graveyard.tsx`, `ui/src/pages/RepoDetail.tsx`, `ui/src/components/Tombstone.tsx`, `ui/src/components/VitalityChart.tsx`, `ui/src/components/Timeline.tsx`; Test `tests/test_backend.py` (TestClient, HMAC-Prüfung im Test deaktivierbar per Env)

**API (unter `/apps/poltergeist/api`):** `GET /repos` ⇒ `[{slug,url,score,state,ghosts_open}]`, `GET /repos/{slug}` ⇒ ganzes RepoRecord, `POST /repos {url}` ⇒ ruft `summon` (Fehler ⇒ 400 mit Meldung), `GET /healthz`.

- UI: Friedhof-Raster (Grabstein/Geist/lebendig je nach `state`, Wert groß), Button „Beschwören“ (URL-Feld → POST), „Jetzt spuken“ ⇒ `useChatLauncher({agent:"poltergeist", message:"Wiederbelebe <slug>"})`; Detailseite mit Séance-Bericht, Wert-Verlauf, Commit-Zeitleiste (rejected grau). Gruselig, aber gut lesbar; Live-Update per Polling alle 5 s.
- [ ] Steps: Backend-Tests → FAIL → implementieren → PASS; UI bauen, in Crew prüfen (Screenshot in `docs/notes/`); Commit `feat: Dashboard`.

### Task 10: Export + Replay-Seite

**Files:** Create `poltergeist/export.py`, `replay/` (Vite-SPA, nutzt Kopien von `Tombstone`, `VitalityChart`, `Timeline` ohne Crew-SDK); Test `tests/test_export.py`

- `export(home: Path, out: Path) -> None` schreibt `out/index.json` + `out/repos/<slug>.json`; Commits mit Link `https://github.com/<pauls-user>/<slug>/commit/<sha>` (GitHub-User als Option `--github-user`).
- Tests: Export enthält nur Repos mit ≥ 1 Lauf; keine lokalen Pfade (`C:\`, `/Users`) in der Ausgabe.
- Replay-Startseite erklärt in 3 Sätzen, was Poltergeist ist, Link zum GitHub-Repo und Video.
- [ ] Steps: Tests → FAIL → implementieren → PASS; `npm run build` in `replay/` ⇒ `replay/dist`; Commit `feat: Export und Replay-Seite`.
- [ ] Deploy: Paul lädt `replay/dist` auf seine Hostinger-Subdomain (Name wählt Paul); Forks der Demo-Repos pushen (`git push` des Branches in Pauls Forks – nur nach Pauls Okay).

### Task 11: Demo-Läufe und Einreichung

- [ ] 3 echte verlassene Python-Repos mit Tests auswählen (Kriterien: ≥ 3 Jahre kein Commit, Tests vorhanden, < 5k Zeilen, MIT/BSD/Apache) – Liste in `docs/notes/demo-repos.md`, Paul bestätigt.
- [ ] Nachtläufe, Export, Replay aktualisieren.
- [ ] README (Was, Warum, Installation, Architekturbild, Kiro-Nutzung: Specs/Steering/Hooks/Crew), Video-Skript < 3 Min, Blog-Post-Entwurf (mit Hinweis „written as part of the Kiroween 2026 hackathon“), Social-Post mit `#KiroweenHackathon26` – Paul postet selbst.
- [ ] Repo öffentlich auf GitHub, Devpost-Einreichung (Kategorie Resurrection, Kiro-Crew-Repo-Link) – Paul reicht ein.
