#!/usr/bin/env python3
"""Die Spielkiste: 4 Knoepfe, 4 Lichter, 4 Spiele. Laeuft ohne Bildschirm.
Rot+Blau 3 Sekunden halten: zurueck zur Spielauswahl.
Gelb+Gruen 5 Sekunden halten: Pi ausschalten.
"""
import math
import random
import struct
import subprocess
import tempfile
import time
import wave
from pathlib import Path

from gpiozero import LED, Button

FARBEN = ["rot", "gelb", "gruen", "blau"]
led = {"rot": LED(17), "gelb": LED(27), "gruen": LED(22), "blau": LED(23)}
knopf = {"rot": Button(5), "gelb": Button(6), "gruen": Button(13), "blau": Button(19)}
HOEHE = {"rot": 262, "gelb": 330, "gruen": 392, "blau": 523}  # C E G C
TOENE = Path(tempfile.mkdtemp(prefix="kiste_"))   # jeder Ton wird nur einmal berechnet
AUSGANG = "plughw:CARD=Headphones"  # Kopfhoererbuchse des Pi 4


class ZurAuswahl(Exception):
    pass


def ton(hz, dauer=0.3):
    datei = TOENE / f"{hz}_{int(dauer * 100)}.wav"
    if not datei.exists():
        with wave.open(str(datei), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(22050)
            for i in range(int(22050 * dauer)):
                wert = int(9000 * math.sin(2 * math.pi * hz * i / 22050))
                w.writeframes(struct.pack("<h", wert))
    start = time.monotonic()
    try:
        subprocess.run(["aplay", "-q", "-D", AUSGANG, str(datei)], check=False, stderr=subprocess.DEVNULL)
    except OSError:
        pass
    # ohne Lautsprecher spielen die Lichter trotzdem weiter und leuchten gleich lang
    time.sleep(max(0, dauer - (time.monotonic() - start)))


def zeige(farbe, dauer=0.4):
    led[farbe].on()
    ton(HOEHE[farbe], dauer)
    led[farbe].off()


def jubel():
    for farbe in FARBEN:
        zeige(farbe, 0.12)


def alle_aus():
    for licht in led.values():
        licht.off()


def ausschalten():
    for farbe in reversed(FARBEN):
        zeige(farbe, 0.3)
    subprocess.run(["sudo", "/usr/sbin/shutdown", "-h", "now"], check=False)
    time.sleep(60)


def gedrueckt(warte=None):
    """Wartet auf EINEN Knopf und gibt die Farbe zurueck (None nach 'warte' Sekunden)."""
    start = time.monotonic()
    while True:
        beteiligt = set()
        seit = {}
        while True:
            jetzt = {f for f in FARBEN if knopf[f].is_pressed}
            if not jetzt:
                break
            beteiligt |= jetzt
            for paar, dauer in ((("rot", "blau"), 3), (("gelb", "gruen"), 5)):
                if set(paar) <= jetzt:
                    if time.monotonic() - seit.setdefault(paar, time.monotonic()) >= dauer:
                        if paar[0] == "gelb":
                            ausschalten()
                        while any(k.is_pressed for k in knopf.values()):
                            time.sleep(0.05)
                        raise ZurAuswahl
                else:
                    seit.pop(paar, None)
            time.sleep(0.02)
        if len(beteiligt) == 1:
            return beteiligt.pop()
        if warte is not None and time.monotonic() - start >= warte:
            return None
        time.sleep(0.02)


def zauberknoepfe():
    while True:
        zeige(gedrueckt())


def finde_die_farbe():
    ziel = None
    while True:
        ziel = random.choice([f for f in FARBEN if f != ziel])
        led[ziel].on()
        while gedrueckt() != ziel:
            ton(150, 0.2)
        led[ziel].off()
        jubel()
        time.sleep(1)


def merk_dir_die_reihe():
    while True:
        reihe = []
        richtig = True
        while richtig:
            reihe.append(random.choice(FARBEN))
            time.sleep(1)
            for farbe in reihe:
                zeige(farbe, 0.5)
                time.sleep(0.2)
            for farbe in reihe:
                druck = gedrueckt()
                zeige(druck, 0.25)
                if druck != farbe:
                    richtig = False
                    break
            if richtig:
                jubel()
        ton(150, 0.8)


def disco():
    while True:
        gedrueckt()
        for _ in range(12):
            zeige(random.choice(FARBEN), 0.12)


SPIELE = {"rot": zauberknoepfe, "gelb": finde_die_farbe,
          "gruen": merk_dir_die_reihe, "blau": disco}


def auswahl():
    """Lichter laufen im Kreis, bis ein Knopf ein Spiel waehlt."""
    i = 0
    while True:
        alle_aus()
        led[FARBEN[i % 4]].on()
        i += 1
        farbe = gedrueckt(warte=0.4)
        if farbe:
            alle_aus()
            for _ in range(2):
                zeige(farbe, 0.2)
                time.sleep(0.1)
            return farbe


def main():
    jubel()
    while True:
        try:
            SPIELE[auswahl()]()
        except ZurAuswahl:
            alle_aus()
            jubel()


if __name__ == "__main__":
    main()
