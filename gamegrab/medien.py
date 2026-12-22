"""Eigene Töne (WAV) und Clips (AVI) für die Rohdaten – statt geschützter Originale (Musik, Videos).

Alles aus einem Hash des Namens erzeugt, ohne Zufall: Gleicher Name ergibt Byte für Byte die gleiche Datei. So
finden die Lernenden Duplikate über den Hash (z. B. derselbe Verein in zwei Saisons).
Nur Standardbibliothek. AVI unkomprimiert (24 Bit) mit PCM-Ton: spielt in VLC und im Windows-Mediaplayer.
"""
from __future__ import annotations

import functools
import hashlib
import math
import struct
from typing import Callable, List, Sequence, Tuple

RGB = Tuple[int, int, int]
RATE = 11025          # Abtastrate der Töne (Hz), klein genug für viele Dateien
PENTATONIK = [0, 2, 4, 7, 9, 12, 14, 16]


def _hash(name: str, art: str) -> bytes:
    return hashlib.sha256(f"{art}:{name}".encode("utf-8")).digest()


# --- Töne -----------------------------------------------------------------------------------------------------
def melodie(name: str, sekunden: float = 2.0, art: str = "ton") -> List[int]:
    """Kurze Melodie mit Takt (Pentatonik, Grundton und Tempo aus dem Hash) als 16-Bit-Samples."""
    h = _hash(name, art)
    grund = 196.0 * 2 ** ((h[0] % 12) / 12)           # G3 bis F#4
    schlaege = 4 + h[1] % 4                            # Noten pro Sekunde
    n = int(RATE * sekunden)
    laenge = RATE // schlaege
    samples = []
    for i in range(n):
        k, t = divmod(i, laenge)
        ton = grund * 2 ** (PENTATONIK[h[2 + k % 28] % len(PENTATONIK)] / 12)
        huelle = min(1.0, t / 80) * math.exp(-3.0 * t / laenge)
        s = 0.55 * math.sin(2 * math.pi * ton * i / RATE) + 0.2 * math.sin(4 * math.pi * ton * i / RATE)
        if k % 2 == 0 and t < 700:                     # Takt: kurzer, tiefer Schlag
            s += 0.5 * math.sin(2 * math.pi * 60 * t / RATE) * (1 - t / 700)
        ausklang = min(1.0, (n - i) / 400)
        samples.append(int(max(-1.0, min(1.0, s * huelle * ausklang)) * 26000))
    return samples


def wav(samples: Sequence[int]) -> bytes:
    daten = struct.pack(f"<{len(samples)}h", *samples)
    fmt = struct.pack("<HHIIHH", 1, 1, RATE, RATE * 2, 2, 16)
    return (b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + len(daten)) + b"WAVE"
            + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(daten)) + daten)


def ton_wav(name: str, sekunden: float = 2.0, art: str = "ton") -> bytes:
    return wav(melodie(name, sekunden, art))


# --- Bilder für Clips -----------------------------------------------------------------------------------------
class Bild:
    def __init__(self, b: int, h: int, farbe: RGB) -> None:
        self.b, self.h = b, h
        self.px = [list(farbe) * b for _ in range(h)]

    def punkt(self, x: int, y: int, f: RGB) -> None:
        if 0 <= x < self.b and 0 <= y < self.h:
            self.px[y][3 * x:3 * x + 3] = f

    def rechteck(self, x0: int, y0: int, x1: int, y1: int, f: RGB) -> None:
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.b, x1)):
                self.px[y][3 * x:3 * x + 3] = f

    def kreis(self, cx: float, cy: float, r: float, f: RGB) -> None:
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.punkt(x, y, f)

    def linie(self, x0: float, y0: float, x1: float, y1: float, f: RGB, dicke: int = 2) -> None:
        schritte = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(schritte + 1):
            t = i / schritte
            self.kreis(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, dicke / 2, f)

    def bgr_unten_zuerst(self) -> bytes:
        zeile_pad = (-3 * self.b) % 4
        out = bytearray()
        for zeile in reversed(self.px):
            for x in range(self.b):
                r, g, b = zeile[3 * x:3 * x + 3]
                out += bytes((b, g, r))
            out += b"\x00" * zeile_pad
        return bytes(out)


