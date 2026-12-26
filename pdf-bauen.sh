#!/bin/sh
# Baut Seite und PDFs neu (Edge headless). Aufruf: sh pdf-bauen.sh
cd "$(dirname "$0")" || exit 1
.venv/Scripts/python build.py || exit 1
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
HERE="$(pwd -W)"
PDFS="anleitung.pdf kurzblatt.pdf projekt8.pdf projekt9.pdf projekt10.pdf"
rm -f $PDFS   # sonst bleiben bei einem Fehler unbemerkt die alten liegen
"$EDGE" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$HERE/anleitung.pdf" "file:///$HERE/anleitung.html" >/dev/null 2>&1
"$EDGE" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$HERE/kurzblatt.pdf" "file:///$HERE/kurzblatt.html" >/dev/null 2>&1
for n in 8 9 10; do
  "$EDGE" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$HERE/projekt$n.pdf" "file:///$HERE/projekt$n.html" >/dev/null 2>&1
done
FEHLT=""
for f in $PDFS; do [ -s "$f" ] || FEHLT="$FEHLT $f"; done
[ -z "$FEHLT" ] || { echo "FEHLER: nicht gebaut:$FEHLT (alte Fassung: git checkout --$FEHLT)" >&2; exit 1; }
ls -la $PDFS
