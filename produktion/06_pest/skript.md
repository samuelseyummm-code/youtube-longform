# Video 6: The Black Death: 1 in 3 Europeans Died (Englisch)

Thema 6 aus `produktion/themenplan.json` (Die Pest 1347, Kl. 7 Mittelalter). Gesprochener Text Satz für Satz in `audio/saetze.txt` (90 Sätze, 1.159 Wörter). Kapitelanfänge in `audio/kapitel.json`.
Erstellt im automatischen Durchlauf am 25.12.2026.

Hauptfrage laut Themenplan: Wie kam die Pest nach Europa, und warum änderte sie danach so viel?

## Hook (yt-script, hookscore.py)
| Hook | Score | Formel |
|---|---|---|
| **You live in Europe in 1347. Within 4 years, 1 in 3 of your neighbours will die of the plague. But if you survive, your life gets better. Why?** (gewählt als Kern; im Skript mit dem Bild von Messina verbunden: Satz 0–5, Einstieg mitten im Geschehen im Hafen) | 73 | You / The Statistic |
| You are in the harbour of Messina, October 1347. The sailors on these 12 ships are dying … How did it get here? | 69 | You |
| You are in the harbour of Messina … But why did the survivors end up richer? | 55 | You / The Question |
| You are standing in the harbour of Messina in October 1347 … Where did it come from? | 51 | The Statistic |
| In 1347, a disease nobody could see reached Europe by ship … the people who survived ended up richer. Why? | 50 | The Question |

Alle Varianten in `hooks.txt` und `hooks2.txt`.

## Loop-Struktur
**Hauptfrage** (Satz 5, bei ca. 25 s; Einsatz in Satz 0–4: Messina, kranke Seeleute, 1 von 3 stirbt, aber Überlebende haben es besser): Wie kam die Krankheit nach Europa, und warum hinterließ sie eine so andere Welt? Beantwortet in Satz 78–82 (Zentralasien um 1338, mongolische Handelswege und italienische Schiffe; weil so viele starben, war die Arbeit der Überlebenden mehr wert).

| Kapitel | Sätze | Einsatz / Frage | Falsche Fährte (fair) | Antwort und Re-Hook |
|---|---|---|---|---|
| Einstieg | 0–6 | Messina, 1 von 3 stirbt, Überlebende besser dran. Hauptfrage | – | RE: „go back 9 years, to a valley far away in the east“ |
| 1 The Source | 7–15 | Begann hier der Schwarze Tod? (9) | – | DNA 2022, Yersinia pestis, Vorfahr; Murmeltiere. RE: „How did a germ … cross half a continent?“ (15) |
| 2 The Road West | 16–28 | Wie über 5000 km? | De Mussis: Leichen über die Mauer, Genuesen fliehen (21–22: „It sounds like the perfect answer“) – fair, die Geschichte ist echt überliefert, wird mit Zweifeln der Forschung entkräftet (23–25) | Handel, Seidenstraße, normale Handelsschiffe, Konstantinopel, Messina. RE: „about to move faster than anyone had ever seen“ (28) |
| 3 The Spread | 29–43 | Wie so schnell? (37) | Hausratten (38: „the answer seemed simple“; Ratten und Flöhe vorher in Satz 18 und 25 gezeigt) | Oslo-Studie 2018: Menschenflöhe und Läuse passen besser, umstritten. RE: „the people of 1348 had no idea“ (43) |
| 4 What They Believed | 44–56 | Was glaubten sie? (44) | Sterne, vergiftete Luft, Strafe Gottes – zeitgenössische Erklärungen, als falsch gekennzeichnet | Keine Idee half (55). RE: „anything that actually worked?“ (56) |
| 5 Quarantine | 57–64 | Was half? | – | Ragusa 1377, 30 Tage, später 40, „quaranta“. RE: „the strangest part of this story“ (64) |
| 6 The Survivors | 65–77 | Warum ging es Überlebenden besser? (65) | Statute of Labourers (71–73: „Did it work? For a few years, it held wages down.“) | Löhne stiegen trotzdem, Aufstand 1381, Leibeigenschaft verschwindet |
| 7 The Answer | 78–87 | Hauptfrage beantwortet (78–82) | – | Twist: Pest nie verschwunden, Yersin 1894 (Name aus Satz 11 aufgelöst), heute heilbar |
| Abschluss | 88–89 | Nächstes Video (Konstantinopel 1453, Nr. 7) | | Abo-Hinweis nur hier |

**Mini-Schleifen** (etwa alle 2 bis 3 Sätze): 1 („sick or already dead“), 3 („the strange part“), 6, 9, 12 („ancestor“), 14 („more than 5 thousand kilometres“), 18 („rats, fleas and sick people“), 20–22, 24, 26, 28, 30–31, 34 („more than half“), 36, 39, 41–42, 46 („blamed the sky“), 51, 53, 56, 59, 61, 63, 66, 68, 70, 72–74, 76, 80, 83, 86.

