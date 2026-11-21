# Requirements – Poltergeist

### Requirement 1: Beschwören
**User Story:** Als Entwickler will ich eine öffentliche GitHub-URL eintragen, damit Poltergeist eine Kopie anlegt.
#### Acceptance Criteria
1. WHEN eine gültige Python-Repo-URL eingetragen wird THEN SHALL das System das Repo nach `workspaces/<slug>` klonen und den Branch `poltergeist/resurrection` anlegen.
2. IF die URL ungültig ist oder kein Python-Code enthalten ist THEN SHALL das System eine klare Fehlermeldung liefern und keinen Workspace zurücklassen.
3. The system SHALL das Original-Repo niemals verändern.

### Requirement 2: Séance
**User Story:** Als Entwickler will ich sehen, wie tot ein Repo ist.
#### Acceptance Criteria
1. WHEN eine Séance läuft THEN SHALL das System im Container installieren, testen und analysieren und einen Lebendigkeits-Wert (0–100) plus Geister-Liste liefern.
2. IF das Repo keine Tests hat THEN SHALL der Testanteil 0 Punkte zählen und ein Geist `no_tests` gemeldet werden.
3. IF eine Phase das Timeout überschreitet THEN SHALL sie als fehlgeschlagen gelten und der Container beendet werden.

### Requirement 3: Wiederbelebung
**User Story:** Als Entwickler will ich, dass der Agent das Repo unbeaufsichtigt repariert, nachvollziehbar und umkehrbar.
#### Acceptance Criteria
1. WHEN ein Versuch den Wert hält oder verbessert und nicht weniger Tests sammelt THEN SHALL genau ein Commit mit Präfix 👻 entstehen.
2. WHEN ein Versuch den Wert verschlechtert oder Tests verschwinden THEN SHALL die Änderung verworfen werden.
3. WHEN ein Versuch nichts ändert THEN SHALL kein Commit entstehen (`no_change`).
4. WHEN derselbe Geist 3-mal nicht vertrieben wird THEN SHALL er als `unbanishable` markiert werden.

### Requirement 4: Dashboard & Replay
1. The system SHALL alle Repos als Friedhof (tomb/ghost/alive) mit Wert und Verlauf anzeigen.
2. The system SHALL echte Läufe als statische Replay-Daten exportieren, ohne lokale Pfade.
