# Stand (16.12.2026)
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

## Video 1 „How Did They Build the Great Pyramid?“ (16.12.2026, Ordner `produktion/01_pyramide/`)
- Ganzer Ablauf durchlaufen: Recherche, Hook (8 Varianten, beste Formel „The Question“), Skript mit Loop-Prüfung (`skript.md`), Stimme Algenib, Bild, Ton, Titel/Vorschaubild, Beschreibung mit Quellen, 8 Kapitel, englische Untertitel (`untertitel_en.srt`).
- `video.mp4`: **6:51 min** (nicht ca. 8 min: Algenib spricht 969 Wörter schneller, trotz Tempo 0.93). Für die nächsten Videos ca. 1.150 Wörter einplanen.
- In der Studio-App mit Status „Zur Prüfung“. Themenplan: Video 1 `fertig`. Nicht hochgeladen.
- Neuer Baukasten `produktion/kit/` (Anleitung `kit/ANLEITUNG.md`): Stimme schneiden/Wortzeiten, Bild-Bauteile, Ägypten-Karte, Ton (Musikbetten, synthetisierte Geräusche, Mischung 17 dB unter Stimme, -14 LUFS). Rendern dauert ca. 1 h.
- Gemini heute 2 Anfragen (ganzes Skript + Satz 62 neu).

## Video 1 hochgeladen (vom Nutzer über die App)
- YouTube-ID gDiO8JIdZ8Q, öffentlich ab 18.12. 16:00.

## Video 2 „How Did Rome Rule the World?“ (21.12.2026, Ordner `produktion/02_rom/`)
- Ganzer Ablauf: Recherche, Hook (beste Variante 57 Punkte, „You could walk from Britain to Syria…“), Skript mit 7 Kapiteln und Loop-Prüfung, Stimme Algenib (1.123 Wörter, **7:53 min**), Bild, Ton, Titel, Vorschaubild „HUTS TO EMPIRE“, Beschreibung mit Quellen, 8 Kapitelmarken, `untertitel_en.srt`.
- Gemini am 21.12.: 1 Anfrage (ganzes Skript).
- Neu im Baukasten: `kit/mittelmeer.py` (Mittelmeer-/Europakarte mit Reichsgrenzen 270 v. Chr. bis 395, Routen). `kit/stimme.py` spricht jetzt auch dreistellige Jahreszahlen richtig.
- Ton: Musik 17,4 dB unter der Stimme.
- `video.mp4` 7:53 min, Endbilder geprüft. In der Studio-App (Mac) mit Status „Zur Prüfung“, Themenplan: Video 2 `fertig`. Nicht hochgeladen.

## Automatische Produktion in der Cloud (21.12.2026, eingerichtet, erster Lauf 22.12. 1:00)
- Wunsch des Nutzers: Videos entstehen ohne Chat und ohne Mac. Hochladen bleibt manuell (Freigabe in der App).
- Geplante Cloud-Aufgabe „Schwarze Epochen: nächstes Video automatisch erstellen“, täglich 1:00 (Europe/Berlin), Opus 5.5 (Nutzer wollte Haiku + Opus-Berater; /advisor ist abgekündigt zum 5.1.2027 und für Cloud-Aufgaben nicht vorgesehen). https://claude.ai/code/routines/trig_01Fgw91H9mTxrJ4UWNUSrYHv
- Ablauf in `produktion/AUTOMATIK.md`: Claude schreibt Skript und Szenen im `claude/`-Zweig → Workflow „Stimme“ (Gemini, Satzprüfung per Spracherkennung, bis 3 Sätze neu) → Claude prüft Standbilder, legt `BAUEN` an → Workflow „Video bauen“ (Studio-Zweig, Quellen nach main, Push). Höchstens 3 Videos auf Vorrat.
- PR #2 (cloud-bau → main) zusammengeführt.
- Offen: Cloud-App als Webseite veröffentlichen (Cloudflare, Nutzer meldet sich an); Themen-Freigabe in der Cloud-App fehlt (Plan 1 reicht bis Video 12); erster echter Lauf ungetestet, Protokoll am 22.12. prüfen; Konnektoren (Gmail, Drive …) hängen an der Aufgabe, Entfernen vorgeschlagen.

## YouTube-Verbindung ohne Wochen-Ablauf (16.12.2026)
- Neuer OAuth-Client „Studio-App Schwarze Epochen“ im Google-Projekt „My Project 14225“ (gleiches Projekt wie social-autopilot, Status „In Produktion“). Client in der Studio-App, alter Client gesichert als `app/daten/client_secret_alt_schwarze-epochen-studio.json`. social-autopilot unverändert.
- 16.12.: Nutzer hat neu verbunden, App zeigt Kanal „Schwarze Epochen“. Feste 7-Tage-Grenze in der App entfernt (`TESTMODUS_TAGE = None`); Push kommt nur noch, wenn Google den Zugang wirklich entzieht. Ältere Hinweise auf „gültig bis 23.12.“ sind überholt.