**Prüfvermerk (story-loop, Audit 25.12.2026):**
- Jede Frage hat eine Antwort: Hauptfrage (5) → 78–82; „Was this where the Black Death started?“ (9) → 10–13; „How did a germ … cross half a continent?“ (15) → 16–26; „perfect answer?“ (22) → 23–25; „how could one disease move so fast?“ (37) → 38–42 (offen gekennzeichnet: „the question is still open“); „what did they think was killing them?“ (44) → 45–54; „anything that actually worked?“ (56) → 57–63; „Why did life get better …?“ (65) → 66–77; „Did it work?“ (72) → 73–74; Name „Yersinia pestis“ (11) → 85–86.
- Nie zwei Kapitelfragen gleichzeitig offen: Jede Kapitelfrage wird am Kapitelende gestellt und im nächsten sofort aufgegriffen. Die Hauptfrage hat zwei Teile (Weg und Folgen), die erst in Kapitel 7 zusammen beantwortet werden; Kapitel 1–3 erzählen den Weg als eigene Kapitelfragen.
- Kein toter Satz: Faktensätze (DNA, Ausbreitungsdaten, Oslo-Studie, Statute) hängen jeweils an einer offenen Frage.
- Falsche Fährten fair: De-Mussis-Geschichte ist eine echte Quelle, die Zweifel sind belegt. Ratten-These war lange Lehrmeinung; Ratten und Flöhe vorher gezeigt. Statute: das Gesetz bremste anfangs tatsächlich.
- Gewalt altersgerecht: Seuche ohne drastische Bilder (Beulen nur genannt, nicht gezeigt). De Mussis' Geschichte nur mit Mauer und Wurfmaschine, keine Leichen im Bild. Judenverfolgung sachlich benannt, als Unrecht und falsche Anschuldigung gekennzeichnet, im Bild nur Gedenkkerzen. Geißler nur als Prozession gezeigt.
- Unsicheres gekennzeichnet: „about 1 in every 3“, „most likely“, „probably never in Caffa“, „Many scholars think“, „may have lost“, „suggested“, „Not every scientist agrees“, „some historians think it was half or even more“.

## Faktenprüfung
Geprüft per Websuche (Suchergebnisse mit Auszügen, Stand 25.12.2026). Vor der Freigabe stichprobenartig gegenlesen.

