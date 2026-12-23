# Video 4: David and Goliath – What Really Happened? (Englisch)

Thema 4 aus `produktion/themenplan.json` (Bibelgeschichte, Religion). Gesprochener Text Satz für Satz in `audio/saetze.txt` (97 Sätze, ca. 1.160 Wörter, erwartet ca. 8 min). Kapitelanfänge in `audio/kapitel.json`.
Erstellt im automatischen Durchlauf am 23.12.2026.

Grundsatz (CLAUDE.md, Bibel): Das Skript trennt durchgehend „The Bible says/tells“ von dem, was Archäologen und Historiker belegen.

## Hook (yt-script, hookscore.py)
| Hook | Score | Formel |
|---|---|---|
| **You are a shepherd boy with 5 stones, and for 40 days a giant has dared your whole army to fight him. If you lose, your people become slaves. Did this really happen?** (gewählt, im Skript auf 4 Sätze verteilt; „slaves“ ersetzt durch den Bibelwortlaut „servants“, 1 Sam 17,9) | 54 | You / The Question |
| You are standing in a valley 3,000 years ago. For 40 days, a giant has dared your army … | 48 | You |
| For 40 days, a giant dared your whole army to fight him … | 47 | The Question |
| For 40 days, a giant walked out every morning … | 45 | I Tried It |
| Why do archaeologists keep digging in a small valley in Israel … | 44 | The Question |

Alle Varianten in `hooks.txt` und `hooks2.txt`.

## Loop-Struktur
**Hauptfrage** (Satz 6, nach ca. 15 s): Hat dieser Kampf wirklich stattgefunden, und wer waren die Leute, von denen der Riese kam? **Einsatz** (Satz 0–3): du als Hirtenjunge, 40 Tage Herausforderung, Verlust (das eigene Volk wird dienstbar). Beantwortet in Satz 81–86 (Kampf) und 14–25 (Philister).

| Kapitel | Sätze | Einsatz / Frage | Falsche Fährte (fair) | Antwort und Re-Hook |
|---|---|---|---|---|
| Einstieg | 0–7 | Hirtenjunge gegen Riesen. Hauptfrage | – | RE: „start with the valley itself“ |
| 1 The Valley | 8–14 | Wer waren die Philister? | „just another local tribe“, Wort *philistine* (Hinweis: zwei Heere auf zwei Hügeln, Fremde) | Neuankömmlinge über das Meer. RE in 14 |
| 2 People from the Sea | 15–25 | Woher kamen sie? | – | Seevölker, Medinet Habu, 5 Städte, Keramik, DNA. RE: „Gath … home town of the giant“ |
| 3 The Giant | 26–39 | Wie groß war Goliat wirklich? | „almost 3 metres“ (Masoretischer Text, steht in den meisten Bibeln) | Älteste Abschriften: ca. 2 m, für damals trotzdem riesig. RE: „So who would face him?“ |
| 4 The Shepherd | 40–50 | Wer stellt sich ihm? | „a boy with a toy“ | David, Rüstung abgelegt, 5 Steine, Schleuder. RE: „was a sling really a toy?“ |
| 5 The Sling | 51–63 | War die Schleuder ein Spielzeug? | (Fährte aus Kap. 4 wird aufgelöst) | Echte Kriegswaffe; der Kampf laut Bibel. RE: „what have archaeologists actually found?“ |
| 6 The Evidence | 64–80 | Was fanden die Archäologen? | Funde (Gath, Scherbe, Festung, Tel-Dan-Stein) wirken wie ein Beweis: „does that prove the fight?“ | Nein: Elhanan in 2 Sam 21,19 |
| 7 The Answer | 81–94 | Hauptfrage beantwortet | | Welt der Geschichte echt, Zweikampf nur in der Bibel, weder beweisbar noch widerlegbar. Twist: Gath zerstört, Philister verschwinden, ihr Name lebt als „Palestine“ weiter |
| Abschluss | 95–96 | Nächstes Video (Napoleon, Nr. 5) | | Abo-Hinweis nur hier |

**Mini-Schleifen** (etwa alle 2 bis 3 Sätze): 2 („Nobody has stepped forward“), 5 („Everybody knows how it ends“ – aber), 11, 13 (Wort philistine – aber), 17–18 (Peleset = ?), 22–23 (DNA – „But within 200 years“), 29 („And his height?“), 32 („it may be“), 36–37, 40 („Not a soldier“), 44, 46, 50, 53–56, 58–60, 63, 69, 72 (wer baute sie?), 74 („by an enemy king“ → 91), 76–77, 84, 87 (Twist), 92 („But their name did not“).

