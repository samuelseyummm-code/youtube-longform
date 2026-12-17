# Baukasten für Langvideos (ca. 7–8 min)

Python aus `~/Developer/whisperx-venv/bin/python` (numpy, PIL, scipy, torch). Erstmals benutzt für Video 1 (`produktion/01_pyramide/`); dieser Ordner dient als Vorlage.

## Ablauf pro Video
1. **Text:** `audio/saetze.txt`, ein Satz pro Zeile, fertig geprüft (Loop-Struktur, Fakten).
2. **Stimme:** ganzes Skript in EINER Anfrage:
   `python3 -c "import gemini_tts as G; G.tts(open('…/audio/saetze.txt').read(), 'Algenib', '…/audio/stimme_roh.wav', 'gemini-2.5-flash-preview-tts')"` (im Ordner `produktion/`).
   Danach prüfen, ob alles gesprochen wurde (grobe Abschrift mit wav2vec2, siehe Video 1). Ein falsch gesprochener Satz wird einzeln neu erzeugt: `audio/patch_<satznr>.wav`.
3. **Kapitel:** `audio/kapitel.json` mit `{"start": [Satznummern]}` legt längere Pausen vor Kapitelanfänge.
4. **Wortzeiten und fertige Stimme:** `kit/stimme.py <ordner> --tempo 0.93` erzeugt `audio/stimme.wav` und `audio/woerter.json`. Der Wert 0.93 verlangsamt Algenib leicht; Algenib spricht lange Texte schnell, etwa 175 Wörter pro Minute.
5. **Bild:** `render.py` im Videoordner. Szenenfunktionen `s_…(t, lt, D)`, Liste `K.SZENEN`.
   - Standbilder prüfen: `render.py --still 12,45,…`, dann `kit/kontakt.py check/k.jpg check/still_*.jpg` für einen Kontaktbogen.
   - Ganz rendern: `render.py --jobs 9`. Das dauert etwa eine Stunde für 7 Minuten.
6. **Ton:** `ton.py` im Videoordner, mit Musik-Abschnitten und Geräuschen. Ergebnis: `audio/mix.wav`, -14 LUFS, Musik 17 dB unter der Stimme.
7. **Zusammenfügen:** `ffmpeg -i bild.mp4 -i audio/mix.wav -c:v copy -c:a aac -b:a 256k -shortest video.mp4`.

## Bauteile (`bild.py`)
- **Hintergrund und Kamera:** `sky`, `glowlayer`, `stars`, `ridge`, `palm`. Statische Ebenen malt `P` doppelt aufgelöst und speichert sie in `ebenen/`. `kamera()` und `place()` bewegen die Ebenen mit Parallax.
- **Figuren und Objekte:** `figur()` kennt die Posen steh, geh, zieh, hau, schreib, trag und zeig sowie den Kopf „nemes“. Dazu `zugmannschaft()` und `schlitten()`. `Dyn` zeichnet bewegte Formen geglättet.
- **Text-Bauteile:**
  - `headline` und `unterzeile`: oben in der Mitte
  - `etikett`: Quelle oder Ort, oben links
  - `kapitelkarte`
  - `zaehler`
  - `iconreihe` mit Icons, zum Beispiel meissel, keil, hammer, brot, krug, fleisch, ofen, speicher, haus, boot, rampe, stein, leute, kalender
  - `stempel`
  - Untertitel: wortgenau, das aktive Wort in Ocker
- **Übergänge:** fade, dunkel, iris, wipe, whip.

**Regel:** Überschrift, Etikett und Kapitelkarte nie gleichzeitig zeigen. Endzeiten immer als absolute Zeit angeben, zum Beispiel `1e9` für „bis Szenenende“, nie die Szenendauer `D`.

## Karten (`karte.py`)
Die Ägypten-Karte ist echt georeferenziert (Breite/Länge), aber vereinfacht. Der Hinweis „SIMPLIFIED MAP“ wird immer eingeblendet. Ansichten lassen sich mit `ansicht_zw()` weich ineinander überblenden. Routen und Flussläufe werden mit `teil()` schrittweise gezeichnet, Orte mit Puls.

## Ton (`ton.py`)
- **Musikbetten:** Rollen hook, spannung, antike, ruhig und traurig = die fünf freigegebenen Pixabay-Titel. Vor jeder Nutzung auf Pixabay neu prüfen.
- **Geräusche, alle synthetisiert:** wind, schritte, schleifen (Steinschlitten), meissel, wasser, ruder, papier, tropfen, murmeln, whoosh, ticks, stempel, ping, knarren, dumpf (Kapitel).
