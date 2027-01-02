# Video 11: The Night the Berlin Wall Fell (Englisch)

Thema 11 aus `produktion/themenplan.json` (Mauerfall 1989, Kl. 10). Gesprochener Text Satz für Satz in `audio/saetze.txt` (108 Sätze, 1.428 Wörter; Video 9: 1.379 Wörter = 7:29, Video 10: 1.520 = 9:25, daher Mittelwert angesetzt). Kapitelanfänge in `audio/kapitel.json`.
Erstellt im automatischen Durchlauf am 02.01.2027.

Hauptfrage laut Themenplan: Wie fiel die Mauer in einer Nacht, und warum durch einen Versprecher?

## Hook (yt-script, hookscore.py)
| Hook | Score | Formel |
|---|---|---|
| It's 11:30 at night. You guard the Berlin Wall, and 20,000 people want through. Nobody tells you what to do. What now? | 65 | – |
| You are a border guard in Berlin, 1989. 20,000 people shout "Open the gate!" You have no orders. … | 61 | – |
| You are a border guard. Thousands shout "Open the gate!" Your boss says nothing. … | 58 | The Mistake |
| Berlin, November 9, 1989, almost midnight. 20,000 people push against a gate … | 57 | The Statistic |
| The Berlin Wall was meant to stand for 100 years. It lasted 28. … | 50 | The Question |
| In 1989 a politician said 2 words by mistake. 6 hours later … | 49 | The Question |
| A wall stood for 28 years. It fell in one night … | 43 | The Question |
| Why did the Berlin Wall fall in just one night? | 39 | The Question |

Gewählt: Siegervariante (65), umgesetzt in Satz 0–4 (Ort, Uhrzeit, Du-Perspektive als Offizier, „Open the gate!“, keine Befehle, „What now?“). Statt „20,000“ im Hook „thousands“, weil die 20.000 erst nach der Öffnung gezählt wurden (Satz 92). Hauptfrage ausformuliert in Satz 7 (ca. 0:30). Alle Varianten in `hooks.txt`.

## Loop-Struktur
**Hauptfrage** (Satz 7, Einsatz vorher: du, bewaffnete Männer, Menge, keine Befehle): Wie konnte die Mauer in einer Nacht fallen, und warum begann es mit einem Fehler im Fernsehen? Beantwortet in Satz 95–101; „What now?“ (Satz 4) beantwortet in Satz 88–91 (Jäger öffnet).

| Kapitel | Sätze | Einsatz / Frage | Falsche Fährte (fair) | Antwort und Re-Hook |
|---|---|---|---|---|
| Einstieg | 0–8 | Bornholmer Straße 23:30, Menge, keine Befehle, „What now?“, Hauptfrage | – | RE 8: „the night the Wall was built“ |
| 1 Barbed Wire Sunday | 9–24 | Wozu war die Mauer da? | Offizieller Name „Schutzwall“ gegen Feinde im Westen (14–15) | Türme und Todesstreifen zeigen nach innen (16–18); Zahlen (19–21); Honecker „100 Jahre“ (22), „Ten months later, it was open“ (23). RE 24: „So what changed?“ |
| 2 The First Crack | 25–36 | Wo bricht es zuerst? | „If the unhappy people could simply go, the rest would stay quiet, right?“ (32–33) | „The opposite happened“ (34–35). RE 36: Kirche in Leipzig |
| 3 We Are the People | 37–49 | Wird in Leipzig geschossen? | Angst vor der „chinesischen Lösung“, bewaffnete Kräfte (39–42) | Rückzug, niemand erschossen (44–45); Honecker weg, Alexanderplatz (46–47). RE 48–49: „His answer was a piece of paper“ |
| 4 The Note | 50–60 | War die neue Regel der Plan, die Mauer zu öffnen? | „So was this the plan to open the Wall?“ (54) | „Not quite“: 4 Uhr früh, Visum, geordnete Schlange (55–58). RE 59–60: Zettel an Schabowski, niemand sagt ihm von der Sperrfrist |
| 5 The Press Conference | 61–73 | Was sagt Schabowski? | Langweilige Stunde (62) | „Immediately, without delay“ (68), „It was a mistake“ (69). Mini: „enough to open the Wall? Not on its own“ (70–72). RE 73: Fernsehen |
| 6 Bornholmer Street | 74–94 | Wie wird aus Worten eine Menge, und was tut Jäger? | Ventil: einige durchlassen, Pässe stempeln (85–87) | Ventil reicht nicht, zu viele Menschen (88); Jäger entscheidet selbst, öffnet (89–91); 20.000 in 45 min, alle Übergänge offen (92–94) |
| 7 The Answer | 95–103 | Hauptfrage | „Slip of the tongue“ als alleinige Ursache (96–97) | Funke und Feuer (96–99), kein Befehl von oben, kein Schuss (100–101); Einheit 1990 (102), Pflastersteine heute (103) |
| Abschluss | 104–107 | Nächstes Video: Die Mauern von Jericho (Thema 12) | | Abo-Hinweis nur hier |