**Prüfvermerk (story-loop, Audit 23.12.2026):**
- Jede Frage hat eine Antwort: Hauptfrage (6) → Philister 14–25, Kampf 81–84; „local tribe?“ (12) → 14; „his height?“ (29) → 30–37; „who would face him?“ (39) → 40–48; „sling a toy?“ (50) → 51–56; „what have archaeologists found?“ (63) → 64–75; „prove the fight?“ (76) → 77–80; „enemy king“ (74) → 91; Twist (87) → 88–94; „who built it?“ (72) → offen gelassen und so benannt („Experts still argue“), das ist eine ehrliche Antwort, keine vergessene Frage.
- Nie zwei Kapitelfragen gleichzeitig offen: Jede Kapitelfrage wird im letzten Satz des Kapitels gestellt und im nächsten sofort aufgegriffen.
- Kein toter Satz: Die Faktensätze in Kap. 2 und 6 hängen an der offenen Kapitelfrage.
- Falsche Fährten fair: 3 m steht wirklich in den meisten Bibelübersetzungen; „Spielzeug“ wird als Eindruck formuliert („It looks like“).
- Gewalt nur sachlich, keine Einzelheiten: „falls face down“, „takes the giant's own sword to finish the fight“ (kein Enthaupten genannt oder gezeigt).
- Bibel und Geschichte getrennt: „The Bible says/places/calls/tells“ bei allen Erzählinhalten (3, 8, 26, 38, 54, 57, 62, 86).

## Faktenprüfung
Geprüft per Websuche (Suchergebnisse mit Auszügen) und Bibeltext. Vor der Freigabe stichprobenartig gegenlesen.

| Satz | Aussage | Befund | Quelle |
|---|---|---|---|
| 1–3 | 40 Tage Herausforderung; Verlierer werden Diener | Bibeltext | 1 Samuel 17,8–10.16 |
| 4 | ca. 3.000 Jahre zurück | Bibel verortet David um 1000 v. Chr. | Britannica „David“ |
| 8–11 | Tal Ela, Heere auf zwei Hügeln, Tal dazwischen; Saul erster König | Bibeltext; Tal Ela liegt westlich/südwestlich von Bethlehem | 1 Samuel 17,1–3; Wikipedia „Valley of Elah“ |
| 13 | engl. *philistine* = kulturlos | belegt (Wörterbuch) | Merriam-Webster „philistine“ |
| 15–18 | Seevölker greifen Ägypten an, Jahr 8 Ramses III. (ca. 1177 v. Chr., Angaben 1180–1175), Reliefs in Medinet Habu, Peleset = Philister | belegt; Datierung schwankt, im Skript „Around“ | Wikipedia „Sea Peoples“, „Battle of the Delta“, „Ramesses III“ |
| 19 | Pentapolis: Gaza, Aschkelon, Aschdod, Ekron, Gat | belegt | Wikipedia „Philistines“; Josua 13,3 |
| 20 | Ägäisch geprägte bemalte Keramik, Schweinefleisch | belegt | Wikipedia „Philistines“; Biblical Archaeology Society |
| 21–23 | DNA-Studie 2019 (Science Advances, Feldman u. a.), Aschkelon, europäischer Anteil bei frühen Philistern, nach höchstens ca. 200 Jahren nicht mehr nachweisbar | belegt; kleine Stichprobe (10 Personen), „southern Europe“ als plausible Quelle laut Studie | PMC6609216; Harvard Gazette; National Geographic 07/2019 |
| 26–28 | Goliat aus Gat; Schuppenpanzer 5.000 Schekel (ca. 57 kg), Speerspitze 600 Schekel Eisen (ca. 7 kg), Schildträger | Bibeltext; Umrechnung mit ca. 11,4 g pro Schekel | 1 Samuel 17,4–7 |
| 30–31 | „6 Ellen und eine Spanne“ (Masoretischer Text) ≈ 2,9–3 m | belegt | Crossway „How Tall Was Goliath?“; Wikipedia „Goliath“ |
| 34–36 | Qumran-Rolle 4QSam(a) (1. Jh. v. Chr.), Septuaginta, Josephus: „4 Ellen und eine Spanne“ ≈ 2 m | belegt; welche Lesart ursprünglich ist, ist umstritten (im Skript „it may be“) | Notre Dame Magazine „A Shorter Goliath“; Crossway |
| 37 | Männer damals ca. 1,65 m | Schätzung aus Skelettfunden (ca. 1,60–1,70 m), im Skript „about“ | Wikipedia „Human height“ (historische Werte) |
| 38 | Saul und Soldaten hatten Angst | Bibeltext | 1 Samuel 17,11 |
| 41–44 | David jüngster von 8 Söhnen Isais, Bethlehem; Hirte; Proviant (Korn, Brot, Käse) | Bibeltext | 1 Samuel 17,12–20 |
| 45–48 | Sauls Rüstung und Schwert, abgelegt; 5 glatte Steine aus dem Bach; Schleuder | Bibeltext | 1 Samuel 17,38–40 |
| 54 | 700 Schleuderer aus Benjamin, treffen aufs Haar | Bibeltext (Richter 20,16) | Richter 20,16 |
| 55 | Assyrische Reliefs der Belagerung von Lachisch (701 v. Chr.) zeigen Schleuderer | belegt (British Museum, Palast Sanheribs in Ninive) | British Museum „Lachish reliefs“ |
| 56 | Schleuderstein ca. 100 km/h | Schätzung aus Versuchen (Korfmann: ca. 100 km/h; Richardson: ca. 30 m/s) | slinging.org (Korfmann); Wikipedia „Sling (weapon)“ |
| 58–61 | Goliat verhöhnt David; Stein an die Stirn; fällt aufs Gesicht; Davids Schwerthieb; Philister fliehen | Bibeltext | 1 Samuel 17,42–52 |
| 64–66 | Tell es-Safi = Gat, Grabung seit 1996 (Aren Maeir, Bar-Ilan); im 10./9. Jh. v. Chr. eine der größten Städte der Region | belegt | Wikipedia „Gath (city)“ |
| 67–69 | 2005: Scherbe mit Namen ALWT und WLT, 10./frühes 9. Jh. v. Chr., sprachlich mit „Goliat“ verwandt, nicht der biblische Goliat | belegt; Deutung umstritten (Cross) | Wikipedia „Tell es-Safi inscription“; phys.org 2005; BASOR 2008 |
| 70–72 | Khirbet Qeiyafa über dem Tal Ela, ca. 1000–975 v. Chr. (Radiokarbon), Zuordnung umstritten | belegt | Wikipedia „Khirbet Qeiyafa“; Radiocarbon 2012/2015 |
| 73–75 | Tel-Dan-Stele 1993 gefunden, „Haus Davids“, 9. Jh. v. Chr., von einem aramäischen König | belegt; allgemein als echt anerkannt | Wikipedia „Tel Dan stele“; Biblical Archaeology Society |
| 78–79 | 2 Sam 21,19: Elhanan aus Bethlehem tötet Goliat aus Gat; 1 Chr 20,5: Elhanan tötet Lachmi, Goliats Bruder | Bibeltext | 2 Samuel 21,19; 1 Chronik 20,5 |
| 86 | „the battle is the Lord's“ | Bibeltext | 1 Samuel 17,47 |
| 88–90 | Gat um 830 v. Chr. von Hasaël von Aram zerstört, Belagerungsgraben gefunden | belegt (2 Kön 12,18 bzw. 12,17; Grabung Maeir) | Wikipedia „Gath (city)“ |
| 91 | Hasaël gilt vielen als Urheber der Tel-Dan-Stele | verbreitete Zuschreibung, im Skript „Many historians think“ | Wikipedia „Tel Dan stele“ |
| 92 | Babylonier zerstören die letzten Philisterstädte (Aschkelon 604 v. Chr.), Philister verschwinden | belegt | Wikipedia „Philistines“ |
| 93–94 | Herodot nennt die Gegend „Palaistinē“; daher „Palestine“ | belegt | Wikipedia „Palestine (region)“, „Name of Palestine“ |
| 95 | Nächstes Video: Napoleons Rückzug (Thema 5) | Themenplan Nr. 5 | `themenplan.json` |

