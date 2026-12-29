# Video 9: One Wrong Turn – Sarajevo 1914 (Englisch)

Thema 9 aus `produktion/themenplan.json` (Sarajevo 1914, Kl. 9). Gesprochener Text Satz für Satz in `audio/saetze.txt` (102 Sätze, 1.379 Wörter; bewusst über 1.100–1.150, weil Algenib zuletzt schnell sprach: Video 6 mit 1.159 Wörtern = 6:45). Kapitelanfänge in `audio/kapitel.json`.
Erstellt im automatischen Durchlauf am 29.12.2026.

Hauptfrage laut Themenplan: Wie konnte ein falsch abgebogenes Auto einen Weltkrieg auslösen?

## Hook (yt-script, hookscore.py)
| Hook | Score | Formel |
|---|---|---|
| You could lose everything because your driver takes 1 wrong turn. In 1914, that turn started a world war. How? | 63 | The Question |
| You are in Sarajevo, 1914. Your plan failed. Then the car stops right in front of you. How does that start a world war? | 59 | The Question |
| Your car stops in the wrong street in Sarajevo, 1914. 37 days later, 5 empires are at war. How? | 59 | The Question |
| **June 28th, 1914. A 19-year-old waits outside a shop in Sarajevo. His plan has already failed. Then a car takes a wrong turn and stops right in front of him. How could one wrong turn start a world war?** (gewählt als Gerüst, Satz 0–6; kürzere „You“-Varianten scorten höher, stellen aber den Thronfolger als „du“ dar, was sachlich schief ist; der Einstieg mitten im Geschehen an der Straßenecke trägt die Szene besser) | 31 (Länge) | The Question |
| In 1914, a driver took a wrong turn in Sarajevo. 37 days later, Europe was at war. Why? | 48 | The Question |

Alle Varianten in `hooks.txt` und `hooks2.txt`.

## Loop-Struktur
**Hauptfrage** (Satz 6, bei ca. 0:30; Einsatz vorher: 19-Jähriger mit Pistole, Plan gescheitert, Wagen hält vor ihm, Thronfolger, 10 Mio. Tote): Wie konnte eine falsche Abbiegung einen Weltkrieg auslösen? Beantwortet in Satz 89–95.
Hinweis: Die Hauptfrage fällt nach ca. 30 s; in den ersten 15 s trägt die offene Spannung („Plan gescheitert – aber jetzt hält der Wagen vor ihm“).

| Kapitel | Sätze | Einsatz / Frage | Falsche Fährte (fair) | Antwort und Re-Hook |
|---|---|---|---|---|
| Einstieg | 0–7 | Straßenecke, Princip, Wagen, Hauptfrage (6) | – | RE 7: „who was in that car, and why some people wanted him gone“ |
| 1 The Heir | 8–19 | Wer war er, warum ein Ziel? | „a cruel tyrant“ (16) | Reformideen, deshalb gefährlicher (17–18). RE 19: „who were they?“ |
| 2 The Conspirators | 20–30 | Wer waren die jungen Männer? | „professional operation“ (27) | „It was not“ – Teenager (28–29). RE 30: 6 am Fluss, der Wagen muss an allen vorbei |
| 3 The Bomb | 31–42 | Schaffen sie es? | Nr. 1 und 2 tun nichts; Bombe trifft (35–37) | Erzherzog unverletzt, Princip verpasst (38–41). RE 42: „why not leave the city?“ |
| 4 The Town Hall | 43–50 | Warum bleibt er? | Neuer Plan klingt sicher (46–47) | „No one told the drivers“ (49). RE 50: zurück ins offene Auto |
| 5 The Wrong Turn | 51–63 | Was passiert an der Brücke? | Sandwich-Mythos (56) | Wagen hält vor Princip, 2 Schüsse (55–61). RE 62–63: „not yet a world war … 37 days“ |
| 6 37 Days | 64–76 | Wie werden Schüsse zum Krieg? | Serbien nimmt fast alles an, Wilhelm: kein Kriegsgrund (71–72) | Wien genügt es nicht, Kriegserklärung (73–74). RE 75–76: „could have stayed small … chain“ |
| 7 The Chain | 77–88 | Warum blieb es nicht klein? | Italien im Bündnis (77) – bleibt draußen (86) | Bündnisse, Mobilmachung, Belgien, Großbritannien (78–87). RE 88: „really the wrong turn?“ |
| 8 The Answer | 89–99 | Hauptfrage | „nur die Abbiegung“ (88) | Chance, nicht Ursache; Brennstoff, 37 Tage Entscheidungen, Schuldfrage, Lunte (89–95); letztes Detail (96–99) |
| Abschluss | 100–101 | Nächstes Video (Pompeji, Nr. 10) | | Abo-Hinweis nur hier |

