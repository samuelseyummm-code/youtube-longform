# Video 10: Pompeii – The City Frozen in Time (Englisch)

Thema 10 aus `produktion/themenplan.json` (Pompeji 79 n. Chr., Kl. 6). Gesprochener Text Satz für Satz in `audio/saetze.txt` (105 Sätze, 1.520 Wörter; bewusst über 1.100–1.150, weil Algenib schnell spricht: Video 9 mit 1.379 Wörtern = 7:29). Kapitelanfänge in `audio/kapitel.json`.
Erstellt im automatischen Durchlauf am 30.12.2026.

Hauptfrage laut Themenplan: Warum flohen so viele nicht rechtzeitig, und woher wissen wir das heute?

## Hook (yt-script, hookscore.py)
| Hook | Score | Formel |
|---|---|---|
| You have maybe 18 hours to leave your city before it disappears. Nobody tells you. Would you go? | 74 | Contrarian Flip |
| A mountain explodes above your town. Stones fall from the sky for 18 hours. Do you run, or do you hide? | 56 | The Question |
| In 79 AD, the people of Pompeii had 18 hours to escape. Most did. About 1,100 did not. Why? | 49 | The Question |
| Pompeii was buried in 2 days. We still find its people today. How do we know how they died? | 47 | The Question |
| Why didn't the people of Pompeii run away from Vesuvius before it was too late? | 46 | The Question |
| Pompeii, around midday, in the year 79. A mountain above the city splits open. … (lang) | 39 | The Question |

Gewählt: die Siegervariante (74), eingebettet in eine kurze Ortsangabe mitten im Geschehen (Satz 0–4): Ort/Zeit, Wolke, Bimsstein-„Hagel“, „18 hours … nobody tells you“, „Would you run, or would you stay?“ (ca. 0:15). Hauptfrage ausformuliert in Satz 6. Alle Varianten in `hooks.txt`.

## Loop-Struktur
**Hauptfrage** (Satz 4/6, Einsatz vorher: du, deine Stadt, 18 Stunden, niemand warnt; ca. 1.150 Tote): Warum blieben so viele, und woher wissen wir das? Beantwortet in Satz 93–99 (warum) und 77–92 (woher).

| Kapitel | Sätze | Einsatz / Frage | Falsche Fährte (fair) | Antwort und Re-Hook |
|---|---|---|---|---|
| Einstieg | 0–7 | Mittag 79, Wolke, Steine, 18 Stunden, Hauptfrage | – | RE 7: „the mountain that nobody feared“ |
| 1 The Mountain Nobody Feared | 8–18 | Wussten sie nicht, dass es ein Vulkan ist? | „Surely the Romans knew … Etna“ (13–14) | Kein Ausbruch seit Menschengedenken, Strabo „long dead“, Plinius nennt ihn nicht Vulkan (15–17). RE 18: Warnung 17 Jahre vorher |
| 2 The Warning | 19–26 | War das Erdbeben die übersehene Warnung? | „the warning that people ignored?“ (22) | Erdbeben galten nicht als Vorzeichen, waren alltäglich (23–25). RE 26–27: „until the mountain opened“, Zeuge auf der anderen Seite |
| 3 The Cloud | 27–36 | Was sah der Zeuge, was tut der Onkel? | Neugier des Forschers (33) | Hilferuf Rectinas → Rettung (34–36). RE 37: Steine fallen schon auf Pompeji |
| 4 Stones From the Sky | 37–51 | Fliehen oder bleiben? | „Waiting can seem like the smarter choice“ (43–45) | „But it did not pass“: 3 m Bims, Dächer stürzen (46–49), die meisten fliehen (50). RE 51: „most dangerous part had not even begun“ |
| 5 Fortune Favours the Bold | 52–61 | Schafft Plinius die Rettung? | „Fortune favours the bold“, er schläft ruhig (55–57) | Rettung unmöglich, Meer zu wild, gefangen; Herculaneum wartet (58–61). RE 62: „something nobody could outrun“ |
| 6 The Surge | 62–76 | Was kam den Berg herab? | Bims als Hauptgefahr (Kap. 4) | Glutwolke, Hitze; 6 von 10 Opfern; Plinius stirbt; Stadt begraben (63–76). RE 77: „how do we know all of this?“ |
| 7 How We Know | 77–92 | Woher wissen wir das? | Geschichten der Abgüsse „mother with child“ (88) | Briefe, Schichten, Grabung, Fiorelli, DNA 2024 (78–91); Datum umstritten (92) |
| 8 The Answer | 93–102 | Hauptfrage | „foolish?“ (97) | 3 Gründe (94–96), vernünftige Wahl (98), woher wir es wissen (99); heute Rote Zone (100–101), ein Drittel noch verschüttet (102) |
| Abschluss | 103–104 | Nächstes Video (Berliner Mauer, Nr. 11) | | Abo-Hinweis nur hier |

