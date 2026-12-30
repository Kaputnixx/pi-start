#!/usr/bin/env python3
"""Handy-Spielesammlung: kleiner Webserver nur mit Python-Bordmitteln.
Ping-Pong, gemeinsames Malen und Buzzer laufen ueber den Pi, Memory im Browser.
Nur fuer das eigene Heimnetz gedacht: nie per Portfreigabe ins Internet stellen.
"""
import json
import math
import pathlib
import random
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SEITE = pathlib.Path(__file__).with_name("index.html")
HOCH = 1.5          # Feld: Breite 1, Hoehe 1.5
SCHLAEGER = 0.28    # Schlaegerbreite
ZIEL = 7            # Punkte bis zum Sieg
WEG = 4             # so viele Sekunden ohne Meldung, dann uebernimmt der Computer
ZURUECK = 60        # so lange darf dasselbe Handy das Spiel danach fortsetzen
VORRANG = 20        # so lange nimmt ein zuschauendes Handy den Platz nicht von selbst
FARBEN = ["#222222", "#e53935", "#fb8c00", "#fdd835", "#43a047", "#1e88e5", "#8e24aa", "#ffffff"]
TIERE = ["🐶", "🐱", "🦊", "🐸", "🦁", "🐼", "🐷", "🐵"]

sperre = threading.Lock()
plaetze = threading.BoundedSemaphore(24)   # hoechstens 24 offene Verbindungen


class Pong:
    def __init__(self):
        self.spieler = [None, None]      # je [kennung, x, zuletzt_gesehen]
        self.frueher = [None, None]      # wer den freien Platz zuletzt hatte, gleicher Aufbau
        self.zuschauer = {}              # kennung: zuletzt gesehen
        self.punkte = [0, 0]
        self.pause = 0
        self.sieger = None
        self.computer = 0.5
        self.ball(1)

    def ball(self, richtung):
        winkel = random.uniform(-0.6, 0.6)
        self.x, self.y, self.tempo = 0.5, HOCH / 2, 0.55
        self.vx, self.vy = math.sin(winkel), math.cos(winkel) * richtung
        self.pause = 1.2

    def melde(self, kennung, x, jetzt):
        """Gibt den Platz (0 unten, 1 oben) zurueck, -1 wenn besetzt."""
        for i, s in enumerate(self.spieler):
            if s and s[0] == kennung:
                if x is not None:
                    s[1] = x
                s[2] = jetzt
                return i
        # Kurz weg (Bildschirm gesperrt, WLAN-Aussetzer): das Spiel geht weiter statt bei 0:0 neu anzufangen
        for i, f in enumerate(self.frueher):
            if f and f[0] == kennung and not self.spieler[i] and jetzt - f[2] <= ZURUECK:
                self.spieler[i] = [kennung, f[1] if x is None else x, jetzt]
                self.frueher[i] = None
                return i
        self.zuschauer = {k: t for k, t in self.zuschauer.items() if jetzt - t < 2}
        for i, s in enumerate(self.spieler):
            f = self.frueher[i]
            if kennung in self.zuschauer and f and jetzt - f[2] <= VORRANG:
                continue
            if not s:
                self.spieler[i] = [kennung, 0.5, jetzt]
                self.frueher = [None, None]
                self.punkte, self.sieger = [0, 0], None
                self.ball(1 if i == 0 else -1)
                return i
        self.zuschauer[kennung] = jetzt
        return -1

    def schritt(self, dt, jetzt):
        for i, s in enumerate(self.spieler):
            if s and jetzt - s[2] > WEG:
                self.frueher[i], self.spieler[i] = s, None
        if not any(self.spieler):
            return
        # Computergegner: folgt dem Ball nur langsam, damit Kinder gewinnen koennen
        frei = 0 if not self.spieler[0] else 1
        ziel = self.x if self.vy * (1 if frei == 0 else -1) > 0 else 0.5
        self.computer += max(-0.45 * dt, min(0.45 * dt, ziel - self.computer))
        if self.pause > 0:
            self.pause -= dt
            if self.pause <= 0 and self.sieger is not None:
                self.punkte, self.sieger = [0, 0], None
            return
        self.x += self.vx * self.tempo * dt
        self.y += self.vy * self.tempo * dt
        if self.x < 0.02 and self.vx < 0 or self.x > 0.98 and self.vx > 0:
            self.vx = -self.vx
        for i, linie in ((0, HOCH - 0.08), (1, 0.08)):
            unterwegs = self.vy > 0 if i == 0 else self.vy < 0
            erreicht = self.y >= linie if i == 0 else self.y <= linie
            if not (unterwegs and erreicht and abs(self.y - linie) < 0.06):
                continue
            treffer = (self.x - self.pos(i)) / (SCHLAEGER / 2)
            if abs(treffer) <= 1.15:
                winkel = max(-1, min(1, treffer)) * 0.9
                self.vx = math.sin(winkel)
                self.vy = math.cos(winkel) * (-1 if i == 0 else 1)
                self.y = linie
                self.tempo = min(1.1, self.tempo + 0.03)
        if self.y > HOCH or self.y < 0:
            gewinner = 1 if self.y > HOCH else 0
            self.punkte[gewinner] += 1
            self.ball(1 if gewinner == 1 else -1)
            if self.punkte[gewinner] >= ZIEL:
                self.sieger, self.pause = gewinner, 4

    def pos(self, i):
        if self.spieler[i]:
            return self.spieler[i][1]
        return self.computer

    def stand(self):
        return {"x": round(self.x, 3), "y": round(self.y, 3),
                "s": [round(self.pos(0), 3), round(self.pos(1), 3)],
                "p": self.punkte, "sieger": self.sieger,
                "mensch": [bool(s) for s in self.spieler]}


