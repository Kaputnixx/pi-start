"""Erzeugt die Grafiken (SVG) für die Anleitung. Alles einfach gehalten und ohne fremde Quellen."""

FONT = 'font-family="system-ui,Segoe UI,Arial,sans-serif"'


def _t(x, y, s, size=11, anchor="middle", fill="#1d1d22", weight="normal", rot=None):
    r = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}" {FONT}{r}>{s}</text>')


def pi4():
    """Draufsicht auf den Raspberry Pi 4 mit allen Anschlüssen."""
    w, h = 640, 400
    o = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="Raspberry Pi 4 von oben mit allen Anschlüssen">']
    o.append(f'<rect width="{w}" height="{h}" fill="#fff"/>')
    # Platine
    o.append('<rect x="90" y="90" width="425" height="240" rx="14" fill="#1f7a3d" stroke="#14562a" stroke-width="3"/>')
    # GPIO oben
    o.append('<rect x="150" y="98" width="260" height="24" fill="#222" rx="2"/>')
    for i in range(20):
        for j in range(2):
            o.append(f'<circle cx="{158 + i * 12.6}" cy="{104 + j * 12}" r="2.6" fill="#e8c34a"/>')
    o.append(_t(280, 76, "GPIO-Leiste (40 Pins) für eigene Bastelprojekte", 13, weight="bold"))
    o.append('<path d="M280 80 L280 96" stroke="#222" stroke-width="2"/>')
    # Chip
    o.append('<rect x="230" y="170" width="70" height="70" rx="4" fill="#c9ccd1" stroke="#888"/>')
    o.append(_t(265, 210, "Chip", 12, fill="#333"))
    # SD-Slot (Unterseite)
    o.append('<rect x="98" y="190" width="46" height="34" fill="none" stroke="#fff" stroke-dasharray="4 3" stroke-width="2"/>')
    o.append(_t(121, 250, "microSD", 12, "middle", "#fff", "bold"))
    o.append(_t(121, 264, "(Unterseite)", 11, "middle", "#fff"))
    # Unten: USB-C, 2x micro-HDMI, Audio
    ports = [(140, 36, "USB-C", "Strom", "#b8bcc4"), (192, 28, "HDMI 0", "micro-HDMI", "#2b2b2b"),
             (232, 28, "HDMI 1", "micro-HDMI", "#2b2b2b"), (332, 22, "Audio", "3,5 mm", "#2b2b2b")]
    for x, pw, name, sub, col in ports:
        o.append(f'<rect x="{x}" y="316" width="{pw}" height="22" rx="3" fill="{col}" stroke="#111"/>')
    o.append(_t(158, 366, "Strom", 12, weight="bold")); o.append(_t(158, 380, "USB-C 5 V / 3 A", 11))
    o.append('<path d="M158 340 L158 354" stroke="#222" stroke-width="2"/>')
    o.append(_t(206, 354, "HDMI 0", 12, weight="bold")); o.append(_t(206, 368, "micro-HDMI", 11))
    o.append(_t(206, 382, "(hier Monitor!)", 11, fill="#b3123f", weight="bold"))
    o.append('<path d="M206 340 L206 342" stroke="#222" stroke-width="2"/>')
    o.append(_t(262, 354, "HDMI 1", 12, weight="bold")); o.append(_t(262, 368, "micro-HDMI", 11))
    o.append(_t(343, 366, "Audio", 12, weight="bold")); o.append(_t(343, 380, "3,5 mm", 11))
    # Rechts: Ethernet, USB
    o.append('<rect x="480" y="100" width="48" height="56" fill="#b8bcc4" stroke="#111" rx="3"/>')
    o.append('<rect x="472" y="172" width="56" height="42" fill="#3a6ee8" stroke="#111" rx="3"/>')
    o.append('<rect x="472" y="226" width="56" height="42" fill="#3a6ee8" stroke="#111" rx="3"/>')
    o.append('<rect x="472" y="280" width="56" height="42" fill="#2b2b2b" stroke="#111" rx="3"/>')
    o.append('<rect x="472" y="280" width="56" height="42" fill="#2b2b2b" stroke="#111" rx="3"/>')
    o.append(_t(580, 124, "Netzwerk", 12, weight="bold")); o.append(_t(580, 138, "(LAN-Kabel)", 11))
    o.append(_t(580, 190, "2× USB 3", 12, weight="bold")); o.append(_t(580, 204, "(blau)", 11))
    o.append(_t(580, 244, "2× USB 3", 12, weight="bold")); o.append(_t(580, 258, "(blau)", 11))
    o.append(_t(580, 298, "2× USB 2", 12, weight="bold")); o.append(_t(580, 312, "(schwarz)", 11))
    o.append('</svg>')
    return "".join(o)


