# Automatische Produktion (Cloud, ohne Mac)

Anweisung für den geplanten Claude-Durchlauf in der Cloud (Claude Code „geplante Aufgabe“, Repo `samuelseyummm-code/youtube-longform`).
Der Durchlauf startet ohne Vorwissen. Er schreibt EIN Video bis zu geprüften Standbildern. Stimme und fertiges Video baut GitHub Actions.

## Wer macht was
| Teil | Wo | Ergebnis |
|---|---|---|
| Thema, Recherche, Hook, Skript, Loop-Prüfung, Szenen (`render.py`), Ton-Plan (`ton.py`), Titel, Beschreibung, Kapitel | Claude (dieser Durchlauf) | Ordner `produktion/<NN_name>/` im eigenen `claude/`-Zweig |
| Stimme (Gemini Algenib), Schnitt, Satzprüfung | GitHub Actions „Stimme“, startet beim Push von `audio/saetze.txt` | `audio/woerter.json`, `audio/stimme_pruefung.json` im selben Zweig |
| Ganzes Video rendern, Ton mischen, in die Studio-App legen, Push ans Handy, Ordner nach `main` | GitHub Actions „Video bauen“, startet beim Push von `produktion/<ordner>/BAUEN` | Video in der Studio-App (Status „Zur Prüfung“) |
| Hochladen zu YouTube | **nur der Nutzer**, per Freigabe in der Studio-App | – |

## Grenzen (gelten immer)
- **Nie zu YouTube hochladen**, nie den Workflow „YouTube-Upload“ starten.
- Nur im eigenen `claude/`-Zweig arbeiten. Nicht nach `main` pushen (das macht der Bau-Workflow).
- Nie ein Thema mit Status `vorschlag` produzieren.
- Keine Schlüssel ausgeben, keine Konten anlegen, nichts in `produktion/app/daten/` anfassen.
- Musik nur aus `produktion/sounds/LIZENZEN.md` (Pixabay, privat im Release „musik“). Vor der Nutzung die Pixabay-Seiten der verwendeten Titel öffnen und prüfen: kein „Content ID Registered“, keine KI-Kennzeichnung. Ist ein Titel betroffen, nicht verwenden und im Bericht nennen. Ist Pixabay aus der Cloud nicht erreichbar, das im Bericht und in `skript.md` vermerken („Musik-Lizenz vor Freigabe prüfen“).

## Ablauf eines Durchlaufs
1. `CLAUDE.md` ganz lesen, dazu `STIL.md`, `produktion/kit/ANLEITUNG.md`. Vorlage für alles ist `produktion/02_rom/` (`skript.md`, `render.py`, `ton.py`, `vorschaubild.py`, `video.json`).
2. Pakete: `pip install numpy pillow scipy` (für Standbilder reicht das, torch wird hier nicht gebraucht).
3. **Lage bestimmen** mit `git fetch origin '+refs/heads/claude/*:refs/remotes/origin/claude/*' studio main`:
   - **Warteschlange:** Liegen im Zweig `studio` unter `videos/*/meta.json` schon 3 oder mehr Videos, die nicht `hochgeladen` sind? Dann nichts produzieren, nur kurz berichten.
   - **Angefangen:** Gibt es einen `claude/video-*`-Zweig, dessen Ordner noch nicht auf `main` liegt? Dann diesen Zweig auschecken und dort weitermachen (Schritt 5 oder 6).
   - **Neu:** sonst `python3 produktion/themen.py status`. Bei `nachschubNoetig: true` zuerst den nächsten Block als Vorschlag anlegen (Regeln in CLAUDE.md, Skill `yt-plan`). Danach `themen.py naechstes`. Gibt es kein freigegebenes Thema: berichten und enden.
4. **Neues Video:** Zweig `claude/video-<NN>-<name>` anlegen. `themen.py setze <nr> in_arbeit <NN_name>`. Recherche mit Quellen (Websuche), Hook-Varianten mit `.claude/skills/yt-script/hookscore.py`, Skript mit Loop-Struktur und Prüfvermerk in `skript.md`.
   - Ziel: 1.100–1.150 Wörter (ergibt ca. 7:30–8:00 min).
   - `audio/saetze.txt` (ein Satz pro Zeile, Zahlen als Ziffern) und `audio/kapitel.json` (`{"start": [Satznummern]}`) schreiben.
   - Committen und pushen. Damit startet „Stimme“ (ca. 10–15 min).
