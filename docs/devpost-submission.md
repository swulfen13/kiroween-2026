# Devpost-Abgabe Poltergeist – zum Kopieren

Alles unter „## ABOUT THE PROJECT“ bis zur nächsten Trennlinie kommt in das Feld „About the project“.
Tipp: Den Abschnitt „Inspiration“ mit eigenen Worten anpassen – die Jury schaut, ob die Geschichte von dir kommt.

---

## ABOUT THE PROJECT

## Inspiration

GitHub is a graveyard. Thousands of useful Python libraries were simply left behind: written for Python 2, pinned to dependencies from 2014, tests that no longer run. Nobody has the time to bring them back – but an agent works the night shift for free.

The catch: I would never let an AI loose on someone's code unsupervised. So the question became: **how do you let an agent change code all night and still trust every single change in the morning?** That became Poltergeist – part necromancer, part prankster ghost, with very strict house rules.

## What it does

Poltergeist is a **Kiro Crew app** that resurrects abandoned Python repositories.

1. **Summon** – paste a GitHub URL. Poltergeist clones a *copy*. The original is never touched.
2. **Séance** – inside a locked-down Docker sandbox (no network during analysis, memory/CPU/process limits) it installs the project, runs the tests, audits dependencies and hunts dead code. The result is a **vitality score (0–100)** and a list of **ghosts**: Python 2 syntax, failing tests, outdated or vulnerable packages, dead code.
3. **Haunt** – a Kiro agent banishes one ghost at a time.
4. **The guard** – after every attempt, *code, not the model,* runs the séance again. A change is committed only if the score went up (or stayed equal while the target ghost is gone) **and no test disappeared**. Everything else is rolled back automatically. Every kept fix is its own `👻` git commit you can revert.

A floating ghost guide in the dashboard tells you what's going on – sometimes helpful, sometimes a little mischievous.

**Real results from three runs on one evening:**

| Repo | untouched since | vitality | kept commits |
| --- | --- | --- | --- |
| DeprecatedCode/oauth2lib | 2013 | 60 → 88 | 6 |
| Miserlou/omnihash | 2016 | 31 → 62 | 4 |
| breily/juno | 2015 | 35 → 60 | 3 (+1 rejected by the guard) |

No test was weakened or deleted in any run – I checked every diff. All commits are public in the forks linked below.

## How I built it

- **Kiro spec-driven development:** requirements, design and tasks live in `.kiro/specs/poltergeist/`. Steering files (`.kiro/steering/`) keep every session on the same rules, and a hook runs the test suite on every save.
- **Kiro Crew** hosts the app: a React dashboard, a small stdlib Python backend behind Crew's signed proxy, three skills (séance, resurrect, export) and a nightly cron.
- **The agent** runs on Kiro CLI (Claude Sonnet 4.5) with only shell and file tools. It can *propose* changes – the guard decides.
- **Core:** Python (vitality scoring, journal, git workspace, guard), Docker sandbox with pytest, pip-audit and vulture. 70+ Python tests and 14 UI tests.
- **Replay site:** a static Vite/React page that replays the real runs, so you can inspect them without installing anything.

Honest note on AI use: besides Kiro, I used Claude as a coding assistant while building, and the demo voice-over was generated locally with an open-source TTS model (Kokoro).

## Challenges

- **"Progress" that wasn't progress.** Early on the guard accepted commits that kept the score equal – including a commit that only changed a comment. The rule now requires the targeted ghost to actually be gone.
- **Hidden tests.** One broken test file stopped pytest from collecting the others, so the agent could "fix" things nobody was testing. The séance now keeps collecting past errors and the guard refuses any change that lowers the number of collected tests.
- **An agent that never stops.** A repo with no tests produced a ghost no code change can banish, and the agent kept trying. Unbanishable ghosts are now excluded from the stop condition.
- **Sandboxing on Windows.** Running foreign code safely meant a three-phase Docker setup: install with network, analyse without network, then read metadata with tools only.
- **Ghosts in my own machine:** interrupted runs left half-summoned folders behind, and the agent sessions came back from the dead on their own. Fitting, but it needed a fix and a test.

## What I learned

Agents are great at the tedious 80 % of a revival – syntax ports, renamed APIs, dependency bumps. But trust comes from structure, not from the model: small steps, one commit per fix, and a judge written in code that cannot be talked into anything.

## What's next

Pull requests back to the original maintainers (with their consent), more languages, and a "dry run" mode that only reports what it would do.

---

## BUILT WITH (Tags, je eins eintragen)

kiro
kiro-crew
kiro-cli
claude-sonnet-4.5
python
typescript
react
vite
docker
git
pytest
pip-audit
vulture
kokoro-tts

---

## "TRY IT OUT" LINKS

1. Replay site: https://y-azure-sigma-18.vercel.app/
2. Source code: https://github.com/swulfen13/kiroween-2026   ← erst eintragen, wenn das Repo öffentlich ist
3. Resurrected fork – oauth2lib: https://github.com/swulfen13/deprecatedcode-oauth2lib/tree/poltergeist/resurrection
4. Resurrected fork – omnihash: https://github.com/swulfen13/miserlou-omnihash/tree/poltergeist/resurrection
5. Resurrected fork – juno: https://github.com/swulfen13/breily-juno/tree/poltergeist/resurrection

---

## PROJECT MEDIA (Image gallery)

Dateien in `docs/gallery/` (alle 1800×1200 = 3:2, unter 300 KB), in dieser Reihenfolge hochladen:

1. 01-title.jpg – Poltergeist with the ghost guide
2. 02-graveyard.jpg – the graveyard: three real repos
3. 03-oauth2lib-vitality.jpg – oauth2lib from 60 to 88
4. 04-guard.jpg – the guard: code decides what stays
5. 05-juno-guard-rejects.jpg – a rejected attempt, rolled back automatically
6. 06-git-log.jpg – every fix is a revertable 👻 commit

---

## DEMO VIDEO (YouTube, öffentlich!)

Datei: `video/out/poltergeist-demo.mp4` (1:51)

YouTube-Titel:
Poltergeist – an AI agent that resurrects abandoned Python repos (Kiroween 2026)

YouTube-Beschreibung:
Poltergeist is a Kiro Crew app that haunts abandoned Python repositories and brings them back to life – one reversible git commit at a time. A guard written in code, not the model, decides what stays.

Replays of the real runs: https://y-azure-sigma-18.vercel.app/
Source: https://github.com/swulfen13/kiroween-2026

Dashboard shots show the real Poltergeist UI with data from the real runs. Voice-over generated locally with Kokoro TTS.
Built for Kiroween 2026 with Kiro.

Sichtbarkeit: **Öffentlich** (nicht gelistet wird von Devpost nicht akzeptiert).