**Mini-Schleifen** (etwa alle 2 bis 3 Sätze): 3–4, 5–6, 10–11, 14–16, 19–21, 22–23, 25, 28–29, 30–31, 32–34, 38–39, 41–42, 44–45, 48–49, 51, 53–55, 57–58, 60, 62–63, 66–67, 70–72, 76–78, 79–80, 83–84, 85–87, 89–90, 93, 96–97, 100–101, 104.

**Prüfvermerk (story-loop, Audit 02.01.2027):**
- Jede Frage hat eine Antwort: „What now?“ (4) → 88–91; Hauptfrage (7) → 95–101; Zweck der Mauer (15–16) → 17–18; „So what changed?“ (24) → 25–31 (Reformen, Ungarn, Prag); „the rest would stay quiet, right?“ (33) → 34–35; „Would the same happen in Leipzig?“ (42) → 44–45; Krenz’ Antwort (48–49) → 50–53; „the plan to open the Wall?“ (54) → 55–58; Schabowski ohne Sperrfrist (60) → 66–69; „When does this start?“ (66) → 68; „enough to open the Wall?“ (70) → 71–79; „What turned his words into a crowd“ (73) → 74–82; Jägers Vorgesetzte (83) → 84; Ventil (85–87) → 88; Jericho (105–106) → nächstes Video (angekündigt, gehört nicht zur Hauptfrage).
- Nie zwei Kapitelfragen gleichzeitig offen: jede Kapitelfrage wird am Kapitelende gestellt, nachdem die vorige beantwortet ist (8, 24, 36, 49, 60, 73, 94).
- Kein toter Satz: Hintergrund (12–13) erklärt, warum West-Berlin eine Insel war (nötig für Klasse 5–13) und hängt an der offenen Frage „Wozu die Mauer?“; Zahlen (19–21) stehen erst nach dem Einsatz.
- Falsche Fährten fair: offizieller Name ist echt (14); „the rest would stay quiet“ war eine echte Erwartung, sofort widerlegt; Angst in Leipzig war real (bewaffnete Kräfte, Tiananmen im Juni 1989); „the plan to open the Wall?“ wird mit den echten Bedingungen (Sperrfrist, Visum) beantwortet.
- Gewalt altersgerecht: Tote an der Mauer nur als Zahl; China nur als „violently crushed a protest“, nichts gezeigt.
- Unsicheres gekennzeichnet: „an estimated 20,000“, „at least 140“, „around 5,000“, „would probably have opened“ (Gegenfrage), „Tens of thousands“, „hundreds of thousands“ (Alexanderplatz: Schätzungen 200.000 bis 1 Million).
- Zitate: „Open the gate!“ (Ruf „Tor auf!“), „We are the people!“ („Wir sind das Volk!“), Schabowski „As far as I know, immediately, without delay“ („Das tritt nach meiner Kenntnis … sofort, unverzüglich“), Friedrichs „The gates in the Wall stand wide open“ – übersetzt, Wortlaut belegt.