GPIO = {1: "3V3", 2: "5V", 3: "GPIO 2", 4: "5V", 5: "GPIO 3", 6: "GND", 7: "GPIO 4", 8: "GPIO 14", 9: "GND",
        10: "GPIO 15", 11: "GPIO 17", 12: "GPIO 18", 13: "GPIO 27", 14: "GND", 15: "GPIO 22", 16: "GPIO 23",
        17: "3V3", 18: "GPIO 24", 19: "GPIO 10", 20: "GND", 21: "GPIO 9", 22: "GPIO 25", 23: "GPIO 11",
        24: "GPIO 8", 25: "GND", 26: "GPIO 7", 27: "ID", 28: "ID", 29: "GPIO 5", 30: "GND", 31: "GPIO 6",
        32: "GPIO 12", 33: "GPIO 13", 34: "GND", 35: "GPIO 19", 36: "GPIO 16", 37: "GPIO 26", 38: "GPIO 20",
        39: "GND", 40: "GPIO 21"}


def gpio(hervor=None):
    """Die ersten 26 Pins (13 Paare) der GPIO-Leiste, liegend gezeichnet (Pin 1 links, Ecke zur SD-Karte)."""
    hervor = hervor or {}
    n = 13
    step = 44
    w, h = 40 + n * step + 20, 300
    o = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="GPIO-Leiste mit Pin-Nummern">']
    o.append(f'<rect width="{w}" height="{h}" fill="#fff"/>')
    o.append(f'<rect x="20" y="118" width="{n * step + 20}" height="64" fill="#222" rx="4"/>')
    for i in range(n):
        x = 42 + i * step
        for row, pin in ((0, 2 * i + 2), (1, 2 * i + 1)):
            y = 136 + row * 28
            name = GPIO[pin]
            col = "#e8c34a"
            if name == "GND": col = "#555"
            if name in ("5V",): col = "#d33"
            if name == "3V3": col = "#e8892a"
            if pin in hervor: col = hervor[pin]
            o.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{col}" stroke="#000" stroke-width="1"/>')
            o.append(_t(x, y + 4, pin, 10, fill="#000" if col in ("#e8c34a", "#e8892a") or pin in hervor else "#fff", weight="bold"))
            ty = 108 if row == 0 else 206
            o.append(_t(x, ty, name.replace(" ", "&#160;"), 10, "start" if row == 0 else "end", rot=-60 if row == 0 else -60))
    o.append(_t(20, 24, "↑ Oberkante der Platine (hier sitzt die GPIO-Leiste außen)", 12, "start", "#5c5c66"))
    o.append(_t(20, 285, "Pin 1 = links (Seite der SD-Karte). Obere Reihe = gerade Zahlen, untere Reihe = ungerade Zahlen.", 12, "start", "#5c5c66"))
    o.append('</svg>')
    return "".join(o)


def _wire(o, pts, col="#222"):
    o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>')


def schaltplan_led():
    w, h = 640, 190
    o = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Schaltplan: GPIO 17, Widerstand, LED, GND">']
    o.append(f'<rect width="{w}" height="{h}" fill="#fff"/>')
    # GPIO 17 -> Widerstand -> LED(+) ... LED(-) -> GND
    _wire(o, "60,80 190,80")
    o.append('<rect x="190" y="65" width="80" height="30" fill="#f2d9b6" stroke="#222" stroke-width="2" rx="3"/>')
    o.append(_t(230, 85, "330 Ω", 13, weight="bold"))
    _wire(o, "270,80 360,80")
    # LED als Dreieck + Strich
    o.append('<polygon points="360,58 360,102 400,80" fill="#fff" stroke="#c0392b" stroke-width="3"/>')
    o.append('<line x1="400" y1="56" x2="400" y2="104" stroke="#c0392b" stroke-width="3"/>')
    o.append('<path d="M385 52 l12 -14 m-4 0 l4 0 l0 4 M400 56 l12 -14 m-4 0 l4 0 l0 4" stroke="#c0392b" stroke-width="2" fill="none"/>')
    _wire(o, "400,80 500,80 500,140 60,140")
    o.append('<circle cx="60" cy="80" r="6" fill="#b3123f"/><circle cx="60" cy="140" r="6" fill="#222"/>')
    o.append(_t(60, 62, "Pin 11 (GPIO 17)", 13, "start", weight="bold"))
    o.append(_t(60, 165, "Pin 9 (GND, Minus)", 13, "start", weight="bold"))
    o.append(_t(380, 128, "LED", 13, weight="bold"))
    o.append(_t(330, 52, "langes Bein (+) vorn", 11, "middle", "#5c5c66"))
    o.append(_t(560, 70, "kurzes Bein (−)", 11, "middle", "#5c5c66"))
    o.append('</svg>')
    return "".join(o)


