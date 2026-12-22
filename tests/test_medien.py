"""Eigene Töne und Clips (gamegrab.medien) statt geschützter Originale."""
import csv
import struct

from conftest import fortnite_session, fussball_session
from gamegrab import medien


def lies_csv(pfad):
    with open(pfad, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _riff(daten: bytes, art: bytes) -> None:
    assert daten[:4] == b"RIFF" and daten[8:12] == art
    assert struct.unpack("<I", daten[4:8])[0] == len(daten) - 8


def test_ton_und_clip_gueltig_und_gleich_bei_gleichem_namen():
    w = medien.ton_wav("Robo-Boogie", art="tanz")
    _riff(w, b"WAVE")
    assert w == medien.ton_wav("Robo-Boogie", art="tanz") != medien.ton_wav("Robo-Boogie2", art="tanz")
    a = medien.tanz_avi("Robo-Boogie")
    _riff(a, b"AVI ")
    assert b"vids" in a and b"auds" in a and b"idx1" in a
    assert a == medien.tanz_avi("Robo-Boogie") != medien.tanz_avi("Anderer Tanz")
    j = medien.jubel_avi("FC Luzern")
    _riff(j, b"AVI ")
    assert j == medien.jubel_avi("FC Luzern")
    assert len(a) < 1_000_000 and len(w) < 100_000  # klein genug für viele Dateien


def test_avi_index_zeigt_auf_die_chunks():
    a = medien.tanz_avi("Index")
    movi = a.index(b"movi")
    idx = a.index(b"idx1")
    n = struct.unpack("<I", a[idx + 4:idx + 8])[0] // 16
    for i in range(n):
        fcc, _, off, laenge = struct.unpack("<4sIII", a[idx + 8 + 16 * i: idx + 24 + 16 * i])
        assert a[movi + off: movi + off + 4] == fcc
        assert struct.unpack("<I", a[movi + off + 4: movi + off + 8])[0] == laenge


def test_fortnite_taenze_mit_eigenem_clip_und_ton(lauf):
    erg, _ = lauf("fortnite", fortnite_session(), typ=["emote"])
    tanz = lies_csv(erg.ziel / "items.csv")[0]
    stamm = tanz["datei"].rsplit(".", 1)[0]
    assert (erg.ziel / f"{stamm}.avi").read_bytes()[8:12] == b"AVI "
    assert (erg.ziel / f"{stamm}.wav").read_bytes()[8:12] == b"WAVE"
    assert tanz["video_link"].startswith("https://youtu.be/")  # Original bleibt nur Link
    assert "selbst erzeugt" in (erg.ziel / "QUELLEN.txt").read_text("utf-8")


def test_fussball_hymne_und_jubel_pro_verein(lauf):
    erg, _ = lauf("fussball", fussball_session(), wettbewerb="ch.1", saison="2024-25")
    vereine = lies_csv(erg.ziel / "vereine.csv")
    hymnen = sorted((erg.ziel / "hymnen").glob("*.wav"))
    jubel = sorted((erg.ziel / "jubel").glob("*.avi"))
    assert len(hymnen) == len(jubel) == len(vereine) == 12
    assert "Hymnen" in (erg.ziel / "QUELLEN.txt").read_text("utf-8")


def test_ohne_medien(lauf):
    erg, _ = lauf("fortnite", fortnite_session(), typ=["emote"], medien=False)
    assert not [p for p in erg.ziel.rglob("*") if p.suffix in (".avi", ".wav")]
    erg, _ = lauf("fussball", fussball_session(), wettbewerb="ch.1", saison="2024-25", medien=False,
                  ziel=str(erg.ziel.parent / "fb"))
    assert not (erg.ziel / "hymnen").exists() and not (erg.ziel / "jubel").exists()


def test_max_dateien_pro_ordner(lauf):
    erg, _ = lauf("fortnite", fortnite_session(), typ=["outfit", "emote"], max_dateien=1)
    zeilen = lies_csv(erg.ziel / "items.csv")
    skins = [z for z in zeilen if z["kategorie"] == "skins"]
    assert len(skins) == 3 and sum(1 for z in skins if z["datei"]) == 1  # alle Datensätze, nur eine Datei
    assert len(list((erg.ziel / "skins").glob("*"))) == 1