## Faktenprüfung
Geprüft per Websuche und Wikipedia am 02.01.2027 (en: „Fall of the Berlin Wall“, „Berlin Wall“, „Günter Schabowski“, „Harald Jäger“, „Bornholmer Straße border crossing“, „Monday demonstrations in East Germany“; de: „Mauerfall“; Opferzahlen: ZZF Potsdam / Gedenkstätte Berliner Mauer; Honecker-Zitat: Bundesregierung, evangelisch.de; Tagesthemen: Das Parlament 2009). bpb.de und chronik-der-mauer.de sind aus der Cloud nicht erreichbar (nur über Suchergebnisse zitiert).

| Satz | Aussage | Befund | Quelle |
|---|---|---|---|
| 0, 88 | Bornholmer Straße, 9.11.1989, ca. 23:30 | belegt (Jäger öffnet gegen 23:30; ältere Angabe 22:45 für andere Stelle) | en/de Wikipedia „Harald Jäger“, „Mauerfall“ |
| 1 | Rufe „Tor auf!“ | vielfach berichtet | NPR 2014 (Jäger), Zeitzeugen |
| 3, 83–84 | Jäger ruft Vorgesetzte an, soll Leute zurückschicken | belegt (Ziegenhorn) | en Wikipedia „Harald Jäger“ |
| 6 | Mauer stand 28 Jahre (1961–1989) | belegt | en Wikipedia „Berlin Wall“ |
| 9 | Nacht zum 13.8.1961, Stacheldraht | belegt | en Wikipedia „Berlin Wall“ |
| 14–15 | „Antifaschistischer Schutzwall“ | belegt | en Wikipedia „Berlin Wall“ |
| 19 | vor 1961 ca. 3,5 Mio., ca. 20 % | belegt | en Wikipedia „Berlin Wall“ |
| 20 | ca. 155 km, 302 Wachtürme (1989) | belegt | en Wikipedia „Fall of the Berlin Wall“ |
| 21 | ca. 5.000 Fluchten (5.075 nach West-Berlin), mind. 140 Tote | belegt | de Wikipedia „Mauerfall“; ZZF/Gedenkstätte (140) |
| 22 | Honecker Januar 1989: „in 50 und auch in 100 Jahren, wenn die Gründe nicht beseitigt sind“ | belegt (19.1.1989, manche Quellen 18.1.) | Bundesregierung „Honeckers mutige Vorhersage“; evangelisch.de |
| 26 | Gorbatschow, Reformen, keine Panzer gegen Verbündete | vereinfacht (Abkehr von der Breschnew-Doktrin) | Standardwissen, en Wikipedia „Fall of the Berlin Wall“ |
| 27 | Mai 1989 Ungarn baut Grenzzaun ab | belegt (ab 2.5.1989) | en Wikipedia „Fall of the Berlin Wall“ |
| 28 | 11.9.1989 Ungarn öffnet Grenze für DDR-Bürger | belegt (Nacht 10./11.9.) | Bundesregierung „Ungarn öffnet seine Grenze“ |
| 29 | Zehntausende in wenigen Tagen | Schätzung (RFE/RL: ca. 70.000) | RFE/RL |
| 30–31 | Prager Botschaft, Tausende; 30.9. Genscher auf dem Balkon | belegt (ca. 4.000 laut bpb, andere Angaben höher) | en Wikipedia; bpb (Suchergebnis) |
| 37 | Montagsgebete Nikolaikirche, Demos ab 4.9. | belegt | en Wikipedia „Monday demonstrations“ |
| 38 | 9.10.: ca. 70.000 | belegt (Angaben 40.000–70.000) | en Wikipedia „Monday demonstrations“ |
| 40 | Polizei, Armee, Kampfgruppen in der Stadt | belegt (Gewalt war genehmigt) | en Wikipedia „Monday demonstrations“ |
| 41 | Tiananmen Juni 1989, DDR-Führung verteidigt es | belegt (Volkskammer-Erklärung 8.6.1989) | Standardwissen; en Wikipedia |
| 43 | „Wir sind das Volk!“ | belegt | en Wikipedia „Monday demonstrations“ |
| 44–45 | Örtliche Führung ohne Befehle aus Berlin, Rückzug, friedlich | belegt | en Wikipedia „Monday demonstrations“ |
| 46 | 18.10. Honecker tritt zurück, Krenz | belegt (Politbüro 17.10., ZK 18.10.) | en Wikipedia „Fall of the Berlin Wall“; de „Mauerfall“ |
| 47 | 4.11. Alexanderplatz, Hunderttausende | belegt (Schätzungen bis 1 Mio.) | de Wikipedia „Mauerfall“ |
| 50–51 | 6.11. Entwurf Reisegesetz, scharf kritisiert | belegt | de Wikipedia „Mauerfall“ |
| 52–53 | 9.11. morgens neue Übergangsregelung (Oberst Lauter u. a.); Reisen und ständige Ausreise über alle Übergänge | belegt | de Wikipedia „Mauerfall“ |
| 56 | Veröffentlichung am 10.11. um 4 Uhr (Sperrfrist) | belegt | de Wikipedia „Mauerfall“ |
| 57 | Antrag/Visum bei der Volkspolizei | belegt (Anträge bei Pass- und Meldestellen) | en Wikipedia „Fall of the Berlin Wall“ |
| 59–60 | Krenz gibt Schabowski den Zettel; Schabowski nicht bei den Beratungen, Sperrfrist nicht genannt | belegt | en Wikipedia „Günter Schabowski“; de „Mauerfall“ |
| 61–62 | Pressekonferenz ab 18 Uhr, live, knapp 1 Stunde | belegt | en Wikipedia „Fall of the Berlin Wall“ |
| 63 | 18:53 Frage von Riccardo Ehrman (ANSA) | belegt | en/de Wikipedia |
| 65 | ständige Ausreise über alle Übergänge, auch nach West-Berlin | belegt (Punkt 3 des Zettels) | en/de Wikipedia |
| 66–68 | „Wann tritt das in Kraft?“ – „nach meiner Kenntnis … sofort, unverzüglich“ | belegt | en Wikipedia „Fall of the Berlin Wall“ |
| 72 | Grenztruppen nicht informiert | belegt | de Wikipedia „Mauerfall“ |
| 74 | dpa-Meldung 19:04 | belegt | en Wikipedia „Fall of the Berlin Wall“ |
| 75 | Tagesschau 20 Uhr als Aufmacher | belegt | en Wikipedia „Fall of the Berlin Wall“ |
| 76 | Die meisten DDR-Bürger sahen Westfernsehen | belegt (außer „Tal der Ahnungslosen“) | Standardwissen |
| 77 | Tagesthemen 22:42, Friedrichs: „Die Tore in der Mauer stehen weit offen.“ | belegt | Das Parlament 2009; de Wikipedia „Mauerfall“ |
| 81 | Jäger, Stasi-Offizier, Leiter der Passkontrolle | belegt | en Wikipedia „Harald Jäger“ |
| 82 | Tausende vor dem Übergang | belegt | en Wikipedia „Bornholmer Straße border crossing“ |
| 85–87 | 21:20 erste Ausreisen, Stempel ungültig = Ausbürgerung, ohne ihr Wissen | belegt | en Wikipedia „Bornholmer Straße border crossing“; de „Mauerfall“ |
| 88–91 | Jäger öffnet aus eigenem Entschluss, Kontrollen eingestellt | belegt | en/de Wikipedia |
| 92 | ca. 20.000 zwischen 23:30 und 0:15 über die Bösebrücke | belegt („geschätzt“) | de Wikipedia „Mauerfall“; en „Bornholmer Straße border crossing“ |
| 93 | bis Mitternacht alle Berliner Übergänge offen | belegt | de Wikipedia „Mauerfall“ |
| 94 | 10.11. Millionen Besucher; 100 DM Begrüßungsgeld | belegt | de Wikipedia „Mauerfall“; Bundesregierung „Tag eins nach dem Mauerfall“ |
| 100 | Öffnung ohne zentralen Befehl | belegt | de Wikipedia „Mauerfall“ |
| 101 | in der Nacht kein Schuss | belegt (friedliche Öffnung) | en/de Wikipedia |
| 102 | 3.10.1990 Einheit (339 Tage später) | belegt | en Wikipedia „Fall of the Berlin Wall“ |
| 103 | Doppelte Pflastersteinreihe markiert den Mauerverlauf | belegt | Standardwissen (Berlin, Mauerweg) |
| 105 | Nächstes Video: Jericho (Thema 12) | Themenplan Nr. 12 | `themenplan.json` |

