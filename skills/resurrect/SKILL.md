---
description: Resurrect a summoned repo ghost by ghost – the nightly loop. Use when asked to resurrect, revive, haunt or fix a repo in the graveyard.
always: false
---

# Resurrection loop

```powershell
$pg = "$env:USERPROFILE\.poltergeist\bin\poltergeist.cmd"
$ws = "$env:USERPROFILE\.poltergeist\workspaces\<slug>"
```

Repeat:

1. `& $pg seance <slug>` – pick the **haunting** ghost with the highest severity
   (order of attack: `install_fail` → `py2_syntax` → `test_fail` → `vuln` → `outdated_dep` → `dead_code`; skip `no_tests` and `unbanishable`).
2. Read the evidence and the relevant files in `$ws`. Make ONE focused change in `$ws`:
   - `install_fail`: fix setup.py/pyproject/requirements (modern build, drop dead pins).
   - `py2_syntax`: port to Python 3 (print(), except … as e, dict.items(), integer division `//` where the old behaviour is intended).
   - `test_fail`: fix the code under test; change the test only if it asserts Python-2-only behaviour.
   - `vuln` / `outdated_dep`: raise the version pin to the fixed/latest version in requirements/setup.
   - `dead_code`: remove only if clearly unused (not public API).
3. `& $pg attempt <slug> -m "Banished <ghost-id>: <what you did>" --ghost <ghost-id>`
   - `committed` → good, the change is a 👻 commit.
   - `rejected` → the guard rolled it back. Try a different approach next time; after 3 failures the ghost is marked unbanishable.
   - `no_change` → you did not actually change a file.
4. `& $pg should-stop <slug> --max-attempts 25` – exit code 1 means stop: write a short final report (start vs. end vitality, ghosts banished, ghosts left) and end.

Each attempt re-runs the sandbox (~2 min). Do not run tests yourself.

For "resurrect everything": run `& $pg status` and do the loop for every repo that is not `alive`, one after another.