**Mini-Schleifen** (etwa alle 2 bis 3 Sätze): 2–3, 5, 10, 13 („Surely …?“), 15–17, 18, 21–22, 25, 27, 29–30, 31, 33–34, 37, 39–40, 42, 45–46, 48, 51, 53–55, 57–58, 60–61, 62–63, 65–66, 69–70, 73–74, 77, 80–81, 82, 85–86, 88–89, 92, 93, 97, 100–102.

**Prüfvermerk (story-loop, Audit 30.12.2026):**
- Jede Frage hat eine Antwort: Hauptfrage „why stay“ (4, 6) → 94–98; „how do we know“ (6, 77) → 78–91, Zusammenfassung 99; „Surely the Romans knew?“ (13) → 15–17; „warning ignored?“ (22) → 23–25; Rettung Rectinas (34–36) → 58 (nicht erreicht); „run or wait?“ (42) → 46–50; „most dangerous part“ (51) → 63–72; „Fortune favours the bold“ (55) → 60, 73–74; Herculaneum-Wartende (61) → 67–68; „something nobody could outrun“ (62) → 63–66; Abgüsse-Geschichten (88) → 89–91.
- Nie zwei Kapitelfragen gleichzeitig offen: jede Kapitelfrage wird am Kapitelende gestellt, nachdem die vorige beantwortet ist (7, 18, 26/27, 37, 51, 62, 77, 93).
- Kein toter Satz: Stadtbeschreibung (8–10) hängt an „the city itself“ und am Einsatz (Menschen, die bleiben); Etna-Satz ist Teil der fairen falschen Fährte.
- Falsche Fährten fair: „Surely the Romans knew“ als Frage, sofort mit Belegen beantwortet; Warten wirkt vernünftig (echte Gründe genannt); Abgüsse-Geschichten waren tatsächlich verbreitet.
- Gewalt altersgerecht: Tod nur benannt (Hitze, „within moments“), keine Verletzungen beschrieben; Abgüsse als Silhouetten, keine Leichen gezeigt.
- Unsicheres gekennzeichnet: „perhaps 11,000“, „probably not for hundreds of years“, „Probably not“ (Erdbeben), „Many must have thought“, „probably hoping“, „Scientists estimate … around 200 degrees“, „about 18 hours“, Datum „may have been in October“.

## Faktenprüfung
Geprüft per Websuche am 30.12.2026 (Wikipedia „Eruption of Mount Vesuvius in 79 AD“, „Pompeii“, „Herculaneum“, „Pliny the Elder“, „Pliny the Younger“, „Mount Vesuvius“; DNA-Studie Pilli et al. 2024 laut NPR, CBS, Archaeology Magazine, Smithsonian).

