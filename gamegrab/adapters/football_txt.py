"""Leser für das Textformat «Football.TXT» von openfootball.

Einige Ligen (z.B. die Schweizer Super League) gibt es bei openfootball nur als Text in
openfootball/europe, nicht als JSON in openfootball/football.json. Dieser Leser macht daraus
dieselbe Struktur wie football.json ({"name": …, "matches": [...]}), damit der Fussball-Adapter
beide Quellen gleich verarbeiten kann.

Unterstützt werden beide Schreibweisen, die openfootball verwendet:

    alt:  18:00  FC Lugano            v Grasshopper Club Zürich  2-1 (0-1)
    neu:  18:00   Servette FC  0-1 (0-0)  FC Basel
                  (Zan CELAR 78'(p))

Spiele ohne Resultat (noch nicht gespielt) haben keinen Eintrag «score».
"""
from __future__ import annotations

import datetime as dt
import re
from typing import List, Optional

MONATE = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}

RE_TITEL = re.compile(r"^=\s*(.+?)\s*$")
RE_RUNDE = re.compile(r"^\s*▪\s*(.+?)\s*$")
RE_DATUM = re.compile(r"^\s*(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s+([A-Z][a-z]{2})\s+(\d{1,2})(?:\s+(\d{4}))?\s*$")
RE_ZEIT = re.compile(r"^\s*(\d{1,2}[:.]\d{2})\s+(.*)$")
RE_RESULTAT = r"(\d+)-(\d+)(?:\s*\((\d+)-(\d+)\))?"
RE_ALT = re.compile(r"^(?P<t1>.+?)\s+v\s+(?P<t2>.+?)(?:\s+" + RE_RESULTAT + r")?\s*$")
RE_NEU = re.compile(r"^(?P<t1>.+?)\s+" + RE_RESULTAT + r"\s+(?P<t2>.+?)\s*$")
RE_MINUTE = re.compile(r"(\d+)(?:\+(\d+))?'\s*(\((?:p|pen|og|o\.g\.)\))?")


def _jahr_naechstes(monat: int, tag: int, vorher: Optional[dt.date], start: Optional[dt.date],
                    start_jahr: int) -> dt.date:
    """Datum ohne Jahr: eines der beiden Saisonjahre wählen.

    Nicht vor dem Saisonstart (erstes Datum, mit 30 Tagen Spielraum), sonst so nah wie möglich beim
    vorherigen Datum. So passen Lücken (Juli → Februar) und verschobene Spiele, die zwischen späteren
    Runden stehen (ein Dezember-Datum mitten im August).
    """
    if vorher is None or start is None:
        return dt.date(start_jahr if monat >= 7 else start_jahr + 1, monat, 28 if (monat, tag) == (2, 29) else tag)
    kandidaten = []
    for j in (start.year, start.year + 1):
        try:
            kandidaten.append(dt.date(j, monat, tag))
        except ValueError:  # 29. Februar
            kandidaten.append(dt.date(j, monat, 28))
    gueltig = [d for d in kandidaten if (start - d).days <= 30] or kandidaten
    return min(gueltig, key=lambda d: abs((d - vorher).days))


def _tore(text: str, heim_tore: Optional[int]) -> tuple:
    """«(A 12', 40'; B 7')» → (Heimtore, Gasttore) als Listen wie in football.json."""
    text = text.strip()
    if text.startswith("(") and text.endswith(")"):
        text = text[1:-1]
    if ";" in text:
        heim, _, gast = text.partition(";")
    elif heim_tore:          # nur eine Liste: gehört dem Team, das getroffen hat
        heim, gast = text, ""
    else:
        heim, gast = "", text
    return _torliste(heim), _torliste(gast)


def _torliste(text: str) -> List[dict]:
    tore: List[dict] = []
    for teil in re.split(r"(?<=['\)])\s*,\s*(?=[^\d\s])", text.strip()):
        teil = teil.strip()
        if not teil:
            continue
        m = RE_MINUTE.search(teil)
        if not m:
            continue
        name = teil[:m.start()].strip().rstrip(",")
        for mm in RE_MINUTE.finditer(teil[m.start():]):
            zusatz = (mm.group(3) or "").lower()
            tor = {"name": name, "minute": int(mm.group(1))}
            if mm.group(2):
                tor["offset"] = int(mm.group(2))
            if "p" in zusatz and "o" not in zusatz:
                tor["penalty"] = True
            if "o" in zusatz:
                tor["owngoal"] = True
            tore.append(tor)
    return tore


def lies(text: str, saison: str) -> dict:
    """Football.TXT lesen. `saison` wie «2024-25», für Daten ohne Jahreszahl."""
    start_jahr = int(saison[:4])
    name, runde, datum, zeit, erstes = "", None, None, None, None
    spiele: List[dict] = []
    zeilen = text.splitlines()
    i = 0
    while i < len(zeilen):
        zeile = zeilen[i].rstrip()
        i += 1
        if not zeile.strip() or zeile.lstrip().startswith("#"):
            continue
        if (m := RE_TITEL.match(zeile)):
            name = m.group(1).replace(" | ", " ")
            continue
        if (m := RE_RUNDE.match(zeile)):
            runde, zeit = m.group(1), None
            continue
        if (m := RE_DATUM.match(zeile)):
            monat, tag = MONATE.get(m.group(1)), int(m.group(2))
            if monat is None:
                continue
            if m.group(3):
                datum = dt.date(int(m.group(3)), monat, tag)
            else:
                datum = _jahr_naechstes(monat, tag, datum, erstes, start_jahr)
            erstes = erstes or datum
            zeit = None
            continue
        if zeile.strip().startswith("("):  # Torschützen zum vorherigen Spiel, evtl. über mehrere Zeilen
            block = zeile.strip()
            while block.count("(") > block.count(")") and i < len(zeilen):
                block += " " + zeilen[i].strip()
                i += 1
            if spiele:
                ft = (spiele[-1].get("score") or {}).get("ft") or [None, None]
                spiele[-1]["goals1"], spiele[-1]["goals2"] = _tore(block, ft[0])
            continue
        rest = zeile.strip()
        if (m := RE_ZEIT.match(rest)):
            zeit, rest = m.group(1).replace(".", ":"), m.group(2)
        m = RE_NEU.match(rest) if " v " not in f" {rest} " else None
        m = m or RE_ALT.match(rest)
        if not m:
            continue
        spiel = {"round": runde, "date": datum.isoformat() if datum else None, "time": zeit,
                 "team1": re.sub(r"\s+", " ", m.group("t1")).strip(),
                 "team2": re.sub(r"\s+", " ", m.group("t2")).strip()}
        g = m.groups()
        if m.re is RE_NEU:
            ft, ht = g[1:3], g[3:5]
        else:
            ft, ht = g[2:4], g[4:6]
        if ft[0] is not None:
            spiel["score"] = {"ft": [int(ft[0]), int(ft[1])]}
            if ht[0] is not None:
                spiel["score"]["ht"] = [int(ht[0]), int(ht[1])]
        spiele.append(spiel)
    return {"name": name, "matches": spiele}
