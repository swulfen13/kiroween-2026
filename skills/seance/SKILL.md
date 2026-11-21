---
description: Summon an abandoned Python repo and read its séance report (what is dead and why).
always: false
---

# Séance – summon a repo and read the report

Use this when the user gives you a GitHub URL or asks how dead a repo is.

```powershell
$pg = "$env:USERPROFILE\.poltergeist\bin\poltergeist.cmd"
& $pg summon https://github.com/<owner>/<repo>   # clones a COPY and runs the first séance (~2 min)
& $pg seance <slug>                              # report: vitality 0–100, ghosts by severity
& $pg status                                     # all repos in the graveyard
```

- The slug is `<owner>-<repo>` in lower case.
- Vitality: tomb < 30, ghost 30–79, alive ≥ 80.
- Ghost kinds: `install_fail`, `py2_syntax`, `test_fail`, `vuln`, `outdated_dep`, `no_tests`, `dead_code`.
- Summon refuses non-Python repos and repos that are already summoned – report the error, do not work around it.
