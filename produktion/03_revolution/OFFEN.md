# Offen: Video 3 (Stand 21.12.2026, automatischer Durchlauf)

## Blockiert: GitHub Actions startet nicht
- Der Workflow „Stimme“ (Lauf 50898532716, Push von `audio/saetze.txt` am 21.12. 21:03 UTC) wurde nicht gestartet.
  Meldung von GitHub: „The job was not started because recent account payments have failed or your spending limit needs to be increased.“
- **Nutzer:** bei GitHub unter Settings → Billing & plans die Zahlung bzw. das Ausgabenlimit für Actions klären.

## Nächster Durchlauf
1. Prüfen, ob Actions wieder läuft. Fehlt `audio/woerter.json`, den Workflow „Stimme“ per Hand starten:
   `gh api -X POST repos/samuelseyummm-code/youtube-longform/actions/workflows/stimme.yml/dispatches -f ref=claude/video-03-revolution -f inputs[id]=03_revolution`
2. Danach wie in `produktion/AUTOMATIK.md` ab Schritt 5 weiter (warten auf `woerter.json`, dann `render.py`, `ton.py`, Vorschaubild, Titel, Beschreibung, Kapitel, BAUEN).

## Sonst noch
- Wikipedia war aus der Cloud nicht abrufbar; Fakten per Websuche geprüft (siehe `skript.md`). Vor der Freigabe Stichprobe gegenlesen.
- Musik-Lizenz (Pixabay) vor Freigabe prüfen; noch nicht geprüft, weil das Video noch nicht vertont ist.
