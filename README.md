# Pi-Start: Anleitung für den Raspberry Pi 4

Webseite und PDF für die Tischtennis-Tombola-Pis (Pi 4 Modell B, 4 GB). Drei Wege (Monitor, ohne Monitor, mit KI) und zehn erste Projekte.

- Quellen: `src/NN-name.html` (erste Zeile `<!--titel: ...|kurz: ...-->`), Grafiken in `svg.py`, Stil `css/stil.css`
- Bauen: `sh pdf-bauen.sh` unter Windows in Git Bash (Python-venv `.venv` mit `segno`, Edge für die PDFs)
- Ausgabe: HTML-Seiten im Wurzelordner (für GitHub Pages), `anleitung.pdf`, `kurzblatt.pdf` (A4 mit QR-Code), `projekt8.pdf` bis `projekt10.pdf`
- `kiste/`: Spielkiste mit Tastern und LEDs (Projekt 8), `handy/`: Spieleserver fürs Handy (Projekt 10), jeweils mit `install.sh` für den Pi
- Adresse: https://kaputnixx.github.io/pi-start/ (in `build.py` als `BASE_URL`)
