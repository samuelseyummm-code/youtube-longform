# Stand (14.12.2026)
- Kanal @SchwarzeEpochen angelegt: Name, Banner, Profilbild, Beschreibung.
- Skills installiert: yt-* und story-loop unter `.claude/skills/`.
- Videosprache jetzt **Englisch** (in CLAUDE.md festgehalten). Stimme: Gemini TTS **"Algenib"** (nach Hörprobe gewählt). Soundeffekte: selbst synthetisiert (vom Nutzer bestätigt).
- Videoplan: 1 Ägypten/Pyramiden, 2 Römisches Reich, 3 Französische Revolution, 4 David gegen Goliat (Vorschlag).
- Stil-Parameter in STIL.md, Stil und Farben am 14.12. vom Nutzer bestätigt.

## Testszene "Napoleon: The Retreat from Moscow" (14.12.2026, Branch `testszene-napoleon`)
- Ordner `produktion/napoleon_test/`: `skript.md` (story-loop und Faktenprüfung mit Quellen), `render.py` (Bild), `audio.py` (Musik, Geräusche, Mischung), `align.py` (Wortzeiten), `tts_platzhalter.swift`.
- Ergebnis: `produktion/napoleon_test/napoleon_testszene.mp4`, **60,4 s** mit Stimme Algenib, 1920x1080, 30 fps. Nicht hochgeladen.
- Wortzeiten jetzt mit whisperx-Alignment (`align_gemini.py`, Modell wav2vec2 einmalig geladen). Alte Platzhalterdaten in `audio/platzhalter_daniel/`.
- Stimmproben: `produktion/stimmproben/` (Google: Charon, Algenib, Orus, Iapetus; lokal: Qwen3-TTS).
- 8 Szenen: brennendes Moskau, 5 Wochen Warten, Abmarsch 19.10., Schneesturm, Einfrieren "November", leere Kolonne, Minard-Karte, Beresina.
- Untertitel wortgenau, 2-4 Wörter, aktives Wort in Ocker. Standbilder geprüft (Übergänge, Text nie über Text).
- Pegel neu (Nutzer: Stimme kaum verständlich): Stimme verdichtet und -16 dB RMS, Musik unter Stimme -29 dB (13 dB Abstand), Gesamt -14 LUFS. Regeln in STIL.md angepasst.
- Musik und Geräusche selbst synthetisiert, vom Nutzer nach Neumischung als passend bestätigt. Schrift DejaVu (freie Lizenz, `stil/fonts/`).

## Offen
- **Upload-Plan:** 3 Videos pro Woche à ca. 8 min (Mo/Mi/Fr 16:00).
- **Studio-App gebaut** (`produktion/app/`, Start: `Studio starten.command`, Anleitung: `produktion/app/ANLEITUNG.md`): Videoliste, Prüfen und Freigeben am Handy, Wochenplan, Upload per YouTube Data API (privat und mit Termin), Push über ntfy, Passwort für Handy-Zugriff im WLAN. Getestet: Oberfläche (Handy-Größe), Login und Sicherheit, Video-Streaming. **Nicht getestet:** echter YouTube-Upload und ntfy-Versand (Zugangsdaten fehlen noch).
- Nutzer muss einrichten: Google-Cloud-Projekt und OAuth-Client (YouTube), ntfy-App, Passwort. Danach Google-Audit beantragen, sonst bleiben API-Uploads privat.
- Napoleon-Testszene ist als erstes Video in der App (Status „Zur Prüfung“).
- **14.12.:** Fester Ablauf pro Video mit Skills (yt-plan, yt-script, story-loop, yt-package, yt-seo, yt-chapters) und Loop-Struktur für 8-Minuten-Videos in CLAUDE.md festgeschrieben. Kanalprofil `.claude/youtube/voice.md` ausgefüllt.
- Offen: Napoleon-Testszene hat nur eine Schleife (laut Skill 2–3 pro Minute nötig); Titel, Beschreibung und Tags noch ohne yt-package/yt-seo.
- Auf GitHub: Branch testszene-napoleon, PR #1 nach main (offen).
- **16.12.: YouTube verbunden** (Google-Cloud-Projekt `schwarze-epochen-studio`, OAuth-Client „Studio-App Mac“, Testnutzer eingetragen). App zeigt „Verbunden mit Schwarze Epochen“. Status bleibt „Testing“ (Entscheidung Nutzer 16.12.): Verbindung gilt 7 Tage, die App erinnert einen Tag vorher per Push und Hinweis, Nutzer verbindet am Mac neu. Aktuelle Verbindung gültig bis 23.12. 19:31. „In Produktion“ erst zusammen mit dem Google-Audit (braucht öffentliche Startseite und Datenschutzerklärung). Noch kein Probe-Upload.
- Nutzer-Feedback zu Stimme Algenib im ganzen Video einholen.
- Länge 60 s statt ca. 45 s (Algenib spricht ruhig). Optional: Tempo +8 % oder Skript kürzen.
- Gemini-Kontingent gratis knapp (3.8-Modell: 10/Tag; dort wurde die Stilanweisung mitgesprochen, deshalb 2.5 nutzen). Für die Langvideos Abrechnung in AI Studio aktivieren.
- Danach: Skript für Video 1. Noch offen: Code für Langvideos (Schnitt, Upload).
- **16.12.: Push eingerichtet** (ntfy, Thema in `produktion/app/daten/einstellungen.json`). Test-Nachricht von ntfy.sh angenommen; Empfang auf dem Handy vom Nutzer zu bestätigen. Handy-Zugriff (Passwort) noch nicht eingerichtet.
- **16.12.: Musik von Pixabay** (5 Titel, je 11–20 min, ohne Content ID, nicht KI) nach Hörprobe vom Nutzer freigegeben. Dateien in `produktion/sounds/pixabay/` (nicht in Git), Liste und Zuordnung in `produktion/sounds/LIZENZEN.md`.
- **16.12.: 4-Wochen-Plan** (12 Videos) als Entwurf in `produktion/plan_4_wochen.md`; Video 1–4 vom Nutzer vorgegeben (Ägypten, Rom, Franz. Revolution, David gegen Goliat), 5–12 Vorschläge. Wartet auf Freigabe.
- „Für Kinder gemacht?“: Tendenz des Nutzers **Nein** (Klasse 5–13, Fokus Ältere). Endgültig entscheidet er beim ersten Upload.
- Hinweis Nutzer: Repo `social-autopilot` (Kanal „Besser Jeden Tag“) enthält fertigen Code für YouTube-Upload, ntfy und eine Cloud-App (GitHub Actions + Dashboard auf Cloudflare Pages). Nur ansehen und wiederverwenden, nichts daran ändern.
