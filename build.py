"""Baut aus src/*.html die Webseite (Wurzelordner) und die Druckfassung anleitung.html.
Aufruf: .venv/Scripts/python build.py
Seitenquellen: src/NN-name.html, erste Zeile  <!--titel: Text|kurz: Menütext-->
Platzhalter: {{svg:name}}, {{url}}
"""
import html
import pathlib
import re
import sys

import segno

from svg import SVGS

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
BASE_URL = "https://kaputnixx.github.io/pi-start/"

MENU = ["index", "einkaufsliste", "weg1", "weg2", "weg3", "grundlagen", "projekte", "hilfe", "glossar"]

EINZELN = {"p8-kinder": "projekt8", "p9-homeassistant": "projekt9", "p10-handyspiele": "projekt10"}   # eigene Druckseiten


def lies_seiten():
    seiten = []
    for f in sorted(SRC.glob("*.html")):
        text = f.read_text(encoding="utf-8")
        m = re.match(r"<!--titel:\s*(.*?)\s*\|\s*kurz:\s*(.*?)\s*-->\s*", text)
        if not m:
            sys.exit(f"{f.name}: Kopfzeile <!--titel: ...|kurz: ...--> fehlt")
        slug = re.sub(r"^\d+-", "", f.stem)
        body = text[m.end():]
        seiten.append({"slug": slug, "titel": m.group(1), "kurz": m.group(2), "body": body})
    return seiten


def ersetze(body):
    body = re.sub(r"\{\{svg:(\w+)\}\}", lambda m: SVGS[m.group(1)](), body)
    return body.replace("{{url}}", BASE_URL)


def seite(s, seiten, i):
    nav = "".join(
        f'<a href="{p["slug"]}.html"{" aria-current=page" if p["slug"] == s["slug"] else ""}>{html.escape(p["kurz"])}</a>'
        for p in seiten if p["slug"] in MENU)
    prev_ = seiten[i - 1] if i > 0 else None
    next_ = seiten[i + 1] if i + 1 < len(seiten) else None
    unten = '<div class="nav-unten">'
    unten += f'<a href="{prev_["slug"]}.html">← {html.escape(prev_["kurz"])}</a>' if prev_ else "<span></span>"
    unten += f'<a href="{next_["slug"]}.html">{html.escape(next_["kurz"])} →</a>' if next_ else "<span></span>"
    unten += "</div>"
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(s["titel"])} – Raspberry-Pi-Start</title>
<meta name="description" content="Schritt-für-Schritt-Anleitung für den Raspberry Pi 4: Einrichten mit und ohne Monitor, mit KI-Hilfe, und zehn erste Projekte.">
<meta name="theme-color" content="#b3123f">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="css/stil.css">
</head>
<body>
<a class="sprung" href="#inhalt">Zum Inhalt springen</a>
<header class="kopf"><div class="zeile"><a class="marke" href="index.html">Raspberry-Pi-Start</a><nav aria-label="Hauptmenü">{nav}</nav></div></header>
<main id="inhalt">
{ersetze(s["body"])}
{unten}
</main>
<footer class="fuss">Diese Anleitung ist ein privates Hobbyprojekt ohne Gewähr. Die Seite nutzt keine Cookies, kein Tracking und lädt nichts von fremden Servern. <a href="datenschutz.html">Datenschutz</a> · <a href="anleitung.pdf">Alles als PDF</a></footer>
</body>
</html>
"""


def druckfassung(seiten):
    druck = [p for p in seiten if p["slug"] not in ("datenschutz",)]
    inhalt = "".join(f'<li><a href="#{p["slug"]}">{html.escape(p["titel"])}</a></li>' for p in druck if p["slug"] != "index")
    deck = f"""<section class="deckblatt kapitel">
{SVGS["deckblatt"]()}
<h1>Raspberry Pi 4<br>Das Starterbuch</h1>
<p class="unter">Einrichten mit Monitor, ohne Monitor oder mit KI-Hilfe.<br>Dazu zehn erste Projekte mit Licht, Spielen, Heimnetz und Smart Home.</p>
<p>Online mit Updates, Links und Hilfe: <strong>{BASE_URL}</strong></p>
</section>
<section class="inhalt kapitel"><h1>Inhalt</h1><ol>{inhalt}</ol></section>
"""
    teile = []
    for p in druck:
        b = ersetze(p["body"])
        teile.append(f'<section class="kapitel" id="{p["slug"]}">{b}</section>')
    gesamt = "\n".join(teile)
    gesamt = re.sub(r'href="([a-z0-9-]+)\.html(?:#[\w-]+)?"', r'href="#\1"', gesamt)
    # im PDF würden relative Links auf den Ordner des Baurechners zeigen
    gesamt = re.sub(r'href="(projekt\d+\.pdf)"', rf'href="{BASE_URL}\1"', gesamt)
    return f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Raspberry Pi 4 – Das Starterbuch</title>
<link rel="stylesheet" href="css/stil.css"></head>
<body><main>{deck}{gesamt}</main></body></html>
"""