### Links
- https://en.wikipedia.org/wiki/Tell_es-Safi_inscription
- https://en.wikipedia.org/wiki/Khirbet_Qeiyafa
- https://en.wikipedia.org/wiki/Tel_Dan_stele
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6609216
- https://news.harvard.edu/gazette/story/newsplus/from-where-did-the-biblical-philistines-originate/
- https://magazine.nd.edu/news/16220
- https://www.crossway.org/articles/how-tall-was-goliath-a-textual-dilemma/
- https://phys.org/news8084.html
- https://slinging.org/44.html

## Musik
Pixabay-Titel laut `produktion/sounds/LIZENZEN.md`, Abschnitte in `ton.py`. Am 23.12.2026 alle fünf Seiten abgerufen (Web-Abruf aus der Cloud): weiterhin „Free for use under the Pixabay Content License“, kein „Content ID Registered“, keine KI-Kennzeichnung.

## Stimme und Bild (23.12.2026)
- Stimme (GitHub Actions „Stimme“, 1 Gemini-Anfrage): **7:07 min** (426,9 s), kürzer als geplant (Algenib spricht schnell). Satzprüfung: nichts auffällig (niedrigste Ähnlichkeit 0,86 bei Satz 21).
- Standbilder geprüft: je Satz eine Aufnahme (97) plus 31 textreiche Satzenden, in Kontaktbögen angesehen. Korrigiert: Speer des Goliat ragte in Überschriften (gekürzt bzw. weggelassen), DNA-Balken zeigte einen zu großen europäischen Anteil (jetzt „mostly local, some southern Europe“), Ägypten-Beschriftung zu tief, Schriftrollen-Text über Linien, „Told in different ways“ über den Rollen, Schleuder-Skizze unter der Kapitelkarte, Goliat fällt jetzt nach vorn (gedreht) statt als Block, Palaistine/Palestine nicht mehr übereinander.
- Effekte: 47 aus der CC0-Sammlung, 46 verschiedene, `sfx_pruefen.py` ohne Fehler und Hinweise.
- Vorschaubild „GIANT OR LEGEND?“ (nicht aus dem Titel), Titel „David and Goliath: What Really Happened?“ (title.py 98/100 mit Vorschaubild).
