# Studio-App – Anleitung

Die App läuft auf dem Mac. Dort liegen die Videos und die Zugangsdaten. Das Handy greift im gleichen WLAN darauf zu.
Hochgeladen wird **nur** nach deinem Klick auf „Freigeben & hochladen“, und auch dann erst einmal als **privat**.

## Starten
Doppelklick auf **`Studio starten.command`** im Projektordner. Es öffnet sich http://127.0.0.1:8765.
Solange das Terminal-Fenster offen ist, läuft die App, und der Mac geht nicht in den Ruhezustand.

## Einmal einrichten (am Mac, Reiter „Einstellungen“)
1. **YouTube verbinden:** Den Schritten in der App folgen (Google Cloud Console, YouTube Data API v3, OAuth-Client „Desktop-App“, JSON-Datei auswählen, „Mit YouTube verbinden“).
2. **Benachrichtigungen:** „Benachrichtigungen einrichten“ antippen, die App **ntfy** aufs Handy laden, das angezeigte Thema abonnieren, „Test senden“.
3. **Handy-Zugriff:** Passwort festlegen (mind. 8 Zeichen), App neu starten (Fenster schließen, Doppelklick). Dann am Handy die angezeigte Adresse öffnen (z. B. `http://192.168.x.x:8765`), anmelden, in Safari „Teilen“ und dann „Zum Home-Bildschirm“.

## Ablauf pro Video
1. Claude produziert das Video und legt es mit Status **„Zur Prüfung“** an. Du bekommst eine Push-Nachricht.
2. Antippen öffnet das Video. Dort anschauen, Titel, Beschreibung und Tags prüfen, Termin wählen, „Für Kinder“ beantworten.
3. Prüfliste abhaken, dann **„Freigeben & hochladen“**. Die App lädt das Video privat hoch und setzt den Termin. Nach dem Upload kommt eine Push-Nachricht.

## Wichtig
- **Wöchentlich neu verbinden:** Die Google-App ist im Testmodus, deshalb gilt die YouTube-Verbindung nur 7 Tage. Einen Tag vorher kommt eine Push-Nachricht (und ein Hinweis in der App). Dann am Mac: Einstellungen → „Neu verbinden“ → Konto wählen → „Continue“ → erlauben. Dauert ca. 30 Sekunden. Abgelöst wird das erst mit „In Produktion“ (braucht öffentliche Startseite und Datenschutzerklärung).
- **Privat-Sperre:** Solange Google dein API-Projekt nicht geprüft hat („Audit“), lässt YouTube per API hochgeladene Videos privat. Bis dahin in YouTube Studio auf „Planen“ stellen.
- Die Ordner `produktion/app/daten/` (Zugangsdaten) und `.env` kommen nie in Git.
- Von unterwegs (außerhalb des WLANs) geht es nur mit einem VPN wie Tailscale. Das kann später ergänzt werden.

## Für Claude: neues Video anmelden
Im Videoordner `produktion/<name>/video.json` anlegen (Vorlage: `produktion/napoleon_test/video.json`), Felder `titel`, `beschreibung`,
`tags`, `datei`, `vorschaubild`, `status: "pruefen"`. Die App meldet es innerhalb einer Minute per Push.