def schaltplan_knopf():
    w, h = 640, 190
    o = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Schaltplan: Taster zwischen GPIO und GND">']
    o.append(f'<rect width="{w}" height="{h}" fill="#fff"/>')
    _wire(o, "60,80 250,80")
    o.append('<circle cx="250" cy="80" r="5" fill="#222"/><circle cx="350" cy="80" r="5" fill="#222"/>')
    o.append('<line x1="250" y1="80" x2="340" y2="52" stroke="#222" stroke-width="3"/>')
    o.append('<rect x="285" y="26" width="30" height="16" rx="3" fill="#ddd" stroke="#222"/>')
    o.append('<line x1="300" y1="42" x2="300" y2="62" stroke="#222" stroke-width="2"/>')
    _wire(o, "350,80 500,80 500,140 60,140")
    o.append('<circle cx="60" cy="80" r="6" fill="#b3123f"/><circle cx="60" cy="140" r="6" fill="#222"/>')
    o.append(_t(60, 62, "GPIO 23 (Pin 16)", 13, "start", weight="bold"))
    o.append(_t(60, 165, "GND (Minus)", 13, "start", weight="bold"))
    o.append(_t(300, 108, "Taster", 13, weight="bold"))
    o.append(_t(420, 165, "Kein Widerstand nötig: der Pi hat einen eingebauten.", 11, "middle", "#5c5c66"))
    o.append('</svg>')
    return "".join(o)


def breadboard():
    """Einfaches Steckbrett-Bild: zeigt, welche Löcher verbunden sind."""
    w, h = 640, 310
    o = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Steckbrett: wie die Löcher verbunden sind">']
    o.append(f'<rect width="{w}" height="{h}" fill="#fff"/>')
    o.append('<rect x="20" y="20" width="600" height="220" rx="10" fill="#efe8d8" stroke="#b9ad90" stroke-width="2"/>')
    # Stromschienen
    o.append('<line x1="44" y1="34" x2="600" y2="34" stroke="#2a6fdb" stroke-width="2"/>')
    o.append('<line x1="44" y1="66" x2="600" y2="66" stroke="#d33" stroke-width="2"/>')
    for i in range(25):
        o.append(f'<circle cx="{50 + i * 22}" cy="44" r="3.5" fill="#444"/>')
        o.append(f'<circle cx="{50 + i * 22}" cy="56" r="3.5" fill="#444"/>')
    o.append(_t(34, 48, "−", 14, weight="bold", fill="#2a6fdb")); o.append(_t(34, 60, "+", 14, weight="bold", fill="#d33"))
    # Hauptfeld: oben a-e, Rinne, unten f-j
    for i in range(25):
        x = 50 + i * 22
        for r in range(5):
            o.append(f'<circle cx="{x}" cy="{96 + r * 14}" r="3.5" fill="#444"/>')
            o.append(f'<circle cx="{x}" cy="{184 + r * 14}" r="3.5" fill="#444"/>')
    o.append('<rect x="40" y="160" width="560" height="14" fill="#d9cfb6"/>')
    o.append(_t(300, 171, "Mittelrinne", 10, fill="#7a6f55"))
    for r, c in enumerate("edcba"):
        pass
    for r, c in enumerate("abcde"):
        o.append(_t(32, 100 + r * 14, c, 9, fill="#7a6f55"))
    for r, c in enumerate("fghij"):
        o.append(_t(32, 188 + r * 14, c, 9, fill="#7a6f55"))
    x = 50 + 7 * 22
    o.append(f'<rect x="{x - 9}" y="88" width="18" height="76" rx="9" fill="none" stroke="#b3123f" stroke-width="2.5"/>')
    o.append(_t(30, 266, "Rot umrandet: Diese 5 Löcher einer Spalte sind innen miteinander verbunden.", 13, "start", "#b3123f", "bold"))
    o.append(_t(30, 286, "Oben (a–e) und unten (f–j) sind durch die Mittelrinne NICHT verbunden.", 13, "start", "#5c5c66"))
    o.append(_t(30, 304, "Die Spaltennummern 1 bis 25 sind auf dem Steckbrett aufgedruckt.", 13, "start", "#5c5c66"))
    o.append('</svg>')
    return "".join(o)


def deckblatt_pi():
    return ('<svg viewBox="0 0 300 190" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
            '<rect x="20" y="30" width="260" height="140" rx="14" fill="#1f7a3d" stroke="#14562a" stroke-width="3"/>'
            '<rect x="70" y="38" width="160" height="16" fill="#222" rx="2"/>'
            + "".join(f'<circle cx="{76 + i * 7.8}" cy="{42 + j * 8}" r="2" fill="#e8c34a"/>' for i in range(20) for j in range(2)) +
            '<rect x="125" y="85" width="50" height="50" rx="3" fill="#c9ccd1" stroke="#888"/>'
            '<rect x="214" y="70" width="66" height="30" fill="#b8bcc4" stroke="#111"/>'
            '<rect x="208" y="108" width="72" height="26" fill="#3a6ee8" stroke="#111"/>'
            '<rect x="208" y="140" width="72" height="26" fill="#2b2b2b" stroke="#111"/>'
            '<circle cx="48" cy="150" r="7" fill="#d33"/><circle cx="68" cy="150" r="7" fill="#4c4"/>'
            '</svg>')


SVGS = {"pi4": pi4, "gpio": gpio, "led": schaltplan_led, "knopf": schaltplan_knopf,
        "breadboard": breadboard, "deckblatt": deckblatt_pi}