def einzeldruck(p):
    b = ersetze(p["body"])
    b = re.sub(r'<p><a href="projekt\d+\.pdf">.*?</a></p>', "", b)
    b = re.sub(r'href="([a-z0-9-]+\.html(?:#[\w-]+)?)"', rf'href="{BASE_URL}\1"', b)
    return f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>{html.escape(p["titel"])}</title>
<link rel="stylesheet" href="css/stil.css"></head>
<body><main>{b}<p>Mehr Anleitungen: {BASE_URL}</p></main></body></html>
"""


def kurzblatt():
    qr = segno.make(BASE_URL, error="m")
    svg = qr.svg_inline(scale=8, dark="#000", border=2)
    return f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Raspberry Pi 4 – Kurzblatt</title>
<link rel="stylesheet" href="css/stil.css">
<style>
@page {{ size: A4 portrait; margin: 14mm; }}
html {{ font-size: 12pt; }}
body {{ max-width: none; }}
main {{ padding: 0; max-width: none; }}
h1 {{ page-break-before: avoid !important; font-size: 1.9rem; margin: 0 0 .3rem; }}
.qr {{ text-align: center; margin: .6rem 0; }}
.qr svg {{ width: 46mm; height: 46mm; }}
.wege {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; margin: .5rem 0; }}
.wege div {{ border: 1px solid #ccc; border-radius: 8px; padding: 4px 8px; font-size: .88rem; }}
.wege b {{ color: var(--rot); }}
p, li {{ max-width: none; }}
h2 {{ margin: .9rem 0 .3rem; font-size: 1.1rem; }}
ul.check {{ margin: .2rem 0; }}
</style></head>
<body><main>
<h1>Dein Raspberry Pi 4 – so geht’s los</h1>
<p>Du hast einen kleinen, vollwertigen Computer gewonnen. Er ist so groß wie eine Zigarettenschachtel und kann viel. <strong>Du brauchst dafür keine Vorkenntnisse.</strong> Die ausführliche Schritt-für-Schritt-Anleitung findest du hier:</p>
<div class="qr">{svg}<br><strong>{BASE_URL}</strong><br><span style="color:#5c5c66;font-size:.85em">(QR-Code mit der Handykamera scannen)</span></div>
<h2>Im Paket ist nur der Pi. Das brauchst du noch:</h2>
<ul class="check">
<li><strong>Netzteil</strong> USB-C, 5 V / 3 A (am besten das offizielle, etwa 10 €)</li>
<li><strong>microSD-Karte</strong> 32 GB (etwa 10 €) und einen <strong>Kartenleser</strong> für den PC</li>
<li><strong>Für Weg 1:</strong> Monitor oder Fernseher, <strong>micro-HDMI-auf-HDMI-Kabel</strong>, USB-Tastatur und -Maus</li>
<li><strong>Für Weg 2 und 3:</strong> WLAN oder LAN-Kabel und einen PC, Laptop oder ein Handy</li>
</ul>
<h2>Drei Wege zum Ziel</h2>
<div class="wege">
<div><b>Weg 1</b><br>Mit Monitor, Tastatur und Maus. Wie ein normaler PC.</div>
<div><b>Weg 2</b><br>Ohne Monitor. Du steuerst den Pi über deinen Laptop.</div>
<div><b>Weg 3</b><br>Mit KI als Lehrer, die dir bei jedem Schritt hilft.</div>
</div>
<h2>Erste Projekte (alle in der Anleitung)</h2>
<p>Mini-PC · LEDs blinken lassen · Reaktionsspiel mit Licht · Retro-Spielekonsole · Werbeblocker fürs WLAN · Mediacenter · Tischtennis-Spiel in Scratch · Spielkiste für Kinder · Home Assistant mit Wärmepumpe · Handy-Spielesammlung</p>
<p style="font-size:.85em;color:#5c5c66">Wichtig: Den Pi nie einfach ausstecken, sondern vorher herunterfahren. Ohne Schutz bitte nicht auf metallische Unterlagen legen.</p>
</main></body></html>
"""


def main():
    seiten = lies_seiten()
    gueltig = {p["slug"] for p in seiten} | {"anleitung", "kurzblatt", *EINZELN.values()}
    # vor dem ersten Schreiben: eine Warnung ginge zwischen den anderen Ausgaben unter
    tot = [f"{s['slug']} verlinkt auf fehlende Seite {l}"
           for s in seiten for l in re.findall(r'href="([a-z0-9-]+)\.html', s["body"]) if l not in gueltig]
    if tot:
        sys.exit("FEHLER, nichts gebaut:\n" + "\n".join(tot))
    for i, s in enumerate(seiten):
        out = ROOT / f'{s["slug"]}.html'
        out.write_text(seite(s, seiten, i), encoding="utf-8")
    (ROOT / "anleitung.html").write_text(druckfassung(seiten), encoding="utf-8")
    for p in seiten:
        if p["slug"] in EINZELN:
            (ROOT / f"{EINZELN[p['slug']]}.html").write_text(einzeldruck(p), encoding="utf-8")
    (ROOT / "kurzblatt.html").write_text(kurzblatt(), encoding="utf-8")
    (ROOT / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#b3123f"/>'
        '<circle cx="16" cy="16" r="7" fill="#fff"/></svg>', encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{len(seiten)} Seiten gebaut")


if __name__ == "__main__":
    main()