**Mini-Schleifen** (etwa alle 2 bis 3 Sätze): 2 („an hour ago, his plan failed“), 3–4, 7, 10, 13–14 („But Sarajevo was different“), 16–17, 18, 21–22, 24, 27–28, 30, 33–35 („But the third …“), 36, 39, 41, 44, 47–49, 52–53, 55, 56–57, 59–60, 62–63, 65–66, 69, 71–73, 75–76, 80–82, 86, 88, 92–93, 96 („one last detail“), 99.

**Prüfvermerk (story-loop, Audit 29.12.2026):**
- Jede Frage hat eine Antwort: Hauptfrage (6) → 89–95; „who was in that car“ (7) → 8–15; „why wanted him gone“ (7) → 16–18; „who were they, what did they want“ (19) → 20–30; „car would have to pass every one“ (30) → 33–41; „why not leave“ (42) → 43–45 (Krankenhausbesuch); „one problem nobody fixed“ (48) → 49; „old plan“ (50) → 52–55; „sandwich“ (56) → 57; „37 days“ (63) → 64–87; „Serbia's powerful friend“ (65) → 79; „could have stayed small“ (75) → 76–87; „really the wrong turn?“ (88) → 89–95; „one last detail“ (96) → 97–99.
- Nie zwei Kapitelfragen gleichzeitig offen: jede Kapitelfrage wird am Kapitelende gestellt, nachdem die vorige beantwortet ist (7, 19, 30, 42, 50, 63, 76, 88).
- Kein toter Satz: Hintergrundsätze (Reich, Sprachen, Annexion) hängen an offenen Fragen (wer, warum).
- Falsche Fährten fair: „cruel tyrant“ ist als Vermutung formuliert und sofort korrigiert; Sandwich-Mythos als verbreitete Geschichte benannt; Serbiens Antwort und Wilhelms Notiz sind echt.
- Gewalt altersgerecht: Schüsse nicht gezeigt (nur zwei kurze Lichtblitze, kein Schussgeräusch), keine Verletzungen, keine Wunden genannt; Explosion als Lichtschein und Rauch.
- Unsicheres gekennzeichnet: „around 20 people“ (Quellen 16–20), „about 10 million soldiers“, Zitate mit „According to people who were there“, „Some historians think“, „probably comes from a novel“, Schuldfrage „still argued about today“.

## Faktenprüfung
Geprüft per Websuche am 29.12.2026 (Wikipedia „Assassination of Archduke Franz Ferdinand“, „July Crisis“, „Gavrilo Princip“). Vor der Freigabe stichprobenartig gegenlesen.

