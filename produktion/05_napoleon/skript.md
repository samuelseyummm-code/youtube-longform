# Video 5: Why Napoleon Lost 400,000 Men in Russia (Englisch)

Thema 5 aus `produktion/themenplan.json` (Napoleons Rückzug 1812, Kl. 8). Gesprochener Text Satz für Satz in `audio/saetze.txt` (111 Sätze, ca. 1.280 Wörter). Kapitelanfänge in `audio/kapitel.json`.
Erstellt im automatischen Durchlauf am 24.12.2026.

Hauptfrage laut Themenplan: Was zerstörte Napoleons Armee, bevor der Winter kam?

## Hook (yt-script, hookscore.py)
| Hook | Score | Formel |
|---|---|---|
| **You are one of 400,000 soldiers marching into Russia in June 1812. Before a single snowflake falls, 3 out of 4 of you will be lost. What killed them?** (gewählt, im Skript auf Satz 0–4 verteilt, „lost“ → „gone“, weil nicht alle starben: viele desertierten, wurden gefangen oder blieben als Besatzung zurück) | 73 | You / The Statistic |
| You are marching into Russia with the biggest army Europe has ever seen … | 68 | You |
| You are one of Napoleon's soldiers, and it is a warm day in October 1812 … | 60 | You |
| You are one of 400,000 soldiers … Only 1 in 4 of you will reach Moscow … | 55 | The Statistic |
| Why did Napoleon's army shrink by 300,000 men before the first frost? | 50 | The Question |

Alle Varianten in `hooks.txt` und `hooks2.txt`.

## Loop-Struktur
**Hauptfrage** (Satz 2–4, ab ca. 8 s gesetzt, ausgesprochen in Satz 4 bei ca. 20 s): Wenn der größte Teil der Armee im Sommer und Herbst verloren ging, was hat sie wirklich zerstört? **Einsatz** (Satz 0–2): du als einer der 400.000, kurzer Krieg versprochen, 3 von 4 sind weg. Beantwortet in Satz 99–101 (Hunger, Hitze, Krankheit, Entfernung; der Winter beendete die Katastrophe nur).

| Kapitel | Sätze | Einsatz / Frage | Falsche Fährte (fair) | Antwort und Re-Hook |
|---|---|---|---|---|
| Einstieg | 0–6 | Du im Heer, 3 von 4 weg. Hauptfrage | „Everybody knows the famous answer: the Russian winter“ (Satz 3, wird sofort durch Satz 2 in Frage gestellt) | RE: „that first day began at a river“ |
| 1 The Crossing | 7–16 | Warum so viele? (12) | – | Kontinentalsperre, Zar, Plan: eine Schlacht, Frieden in Wochen. RE: „There was just one problem.“ |
| 2 The Empty Road | 17–30 | Die Russen kämpfen nicht: was nun? | – | Verbrannte Erde, Wagen zu langsam, Sturm, 10.000 Pferde, Hitze, Desertion. RE: „hunger was not the only enemy“ |
| 3 The Invisible Enemy | 31–43 | Welcher Feind? Woher wissen wir das? (37) | – | Läuse, Fleckfieber, Ruhr; Vilnius-Grab, DNA 2006/2025. RE: „still not fought its big battle“ |
| 4 Borodino | 44–55 | Wurde die Armee hier zerstört? (46) | „Surely this was where Napoleon's army was destroyed“ (Hinweis vorher: Zahlen 400.000 und „tens of thousands lost“ vor der Schlacht) | Bei Borodino nur noch ca. 130.000: fast 300.000 schon vorher weg. RE: „would the Tsar now make peace?“ |
| 5 Moscow | 56–70 | Frieden? | Mildes Wetter am 19.10. („the winter could not have caught them yet“) als ehrlicher Hinweis gegen die Winter-These | Niemand kommt, Brand, keine Antwort, 5 Wochen, Abmarsch. RE: „the road home was about to make everything worse“ |
| 6 The Road Home | 71–88 | Was macht den Rückweg schlimmer? | Jetzt kommt der Winter wirklich (Satz 81) – fair, er ist real, aber spät | Alte, leergegessene Straße, Kosaken, Frost erst im November, Beresina. RE: „So, what really destroyed Napoleon's army?“ |
| 7 The Answer | 89–108 | Hauptfrage beantwortet | – | Minard: 422.000 → 100.000 schon vor dem Winter; Kälte erst auf dem Rückweg; 10.000. Twist: Napoleon selbst schob die Schuld auf die Kälte (29. Bulletin) |
| Abschluss | 109–110 | Nächstes Video (Schwarzer Tod, Nr. 6) | | Abo-Hinweis nur hier |

