# Schwarze Epochen – Richtlinien

YouTube-Kanal @SchwarzeEpochen: Geschichte in langen Videos (keine Shorts).

## Sprache
- Videosprache ist **Englisch**: Stimme, Untertitel, Titel und Einblendungen (vom Nutzer festgelegt am 14.12.2026, ersetzt das frühere "auf Deutsch").
- Arbeitsdokumente (STAND.md, STIL.md, Notizen) bleiben auf Deutsch.
- Stimme: Gemini TTS **"Algenib"** (tief, warm, ruhig; vom Nutzer am 14.12.2026 nach Hörprobe gewählt statt "Charon").
  Modell `gemini-2.5-flash-preview-tts`, Schlüssel in `.env` (`GEMINI_API_KEY`, nie committen). Werkzeug: `produktion/gemini_tts.py`.
  Ganzes Skript in EINER Anfrage erzeugen (gleichmäßiger Klang, Gratis-Kontingent nur ca. 10 Anfragen/Tag pro Modell).
- Soundeffekte und Musik: **selbst synthetisiert** (`audio.py`, eigenes Werk, Lizenz geklärt). Vom Nutzer am 14.12.2026 als passend bestätigt; Ergänzend Musik von Pixabay (Liste und Prüfung in `produktion/sounds/LIZENZEN.md`): nur Titel ohne „Content ID Registered“ und ohne KI-Kennzeichnung, Status vor jeder Nutzung neu prüfen. YouTube Audio Library nur bei Bedarf ergänzen.

## Zielgruppe
- Hauptsächlich Schüler der 5. bis 13. Klasse.
- Verständliche Sprache, Fachbegriffe kurz erklären, sachlich richtig, altersgerecht (keine drastische Gewalt).

## Themenfolge
- Themenplan: `produktion/themenplan.json` (Werkzeug `produktion/themen.py`). Plan 1 (Video 1–12) vom Nutzer am 16.12.2026 freigegeben, Video 1–4 von ihm vorgegeben. Lesbare Fassung: `produktion/plan_4_wochen.md`.

## Themenplan automatisch nachfüllen (vom Nutzer am 16.12.2026 gewünscht)
Bei jedem Arbeitsstart zuerst `python3 produktion/themen.py status` ausführen.
- Produziert wird immer das nächste **freigegebene** Thema (`themen.py naechstes`). Danach den Status setzen: `in_arbeit` mit Videoordner, nach der Anmeldung in der App `fertig`.
- Zeigt `status` „nachschubNoetig: true“ (weniger als 6 freigegebene Themen offen, kein Vorschlag wartet): mit Skill `yt-plan` die nächsten 12 Themen als **Vorschlag** anlegen.
  - Nummern fortlaufend; Bibelgeschichte genau bei den Nummern aus `bibelNr` (jedes 4. Video).
  - Möglichst nah am Schulstoff Klasse 5–13. Epochen abwechseln. Kein Thema doppelt; auch abgelehnte nicht erneut vorschlagen.
  - Wünsche des Nutzers (Feld `wunsch` bei abgelehnten Themen) berücksichtigen.
  - Für jedes Thema eine Hauptfrage nach der Loop-Struktur. Alle Felder wie bei Plan 1 ausfüllen, dazu `status: "vorschlag"` und `plan: "Plan N (Datum)"`.
  - Die Studio-App meldet den Vorschlag per Push. Der Nutzer gibt in der App frei oder lehnt einzelne Themen ab.
- Für ein abgelehntes Thema mit derselben Nummer einen Ersatz vorschlagen.
- Nie ein Thema produzieren, das nur „vorschlag“ ist.
- Jedes 4. Video ist eine Bibelgeschichte (Video 4, 8, 12, ...).
- Die übrigen Videos: Geschichtsthemen, möglichst nah am Schulstoff.

## Fakten
- Aussagen mit Quellen prüfen, Unsicheres kennzeichnen.
- Bei Bibelgeschichten klar sagen, was die Bibel erzählt und was historisch belegt ist.

## Produktion
- Spannend erzählen nach der Loop-Struktur unten (Skill `story-loop`). Jede offene Frage wird beantwortet.
- Passende Musik ist immer Pflicht: Stimmung je Szene, leiser unter der Stimme.
- Soundeffekte gezielt und passend zur Handlung.
- Logische, weiche Bewegungen (Kamera, Karten, Übergänge).
- Einstieg mitten im Geschehen. Kein Abo-Hinweis in der Mitte, nur am Ende.
- Hochwertige Bauteile (Karten, Zeitstrahl, Einblendungen), die das Video abheben.
- Nichts Klatschiges: keine falsch platzierten oder überlappenden Texte. Vor dem Upload Standbilder prüfen.
- Nur Musik, Sounds und Bilder mit geklärter Lizenz; Quellen notieren.

## Ablauf pro Video (fest, vom Nutzer am 14.12.2026 beschlossen)
Kanalprofil für alle yt-Skills: `.claude/youtube/voice.md` im Projekt. Die Skills nennen `~/.claude/youtube/voice.md`, gemeint ist hier immer die Projektdatei.