| Satz | Aussage | Befund | Quelle |
|---|---|---|---|
| 0 | Sonntag, 28. Juni 1914, Sarajevo | belegt (28.6.1914 war ein Sonntag) | Wikipedia „Assassination …“ |
| 1, 97 | Princip 19 Jahre, unter 20 → keine Todesstrafe, 20 Jahre Haft | belegt (geb. 25.7.1894; Urteil 28.10.1914) | Wikipedia „Gavrilo Princip“ |
| 1, 55 | Princip vor Schillers Feinkostladen an der Lateinerbrücke | belegt | Wikipedia „Assassination …“ |
| 5 | 37 Tage bis zum Krieg der Großmächte (4.8.); ca. 10 Mio. tote Soldaten | belegt; Opferzahlen sind Schätzungen (gerundet) | Wikipedia „July Crisis“; Schulbuch-Standardwert |
| 8 | Franz Ferdinand, 50 (geb. 18.12.1863), Thronfolger | belegt | Wikipedia |
| 9 | Österreich-Ungarn über 50 Mio. Einwohner, über 10 Sprachen | belegt (Volkszählung 1910: ca. 51 Mio., 11 anerkannte Nationalitäten) | Schulbuch-Standardwert |
| 12–13 | Sophie Chotek, morganatische Ehe, am Hof zurückgesetzt | belegt | Wikipedia „Assassination …“ |
| 15 | Besuch als Generalinspektor der Armee (Manöver) | belegt | Wikipedia „Assassination …“ |
| 17–18 | Reformideen (mehr Rechte für slawische Völker), deshalb für Nationalisten gefährlich | in der Forschung vertreten, im Skript als „Some historians think“ | Wikipedia „Assassination …“ (Motive) |
| 21 | 1878 Besetzung, 1908 Annexion Bosniens | belegt | Wikipedia |
| 23–24 | Junges Bosnien; Sohn armer Bauern; von Tankosić als zu klein und schwach abgelehnt | belegt | Wikipedia „Gavrilo Princip“ |
| 25–26 | Schwarze Hand, Apis (Dimitrijević); 6 Bomben, 4 Pistolen, über geheime Wege nach Bosnien | belegt | Wikipedia „Assassination …“ |
| 29–30 | Meist Teenager; 6 Attentäter am Appel-Kai (koordiniert von Ilić) | belegt (Čubrilović 17, Popović 18, Princip/Čabrinović/Grabež 19) | Wikipedia „Assassination …“ |
| 33–37 | Mehmedbašić und Čubrilović handeln nicht; Čabrinović wirft gegen ca. 10:10, Bombe prallt vom Verdeck ab, explodiert unter dem nächsten Wagen | belegt | Wikipedia „Assassination …“ |
| 38 | 16–20 Verletzte; Sophie leichte Schramme | belegt | Wikipedia „Assassination …“ |
| 39 | Gift wirkte nicht, Miljacka nur ca. 13 cm tief | belegt | Wikipedia „Assassination …“ |
| 43–44 | Rede des Bürgermeisters; Protest des Erzherzogs („I come here as a guest …“) | belegt als Zeugenbericht, Wortlaut variiert | Wikipedia „Assassination …“ |
| 45–49 | Besuch der Verwundeten im Krankenhaus; Potiorek: geradeaus am Kai; Fahrer nicht informiert | belegt | Wikipedia „Assassination …“ |
| 50 | ca. 10:45 wieder im Wagen | belegt | Wikipedia „Assassination …“ |
| 52–55 | Erste Wagen biegen rechts in die Franz-Joseph-Straße, Lojka folgt, Potiorek ruft, Wagen hält | belegt | Wikipedia „Assassination …“ |
| 56–57 | Sandwich-Geschichte ohne Quelle, vermutlich aus Roman (2001, „Twelve Fingers“) | belegt | Wikipedia „Assassination …“ |
| 59–61 | Beide zunächst aufrecht; „Sophie, don't die! Live for our children!“ (Harrach); beide tot vor 11:30 | belegt | Wikipedia „Assassination …“ |
| 64–68 | Wien beschuldigt Serbien; 5./6. Juli „Blankoscheck“ Wilhelms II. | belegt | Wikipedia „July Crisis“ |
| 69–70 | 23. Juli Ultimatum, 48 Stunden; Forderung nach Beteiligung österreichischer Organe an der Untersuchung in Serbien | belegt | Wikipedia „July Crisis“ |
| 71–73 | Antwort 25. Juli nimmt fast alles an, Vorbehalte (v. a. Punkt 6); Wilhelm: „jeder Grund zum Krieg entfällt“ | belegt; Wilhelms Notiz als sinngemäß eingeblendet | Wikipedia „July Crisis“ |
| 74 | 28. Juli Kriegserklärung an Serbien | belegt | Wikipedia „July Crisis“ |
| 77–78 | Dreibund (D, Ö-U, Italien); Russland–Frankreich, Großbritannien als Partner (Entente) | belegt | Schulbuch-Standardwissen |
| 79–85 | 30.7. Generalmobilmachung Russlands; Schlieffen-Plan; 1.8. Krieg gegen Russland, 3.8. gegen Frankreich, 4.8. Einmarsch in Belgien und britische Kriegserklärung (Londoner Vertrag 1839) | belegt | Wikipedia „July Crisis“ |
| 86 | Italien bleibt 1914 neutral | belegt (Kriegseintritt 1915 auf Seiten der Entente) | Standardwissen |
| 87 | 5 Großmächte im Krieg (D, Ö-U, Russland, Frankreich, Großbritannien) | belegt | – |
| 93 | Fischer (1961): Hauptschuld Deutschland; Clark (2012): „Schlafwandler“ | belegt | Wikipedia „July Crisis“ (Historikerdebatte) |
| 98 | Princip stirbt 28.4.1918 an Tuberkulose (Theresienstadt) | belegt | Wikipedia „Gavrilo Princip“ |
| 99 | Wagen im Heeresgeschichtlichen Museum Wien | belegt | Wikipedia „Assassination …“ |
| 100 | Nächstes Video: Pompeji (Thema 10) | Themenplan Nr. 10 | `themenplan.json` |

