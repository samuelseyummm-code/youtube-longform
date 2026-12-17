#!/bin/bash
# Führt der Nutzer selbst aus: legt den YouTube-Zugang und das Push-Thema als GitHub-Secrets ab.
# Die Werte werden nicht angezeigt.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import json, subprocess
d = 'produktion/app/daten/'
c = json.load(open(d + 'client_secret.json'))['installed']
werte = {'YT_CLIENT_ID': c['client_id'], 'YT_CLIENT_SECRET': c['client_secret'],
         'YT_REFRESH_TOKEN': json.load(open(d + 'token.json'))['refresh_token'],
         'NTFY_TOPIC': json.load(open(d + 'einstellungen.json')).get('ntfy')}
for name, wert in werte.items():
    if wert: subprocess.run(['gh', 'secret', 'set', name], input=wert, text=True, check=True)
PY