| Satz | Aussage | Befund | Quelle |
|---|---|---|---|
| 0, 29 | Ausbruch nach Mittag (Plinius: „7. Stunde“), Jahr 79 | belegt | Wikipedia „Eruption …“ |
| 3, 69 | ca. 18 Stunden bis zu den Glutwolken in Pompeji | plinianische Phase 18–20 h, Surges am frühen Morgen; „about“ | Wikipedia „Eruption …“ |
| 5 | Überreste von ca. 1.150 Menschen in Pompeji | belegt (ca. 1.044 Abgüsse/Skelette + ca. 100) | Wikipedia „Pompeii“, „Eruption …“ |
| 8 | ca. 11.000 Einwohner | Schätzung 10.000–20.000, neuere 11.000–11.500; „perhaps“ | Wikipedia „Pompeii“ |
| 9 | mind. 31 Bäckereien | belegt | Wikipedia „Pompeii“ |
| 10 | Wahlplakate, Graffiti | belegt | Wikipedia „Pompeii“ |
| 11 | Vesuv ca. 10 km entfernt | belegt (Krater ca. 10 km NW) | Wikipedia „Pompeii“ |
| 12 | Hänge mit Weinbergen | belegt (Strabo) | Wikipedia „Mount Vesuvius“ |
| 15–17 | Kein Ausbruch in Erinnerung; Strabo: verbrannte Gesteine, Feuer erloschen; Plinius d. Ä. beschreibt ihn nicht als Vulkan (37 Bücher Naturalis historia) | belegt; „probably not for hundreds of years“ vorsichtig | Wikipedia „Mount Vesuvius“, „Pliny the Elder“; History Today; Sigurdsson 2002 (zitiert) |
| 19–21 | Erdbeben 5.2.62, Schäden, 79 noch Reparaturen | belegt | Wikipedia „Pompeii“, „Eruption …“ |
| 25 | Kleine Beben mehrere Tage vorher, nicht beunruhigend, da häufig in Kampanien | belegt (Plinius, Brief 6.20) | Wikipedia „Eruption …“ |
| 27–28 | Plinius d. J. 17 Jahre, in Misenum ca. 29 km | belegt | Wikipedia „Pliny the Younger“, „Eruption …“ |
| 30 | Wolke wie eine Pinie | belegt | Wikipedia „Eruption …“ |
| 31 | Säule mehr als 15 km hoch | belegt (15–30 km, Spitze 33 km) | Wikipedia „Eruption …“ |
| 32–36 | Plinius d. Ä. Flottenkommandant in Misenum; Nachricht Rectinas; Rettung | belegt | Wikipedia „Pliny the Elder“ |
| 38 | Wind trug die Wolke nach Südosten (Pompeji) | belegt (Ablagerung südlich/südöstlich) | Wikipedia „Eruption …“ |
| 47–48 | bis ca. 2,8 m Bims, Dächer stürzen ein | belegt | Wikipedia „Eruption …“ |
| 49, 72 | 38 % der Opfer in der Fallphase, 62 % in den Glutwolken | belegt | Wikipedia „Eruption …“ |
| 53–55 | Steuermann rät zur Umkehr; „Fortune favours the bold“ | belegt | Wikipedia „Pliny the Elder“ |
| 56 | Stabiae ca. 4,5 km von Pompeji, Freund Pomponianus | belegt | Wikipedia „Eruption …“, „Pliny the Elder“ |
| 57–60 | Bad, Essen, Schlaf mit Schnarchen; geweckt; Kissen auf dem Kopf; Meer zu wild | belegt (Plinius, Brief 6.16) | Wikipedia „Eruption …“ |
| 61, 67–68 | Herculaneum ca. 300 Menschen in den Bootshäusern; erste Glutwolke nachts; Tod durch Hitze | belegt | Wikipedia „Herculaneum“, „Eruption …“ |
| 65 | pyroklastisch = „durch Feuer zerbrochen“ (griech. pyr + klastos) | belegt | Standardwissen |
| 66 | schneller als ein Pferd | Glutwolken meist über 100 km/h; vereinfachte Aussage | Standardwissen Vulkanologie |
| 70 | ca. 200 °C in Pompeji | belegt (180–260 °C, Magnetikstudie) | Wikipedia „Eruption …“ |
| 73–74 | Plinius setzt sich am Strand hin, steht nicht mehr auf; Leiche ohne sichtbare Verletzung | belegt | Wikipedia „Eruption …“, „Pliny the Elder“ |
| 75 | Flucht mit der Mutter, Dunkel wie im geschlossenen Raum ohne Lampen | belegt (Brief 6.20) | Wikipedia „Eruption …“ |
| 76 | bis 6 m Asche und Bims | belegt (4–6 m) | Wikipedia „Pompeii“ |
| 79–81 | Briefe an Tacitus ca. 25 Jahre später; Begriff „plinianisch“ | belegt | Wikipedia „Pliny the Younger“ |
| 82–83 | Schichten (bis 12 Lagen) | belegt | Wikipedia „Pompeii“ |
| 84 | Grabungen ab 1748 | belegt | Wikipedia „Pompeii“ |
| 85–87 | Fiorelli (ab 1863) Gipsabgüsse in Hohlräumen | belegt | Wikipedia „Pompeii“ |
| 88–90 | DNA-Studie 2024: Erwachsener im „Haus des Goldenen Armbands“ männlich, nicht verwandt; im umarmenden Paar (Haus des Kryptoportikus) mind. einer männlich | belegt | NPR, CBS, Archaeology Magazine (Nov. 2024), Current Biology (Pilli et al.) |
| 92 | Kohleinschrift 2018 (17. Oktober), Datum umstritten | belegt; Jahr der Inschrift nicht angegeben | Wikipedia „Eruption …“ |
| 100 | letzter Ausbruch 1944 | belegt | Wikipedia „Mount Vesuvius“ |
| 101 | ca. 600.000 Menschen in der Roten Zone | belegt | Wikipedia „Mount Vesuvius“ |
| 102 | ca. ein Drittel unausgegraben | belegt (zwei Drittel ausgegraben) | Wikipedia „Pompeii“ |
| 103 | Nächstes Video: Berliner Mauer (Thema 11) | Themenplan Nr. 11 | `themenplan.json` |