**Mini-Schleifen** (etwa alle 2 bis 3 Sätze): 2 („3 out of 4 … gone“), 4, 6, 10 („not even French“), 12, 17, 22 („needed a lot to eat“), 24–27 (Kette Pferde → Wagen → Brot), 31–32, 37, 41 („2 more“), 43, 46, 49 („look at the numbers again“), 53 („at least on paper“), 57–58, 61 („historians still argue“), 65, 69–71, 74, 79, 84, 89, 94, 97, 102–103, 106.

**Prüfvermerk (story-loop, Audit 24.12.2026):**
- Jede Frage hat eine Antwort: Hauptfrage (4) → 99–101; „Why so many?“ (12) → 13–16; „one problem“ (17) → 18–21; „worst one too small to see“ (32) → 33–35; „How do we know?“ (37) → 38–42; „Surely this was where …“ (46) → 49–52; „would the Tsar make peace?“ (55) → 58, 64–65; „road home worse“ (71) → 72–82; „why blame the winter?“ (102) → 103–107.
- Nie zwei Kapitelfragen gleichzeitig offen: Jede Kapitelfrage wird am Kapitelende gestellt und im nächsten sofort aufgegriffen.
- Kein toter Satz: Die Faktensätze (Kontinentalsperre, DNA, Minard) hängen jeweils an einer offenen Frage.
- Falsche Fährten fair: Die Winter-These ist die verbreitete Antwort und wird mit Daten (mildes Wetter 19.10., Frost erst im November, Zahlen vor Borodino) entkräftet, die vorher gezeigt wurden. Borodino als Fährte: Die Zahlen 400.000 und „tens of thousands lost“ waren vorher genannt.
- Gewalt altersgerecht: Verluste nur als Zahlen, keine Verwundungen beschrieben oder gezeigt; die Schlacht nur mit Kanonen und Rauch.
- Unsicheres gekennzeichnet: „Historians estimate“, „about“, „is thought to have ordered them, but historians still argue“, „Many historians think“.

## Faktenprüfung
Geprüft per Websuche (Suchergebnisse mit Auszügen, Stand 24.12.2026). Vor der Freigabe stichprobenartig gegenlesen.

