# Sounds und Musik – Quellen und Lizenzen

Quelle für Soundeffekte: **YouTube Audio Library** (YouTube Studio > Audio-Mediathek > Soundeffekte).
Nutzung erlaubt in eigenen YouTube-Videos, auch monetarisiert. Bei Titeln mit "Namensnennung erforderlich"
den angezeigten Text in die Videobeschreibung übernehmen.

Dateien ablegen in `produktion/sounds/youtube_audio_library/`, Dateinamen unverändert lassen.

| Datei | Kategorie / Suchbegriff | Verwendet in | Namensnennung nötig? |
|---|---|---|---|
| | | | |

## Pixabay – Musik (heruntergeladen 16.12.2026 nach `produktion/sounds/pixabay/`, nicht in Git)
Lizenz: Pixabay Content License (kostenlos, auch für monetarisierte YouTube-Videos, keine Namensnennung nötig).
Geprüft am 16.12.2026: alle ≥ 10 min, **nicht** „Content ID Registered“, **nicht** als KI-generiert markiert.
Vor jeder Nutzung erneut prüfen (Content-ID-Status kann sich ändern) und Seite als Nachweis sichern.

| Titel | Künstler | Länge | Stimmung laut Pixabay | Link |
|---|---|---|---|---|
| Mists in the Elven Lands | elias_weber | 13:47 | dunkel, geheimnisvoll, Spannung, episch | https://pixabay.com/music/main-title-mists-in-the-elven-lands-127808/ |
| Carls Valley | Andreas-Woll-Music | 11:23 | dark cinematic ambient, Spannungsaufbau, episch | https://pixabay.com/music/main-title-carls-valley-10414/ |
| Gothic melody 1 | Fayette35 | 14:54 | Orchester und Chor, geheimnisvoll | https://pixabay.com/music/modern-classical-gothic-melody-1-468822/ |
| The Ancient Forest | smccleery | 19:47 | Ambient, langsam, ruhig | https://pixabay.com/music/ambient-the-ancient-forest-314814/ |
| old story remains (ambient piano) | RibhavAgrawal | 16:40 | Ambient-Klavier, ruhig, nachdenklich | https://pixabay.com/music/ambient-old-story-remains-ambient-piano-230863/ |

Aussortiert wegen Content ID: Into The Darkness (Cello/Choir, Onetent), Bugbears be Approaching, Cinematic Epic Music (STAROSTIN),
Sad Cinematic Despair, Earth Science Documentary, Dark Hybrid Synth Score. Wegen KI-Kennzeichnung: Midnight Creaks in Empty Halls, Medieval Horizon.

Dateien (MP3, 256 kbit/s; Lautheit gemessen, vor dem Mischen angleichen):
- `andreas-woll-music-carls-valley-10414.mp3` – 11:23, -17.9 LUFS
- `elias_weber-mists-in-the-elven-lands-127808.mp3` – 13:47, -14.4 LUFS
- `fayette35-gothic-melody-1-468822.mp3` – 14:54, -13.9 LUFS
- `ribhavagrawal-old-story-remains-ambient-piano-230863.mp3` – 16:40, -22.0 LUFS
- `smccleery-the-ancient-forest-314814.mp3` – 19:47, -21.1 LUFS
**Vom Nutzer am 16.12.2026 nach Hörprobe freigegeben: alle fünf.** Zuordnung: Carls Valley = Einstieg/Hook, Mists in the Elven Lands = Spannung, Gothic melody 1 = Antike/Bibel, The Ancient Forest = ruhiger Teppich für Erklärteile, old story remains = traurige Momente/Schluss.
In der Videobeschreibung freiwillig nennen: „Music: <Titel> by <Künstler> (Pixabay)“.

### Nutzung
- Video 1 (Pyramide), 16.12.2026: alle fünf Titel vor der Nutzung erneut auf Pixabay geprüft: weiterhin „Free for use under the Pixabay Content License“, ohne Content ID, ohne KI-Kennzeichnung. Abschnitte und Zuordnung in `produktion/01_pyramide/ton.py`.

## Soundeffekte-Sammlung (ab 22.12.2026): Freesound, nur CC0
- Quelle: freesound.org über die offizielle API (Schlüssel `FREESOUND_API_KEY` in `.env`, vom Nutzer angelegt). Nur Lizenz **CC0 1.0** (gemeinfrei): Nutzung auch monetarisiert, keine Namensnennung, Weitergabe erlaubt.
- Werkzeuge: `sfx_sammeln.py` (Download, Vorschau-MP3 in hoher Qualität), `sfx_klangpruefung.py` (CLAP hört jede Datei an: passt sie zum Suchbegriff? Technik, drastische Inhalte), `sfx_pruefen.py` (pro Video: Effekt passt zum gesprochenen Satz, höchstens 2x, Abwechslung).
- Nachweis je Datei (Urheber, Link, Lizenz, Datum) in `sfx_katalog.json`. Dateien selbst nicht in Git, sondern im Release `sfx-cc0`.
- Restrisiko: Freesound-Nutzer laden selbst hoch. Gibt jemand fremde Aufnahmen als CC0 aus, kann es eine Content-ID-Meldung geben. Dann den Effekt im Katalog auf `pruefung: "raus"` setzen.
- Nicht verwendet: Sonniss GDC (Download nur per Browser), BBC Sound Effects (nur nicht kommerziell).