### Links
- https://en.wikipedia.org/wiki/Eruption_of_Mount_Vesuvius_in_79_AD
- https://en.wikipedia.org/wiki/Pompeii
- https://en.wikipedia.org/wiki/Herculaneum
- https://en.wikipedia.org/wiki/Pliny_the_Elder
- https://en.wikipedia.org/wiki/Pliny_the_Younger
- https://en.wikipedia.org/wiki/Mount_Vesuvius
- https://www.npr.org/2024/11/08/g-s1-33553/pompeii-dna-evidence-vesuvius-victims
- https://archaeology.org/news/2024/11/08/dna-from-pompeiis-dead-analyzed

Hinweis: Plinius-Briefe über Wikipedia zitiert (Wikisource aus der Cloud nicht erreichbar), nicht im Original eingesehen.

## Musik
Pixabay-Titel laut `produktion/sounds/LIZENZEN.md`, Abschnitte in `ton.py`. Am 30.12.2026 alle fünf Seiten abgerufen (Web-Abruf aus der Cloud): weiterhin „Free for use under the Pixabay Content License“, kein „Content ID Registered“, keine KI-Kennzeichnung.

## Stimme und Bild (30.12.2026)
- Stimme (GitHub Actions „Stimme“, 1 Gemini-Anfrage): **9:25 min** (564,9 s) bei 1.520 Wörtern (ca. 161 Wörter/min, deutlich langsamer als bei Video 9 mit 184/min). Länger als die geplanten ca. 8 min; bewusst nicht neu erzeugt (Kontingent, Zeit). Satzprüfung: nichts auffällig, keine Sätze neu erzeugt (niedrigste Ähnlichkeit 0,89, Satz 5). Für die nächsten Videos: Wortzahl wieder eher bei 1.300–1.380 ansetzen.
- Standbilder geprüft: je Satz eine Aufnahme in der Satzmitte (105, 9 Kontaktbögen) und je Satz eine am Satzende (105, 9 Kontaktbögen), dazu Nachkontrollen der korrigierten Stellen.
- Korrigiert: Pinienwolke über dem Bildrand (niedriger), Überschrift und Unterzeile überlappt (Hauptfrage), Kartenbeschriftungen (Herculaneum, „≈ 30 km“, Vesuv unter Unterzeile, Windpfeil über „Vesuvius“), Höhenmaßstab an der Überschrift, Bimsschicht zu hell hinter den Untertiteln, Hauseinsturz unverständlich (neu gezeichnet: Wände, Dach, Bims), Galeere unsichtbar, Glutwolke als gerade Striche (rollt jetzt die Hänge hinab), Arbeiterfüße im Untertitelbereich, Text der Antwortliste zu nah am Rand, Text in Tafeln zu breit, leere Bilder bei Satz 77 und 78 (Frage bzw. schreibender Plinius), Zahl der Funde als Anteil (5 von 46 hervorgehoben ≈ 1.150 von ca. 11.000).
- Keine erfundenen Zitate: Rectinas Bitte und der Rat des Steuermanns ohne Anführungszeichen; Plinius-Brief 6.20 als „in short“ gekennzeichnet. Echte Zitate (übersetzt): „Fortune favours the bold“, „like a closed room with the lamps put out“.
- Gewalt altersgerecht: Tod nur als Lichtschein und Abdunklung, Gipsabgüsse als schlichte helle Formen ohne Details.
- Effekte: 62 aus der CC0-Sammlung, 62 verschiedene, `sfx_pruefen.py` ohne Fehler (4 Hinweise: „stone drop“, „boom low“ schon in Video 4, „sub drop“ in Video 8).
- Titel „Pompeii, AD 79: 18 Hours to Escape“ (title.py 100/100; Planungstitel „Pompeii: The City Frozen in Time“ 90/100, ohne Zahl). Vorschaubild „RUN OR STAY?“ (nicht aus dem Titel, title.py: verschiedene Wörter).
- Kapitel aus den echten Satzzeiten (je 0,6 s vor Satzbeginn): 0:00, 0:53, 2:04, 2:47, 3:46, 5:01, 5:57, 7:10, 8:30.