| Satz | Aussage | Befund | Quelle |
|---|---|---|---|
| 0, 9, 92 | Über 400.000 Mann im Hauptheer; Minard: 422.000 | Schätzung; Minard 422.000 (Hauptheer am Njemen), andere Angaben „over 400,000“, Gesamtheer mit Nachschub ca. 600.000 | Minard 1869 (cseweb.ucsd.edu/~goguen); worldhistory.org |
| 2, 93 | Ca. 100.000 erreichen Moskau = rund 3 von 4 weg, bevor Schnee fällt | Minard ca. 100.000 in Moskau (14.9.); erster leichter Schnee über Moskau erst am 13.10. | Minard; napoleon-empire.org Chronologie 1812 |
| 7 | 24.6.1812 Übergang über den Njemen | belegt | Wikipedia „French invasion of Russia“ |
| 10–11 | Viele Soldaten keine Franzosen (Polen, Deutsche, Italiener, Niederländer, Schweizer) | belegt | Wikipedia „Order of battle of the French invasion of Russia“ |
| 13–15 | Kontinentalsperre gegen Großbritannien; Russland hält sich ab 1810 nicht mehr daran | belegt (Ukas Dez. 1810, Öffnung für neutrale Schiffe) | Wikipedia „Continental System“ |
| 16 | Plan: kurzer Krieg, schnelle Entscheidungsschlacht | belegt | History.com (Greenspan) |
| 19–21 | Russischer Rückzug, verbrannte Erde | belegt | worldhistory.org; History.com |
| 23 | Vorräte nur für wenige Wochen, Wagen zu langsam | belegt (im Skript ohne genaue Tageszahl) | Wikipedia „French invasion of Russia“ |
| 24–25 | Ende Juni Unwetter, Schlamm, ca. 10.000 Pferde tot | Schätzung eines Historikers, im Skript „Historians estimate“; genaues Datum schwankt (Ende Juni/Anfang Juli bei Wilna) | historynet.com „1812: The Bitter End“; Wikipedia |
| 28–30 | Hitze im Juli, Staub, wenig Wasser, Desertion | belegt | Wikipedia „Battle of Smolensk (1812)“ |
| 33–36 | Läuse übertragen Fleckfieber; Ruhr durch schlechtes Wasser; Ursachen damals unbekannt | belegt | montana.edu „Typhus in Russia“; Wikipedia |
| 38 | 2001 Massengrab in Vilnius (Bauarbeiten), Tausende Soldaten von 1812 | belegt (Fund 2001, Grabung 2002; 2.000–3.000+ Tote) | Institut Pasteur 2025; National Geographic |
| 40 | 2006: Fleckfieber und Schützengrabenfieber (Rickettsia prowazekii, Bartonella quintana) | belegt | Raoult et al. 2006, J Infect Dis; Scientific American |
| 41 | 2025: Paratyphus C und Rückfallfieber (läuseübertragen) | belegt, kleine Stichprobe (13 Personen) | Current Biology 24.10.2025; Institut Pasteur; NPR |
| 42 | Die Toten im Grab starben auf dem Rückweg | belegt (Rückzug Dez. 1812) | Institut Pasteur |
| 43 | Bis Mitte August Zehntausende verloren | belegt (vorsichtig formuliert) | Wikipedia „Battle of Smolensk (1812)“; montana.edu |
| 45 | 7.9.1812 Borodino, über 100 km westlich von Moskau | belegt (ca. 110–125 km) | Wikipedia „Battle of Borodino“ |
| 47 | Blutigster einzelner Tag der Napoleonischen Kriege | verbreitete Einordnung | Wikipedia; History Hit |
| 48 | Ca. 30.000 Tote und Verwundete bei Napoleon, mehr Russen | belegt (Franzosen 28.000–35.000, Russen 40.000–53.000) | Wikipedia; EBSCO |
| 50–51 | Bei Borodino ca. 130.000 Mann; fast 300.000 schon weg (krank, tot, vermisst, als Besatzung zurückgelassen) | Schätzung (Angaben 115.000–135.000); im Skript ausdrücklich mit „left behind to guard the long road“ | Wikipedia „Battle of Borodino“; Minard |
| 56–59 | 14.9. Einzug in Moskau; keine Schlüsselübergabe; Stadt weitgehend verlassen | belegt | History.com „Napoleon enters Moscow“ |
| 60–62 | Brände ab der Nacht, Gouverneur Rostoptschin als Urheber vermutet, umstritten; ca. 3/4 der Gebäude zerstört (14.–18.9.) | belegt | Wikipedia „Fire of Moscow (1812)“; Smithsonian |
| 63–66 | Napoleon im Kreml, Briefe an den Zaren ohne Antwort, ca. 5 Wochen | belegt (14.9.–19.10.) | History.com; napoleon-empire.org |
| 67–69 | 19.10. Abmarsch, ca. 100.000 Mann, viele Beutewagen, gutes Wetter | belegt | History.com „Napoleon retreats from Moscow“ |
| 72–75 | Südroute geplant, 24.10. Malojaroslawez, danach Rückzug über die alte Straße (Moschaisk, Smolensk) | belegt | Wikipedia „Battle of Maloyaroslavets“ |
| 78 | Kosaken greifen Nachzügler an | belegt | Wikipedia „French invasion of Russia“ |
| 79–80 | Wetterumschwung Anfang November (29. Bulletin: Kälte ab 7.11.), starker Frost | belegt | 29. Bulletin (napoleon.org); Ségur |
| 83–86 | Beresina Ende November (26.–29.11.), nicht fest zugefroren, Brücke zerstört, Pioniere (Eblé) bauen 2 Brücken im eisigen Wasser | belegt | Wikipedia „Battle of Berezina“ |
| 87 | 5.12. Napoleon verlässt die Armee (Smorgon) im Schlitten nach Paris | belegt (manche Quellen: Abend des 4.12.) | Wikipedia; Foord (Gutenberg) |
| 88 | Mitte Dezember zurück über den Njemen | belegt (ca. 14.12.) | Wikipedia |
| 90–98 | Minard 1869: Band Hinweg, schwarzes Band Rückweg, Temperatur nur für den Rückweg, Ende ca. 10.000 | belegt; Temperaturen bei Minard in Réaumur, im Bild in °C umgerechnet (−21 °R ≈ −26 °C am 14.11., −30 °R ≈ −38 °C am 7.12.) | Minard; edspace.american.edu; Wikipedia |
| 104–105 | 29. Bulletin vom 3.12.1812 gibt der Kälte die Schuld | belegt | napoleon.org; revolution.chnm.org |
| 106 | Leichter, das Wetter zu beschuldigen als den Plan | Deutung, im Skript „Many historians think“ | rbth.com „No, winter didn't destroy Napoleon's army“ |
| 108 | Innerhalb von 2 Jahren verliert Napoleon den Thron | belegt (Abdankung April 1814) | Wikipedia „Napoleon“ |
| 109 | Nächstes Video: Schwarzer Tod 1347 (Thema 6) | Themenplan Nr. 6 | `themenplan.json` |

