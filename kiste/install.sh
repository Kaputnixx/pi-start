#!/bin/sh
# Installiert die Spielkiste und startet sie bei jedem Einschalten.
# Aufruf auf dem Pi:  curl -fsSL https://kaputnixx.github.io/pi-start/kiste/install.sh | sh
set -e
QUELLE="https://kaputnixx.github.io/pi-start/kiste/spielkiste.py"
WER=$(id -un)
[ "$WER" != root ] || { echo "Bitte ohne sudo starten."; exit 1; }
ORDNER="$HOME/spielkiste"

echo "1/3 Programme holen (dauert ein paar Minuten) ..."
sudo apt-get update -qq
sudo apt-get install -y -qq python3-gpiozero python3-lgpio alsa-utils curl >/dev/null

echo "2/3 Spiele speichern ..."
mkdir -p "$ORDNER"
curl -fsSL "$QUELLE" -o "$ORDNER/spielkiste.py"

echo "3/3 Automatischen Start einrichten ..."
echo "$WER ALL=(root) NOPASSWD: /usr/sbin/shutdown -h now" | sudo tee /etc/sudoers.d/spielkiste >/dev/null
sudo chmod 440 /etc/sudoers.d/spielkiste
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
echo "Fertig! Die Kiste spielt jetzt bei jedem Einschalten von selbst."
