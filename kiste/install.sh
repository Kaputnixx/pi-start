#!/bin/sh
# Installiert die Spielkiste und startet sie bei jedem Einschalten.
# Aufruf auf dem Pi:  curl -fsSL https://kaputnixx.github.io/pi-start/kiste/install.sh | sh
set -e

# Erst vollstaendig laden, dann ersetzen: ein Abbruch laesst die alte Datei heil.
hole() {
  curl -fsSL "$1" -o "$2.neu"
  mv "$2.neu" "$2"
}

# Alles in einer Funktion: bricht der Download ab, wird nichts halb ausgefuehrt.
main() {
QUELLE="https://kaputnixx.github.io/pi-start/kiste/spielkiste.py"
WER=$(id -un)
[ "$WER" != root ] || { echo "Bitte ohne sudo starten."; exit 1; }
ORDNER="$HOME/spielkiste"

echo "1/3 Programme holen (dauert ein paar Minuten) ..."
sudo apt-get update -qq
sudo apt-get install -y -qq python3-gpiozero python3-lgpio alsa-utils curl >/dev/null

echo "2/3 Spiele speichern ..."
mkdir -p "$ORDNER"
hole "$QUELLE" "$ORDNER/spielkiste.py"

echo "3/3 Automatischen Start einrichten ..."
# Regel erst pruefen, dann einsetzen: eine kaputte Datei wuerde sudo sperren.
REGEL=$(mktemp)
trap 'rm -f "$REGEL"' EXIT
echo "$WER ALL=(root) NOPASSWD: /usr/sbin/shutdown -h now" > "$REGEL"
sudo visudo -cq -f "$REGEL"
sudo install -m 440 -o root -g root "$REGEL" /etc/sudoers.d/spielkiste
rm -f "$REGEL"
sudo tee /etc/systemd/system/spielkiste.service >/dev/null <<ENDE
[Unit]
Description=Spielkiste
After=sound.target

[Service]
User=$WER
SupplementaryGroups=gpio audio
WorkingDirectory=$ORDNER
ExecStart=/usr/bin/python3 $ORDNER/spielkiste.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
ENDE
sudo systemctl daemon-reload
sudo systemctl enable --quiet spielkiste
sudo systemctl restart spielkiste
# Ein Fehler beim Start zeigt sich erst nach ein paar Sekunden (dann startet der Dienst immer wieder neu).
sleep 8
if ! systemctl is-active --quiet spielkiste || [ "$(systemctl show -p NRestarts --value spielkiste)" != 0 ]; then
  echo "Das Programm startet nicht richtig. Die letzten Meldungen:"
  sudo journalctl -u spielkiste -n 8 --no-pager
  exit 1
fi
echo "Fertig! Die Kiste spielt jetzt bei jedem Einschalten von selbst."
}

main
