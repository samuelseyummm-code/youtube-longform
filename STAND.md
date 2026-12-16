# Stand (14.12.2026)
- Kanal @SchwarzeEpochen angelegt: Name, Banner, Profilbild, Beschreibung.
- Skills installiert: yt-* und story-loop unter `.claude/skills/`.
- Stimme: Gemini TTS geplant (Stimme noch nicht gewählt).
- Videoplan: 1 Ägypten/Pyramiden, 2 Römisches Reich, 3 Französische Revolution, 4 David gegen Goliat (Vorschlag).
- Nächster Schritt: Testszene ca. 45 s zu Video 1 (noch nicht bestätigt), dann Skript.
- Noch offen: Code für Langvideos (Schnitt, Musik, Upload).
- Stil-Parameter in STIL.md festgelegt - Stil und Farben am 14.12. vom Nutzer bestätigt.

# ZIEL (Nutzer, 16.12.): komplett fertig bis 23.12., dann Vollautomatik
- Bis 23.12.: alles fertig gebaut. Der Nutzer schaut sich bis dahin alles selbst an (Testszene, erstes komplettes Video, Themenplan `plan.yaml`).
- Am 23.12. schaltet Claude die Automatik scharf (GitHub-Actions-Zeitplan, GitHub-Secrets, Upload).
- Ablauf danach ohne Handarbeit bis zum öffentlichen Upload, KEINE manuelle Freigabe (Wunsch des Nutzers).
- Ersatz für die Freigabe: automatische Faktenprüfung (Jahreszahlen, Namen, Quellenliste) und Qualitätsprüfung (Text überlappt nicht, Lautstärke, Länge). Bei Fehlschlag: nicht veröffentlichen, Push-Nachricht an den Nutzer.
- Pipeline: Thema aus plan.yaml, Skript, Stimme, Szenen im Stil von STIL.md, Musik/SFX, Untertitel, Prüfung, Upload, Push.
## Vom Nutzer nötig (nur Eingaben, keine Passwörter in den Chat)
- GEMINI_API_KEY und YouTube-OAuth für @SchwarzeEpochen als GitHub-Secrets.
- Entscheidungen: Kanalsprache, "Für Kinder gemacht?".
## Zu prüfen
- Ob Uploads öffentlich gehen, hängt vom YouTube-API-Audit des verwendeten Google-Cloud-Projekts ab. Nicht annehmen: früh mit einem Test-Upload prüfen. Bleibt es privat, Veröffentlichung zunächst per Hand oder Audit beantragen.