def _farbe(h: bytes, i: int, hell: float = 1.0) -> RGB:
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h[i] / 255, 0.55 + h[i + 1] / 255 * 0.4, hell)
    return int(r * 255), int(g * 255), int(b * 255)


def tanz_bilder(name: str, groesse: int = 96, bilder: int = 24) -> List[Bild]:
    """Strichfigur tanzt unter Discolicht; Schritte und Farben aus dem Hash."""
    h = _hash(name, "tanz")
    hinten, boden, figur = _farbe(h, 0, 0.35), _farbe(h, 2, 0.6), _farbe(h, 4, 0.98)
    stil = h[6] % 3
    liste = []
    for k in range(bilder):
        w = 2 * math.pi * k / bilder
        bild = Bild(groesse, groesse, hinten)
        g = groesse
        for j in range(4):                                     # Bodenkacheln, blinken im Takt
            f = boden if (j + k // 3) % 2 else _farbe(h, 8 + j, 0.85)
            bild.rechteck(j * g // 4, int(g * 0.8), (j + 1) * g // 4, g, f)
        if (k // 2) % 2:                                       # Discolicht
            bild.kreis(g * (0.2 + 0.6 * ((h[12] + k * 7) % 100) / 100), g * 0.12, g * 0.05, (255, 255, 210))
        cx, hueft = g / 2 + (g * 0.08 * math.sin(w) if stil != 1 else 0), g * 0.55 - abs(math.sin(2 * w)) * g * 0.04
        schulter = hueft - g * 0.22
        bild.kreis(cx, schulter - g * 0.09, g * 0.07, figur)  # Kopf
        bild.linie(cx, schulter, cx, hueft, figur, 3)
        a = math.sin(2 * w) if stil == 0 else (math.sin(w) if stil == 1 else math.cos(3 * w))
        for seite in (-1, 1):
            bild.linie(cx, schulter + 2, cx + seite * g * 0.15, schulter - g * 0.1 * a * seite, figur)
            bild.linie(cx, hueft, cx + seite * g * (0.08 + 0.05 * abs(math.sin(w))), g * 0.79, figur)
        liste.append(bild)
    return liste


def wappen_bilder(pixel: Callable[[float, float], RGB], groesse: int = 96, bilder: int = 24) -> List[Bild]:
    """Wappen springt ins Bild und pulsiert (Torjubel). pixel(x, y) mit x, y in 0..1 gibt die Farbe oder None."""
    R = groesse  # Wappen einmal rastern, dann pro Bild nur skalieren (schnell)
    raster = [[pixel((x + 0.5) / R, (y + 0.5) / R) for x in range(R)] for y in range(R)]
    liste = []
    for k in range(bilder):
        t = k / bilder
        massstab = min(1.0, 0.35 + t * 1.6) * (1 + 0.06 * math.sin(6 * math.pi * t))
        rasen = (34, 120, 52) if k % 6 < 3 or t < 0.5 else (70, 160, 80)     # Rasen, blitzt beim Jubel
        bild = Bild(groesse, groesse, rasen)
        for j in range(0, groesse, 12):                                       # Mähstreifen
            bild.rechteck(0, j, groesse, j + 6, tuple(c + 10 for c in rasen))
        s = groesse * 0.7 * massstab
        x0, y0 = (groesse - s) / 2, (groesse - s) / 2
        for y in range(groesse):
            v = (y - y0) / s
            if not 0 <= v < 1:
                continue
            zeile = raster[int(v * R)]
            for x in range(groesse):
                u = (x - x0) / s
                if 0 <= u < 1:
                    f = zeile[int(u * R)]
                    if f is not None:
                        bild.punkt(x, y, f)
        liste.append(bild)
    return liste


# --- AVI ------------------------------------------------------------------------------------------------------
def _chunk(fcc: bytes, daten: bytes) -> bytes:
    return fcc + struct.pack("<I", len(daten)) + daten + (b"\x00" if len(daten) % 2 else b"")


def _liste(art: bytes, inhalt: bytes) -> bytes:
    return b"LIST" + struct.pack("<I", 4 + len(inhalt)) + art + inhalt


def avi(bilder: List[Bild], fps: int = 12, ton: Sequence[int] = ()) -> bytes:
    """Unkomprimiertes AVI (RGB 24 Bit) mit optionalem PCM-Ton (mono, 16 Bit, RATE)."""
    b, h, n = bilder[0].b, bilder[0].h, len(bilder)
    rahmen = [x.bgr_unten_zuerst() for x in bilder]
    groesse = len(rahmen[0])
    pro_bild = RATE // fps
    tondaten = struct.pack(f"<{len(ton)}h", *ton) if ton else b""
    stroeme = 2 if ton else 1
    avih = struct.pack("<10I4I", 1000000 // fps, (groesse + 2 * pro_bild) * fps, 0, 0x10, n, 0, stroeme,
                       groesse + 2 * pro_bild, b, h, 0, 0, 0, 0)
    strh_v = struct.pack("<4s4sIHHIIIIIIIIhhhh", b"vids", b"DIB ", 0, 0, 0, 0, 1, fps, 0, n, groesse,
                         0xFFFFFFFF, 0, 0, 0, b, h)
    strf_v = struct.pack("<IiiHHIIiiII", 40, b, h, 1, 24, 0, groesse, 0, 0, 0, 0)
    hdrl = _chunk(b"avih", avih) + _liste(b"strl", _chunk(b"strh", strh_v) + _chunk(b"strf", strf_v))
    if ton:
        strh_a = struct.pack("<4s4sIHHIIIIIIIIhhhh", b"auds", b"\x00\x00\x00\x00", 0, 0, 0, 0, 2, RATE * 2, 0,
                             len(ton), 2 * pro_bild, 0xFFFFFFFF, 2, 0, 0, 0, 0)
        strf_a = struct.pack("<HHIIHHH", 1, 1, RATE, RATE * 2, 2, 16, 0)
        hdrl += _liste(b"strl", _chunk(b"strh", strh_a) + _chunk(b"strf", strf_a))
    movi, index = bytearray(), bytearray()
    for i, r in enumerate(rahmen):
        teile = [(b"00db", r)]
        if ton:
            stueck = tondaten[2 * i * pro_bild: 2 * (i + 1) * pro_bild] if i < n - 1 else tondaten[2 * i * pro_bild:]
            if stueck:
                teile.append((b"01wb", stueck))
        for fcc, daten in teile:
            index += fcc + struct.pack("<III", 0x10, 4 + len(movi), len(daten))
            movi += _chunk(fcc, daten)
    inhalt = _liste(b"hdrl", hdrl) + _liste(b"movi", bytes(movi)) + _chunk(b"idx1", bytes(index))
    return b"RIFF" + struct.pack("<I", 4 + len(inhalt)) + b"AVI " + inhalt


@functools.lru_cache(maxsize=256)
def tanz_avi(name: str, sekunden: float = 2.0, fps: int = 12) -> bytes:
    return avi(tanz_bilder(name, bilder=int(sekunden * fps)), fps, melodie(name, sekunden, "tanz"))


@functools.lru_cache(maxsize=256)
def jubel_avi(name: str, sekunden: float = 2.0, fps: int = 12) -> bytes:
    from .wappen import wappen_pixel
    return avi(wappen_bilder(wappen_pixel(name), bilder=int(sekunden * fps)), fps, melodie(name, sekunden, "hymne"))
