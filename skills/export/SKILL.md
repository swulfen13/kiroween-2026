---
description: Export real resurrection runs as JSON for the public replay site.
always: false
---

# Export for the replay site

```powershell
& "$env:USERPROFILE\.poltergeist\bin\poltergeist.cmd" export --out <repo>\replay\public\data --github-user <github-user>
```

Only repos with at least one attempt are exported; local paths are scrubbed. Never invent or edit run data – the replay shows real runs only.
