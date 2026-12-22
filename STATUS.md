# Status DataGrappler

Jeder Prompt an Claude mit kurzer Zusammenfassung, **neueste oben**. Offene Punkte stehen in [`CHECKLISTE.md`](CHECKLISTE.md).

---

## 2026-12-22 16:45 CET

**Prompt:** «gamegrab mit eigenen tönen und clips erweitern ausser es gäbe eine möglichkeit die originalen zu nehmen»

**Zusammenfassung (1.4.0):** Originale gehen nicht (Musik der Tänze gehört Labels, Videos nur auf YouTube, deren
Bedingungen den Download verbieten; die Fan Content Policy von Epic deckt kein Weitergeben von Rohdateien). Neu
`gamegrab/medien.py` (nur Standardbibliothek): eigene Melodien als WAV und Clips als unkomprimiertes AVI mit Ton,
aus einem Hash des Namens (gleicher Name = gleiche Datei). Fortnite: pro Tanz Clip und Ton in `taenze/`. Fussball:
pro Verein Hymne (`hymnen/`) und Jubel-Clip mit dem Wappen (`jubel/`). Abschalten mit `--ohne-medien`. 74 Tests grün.

## 2026-12-02 14:46 CET

**Prompt:** «fussball-varianten einmal ganz durchspielen»

**Zusammenfassung (1.3.1):** Beim Durchspielen aller vier Ligen bis in die Datenbank gefunden: leere `stadien.csv`
(nur Kopfzeile) und `.gitignore` im Archiv. Leere Tabellen werden nicht mehr als CSV geschrieben, das ZIP enthält
keine `.gitignore` mehr (der Ordner bleibt geschützt). Neuer Test, 69 grün.

## 2026-12-02 14:16 CET

**Prompt:** «in actions war ein hinweis»

**Zusammenfassung:** Im Actions-Tab stand ein Hinweis (vom Nutzer gesehen). Test-Push löst jetzt einen Lauf aus (grün). Problem behoben, Checkliste abgehakt.

## 2026-12-02 14:10 CET

**Prompt:** «ja, dependabot PRs mergen wenn grün, vorher noch was muss ich unter settings machen bei datagrappler»

**Zusammenfassung:** Einstellungen per API geprüft (Actions erlaubt, Workflow aktiv, keine Rulesets) – unauffällig.
Workflow aus- und wieder eingeschaltet, Test-Push dieses Eintrags.

## 2026-12-02 13:55 CET

**Prompt:** «bitte keine alten python mehr verwenden in keinem projekt»

**Zusammenfassung:** Version 1.3.0: `requires-python >=3.11` (3.10 seit Oktober 2026 ohne Pflege), CI mit 3.11 und
neuestem Python, README. Lokal 68 Tests grün mit 3.11.18 und 3.15.2.

## 2026-12-02 13:30 CET

**Prompt:** «du kannst gerne die bentuzer ung benutzergruppen pro auftrag und so passend irgendwie anpassen und dann auch
die daten beim genreriene so beschreiben, entsprechend den kundenaufträgen, damit dass irgendwie sinn macht, data grappler
kaönntest du versionen auf aktuelle versionen setzen ubuntu und python das aktuelle enhemen und prüfen dassa es immer aktueles nimmt»

**Zusammenfassung (DataGrappler, Version 1.2.0):** CI auf `ubuntu-latest` (26.04) mit Python `3.x` + `check-latest`
(zurzeit 3.15.2) und Python 3.10 als Minimum; `scripts/neueste_versionen.py` bricht ab, wenn nicht das neueste stabile
Python läuft. Wöchentlicher Lauf (Montag) und `workflow_dispatch`; Dependabot für Actions und pip. Actions v7
(checkout, setup-python). `requires-python >=3.10` (3.9 ist seit Oktober 2025 ohne Pflege und fehlt auf Ubuntu 26.04),
`requests>=2.32.4`, `pytest>=8`. Lokal geprüft mit 3.10.22 und 3.15.2: je 67 Tests grün.
CI manuell gestartet: grün auf Ubuntu 26.04 mit Python 3.15.2 und 3.10.22. Push-Events lösen keine Läufe aus (offen).
Dazu: `gamegrab` nennt am Ende den passenden Kundenauftrag in Durchblick 2.3 (Fussball: «Fussballverein –
Saisonarchiv», Benutzer `mitglied`; Spiele: «eSport-Verein – Medienarchiv», Benutzer `gamer`), README angepasst, 68 Tests.

## 2026-12-02 13:15 CET

**Prompt:** «1 und dann 2 und bitte deutschen fussball, spanischen fussball und englischen fussball und schweizer fussball
und dann alels pushen was nötig in allen projekten die du machst, immer alles in einem status dokuemnt ablegen»
(1 = veraltete Stellen in m141-auftrag, 2 = neue Fussball-Varianten)

**Zusammenfassung:** Für die Schweizer Variante braucht `gamegrab` die Super League. openfootball hat sie nur als
Football.TXT, darum neuer Leser `gamegrab/adapters/football_txt.py` (altes und neues Format, Daten ohne Jahr,
Torschützen). `--wettbewerb ch.1` / `ch.2`. Gegen alle echten Saisons geprüft (Spielzahl, Tore pro Team).
4 neue Tests (65 grün), README mit Liga-Tabelle, Version 1.1.0. Status-Dateien neu angelegt.
CI: Runner fest auf `ubuntu-24.04` (auf `ubuntu-latest` fehlt Python 3.9). Bisher gab es im Repo keinen einzigen CI-Lauf.