## Cloud-Version der Studio-App (17.12.2026, gebaut, noch NICHT in Betrieb)
- `cloud/web/` (Webseite, `?demo` = Beispieldaten), `cloud/upload.py` + `.github/workflows/youtube-upload.yml` (Upload in GitHub Actions, nur per Freigabe-Knopf), `cloud/hochladen_in_cloud.py <ordner>` (Video vom Mac in die Cloud), `cloud/secrets_setzen.sh` (führt der Nutzer aus).
- Getestet: Sperren vor dem Upload, Webseite mit Beispieldaten in Handygröße. Nicht getestet: echter GitHub-Ablauf.
- Offen: commit/push und PR #1 mergen (Workflow muss auf main liegen), Webseite veröffentlichen (Cloudflare Pages), Secrets setzen, Schlüssel am Handy, Pyramiden-Video in die Cloud.
- Videoplan-Freigabe und Wochenplan sind in der Cloud-App noch nicht enthalten.

## Von `main` übernommen (notiert am 16.12., vor Video 1 und Cloud-Version)
**Noch zu klären:** Der Plan „ab 23.12. Vollautomatik ohne Freigabe“ widerspricht der Regel in CLAUDE.md (Upload nur nach Freigabe des Nutzers). Bis der Nutzer das ausdrücklich ändert, gilt die Freigabe.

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

### Stand 17.12. abends
- Video 1 ist auf YouTube (ID `gDiO8JIdZ8Q`), privat, geplant Fr 18.12. 16:00. Nach dem Termin prüfen, ob es wirklich öffentlich ist (API-Audit).
- Cloud-App online: https://schwarze-epochen-studio.pages.dev (Cloudflare Pages). PR #1 gemergt, Workflow auf main, Secrets gesetzt. Noch kein Video in der Cloud, Ablauf dort nie echt durchlaufen.
- Erstes Video für die Cloud: Video 2 (`python3 cloud/hochladen_in_cloud.py <ordner>`).
- Offen: Handy-Schlüssel einrichten; „Vollautomatik ohne Freigabe“ mit dem Nutzer klären.

## Nachtrag 21.12. abends: Cloud komplett
- Repo `youtube-longform` ist **öffentlich** (Wunsch des Nutzers, wegen freier GitHub-Minuten; vorher Historie auf Geheimnisse geprüft: keine). Pixabay-Musik nur noch verschlüsselt (Release `musik-verschluesselt`, Secret `MUSIK_SCHLUESSEL`); unverschlüsseltes Release gelöscht.
- Hinweis: Videos liegen vor der Freigabe öffentlich abrufbar in Releases und im Zweig `studio`.
- Cloud-App https://schwarze-epochen-studio.pages.dev hat jetzt den Reiter „Themen“ (Vorschläge freigeben/ablehnen, schreibt `themenplan.json` auf main). Der Themenplan auf **main ist maßgeblich**; die Mac-App ist nicht mehr nötig.
- Video 2 liegt in der Cloud-App (Status „Zur Prüfung“). Video 3: Stimme in der Cloud erzeugt (7:35, 0 auffällige Sätze), zweiter Cloud-Durchlauf baut die Szenen.
- Netzwerk der Cloud-Umgebung: `*.wikipedia.org`, `pixabay.com` erlaubt (Nutzer).

## Automatischer Durchlauf 27.12.2026: Video 8 „Moses and the Exodus: Did It Really Happen?“ (Zweig `claude/video-08-mose`)
- Warteschlange vorher: 2 Videos nicht hochgeladen (06_pest, 07_konstantinopel), also produziert.
- Themen-Nachschub: Plan 2 (Nr. 13–24) als **Vorschlag** angelegt (Bibel bei 16, 20, 24), Übersicht in `produktion/plan_4_wochen.md`. Wartet auf Freigabe in der App; erscheint dort, sobald „Video bauen“ den Themenplan nach main zusammenführt.
- Video 8: Skript (1.180 Wörter, 7 Kapitel, Loop-Prüfung, Faktentabelle), Stimme 7:22 min ohne auffällige Sätze, Szenen (166 Standbilder geprüft), 54 Effekte ohne Fehler, Vorschaubild „LEGEND OR HISTORY?“, Beschreibung mit Quellen, 8 Kapitelmarken. Musik-Lizenzen auf Pixabay geprüft (unverändert frei).
- `BAUEN` gepusht, „Video bauen“ legt es in die Studio-App.
