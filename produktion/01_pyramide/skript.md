# Video 1: How Did They Build the Great Pyramid? (ca. 8 min, Englisch)

Thema 1 aus `produktion/themenplan.json`. Gesprochener Text Satz für Satz in `audio/saetze.txt` (969 Wörter; fertige Stimme 6:51 min (Algenib, Tempo 0.93). Satz 62 (Herodot) einzeln neu erzeugt (patch_62.wav), weil „a hundred thousand“ falsch gesprochen wurde.

## Hook (yt-script, hookscore.py)
| Hook | Score | Formel |
|---|---|---|
| **How do you lift a stone heavier than a car 146 metres into the sky, without cranes or engines? The Egyptians did it about two million times.** (gewählt, im Skript leicht ergänzt) | 50 | The Question |
| How would you lift a stone heavier than a car 146 metres high without cranes or engines? Get it wrong and the whole pyramid collapses. … | 46 | The Question |

Alle Varianten stehen in `hooks.txt` und `hooks2.txt`. Hinweis: Der Scorer ist auf Ratgeber-Kanäle geeicht („you“, Kosten). Für Geschichtsvideos liegen die Werte deshalb niedrig. Gewählt ist die Frage-Formel, weil sie den Titel sofort bestätigt und die Hauptfrage öffnet.

## Loop-Struktur (CLAUDE.md, drei Ebenen)
**Hauptfrage** (Satz 1–4): Wie hoben Menschen ohne Maschinen solche Steine, und wer tat die Arbeit? Beantwortet in Satz 76–80.

| Kapitel | Sätze | Einsatz / Frage | Falsche Fährte | Antwort und Re-Hook |
|---|---|---|---|---|
| 1 Der Auftrag | 5–12 | STAKE: Khufu, ca. 20 Jahre, Tod vor Fertigstellung gefährdet das Jenseits | – | Q: „So how do you even start?“ |
| 2 Der Stein | 13–23 | Q: Woher kommen 2,3 Mio. Blöcke? | FAKE: Steine durch die Wüste geschleift | Antwort: Kern aus dem Steinbruch vor Ort. RE: Feiner Kalkstein und Granit liegen jenseits des Nils. Wie rüber? |
| 3 Merers Tagebuch | 24–35 | Q: Transport über den Fluss | – (Hinweis: „nobody could say for sure“) | Antwort: Boote, Kanäle, Hafen. RE: Der Nil ist heute weit weg. Wie kamen die Boote hin? |
| 4 Der verlorene Nilarm | 36–43 | Q: Wasserweg nach Giza | – | Antwort: Ahramat-Arm (2024). RE: „lifting them up“ |
| 5 Rampen | 44–60 | Q: Wie nach oben? | FAKE: „Einfach eine Rampe“, doch die Form ist unbekannt | Ehrliche Antwort: Rampen sicher, Form offen. Hatnub zeigt Seile und Pfosten. RE: „it needed people. So who were they?“ |
| 6 Die Arbeiter | 61–75 | Q: Wer baute die Pyramide? | FAKE: Herodot, Filme, Sklaven unter der Peitsche | Antwort: Arbeiterstadt, Gräber, Teamnamen („Companions of Khufu“) |
| Auflösung | 76–83 | Hauptfrage beantwortet (Stein vor Ort, Boote, Rampen, Arbeiter) | | Schlussbild: Die Arbeiter kehren ins Licht zurück |
| Abschluss | 84–86 | RE: nächstes Video (Rom) | | Abo-Hinweis nur hier (CLAUDE.md) |

**Mini-Schleifen:** etwa alle 3 bis 5 Sätze eine kleine offene Frage oder ein „but“ (Satz 12, 18, 23, 36, 39, 47–50, 59, 62).
**Prüfung:** Jede gestellte Frage wird beantwortet. Einzige Ausnahme ist die genaue Form der Rampen. Das Skript sagt offen „nobody knows every detail“, es bleibt also keine Frage hängen. Kein toter Satz.

## Faktenprüfung
| Aussage | Befund | Quelle |
|---|---|---|
| Khufu, ca. 2560 v. Chr., Bauzeit ca. 20 Jahre | Datierungen schwanken (Regierungszeit ca. 2589–2566 v. Chr.). Im Skript „around“ und „about“ | Wikipedia „Great Pyramid of Giza“; History.com „How long did it take to build the Great Pyramid“ |
| Ursprünglich ca. 146 m hoch, ca. 2,3 Mio. Blöcke | Schätzung, im Skript „about“ | Wikipedia; Smarthistory „Pyramid of Khufu“ |
| Höchstes Bauwerk ca. 3.800 Jahre, bis Lincoln Cathedral | belegt; Jahr des Turms je nach Quelle ca. 1300 bis 1311, deshalb im Skript ohne Jahreszahl | Wikipedia |
| Kern aus Steinbruch in Giza, Verkleidung aus Tura-Kalkstein, Granit aus Assuan | belegt | Wikipedia; Merer-Tagebuch |
| Merer-Tagebuch: 2013 in Wadi al-Jarf (Team Pierre Tallet), älteste beschriftete Papyri, Mannschaft ca. 200, Kalkstein aus Tura per Boot nach Giza, Kanäle und Hafen | belegt; Datierung schwankt je nach Quelle | Wikipedia „Diary of Merer“; National Geographic „Red Sea Scrolls“; LRB (Cioffi) |
| Rundfahrt dauerte nur wenige Tage | Schätzung: 2–3 Rundfahrten pro 10 Tage | arXiv 2411.08061 „Timekeeping at Akhet Khufu“ |
| Ahramat-Nilarm entlang der Pyramidenfelder | Ghoneim u. a. 2024, Communications Earth & Environment 5, 233 | nature.com s43247-024-01379-7; National Geographic |
| Rampen, Form unbekannt (gerade, spiralförmig, innen) | Forschungsstand: mehrere Theorien | allgemeine Darstellung; im Skript als offen gekennzeichnet |
| Hatnub-Rampe mit Treppen und Pfostenlöchern, Khufu-Inschriften | Fund 2018 (Liverpool, IFAO). Bezug zu Giza ist unbelegt, im Skript „We do not know yet“ | Archaeology.org 31.10.2018; History.com; Scientific American |
| Herodot: 100.000 Arbeiter; heute geschätzt 20.000–30.000 | belegt als Schätzung | Harvard Magazine „Who Built the Pyramids?“ (2003); PBS NOVA |
| Arbeiterstadt mit Bäckereien, Brot und Bier, Fleisch, Gräber nahe der Pyramide; keine Sklaven | Lehner und Hawass. Die These „keine Sklaven“ ist Forschungsmeinung, im Skript als Befund der Ausgräber erzählt | Harvard Magazine; PBS NOVA „Excavating the Lost City“ |
| Teils Fachleute ganzjährig, teils Bauern im Wechsel | im Skript mit „perhaps“ | PBS NOVA (Lehner, Hawass) |
| Teamnamen in den Entlastungskammern, „Companions of Khufu“ | Mainstream-Ägyptologie hält sie für echt (Vyse 1837 fand sie). Fälschungsvorwurf ist eine Randthese | Wikipedia „Howard Vyse“ |

Für Schüler: keine Gewalt; die „Sklaven unter der Peitsche“ werden nur als widerlegtes Klischee genannt.

### Links
- https://en.wikipedia.org/wiki/Great_Pyramid_of_Giza
- https://en.wikipedia.org/wiki/Diary_of_Merer
- https://www.nationalgeographic.com/premium/article/red-sea-scrolls-pyramids-egypt
- https://arxiv.org/abs/2411.08061
- https://www.nature.com/articles/s43247-024-01379-7
- https://archaeology.org/news/2018/10/31/181031-egypt-quarry-ramp/
- https://www.harvardmagazine.com/2003/07/who-built-the-pyramids-html
- https://www.pbs.org/wgbh/nova/article/lehner-giza
- https://www.history.com/articles/how-long-did-it-take-to-build-the-great-pyramid
- https://smarthistory.org/pyramid-of-khufu
- https://en.wikipedia.org/wiki/Howard_Vyse