pong = Pong()
bild = {"nr": 0, "striche": []}
buzzer = {"sieger": None, "version": 0}


def spielschleife():
    letzte = time.monotonic()
    while True:
        time.sleep(1 / 60)
        jetzt = time.monotonic()
        with sperre:
            pong.schritt(min(0.05, jetzt - letzte), jetzt)
        letzte = jetzt


def zahl(w):
    if isinstance(w, bool) or not isinstance(w, (int, float)) or not math.isfinite(w):
        raise ValueError("keine Zahl")
    return max(0.0, min(1.0, float(w)))


class Anfrage(BaseHTTPRequestHandler):
    timeout = 20
    disable_nagle_algorithm = True     # sonst stockt Ping-Pong

    def log_message(self, *args):
        pass

    def antwort(self, code, typ, inhalt):
        try:
            self.send_response(code)
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(inhalt)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(inhalt)
        except OSError:      # Handy hat schon aufgelegt
            self.close_connection = True

    def json(self, daten, code=200):
        self.antwort(code, "application/json", json.dumps(daten).encode())

    def do_GET(self):
        pfad = self.path.split("?")[0]
        if pfad == "/":
            self.antwort(200, "text/html; charset=utf-8", SEITE.read_bytes())
        elif pfad in ("/live/pong", "/live/malen", "/live/buzzer"):
            self.live(pfad.rsplit("/", 1)[1])
        else:
            self.json({"fehler": "nicht gefunden"}, 404)

    def live(self, raum):
        """Server-Sent Events: schickt Aenderungen, solange die Seite offen ist."""
        if not plaetze.acquire(blocking=False):
            self.json({"fehler": "zu viele Geraete"}, 503)
            return
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            gesehen, nr, ruhe = 0, None, 0
            while True:
                with sperre:
                    if raum == "pong":
                        daten = pong.stand()
                    elif raum == "buzzer":
                        daten = dict(buzzer) if buzzer["version"] != nr else None
                        nr = buzzer["version"]
                    else:
                        neu = bild["nr"] != nr
                        if neu:
                            gesehen, nr = 0, bild["nr"]
                        daten = None
                        if neu or len(bild["striche"]) > gesehen:
                            daten = {"neu": neu, "striche": bild["striche"][gesehen:]}
                            gesehen = len(bild["striche"])
                ruhe += 1
                if daten is not None:
                    self.wfile.write(f"data: {json.dumps(daten)}\n\n".encode())
                    ruhe = 0
                elif ruhe > 100:
                    self.wfile.write(b": da\n\n")
                    ruhe = 0
                self.wfile.flush()
                time.sleep(1 / 30 if raum == "pong" else 0.1)
        except OSError:
            pass
        finally:
            plaetze.release()

    def do_POST(self):
        try:
            laenge = int(self.headers.get("Content-Length", 0))
            # nur JSON: so kann keine fremde Webseite im Browser hier etwas ausloesen
            if not 0 < laenge <= 8192 or self.headers.get_content_type() != "application/json":
                raise ValueError("Anfrage")
            d = json.loads(self.rfile.read(laenge))
            with sperre:
                if self.path == "/pong":
                    x = None if d.get("x") is None else zahl(d["x"])
                    ergebnis = {"platz": pong.melde(str(d["id"])[:40], x, time.monotonic())}
                elif self.path == "/malen":
                    if d.get("loeschen") is True:
                        bild["striche"], bild["nr"] = [], bild["nr"] + 1
                    else:
                        if d["f"] not in FARBEN:
                            raise ValueError("Farbe")
                        punkte = [[zahl(a), zahl(b)] for a, b in d["p"][:200]]
                        if len(bild["striche"]) >= 3000:
                            bild["striche"], bild["nr"] = bild["striche"][1000:], bild["nr"] + 1
                        bild["striche"].append({"f": d["f"], "p": punkte})
                    ergebnis = {}
                elif self.path == "/buzzer":
                    if d.get("neu") is True:
                        buzzer["sieger"] = None
                        buzzer["version"] += 1
                    elif d["tier"] not in TIERE:
                        raise ValueError("Tier")
                    elif buzzer["sieger"] is None:
                        buzzer["sieger"] = d["tier"]
                        buzzer["version"] += 1
                    ergebnis = {}
                else:
                    return self.json({"fehler": "nicht gefunden"}, 404)
            self.json(ergebnis)
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            self.json({"fehler": "ungueltig"}, 400)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    offen = threading.BoundedSemaphore(64)   # mehr Verbindungen gleichzeitig nimmt der Pi nicht an

    def process_request(self, request, client_address):
        if not self.offen.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.offen.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.offen.release()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 80
    threading.Thread(target=spielschleife, daemon=True).start()
    Server(("0.0.0.0", port), Anfrage).serve_forever()