| Satz | Aussage | Befund | Quelle |
|---|---|---|---|
| 0–1, 26 | Oktober 1347: 12 genuesische Schiffe aus dem Schwarzen Meer in Messina, Seeleute krank/tot; Messina vertreibt die Schiffe | belegt (Chronist Michele da Piazza; „12 Genoese galleys“) | Wikipedia „Black Death in Italy“; PBS „How the Black Death set sail for Europe“ |
| 2, 80 | Etwa 1/3 Europas stirbt; manche Historiker: Hälfte oder mehr | belegt als Spanne; Benedictow schätzt ca. 60 % | Wikipedia „Consequences of the Black Death“; Benedictow 2004; History Today |
| 2 | „Within 4 years“ (1347–1351) | Hauptwelle in Europa 1347–1351 (Benedictow: 1346–1353 insgesamt) | Wikipedia „Black Death“ |
| 7–8 | 1338/39 Friedhöfe am Issyk-Kul (Tschüi-Tal), christliche Gemeinde (Kirche des Ostens), Grabinschriften „died of pestilence“ (Syrisch) | belegt | Spyrou et al. 2022, Nature; MPG-Pressemitteilung; Universität Stirling |
| 10–12 | 2022 alte DNA aus Zähnen; Yersinia pestis; Stamm an der Wurzel der Linien des Schwarzen Todes („ancestor“) | belegt; Kritiker: Ursprung könnte früher/anderswo liegen (im Skript „most likely“ in Satz 79 nur „around 1338“) | Nature 2022; Science News; Scientific American |
| 13 | Erreger lebt heute in Murmeltieren im Tian Shan | belegt (moderne Reservoirstämme in Murmeltieren) | Spyrou et al. 2022; NPR 30.6.2022 |
| 14 | Messina über 5000 km entfernt | Luftlinie Issyk-Kul–Messina ca. 5.500 km (eigene Rechnung) | – |
| 17–18 | Mongolische Herrscher von China bis zum Schwarzen Meer; Seidenstraße | belegt (Yuan, Tschagatai, Ilchane, Goldene Horde im 14. Jh.) | Wikipedia „Mongol Empire“; TheCollector |
| 19 | 1346 Pest im Heer der Goldenen Horde vor Caffa (Krim), genuesische Stadt | belegt | Wikipedia „Siege of Caffa“ |
| 20–21 | De Mussis (Notar aus Piacenza) berichtet von Leichen über die Mauern und Flucht der Genuesen | belegt als Quelle | Wikipedia „Gabriel de Mussis“; Wheelis 2002 (EID) |
| 24 | De Mussis war wohl nie in Caffa | belegt („probably never left home“), im Skript „probably“ | Wikipedia „Gabriel de Mussis“ |
| 25 | Viele Forscher: Ausbreitung über normalen Handel (Getreideschiffe) | belegt (Wheelis; Barker), Gegenstimmen gibt es | Wikipedia „Siege of Caffa“; PMC10556421 |
| 26 | Sommer 1347 Konstantinopel | belegt (Frühjahr/Sommer 1347) | Wikipedia „Black Death“ |
| 29 | November 1347 Marseille | belegt (Herbst/Nov. 1347) | Wikipedia „Black Death in France“; UEN Pressbooks |
| 30 | Januar 1348 Genua und Pisa | belegt (Agnolo di Tura) | Wikipedia „Black Death in Italy“ |
| 31 | März 1348 Florenz | belegt (März–Juli 1348) | Wikipedia „Black Death in Italy“ |
| 32–33 | Boccaccio beschreibt Schwellungen in Achsel und Leiste/Hals („buboes“) → Beulenpest | **ungenau:** Boccaccio nennt Leiste und Achsel, die Stimme sagt „armpit or the neck“ (Beulen am Hals sind medizinisch richtig, aber nicht bei Boccaccio). Einblendung deshalb neutral („PAINFUL SWELLINGS · BOCCACCIO, DECAMERON“). Bei einer neuen Stimme „groin“ statt „neck“ sprechen lassen | worldhistory.org „Boccaccio on the Black Death“ |
| 34 | Florenz verlor vielleicht mehr als die Hälfte | Schätzung (Villani 3/5; Boccaccios 100.000 übertrieben), im Skript „may have“ | Brown University Decameron Web; Wikipedia |
| 35 | Sommer 1348 Paris und Südküste Englands (Weymouth/Melcombe, Juni 1348) | belegt | Wikipedia „Black Death in England“; History Today |
| 36 | Ende 1349 London (Herbst 1348), deutsche Länder, Norwegen (Bergen 1349) | belegt | Wikipedia „Black Death in England“; „Black Death in Norway“ |
| 38–39 | Lange Lehrmeinung: Hausratten, deren Flöhe den Erreger tragen | belegt | National Geographic 2018 |
| 40–42 | 2018 Universität Oslo (Dean et al., PNAS): 9 Ausbrüche, Modell mit Menschenflöhen und Läusen passt besser (7 von 9); umstritten | belegt; im Skript „suggested“, „Not every scientist agrees“ | PNAS 2018 (PMC5819418); phys.org |
| 45–47 | Oktober 1348 Gutachten der Pariser Medizinischen Fakultät für Philipp VI.: Konjunktion Saturn, Jupiter, Mars 1345 (20. März), verdorbene Luft | belegt | Horrox 1994; Brown Decameron Web; Wikipedia „The Paris Concilium“ |
| 48 | Duftende Kräuter, Feuer gegen „schlechte Luft“ | belegt (Miasma-Lehre) | History.com; Wikipedia „Miasma theory“ |
| 50 | Geißler (Flagellanten) | belegt (1348/49) | Wikipedia „Flagellants“ |
| 52–54 | Juden fälschlich der Brunnenvergiftung beschuldigt; Papst Clemens VI. (Bullen Juli/Sept. 1348): Juden sterben auch; trotzdem Verfolgungen, Gemeinden ausgelöscht (z. B. Straßburg 1349) | belegt | Wikipedia „Black Death Jewish persecutions“ |
| 57–59 | Ragusa (Dubrovnik), Großer Rat 27.7.1377: 30 Tage Isolation („trentino“) auf Inseln vor der Stadt | belegt | EID „Etymologia: Quarantine“ (PMC3559069); NPR 2021; Total Croatia News |
| 60–61 | Später 40 Tage; quaranta → quarantine | belegt (Ausweitung auf 40 Tage später, Daten schwanken) | EID; History.com |
| 66–70 | Arbeitskräftemangel, höhere Löhne, Wechsel zu anderen Herren | belegt | Wikipedia „Statute of Labourers 1351“; „Consequences of the Black Death“ |
| 68 | „In many villages, almost half of the people are gone“ | England: Schätzungen 30–50 % | Wikipedia; UMSL |
| 71 | 1351 Statute of Labourers: Löhne auf Stand von 1346 | belegt | Wikipedia „Statute of Labourers 1351“ |
| 73–74 | Zunächst gebremst, auf Dauer stiegen die Löhne; Herren brachen das Gesetz | belegt (Forschung uneinig über die ersten Jahre, im Skript vorsichtig) | Wikipedia „Statute of Labourers 1351“ |
| 75–77 | Bauernaufstand 1381, Marsch auf London, gescheitert; Leibeigenschaft stirbt in England langsam aus | belegt | Wikipedia „Peasants' Revolt“; Obsidian World History |
| 82 | Bessere Ernährung, alte Ordnung bekommt Risse | Deutung, verbreitet in der Forschung | Wikipedia „Consequences of the Black Death“ |
| 85–86 | 1894 Hongkong, Alexandre Yersin entdeckt den Erreger → Yersinia pestis | belegt | Wikipedia „Alexandre Yersin“ |
| 87 | Heute mit Antibiotika heilbar, wenn früh behandelt | belegt | WHO „Plague“ Faktenblatt |
| 88 | Nächstes Video: Fall Konstantinopels 1453 (Thema 7) | Themenplan Nr. 7 | `themenplan.json` |