5. **Auf die Stimme warten:** alle 60 s `git pull`, bis `audio/woerter.json` da ist (höchstens 40 min, sonst berichten und enden; der nächste Durchlauf macht weiter). Fehlt `woerter.json` und läuft im Zweig kein Workflow „Stimme“ (`gh run list -b <zweig> -w Stimme`), die Stimme selbst starten: `gh workflow run stimme.yml --ref <zweig> -f id=<ordner>`. Ebenso „Video bauen“, wenn `BAUEN` gepusht ist, der Ordner aber nach einem Fehlschlag nicht auf `main` liegt: `gh workflow run video-bauen.yml --ref <zweig> -f id=<ordner>`. Startet GitHub Actions gar nicht (Abrechnung, Sperre), das im Bericht klar sagen. Danach `audio/stimme_pruefung.json` lesen. Stehen dort Sätze unter `nochAuffaellig`, im Bericht nennen.
6. **Szenen:** `render.py` nach Vorlage `02_rom` schreiben (Wortzeiten kommen aus `woerter.json`).
   - Standbilder prüfen: `python render.py --still <zeiten>`, dann `python produktion/kit/kontakt.py check/k1.jpg check/still_*.jpg`, und die Kontaktbögen ansehen. Mindestens eine Aufnahme pro Szene, dazu die textreichen Momente.
   - So lange korrigieren, bis kein Text abgeschnitten ist oder sich überlappt, nichts in den Untertitelbereich (y > 940) ragt, und jede Szene zum gesprochenen Satz passt.
   - `ton.py` nach Vorlage schreiben. **Soundeffekte aus der Sammlung** statt nur synthetischer Geräusche:
     - Sammlung holen: `gh release download sfx-cc0 -D /tmp/sfx && tar -xzf /tmp/sfx/sfx.tar.gz -C produktion/sounds` (über 1000 geprüfte CC0-Effekte; Liste mit Suchbegriffen in `produktion/sounds/sfx_katalog.json`, Begriffe in `produktion/sounds/sfx_sammeln.py`).
     - Im `ton.py` oben `S.VIDEO = '<ordner>'` setzen. Effekte mit `S.effekt(buf, zeit, 'horse gallop', anlass='horses', amp=.5)` legen. `anlass` ist ein Wort aus dem Satz, der in diesem Moment gesprochen wird (nur bei Übergängen `'-'`). Am Ende von `geraeusche()` `S.effekte_speichern(HERE)` aufrufen.
     - Gezielt einsetzen: pro Kapitel 3 bis 6 Effekte, die zur Handlung passen (Ort, Wetter, Tiere, Waffen, Menge, Werkzeuge), mindestens 12 verschiedene pro Video. Keine drastischen Geräusche (Schreie, Verletzungen).
     - Braucht `ffmpeg` (falls es fehlt: `apt-get install -y ffmpeg`).
     - Testen ohne Musikdateien: `python -c "import sys; sys.argv=['x']; sys.path.insert(0,'produktion/<ordner>'); import ton, numpy as np; ton.geraeusche(np.zeros((int((ton.DUR+2)*48000), 2))); print('ok')"`.
     - Prüfen: `python produktion/sounds/sfx_pruefen.py produktion/<ordner>`. Jeder FEHLER wird behoben (falscher Anlass, Effekt öfter als zweimal). HINWEISE möglichst auch. `audio/effekte.json` mit committen. „Video bauen“ bricht bei FEHLERN ab.
   - `vorschaubild.py` (3 Wörter, nicht aus dem Titel) und das Bild selbst prüfen.
   - Titel (10 Varianten, `.claude/skills/yt-package/title.py`), Beschreibung mit Quellen und Musik-Nachweis, Tags, Kapitel aus den echten Zeiten (mindestens 10 s Abstand). `untertitel_en.srt`.
   - `video.json` wie in `02_rom`: `themaNr`, `status: "entwurf"`, `termin: null`, `fuerKinder: false`.
7. **Bauen auslösen:** leere Datei `produktion/<ordner>/BAUEN` anlegen. Committen (ohne `check/`, `ebenen/`, `frames/`) und pushen. „Video bauen“ braucht ca. 1 h und schickt danach die Push-Nachricht.
8. **Bericht** in 3–5 Sätzen: Thema, erwartete Länge, was geprüft ist, was auffällig war.

## Wenn etwas schiefgeht
Nichts halb Fertiges bauen lassen. Den Stand im Zweig committen, das Problem in `produktion/<ordner>/OFFEN.md` notieren und im Bericht nennen. Der nächste Durchlauf macht dort weiter.
