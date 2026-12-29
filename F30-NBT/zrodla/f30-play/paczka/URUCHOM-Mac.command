#!/bin/sh
# F30 Play na Macu. Pierwsze uruchomienie pobiera paramiko, wiec wtedy potrzebny jest internet.
cd "$(dirname "$0")" || exit 1
D="$HOME/Library/Application Support/F30-Play"
if [ ! -x "$D/bin/python3" ] || ! "$D/bin/python3" -c 'import paramiko' 2>/dev/null; then
  echo "Przygotowuje program, okolo 1 minuty..."
  python3 -m venv "$D" && "$D/bin/python3" -m pip install -q "paramiko>=3.4,<4" || { echo "Nie udalo sie. Sprawdz internet."; read -r _; exit 1; }
fi
exec "$D/bin/python3" program/instalator.py