### Links
- https://en.wikipedia.org/wiki/Fall_of_the_Berlin_Wall
- https://de.wikipedia.org/wiki/Mauerfall
- https://en.wikipedia.org/wiki/Berlin_Wall
- https://en.wikipedia.org/wiki/G%C3%BCnter_Schabowski
- https://en.wikipedia.org/wiki/Harald_J%C3%A4ger
- https://en.wikipedia.org/wiki/Bornholmer_Stra%C3%9Fe_border_crossing
- https://en.wikipedia.org/wiki/Monday_demonstrations_in_East_Germany
- https://zzf-potsdam.de/en/research/projects/victims-at-the-berlin-wall
- https://www.bundesregierung.de/breg-de/schwerpunkte/deutsche-einheit/honeckers-mutige-vorhersage-459118
- https://www.npr.org/sections/parallels/2014/11/06/361785478/the-man-who-disobeyed-his-boss-and-opened-the-berlin-wall

## Musik
Pixabay-Titel laut `produktion/sounds/LIZENZEN.md`, Abschnitte in `ton.py`. Prüfung siehe unten.
Am 02.01.2027 alle fünf Seiten abgerufen (Web-Abruf aus der Cloud): weiterhin „Free for use under the Pixabay Content License“, kein „Content ID Registered“, keine KI-Kennzeichnung.