### Links
- https://en.wikipedia.org/wiki/Assassination_of_Archduke_Franz_Ferdinand
- https://en.wikipedia.org/wiki/July_Crisis
- https://en.wikipedia.org/wiki/Gavrilo_Princip

Hinweis: Clark und Fischer sind über Wikipedia („July Crisis“) zitiert, nicht selbst eingesehen. Einwohnerzahl Österreich-Ungarns und Bündnisdaten nach Schulbuch-Standardwissen, nicht eigens nachgeschlagen.

## Musik
Pixabay-Titel laut `produktion/sounds/LIZENZEN.md`, Abschnitte in `ton.py`. Am 29.12.2026 alle fünf Seiten abgerufen (Web-Abruf aus der Cloud): weiterhin „Free for use under the Pixabay Content License“, kein „Content ID Registered“, keine KI-Kennzeichnung.

## Stimme und Bild (29.12.2026)
- Stimme (GitHub Actions „Stimme“, 1 Gemini-Anfrage): **7:29 min** (448,8 s) bei 1.379 Wörtern (ca. 184 Wörter/min). Satzprüfung: nichts auffällig, keine Sätze neu erzeugt (niedrigste Ähnlichkeit 0,80, Satz 83).
- Standbilder geprüft: je Satz eine Aufnahme (102) in 12 Kontaktbögen, dazu Bombenwurf, Abbiegung, Kapitelkarten; danach zwei Runden Nachkontrolle. Zusätzlich automatische Prüfung jedes Bildes im Abstand 0,5 s: kein Text näher als 90 px am Rand, nichts im Untertitelbereich (y > 940).
- Korrigiert: Etikett über Überschrift (Einstieg, Rathaus, Museum), Stadtplan zu klein und Beschriftungen über Punkten/Routen (Plan vergrößert, Beschriftungen versetzt, „Appel Quay“ ausgeblendet, solange Routen gezeigt werden), Kapitelkarten 7 und 8 zur falschen Zeit und Kapitel 4 fehlte (jetzt an den Kapitelanfängen aus `kapitel.json`, mit kräftiger Abdunklung), Autos in der Abbiegeszene zu schnell (jetzt an „turned“ und „followed“ gekoppelt), Wagen fuhr über den Bombenwerfer (Menge jetzt hinter dem Wagen), Schmuggelkarte zu früh, Kronleuchter über der Unterzeile, Pflaster und Fluss scheinen durch (Ebenen deckend), Italien-Beschriftung, Historiker-Kästen zu schmal, zu breite Überschriften verkleinert.
- Gewalt: Schüsse nur als zwei kurze Lichtblitze, kein Schussgeräusch; Bombe als Lichtschein und Rauch.
- Effekte: 55 aus der CC0-Sammlung, 55 verschiedene, `sfx_pruefen.py` ohne Fehler (1 Hinweis: „war drums“ schon in Video 4).
- Titel „One Wrong Turn in 1914: How World War I Began“ (title.py 98/100; Planungstitel ohne Zahl 90/100). Vorschaubild „37 DAYS LATER“ (nicht aus dem Titel).
- Kapitel aus den echten Satzzeiten (je 0,6 s vor Satzbeginn): 0:00, 0:55, 1:57, 2:54, 3:38, 4:09, 4:59, 5:50, 6:33.
