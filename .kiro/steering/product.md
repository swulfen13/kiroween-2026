# Produkt: Poltergeist

Poltergeist ist eine Kiro-Crew-App, die nachts unbeaufsichtigt durch verlassene Python-Repos spukt:
Sie findet alles, was verrottet ist (Séance), und belebt das Repo Schritt für Schritt wieder.

## Ziele
- Repo-URL rein → Séance-Bericht → autonome Wiederbelebung → Tests laufen wieder.
- Jede behaltene Änderung ist genau ein Git-Commit (Nachricht beginnt mit 👻) und einzeln umkehrbar.
- Dashboard mit Friedhof (tomb → ghost → alive) und Nacht-Verlauf; öffentliche Replay-Seite mit echten Läufen.

## Anti-Ziele (niemals)
- Das Original-Repo verändern oder pushen. Gearbeitet wird nur an einer Kopie.
- Fremden Code außerhalb des Docker-Containers ausführen.
- Tests löschen oder abschwächen, um „grün“ zu werden.
- Gestellte Demos: die Replay-Seite zeigt nur echte Läufe.

## Zielgruppe des Projekts
Portfolio-Stück für Arbeitgeber: zeigt sichere, nachvollziehbare autonome Agenten.