| Schritt | Skill | Ergebnis im Videoordner `produktion/<name>/` |
|---|---|---|
| 1. Thema und Termin | `yt-plan` (Themenfolge oben beachten) | Eintrag in STAND.md |
| 2. Recherche | – | Faktentabelle mit Quellen in `skript.md` |
| 3. Hook | `yt-script` (Hook-Varianten mit Bewertung, beste wählen) | Hook in `skript.md` |
| 4. Skript | `yt-script` für den Aufbau, dann `story-loop` für die Schleifen | `skript.md` mit Beat-Markierung pro Satz |
| 5. Loop-Prüfung | `story-loop` (Audit) | Prüfvermerk in `skript.md` |
| 6. Stimme, Bild, Ton | `gemini_tts.py`, Baukasten `produktion/kit/` (`stimme.py`, `bild.py`, `karte.py`, `ton.py`), Videoskripte `render.py`, `ton.py` | `video.mp4`, Standbilder in `check/` |
| 7. Titel und Vorschaubild | `yt-package` | `video.json` (titel), `vorschaubild.jpg` |
| 8. Beschreibung und Tags | `yt-seo` (Quellen in die Beschreibung) | `video.json` (beschreibung, tags) |
| 9. Kapitel | `yt-chapters` (aus den echten Zeitmarken) | Kapitel am Anfang der Beschreibung |
| 10. Anmelden | – | `video.json` mit Status "pruefen" |

## Loop-Struktur für lange Videos (ca. 8 min)
Drei Ebenen, die ineinandergreifen:
1. **Hauptfrage:** in den ersten 15 Sekunden gestellt (Einsatz: Person, Verlust, Zeitdruck), erst im letzten Kapitel beantwortet.
2. **Kapitel-Schleife:** alle 60 bis 90 Sekunden ein Kapitel mit Einsatz, eigener Frage, fairer falscher Fährte und Antwort. Die Antwort öffnet im selben Satz die Frage des nächsten Kapitels (Re-Hook, keine Pause dazwischen).
3. **Mini-Schleifen:** alle 8 bis 12 Sekunden Sprechzeit ein kleiner offener Punkt (Zahl, Detail, "aber").

Regeln:
- Nie zwei Fragen derselben Ebene gleichzeitig offen.
- Erst der Einsatz, dann Zahlen und Fakten.
- Falsche Fährten sind fair: Der Hinweis wurde vorher gezeigt. Nichts erfinden, keine Dramatik, die es nicht gab.
- Jeder Beat hat ein konkretes Detail (Ort, Datum, Name, Zahl mit Quelle).

Prüfung pro Skript:
- Jeder Satz bekommt eine Markierung (STAKE, Q, FAKE, Antwort, RE).
- Es darf keine Stelle ohne offene Frage geben (kein toter Satz).
- Eine Liste aller gestellten Fragen mit dem Satz, der sie beantwortet.
- Nicht beantwortete Fragen werden gestrichen oder beantwortet, bevor gerendert wird.

## Veröffentlichen
- „Für Kinder gemacht?“ ist für alle Videos **Nein** (vom Nutzer am 17.12.2026 festgelegt). Die Apps fragen nicht mehr danach.
- Fertige Videos in der Studio-App anmelden (`produktion/<name>/video.json`, Status "pruefen"), siehe `produktion/app/ANLEITUNG.md`.
- Claude lädt nie selbst hoch. Hochgeladen wird nur über die Freigabe des Nutzers in der App.

## Codewort "Projekt ALPHA"
Schreibt der Nutzer "Projekt ALPHA", ist dieses Projekt gemeint (Kanal Schwarze Epochen). Dann:
1. Diese Datei ganz lesen und befolgen.
2. Stand in `STAND.md` und Stil in `STIL.md` lesen.
3. Kurz sagen, wo wir stehen, und den nächsten Schritt vorschlagen.
Am Ende jeder Arbeitssitzung `STAND.md` aktualisieren.

## Entscheidungen (Stand 16.12.2026)
Ältere Notiz von `main`. Wo sie den Abschnitten oben widerspricht (Stimme, Sprache, Themenplan), gelten die Abschnitte oben.
- Kanal: Schwarze Epochen (@SchwarzeEpochen) ist bereits angelegt mit Name, Banner, Profilbild, Beschreibung. Nicht neu anlegen.
- Stil und Farben: verbindlich, siehe `STIL.md` und `stil/referenz_napoleon.png` (vom Nutzer bestätigt).
- Stimme: männlich, tief, warm, ruhig (Gemini TTS, Vorschlag `Charon`). Nutzer wünscht eine ENGLISCHE Stimme.
- Offen, Nutzer entscheidet: Sprache des ganzen Kanals (Deutsch oder Englisch) und "Für Kinder gemacht?" bei YouTube.
- Themenplan: Nutzer hat noch keinen festgelegt. Gewünscht ist ein Vorschlag nach Schulstoff, jedes 4. Video Bibelgeschichte.
- Testszene: Napoleon, Rückzug aus Moskau 1812. Zuerst als Datei liefern, nichts hochladen, bis der Nutzer es sagt.
- Zum Hochladen und für Push-Nachrichten gibt es im Repo social-autopilot (anderes Projekt) fertigen Code. Dort nichts ändern, nur ansehen.