### Links
- https://www.mpg.de/18778852/origins-of-the-black-death-identified
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9217749
- https://www.sciencenews.org/article/plague-black-death-ancient-dna-bacteria-europe-origin-asia
- https://en.wikipedia.org/wiki/Gabriel_de_Mussis
- https://en.wikipedia.org/wiki/Siege_of_Caffa
- https://en.wikipedia.org/wiki/Black_Death_in_Italy
- https://en.wikipedia.org/wiki/Black_Death_in_England
- https://pmc.ncbi.nlm.nih.gov/articles/PMC5819418
- https://www.nationalgeographic.com/science/article/rats-plague-black-death-humans-lice-health-science
- https://sites.uwm.edu/carlin/?p=1011
- https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3559069/
- https://www.npr.org/2021/07/06/1012490871/how-a-medieval-city-dealing-with-the-black-death-invented-quarantine
- https://en.wikipedia.org/wiki/Statute_of_Labourers_1351
- https://www.wikipedia.org/wiki/Consequences_of_the_Black_Death
- https://www.worldhistory.org/article/1537/boccaccio-on-the-black-death-text%E2%80%94commentary/
- https://webhelper.brown.edu/decameron/plague/effects/death_toll.php

## Musik
Pixabay-Titel laut `produktion/sounds/LIZENZEN.md`, Abschnitte in `ton.py`. Am 25.12.2026 alle fünf Seiten abgerufen (Web-Abruf aus der Cloud): weiterhin „Free for use under the Pixabay Content License“, kein „Content ID Registered“, keine KI-Kennzeichnung.

## Stimme und Bild (25.12.2026)
- Stimme (GitHub Actions „Stimme“, 1 Gemini-Anfrage): **6:45 min** (405,0 s), kürzer als die Zielvorgabe von 7:30–8:00 bei 1.159 Wörtern: Algenib sprach diesmal schnell (ca. 172 Wörter/min, Video 5: 139). Satzprüfung: nichts auffällig (niedrigste Ähnlichkeit 0,89).
- Standbilder geprüft: je Satz eine Aufnahme (90) plus je Szene eine Aufnahme (36), in 11 Kontaktbögen angesehen, danach Nachkontrollen. Korrigiert: Etikett überlappte Überschrift (Hook, Boccaccio, Ragusa), Kartenlabel CHINA am Bildrand abgeschnitten, Karten-Labels CRIMEA/VENICE unter Überschriften, Messina-Label im Untertitelbereich (Ausbreitungskarten neu ausgerichtet, Nordkarte mit Etikett statt Überschrift), Genua/Pisa/Florenz-Labels überlappten, Untertexte auf Pergamenten von der Linie durchgestrichen, „Statute of Labourers“ auf dem Pergament abgeschnitten, Schreiber (De Mussis, Boccaccio) unsichtbar (jetzt am Pult mit Kerzenlicht), Ratten unsichtbar, Brunnen als Kasten, Figuren ragten in den Untertitelbereich, zu breite Überschriften verkleinert, leere Momente gefüllt (Überlebender mit Münzen, Erreger im Kreis), Pillen als Kapseln.
- Effekte: 51 aus der CC0-Sammlung, 51 verschiedene, `sfx_pruefen.py` ohne Fehler und Hinweise.
- Vorschaubild „SURVIVORS GOT RICHER?“ (nicht aus dem Titel), Titel „The Black Death: 1 in 3 Europeans Died“ (title.py 100/100). Planungstitel „The Black Death: How a Plague Changed Europe“ hatte 76/100 (keine Zahl, mobil abgeschnitten).
