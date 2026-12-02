# Status DataGrappler

Jeder Prompt an Claude mit kurzer Zusammenfassung, **neueste oben**. Offene Punkte stehen in [`CHECKLISTE.md`](CHECKLISTE.md).

---

## 2026-12-02 13:15 CET

**Prompt:** «1 und dann 2 und bitte deutschen fussball, spanischen fussball und englischen fussball und schweizer fussball
und dann alels pushen was nötig in allen projekten die du machst, immer alles in einem status dokuemnt ablegen»
(1 = veraltete Stellen in m141-auftrag, 2 = neue Fussball-Varianten)

**Zusammenfassung:** Für die Schweizer Variante braucht `gamegrab` die Super League. openfootball hat sie nur als
Football.TXT, darum neuer Leser `gamegrab/adapters/football_txt.py` (altes und neues Format, Daten ohne Jahr,
Torschützen). `--wettbewerb ch.1` / `ch.2`. Gegen alle echten Saisons geprüft (Spielzahl, Tore pro Team).
4 neue Tests (65 grün), README mit Liga-Tabelle, Version 1.1.0. Status-Dateien neu angelegt.
CI: Runner fest auf `ubuntu-24.04` (auf `ubuntu-latest` fehlt Python 3.9). Bisher gab es im Repo keinen einzigen CI-Lauf.
