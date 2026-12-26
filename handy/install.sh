#!/bin/sh
# Installiert die Handy-Spielesammlung und startet sie bei jedem Einschalten.
# Aufruf auf dem Pi:  curl -fsSL https://kaputnixx.github.io/pi-start/handy/install.sh | sh
set -e

# Erst vollstaendig laden, dann ersetzen: ein Abbruch laesst die alte Datei heil.
hole() {
  curl -fsSL "$1" -o "$2.neu"
  mv "$2.neu" "$2"
}

# Alles in einer Funktion: bricht der Download ab, wird nichts halb ausgefuehrt.
main() {
QUELLE="https://kaputnixx.github.io/pi-start/handy"
WER=$(id -un)
[ "$WER" != root ] || { echo "Bitte ohne sudo starten."; exit 1; }
ORDNER="$HOME/handyspiele"

echo "1/2 Spiele holen ..."
mkdir -p "$ORDNER"
hole "$QUELLE/server.py" "$ORDNER/server.py"
hole "$QUELLE/index.html" "$ORDNER/index.html"

echo "2/2 Automatischen Start einrichten ..."
sudo tee /etc/systemd/system/handyspiele.service >/dev/null <<ENDE
[Unit]
Description=Handy-Spielesammlung
After=network.target

[Service]
User=$WER
ExecStart=/usr/bin/python3 $ORDNER/server.py
AmbientCapabilities=CAP_NET_BIND_SERVICE
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=read-only
PrivateTmp=true
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
ENDE
sudo systemctl daemon-reload
sudo systemctl enable --quiet handyspiele
sudo systemctl restart handyspiele
# Ein Fehler beim Start zeigt sich erst nach ein paar Sekunden (dann startet der Dienst immer wieder neu).
sleep 8
if ! systemctl is-active --quiet handyspiele || [ "$(systemctl show -p NRestarts --value handyspiele)" != 0 ]; then
  echo "Das Programm startet nicht richtig. Die letzten Meldungen:"
  sudo journalctl -u handyspiele -n 8 --no-pager
  exit 1
fi
echo "Fertig! Am Handy im selben WLAN oeffnen:  http://$(hostname).local"
echo "Falls das nicht geht:                     http://$(hostname -I | cut -d' ' -f1)"
}

main
