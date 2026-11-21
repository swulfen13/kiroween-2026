# Poltergeist – Design (Kiroween 2026)

Stand: 21.11.2026 · Deadline: 4.12.2026, 23:00 deutsche Zeit (14:00 PT)

## 1. Worum es geht und warum

Poltergeist ist eine **Kiro-Crew-App**, die nachts unbeaufsichtigt durch verlassene Code-Repos „spukt“:
Sie findet alles, was verrottet ist (Spuk), und bringt das Repo danach Schritt für Schritt wieder zum Laufen (Wiederbelebung).

**Warum Paul mitmacht:**
- Hauptgrund: ein starkes **Portfolio-Stück für Arbeitgeber**. Es soll zeigen, dass er KI-Agenten bauen kann, die echte Arbeit autonom und nachvollziehbar erledigen.
- Nebenbei realistisch einen **kleinen Preis** mitnehmen. Um die Hauptpreise geht es nicht.

**Preisstrategie** (ein Projekt kann 1 Kategoriepreis + beliebig viele Bonuspreise gewinnen):
- Kategorie **Resurrection** (Best of Category: 5.000 $)
- **Best Kiro Crew App** (1.000 $, wenig Konkurrenz)
- **Bonus Blog Prize** (100 Gewinner, Kiro-Credits)
- **Social Blitz Prize** (Post mit #KiroweenHackathon26)
- **Best Demo** (1.000 $, nur wenn das Projekt insgesamt in den Top 10 % landet)

## 2. Ziele, Nicht-Ziele, Anti-Ziele

**Ziele**
- Ein Repo rein → Séance-Bericht (was ist tot?) → autonome Wiederbelebung → am Ende laufen die Tests wieder.
- Jede Änderung ist ein eigener, verständlich benannter Git-Commit und einzeln umkehrbar.
- Ein Dashboard zeigt den Zustand jedes Repos (Grabstein → Geist → lebendig) und den Verlauf der Nacht.
- Eine öffentliche Replay-Seite mit echten Ergebnissen, die Juroren ohne Installation ansehen können.

**Nicht-Ziele (in diesen 13 Tagen)**
- Andere Sprachen als Python.
- Live-Wiederbelebung beliebiger Repos durch Fremde über das Internet.
- Pull Requests an die Original-Projekte.

**Anti-Ziele (wäre ein Fehlschlag, auch wenn es technisch läuft)**
- Das Original-Repo wird verändert. → Der Agent arbeitet **nur an einer Kopie**.
- Fremder Code läuft direkt auf Pauls Rechner. → Ausführung nur im Docker-Container.
- Eine Änderung lässt sich nicht nachvollziehen oder zurückdrehen.
- Die Demo ist gestellt. → Die Replay-Seite zeigt nur echte Läufe.

## 3. Rahmenbedingungen (aus den Hackathon-Regeln)

- Gebaut **mit Kiro** (IDE/CLI/Crew). Der Ordner `/.kiro` liegt im Repo-Root und steht nicht in `.gitignore`. Specs, Hooks und Steering werden sichtbar genutzt, weil das Write-up genau danach fragt.
- Öffentliches **GitHub**-Repo mit Open-Source-Lizenz (MIT).
- Live-URL zur App, Demo-Video unter 3 Minuten (YouTube, öffentlich), Textbeschreibung und Write-up zur Kiro-Nutzung.
- Projekt wird im Wettbewerbszeitraum neu begonnen. Es wird kein Code aus früheren Projekten übernommen.
- Pauls Rechner läuft mit **Windows**. Crew läuft dort über WSL2 oder Docker, falls es keine native Windows-Version gibt.
- Der Agent bekommt seine Modell-Antworten über kiro-cli und verbraucht dabei Kiro-Credits.
- **Kiro-Credits:** Paul hat ein neues Konto (er war nicht bei Kiroween 2025 dabei, „Best Ghost of Kiroween Past“ fällt also weg) und die **4.000 Hackathon-Credits** beantragt und erhalten. Sie verfallen am 31.12.2026. Es fällt kein Geld an. Der Agent nutzt standardmäßig ein günstiges Modell (Qwen3 Coder Next) und für schwierige Reparaturen ein stärkeres. Ein Credit-Limit pro Repo und Lauf bleibt.
- Alle anderen Bausteine kosten nichts extra: GitHub, Docker, WSL, und das Hostinger-Hosting hat Paul schon.
- **Credits sparen:** Alles, was ohne KI geht (installieren, Tests laufen lassen, pip-audit, Lebendigkeits-Wert berechnen), läuft als normales Programm im Container und kostet keine Credits. Das Modell wird nur gefragt, wenn etwas entschieden oder Code geändert werden muss. Jedes Repo hat ein Credit-Limit pro Lauf. *(Claude)*

## 4. Ansätze

| | Ansatz | Abwägung |
|---|---|---|
| **A ✅ gewählt** | Kiro-Crew-App lokal plus öffentliche Replay-Seite (statisch, Hostinger) | Passt am besten zum Kiro-Crew-Preis, ist in 13 Tagen machbar und hat kein Server-Sicherheitsrisiko. Die Juroren sehen echte Ergebnisse statt einer Live-Bedienung. |
| B | Eigene Web-App auf einem Server, Juroren fügen eine Repo-URL ein | Am beeindruckendsten, braucht aber Server-Infrastruktur, fremder Code läuft öffentlich, es ist keine Crew-App mehr, und die Zeit reicht nicht. |
| C | Nur ein Kommandozeilen-Tool | Am schnellsten gebaut, aber schwach fürs Video, fürs Portfolio und für den Kategoriepreis. |

Paul hat **A** gewählt. Den Entwurf hat er am 21.11. freigegeben („bau ma“).

## 5. Was Paul entschieden hat

- Idee: Poltergeist (Spuk) und Necromancer (Wiederbelebung) in einer App.
- Zielgruppe des Portfolios: Arbeitgeber.
- **Der Agent darf alles selbst machen**, aber nur an einer **Kopie** des Repos, und **jede Änderung wird als Git-Commit gespeichert**, damit sie umkehrbar ist.
- Weg A: Crew-App plus Replay-Seite.

## 6. Wie es funktioniert (Vorschlag, als „Claude“ markierte Punkte sind meine Annahmen)

**Ablauf pro Repo**
1. **Beschwören:** Im Dashboard wird eine öffentliche GitHub-URL eingetragen. Poltergeist klont sie in einen eigenen Arbeitsordner (die Kopie) und legt den Branch `poltergeist/resurrection` an.
2. **Spuk (Analyse):** Der Agent untersucht das Repo im Container: Python-Version, Abhängigkeiten (veraltet oder unsicher), ob es sich installieren und importieren lässt, ob Tests laufen, toter Code. Ergebnis ist der **Séance-Bericht**: eine Liste von „Geistern“, jeder mit Schwere und Beweis (z. B. die Fehlermeldung).
3. **Wiederbelebung (Schleife):** Der Agent nimmt sich den wichtigsten Geist vor, ändert den Code, baut und testet im Container.
   - Wird der Zustand besser oder bleibt er gleich gut: Commit („👻 Geist #3 ausgetrieben: requests 2.6 → 2.32“).
   - Wird er schlechter: Änderung verwerfen und den Versuch im Protokoll vermerken. *(Claude)*
4. **Ende:** Die Schleife hört auf, wenn alles grün ist, eine Höchstzahl an Versuchen oder ein Credit-Budget erreicht ist oder ein Geist mehrmals nicht zu vertreiben war. *(Claude, Grenzwerte konfigurierbar)*
5. **Bericht:** Vorher/Nachher-Bilanz, alle Commits, verbliebene Geister.

**Lebendigkeits-Wert (0–100)** *(Claude)*: setzt sich zusammen aus „lässt sich installieren“, „Anteil grüner Tests“, „Abhängigkeiten aktuell“ und „keine bekannten Sicherheitslücken“. Daraus ergibt sich der Zustand: Grabstein (unter 30), Geist (30–79), lebendig (ab 80). Der Wert steigt im Dashboard mit jedem Commit, und genau das ist der Höhepunkt im Video.

**Bausteine**
- **Crew-App** (Manifest, ein Agent `poltergeist`, Skills: `seance` (Analyse), `resurrect` (Reparatur-Schleife), `export` (Replay-Daten)).
- **Sandbox:** ein Docker-Container pro Repo, ohne Zugriff auf Pauls Dateien, nur der Arbeitsordner ist eingebunden. Netzwerk nur für Paket-Installationen. *(Claude)*
- **Nachtlauf:** über die Zeitplan-Funktion von Crew, z. B. jede Nacht alle eingetragenen Repos. Für die Demo ist auch ein manueller Start möglich.
- **Dashboard** (Crew-App-UI): Friedhof-Ansicht mit allen Repos als Grabsteine bzw. Geister bzw. lebendig, eine Detailseite pro Repo mit Séance-Bericht, Commit-Zeitleiste und Lebendigkeits-Verlauf. Gruseliger Look, aber gut lesbar.
- **Replay-Seite:** Der Export erzeugt statische Daten (JSON) und eine statische Seite mit derselben Optik. Sie liegt auf Pauls Hostinger-Hosting unter einer eigenen Subdomain. Die wiederbelebten Kopien kommen zusätzlich als Forks auf Pauls GitHub, damit jeder die Commits nachprüfen kann. *(Claude)*

**Demo-Repos** *(Claude)*: 3–5 echte, verlassene Python-Projekte mit Tests, die seit Jahren nicht mehr laufen. Sie werden vorab ausgewählt und getestet, damit das Video sicher gelingt. Mindestens eines davon soll komplett wiederbelebt werden.

## 7. Grober Zeitplan *(Claude)*

| Tage | Was |
|---|---|
| 21.–22.11. | Kiro und Crew auf Windows/WSL zum Laufen bringen, Kiro-Specs anlegen, Demo-Repos suchen |
| 23.–26.11. | Sandbox, Séance-Analyse, Reparatur-Schleife mit Commits |
| 27.–29.11. | Dashboard und Nachtlauf, echte Läufe auf den Demo-Repos |
| 30.11.–1.12. | Export und Replay-Seite live, README |
| 2.–4.12. | Video, Write-up, Blog-Post, Social-Post, Einreichung (Puffer!) |

## 8. Was dem Bauenden überlassen ist

- Genaue Struktur von Manifest und Skills nach der aktuellen Crew-Doku.
- Welche Analyse-Werkzeuge im Container eingesetzt werden (z. B. pip-audit, vulture, pytest).
- UI-Bibliothek und Feinheiten der Gestaltung im Rahmen der Crew-App-Vorgaben.
- Genaue Grenzwerte für Versuche und Budget.
