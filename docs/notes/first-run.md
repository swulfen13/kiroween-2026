# Erster echter Lauf – 1.12.2026

Repo: tests/fixtures/dead_repo (als lokales Git-Repo beschworen, Slug octo-dead_repo)
Agent: poltergeist, Modell qwen3-coder-next, `kirocrew chat --headless --approval-mode trust --until-done --budget 40`

| Zeit | Ereignis | Wert |
| --- | --- | --- |
| 14:38 | beschworen, Séance: 10 Geister | 36 |
| 14:51 | 👻 fix print() | 56 |
| 14:53 | 👻 requests → 2.32.4 | 60 |
| 14:55 | 👻 idna >= 3.7 | 76 |
| 14:56 | 👻 legacy_div mit // | 96 |
| 14:58 | 👻 six >= 1.17, chardet >= 7.7 | 100 |
| 14:58 | Stopp: Vitality 100 | 100 |

- Dauer des Wiederbelebungslaufs: 522 s (8 min 42 s), 5 Commits, 0 verworfen.
- Credits: 0,83 für den Lauf; 1,03 am Tag inkl. zwei Fehlstarts (`kirocrew usage --by model`).
- Tests unverändert (nur Code und Versionen geändert), Original-Repo unverändert (1 Commit).

Gefundene und behobene Probleme:
1. Agent hatte keine Werkzeuge (`"tools": []`) → `execute_bash`, `fs_read`, `fs_write`, `grep`, `glob`, `thinking`; Skills als `resources` (`skill://…/SKILL.md`). Crew registriert eine Kopie unter `~/.kiro/agents/poltergeist--poltergeist.json` – die muss bei Änderungen mit.
2. Ohne laufendes Docker meldete die Séance einen falschen `install_fail` → jetzt `SandboxUnavailable` mit klarer Meldung.
3. Build-Reste (__pycache__, egg-info) landeten in Commits → per `.git/info/exclude` ausgeschlossen.