Hinweis: Russische Quellen datieren julianisch, hier gelten gregorianische Daten.

### Links
- https://cseweb.ucsd.edu/~goguen/courses/napoleon.html
- https://www.worldhistory.org/Napoleon's_Invasion_of_Russia/
- https://www.history.com/news/napoleons-disastrous-invasion-of-russia
- https://www.history.com/this-day-in-history/october-19/napoleon-retreats-from-moscow
- https://www.pasteur.fr/en/press-area/press-documents/study-suggests-two-unsuspected-pathogens-struck-napoleon-s-army-during-retreat-russia-1812
- https://www.npr.org/sections/shots-health-news/2025/10/24/nx-s1-5582719/napoleon-war-russia-pathogens-disease-1812
- https://en.wikipedia.org/wiki/Battle_of_Borodino
- https://en.wikipedia.org/wiki/Fire_of_Moscow_(1812)
- https://en.wikipedia.org/wiki/Battle_of_Berezina
- https://www.napoleon.org/histoire-des-2-empires/articles/29e-bulletin-de-la-grande-armee-molodetchna-3-decembre-1812/
- https://www.rbth.com/history/334546-no-winter-didnt-destroy-napoleons-army-general-frost
- https://www.historynet.com/1812-bitter-end.htm

## Musik
Pixabay-Titel laut `produktion/sounds/LIZENZEN.md`, Abschnitte in `ton.py`. Am 24.12.2026 alle fünf Seiten abgerufen (Web-Abruf aus der Cloud): weiterhin „Free for use under the Pixabay Content License“, kein „Content ID Registered“, keine KI-Kennzeichnung.

## Stimme und Bild (24.12.2026)
- Stimme (GitHub Actions „Stimme“, 1 Gemini-Anfrage): **9:10 min** (549,7 s), länger als die Zielvorgabe von ca. 8 min (1.276 Wörter, ca. 139 Wörter/min). Satzprüfung: nichts auffällig (niedrigste Ähnlichkeit 0,85 bei Satz 110).
- Standbilder geprüft: je Satz eine Aufnahme (111) plus je Szene eine Aufnahme (31) und Nachkontrollen, in Kontaktbögen angesehen. Korrigiert: zu breite Zeile „MOST WERE LOST IN SUMMER AND AUTUMN“, Soldaten der Völker-Szene zu dunkel, Kartenlabels NAPOLEON/VILNA und BORODINO/MOZHAYSK überlappten, Pfeil zwischen „NO HORSES“ und „NO WAGONS“ berührte den Text, Kreisdiagramm über den Türmen (jetzt abgedunkelter Hintergrund), Minard-Beschriftungen (Quelle, Rot-Markierung, ≈10,000, Temperaturen) überlappten, Rückweg auf den Karten zu dunkel, Feuer im Winter jetzt mit Flammen hinter dem Wagen, Mündungsrauch weich, Krone fällt nicht mehr durch den Hut, leere Szenenmomente gefüllt.
- Effekte: 46 aus der CC0-Sammlung, 46 verschiedene, `sfx_pruefen.py` ohne Fehler und Hinweise.
- Vorschaubild „GONE BEFORE SNOW?“ (nicht aus dem Titel), Titel „Why Napoleon Lost 400,000 Men in Russia“ (title.py 100/100 mit Vorschaubild). Planungstitel „Napoleon's Retreat: It Wasn't the Winter“ hatte 94/100 (keine Zahl).
