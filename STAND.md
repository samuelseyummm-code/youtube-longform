# Stand (14.12.2026)
- Kanal @SchwarzeEpochen angelegt: Name, Banner, Profilbild, Beschreibung.
- Skills installiert: yt-* und story-loop unter `.claude/skills/`.
- Stimme: Gemini TTS geplant (Stimme noch nicht gewählt).
- Videoplan: 1 Ägypten/Pyramiden, 2 Römisches Reich, 3 Französische Revolution, 4 David gegen Goliat (Vorschlag).
- Nächster Schritt: Testszene ca. 45 s zu Video 1 (noch nicht bestätigt), dann Skript.
- Noch offen: Code für Langvideos (Schnitt, Musik, Upload).
- Stil-Parameter in STIL.md festgelegt - Stil und Farben am 14.12. vom Nutzer bestätigt.

# ZIEL: Vollautomatik bis 30.12.2026 (Nutzer, 16.12.)
Ein Video pro Woche entsteht ohne Handarbeit: Thema aus Plan, Skript, Stimme, Bild, Musik, Untertitel, Prüfung, privater Upload, Push-Nachricht, Freigabe per Knopfdruck.
## Bis 23.12. (Pipeline von Hand auslösbar)
- Testszene Napoleon fertig und vom Nutzer freigegeben.
- Ein Befehl erzeugt aus einem Thema ein komplettes MP4 (Skript, TTS, Szenen-Renderer im Stil von STIL.md, Musik/SFX, Untertitel, Standbild-Prüfung).
- Themenplan 12 Videos in `plan.yaml`.
## Bis 30.12. (Automatik)
- GitHub Actions: wöchentlich nächstes Thema aus `plan.yaml` rendern.
- YouTube-API-Upload (privat) für @SchwarzeEpochen, Push-Nachricht, Freigabe-Knopf (Code aus social-autopilot als Vorbild).
- Qualitätsprüfung automatisch: Text überlappt nicht, Lautstärke, Länge, Faktenliste mit Quellen.
## Vom Nutzer nötig
- GEMINI_API_KEY und YouTube-OAuth (Kanal @SchwarzeEpochen wählen) als GitHub-Secrets.
- Entscheidungen: Kanalsprache, "Für Kinder gemacht?".
- Hinweis: Uploads einer nicht geprüften YouTube-API-App bleiben privat, bis das API-Audit durch ist. Bis dahin Freigabe manuell in YouTube Studio.
