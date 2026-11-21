# Technik

- Python 3.12, Paket `poltergeist` (typer-CLI, FastAPI-Backend), Tests mit pytest (TDD, Docker-Tests mit Marker `docker`).
- Docker-Sandbox `poltergeist-sandbox` (python:3.12-slim + pytest, pip-audit, vulture).
  Install-Phase mit Netz, Analyse-/Test-Phase mit `--network none`; `--memory 2g --cpus 2 --pids-limit 512`, Timeout 600 s.
- Daten unter `$POLTERGEIST_HOME` (Default `~/.poltergeist`): `workspaces/<slug>`, `journal/<slug>.json`.
- Arbeitsbranch in der Kopie: `poltergeist/resurrection`.
- Lebendigkeit 0–100: installierbar 25, Anteil grüner Tests 40, Abhängigkeiten aktuell 20, keine Sicherheitslücken 15.
  Zustand: tomb < 30, ghost 30–79, alive ≥ 80.
- Stopp: Wert 100 / keine Geister, max_attempts (Default 25), 3 Fehlversuche am selben Geist ⇒ unbanishable.
- Der Commit-Wächter im Code entscheidet über Commit oder Verwerfen – nie das Modell.
- UI: React + TypeScript + Vite (Crew-App-Library-Mode); Replay: statische Vite-SPA.
