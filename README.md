# Pi-Start: Anleitung für den Raspberry Pi 4

Webseite und PDF für die Tischtennis-Tombola-Pis (Pi 4 Modell B, 4 GB). Drei Wege (Monitor, ohne Monitor, mit KI) und sieben erste Projekte.

- Quellen: `src/NN-name.html` (erste Zeile `<!--titel: ...|kurz: ...-->`), Grafiken in `svg.py`, Stil `css/stil.css`
- Bauen: `sh pdf-bauen.sh` (Python-venv mit `segno`, Edge für die PDFs)
- Ausgabe: HTML-Seiten im Wurzelordner (für GitHub Pages), `anleitung.pdf`, `kurzblatt.pdf` (A4 mit QR-Code)
- Adresse (geplant): https://kaputnixx.github.io/pi-start/ (in `build.py` als `BASE_URL`)