## Stimme und Bild (02.01.2027)
- Stimme (GitHub Actions „Stimme“, 1 Gemini-Anfrage): **8:08 min** (488,1 s) bei 1.428 Wörtern (ca. 176 Wörter/min). Satzprüfung: nichts auffällig, keine Sätze neu erzeugt (niedrigste Ähnlichkeit 0,83, Satz 42).
- Standbilder geprüft: je Satz eine Aufnahme am Satzende (108, 9 Kontaktbögen) und je Satz eine in der Satzmitte (108, 9 Kontaktbögen), dazu Nachkontrollen der korrigierten Stellen.
- Korrigiert: Hauptfrage zu breit (jetzt dreizeilig), Überschriften zu breit („10 months later“, Karte „one-party state“), Kartenbeschriftungen überlappt (Berlin/East Germany, Sopron/Budapest/Vienna, Übergänge auf der Berlin-Karte), Ungarn-Karte mit schwarzem Rand (Kamera), Berlin-Karte ragte in den Untertitelbereich und an die Überschrift, leere Bilder („something fast“ jetzt über dem Alexanderplatz, „West TV“ und „they went to see“ mit Straße, 21:20 Uhr jetzt am Übergang), Kacheln 5.000/140 zu schmal, Liste im Antwortkapitel zu nah am Untertitel, Zeitangabe unter dem Schabowski-Zitat entfernt (18:57 nicht sicher belegt).
- Gewalt altersgerecht: keine Waffen im Einsatz, China nur als Text, Tote nur als Zahl.
- Effekte: 57 aus der CC0-Sammlung, 57 verschiedene, `sfx_pruefen.py` ohne Fehler (8 Hinweise: Effekte schon in früheren Videos benutzt).
- Titel „Berlin 1989: The Night the Wall Fell“ (title.py 100/100; Planungstitel „The Night the Berlin Wall Fell“ 90/100, ohne Zahl). Vorschaubild „OPEN THE GATE!“ (nicht aus dem Titel, title.py: verschiedene Wörter).
- Kapitel aus den echten Satzzeiten (je 0,6 s vor Satzbeginn): 0:00, 0:59, 2:41, 3:43, 4:31, 5:13, 5:57, 7:15.
