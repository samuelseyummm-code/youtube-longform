#!/bin/bash
# Doppelklick startet die Studio-App. Mit gesetztem Passwort auch fürs Handy im WLAN.
cd "$(dirname "$0")"
if [ -f produktion/app/daten/einstellungen.json ] && grep -q '"pw"' produktion/app/daten/einstellungen.json; then
  export NETZ=1
fi
open "http://127.0.0.1:8765" >/dev/null 2>&1 &
caffeinate -i python3 produktion/app/server.py
