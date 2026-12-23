"""Video 4 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), Effekte aus der CC0-Sammlung und synthetisierte Geräusche.
Aufruf: python produktion/04_david/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

S.VIDEO = '04_david'
T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(8, 1.0), 'hook', 30, 0),               # Tal, Riese, Hauptfrage
    (st(8, 1.0), st(26, 1.0), 'antike', 60, 0),   # Kapitel 1-2: Tal, Seevölker, Philister
    (st(26, 1.0), st(40, 1.0), 'spannung', 120, 0),  # Kapitel 3: der Riese
    (st(40, 1.0), st(51, 1.0), 'ruhig', 200, 0),  # Kapitel 4: der Hirte
    (st(51, 1.0), st(64, 1.0), 'spannung', 400, 0),  # Kapitel 5: Schleuder und Kampf
    (st(64, 1.0), st(81, 1.0), 'ruhig', 500, 0),  # Kapitel 6: Funde
    (st(81, 1.0), st(87), 'traurig', 200, 0),     # Kapitel 7: Antwort
    (st(87), DUR + 1, 'antike', 400, 0),          # Twist, Ausblick
]


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .4)
    for i in (8, 15, 26, 40, 51, 64, 81): S.dumpf(b, T(i) - .5, .9)
    # Einstieg: Tal am Morgen, Steine, Heer, der Riese fordert heraus
    S.wind(b, 0, st(4, .5), .2)
    S.effekt(b, wort('stones', 0) - .1, 'stone drop', 'stones', amp=.35)
    S.effekt(b, wort('valley', 1) - .3, 'wind desert', 'valley', amp=.3, laenge=6)
    S.effekt(b, wort('army', 1) - .2, 'marching army', 'army', amp=.25, laenge=4)
    S.effekt(b, T(3) - .2, 'war drums', 'loses', amp=.3, laenge=4)
    S.effekt(b, T(6) - .3, 'riser cinematic', 'fight', amp=.3, laenge=4)
    # Kapitel 1: das Tal, zwei Heere, Bach, das Meer
    S.effekt(b, wort('army', 9) - .2, 'crowd murmur', 'army', amp=.25, laenge=4, pan=-.4)
    S.effekt(b, wort('Philistines', 10) - .2, 'chainmail', 'Philistines', amp=.25, pan=.4, laenge=3)
    S.effekt(b, wort('stream', 11) - .3, 'river stream', 'stream', amp=.2, laenge=4)
    S.papier(b, T(13) - .1, 1.0, .35)
    S.effekt(b, wort('sea', 14) - .4, 'ocean waves', 'sea', amp=.35, laenge=6)
    # Kapitel 2: Seevölker, Tempelrelief, Städte, Keramik, DNA
    S.effekt(b, wort('attacked', 15) - .2, 'battle horn', 'attacked', amp=.3, laenge=3)
    S.effekt(b, wort('carved', 16) - .2, 'stone scrape', 'carved', amp=.3, laenge=3)
    for k, tok in enumerate(('Gaza', 'Ashkelon', 'Ashdod', 'Ekron', 'Gath')): S.ping(b, wort(tok, 19) - .1, .2, 660 + k * 60, (k - 2) * .3)
    S.effekt(b, wort('pottery', 20) - .2, 'pottery', 'pottery', amp=.35, laenge=2.5)
    S.effekt(b, wort('studied', 21) - .2, 'page turn', 'studied', amp=.3, laenge=2)
    S.zaehler_ticks(b, T(22) - .1, T(22) + 1.0, .14, .06)
    S.dumpf(b, wort('Gath', 25) - .2, .5)
    # Kapitel 3: der Riese, Rüstung, Speer, Größe, Schriftrolle, Angst
    S.effekt(b, wort('scales', 27) - .3, 'armor movement', 'scales', amp=.35, laenge=3)
    S.effekt(b, wort('spear', 28) - .2, 'sword draw', 'spear', amp=.25)
    S.effekt(b, wort('walked', 28) - .1, 'footsteps gravel', 'walked', amp=.3, laenge=3)
    S.zaehler_ticks(b, wort('6', 30) - .2, wort('6', 30) + 1.4, .14, .08)
    S.effekt(b, wort('scroll', 34) - .3, 'scroll unroll', 'scroll', amp=.35, laenge=3)
    S.effekt(b, wort('Greek', 35) - .2, 'book pages', 'Greek', amp=.25, laenge=2)
    S.zaehler_ticks(b, T(36) - .1, T(36) + 1.2, .14, .08)
    S.effekt(b, wort('terrified', 38) - .4, 'crowd gasp', 'terrified', amp=.25, laenge=3)
    # Kapitel 4: Hirte, Schafe, Proviant, Rüstung, Bach, Steine
    S.effekt(b, wort('sheep', 42) - .3, 'sheep', 'sheep', amp=.3, laenge=4)
    S.effekt(b, wort('camp', 43) - .2, 'footsteps gravel', 'camp', amp=.25, laenge=4, nr=1)
    S.effekt(b, wort('armour', 45) - .2, 'chainmail', 'armour', amp=.3, laenge=3, nr=1)
    S.effekt(b, wort('off', 46) - .1, 'armor movement', 'off', amp=.35, laenge=2, nr=1)
    S.effekt(b, wort('stream', 47) - .4, 'river stream', 'stream', amp=.25, laenge=5, nr=1)
    S.effekt(b, T(47) + 1.2, 'stone drop', 'stones', amp=.2, laenge=.6, nr=1)
    # Kapitel 5: die Schleuder, Schleuderer, der Kampf
    S.effekt(b, wort('cords', 51) - .2, 'rope creak', 'cords', amp=.3, laenge=2)
    S.effekt(b, wort('swing', 52) - .1, 'swoosh', 'swing', amp=.35, laenge=1.5)
    S.effekt(b, wort('flies', 52) - .3, 'arrow whoosh', 'flies', amp=.4, laenge=1.5)
    S.effekt(b, wort('armies', 53) - .2, 'marching army', 'armies', amp=.25, laenge=4, nr=1)
    S.zaehler_ticks(b, T(56) + .2, T(56) + 2.0, .16, .08)
    S.effekt(b, wort('laughs', 58) - .3, 'crowd murmur', 'laughs', amp=.2, laenge=3, nr=1)
    S.effekt(b, wort('runs', 59) - .1, 'running footsteps', 'runs', amp=.35, laenge=2.5)
    S.effekt(b, wort('go', 59) - .1, 'arrow whoosh', 'lets it go', amp=.4, laenge=1.2, nr=1)
    S.effekt(b, wort('hits', 60) - .05, 'hit deep', 'hits', amp=.45, laenge=2)
    S.effekt(b, wort('falls', 60) + .4, 'impact cinematic', 'falls', amp=.35, laenge=3)
    S.effekt(b, wort('away', 61) - .5, 'running footsteps', 'runs away', amp=.3, laenge=3, nr=1)
    # Kapitel 6: Grabung, Scherbe, Festung, Stein von Tel Dan, Elhanan
    S.effekt(b, wort('digging', 64) - .2, 'stone scrape', 'digging', amp=.25, laenge=4, nr=1)
    S.effekt(b, wort('pottery', 67) - .2, 'pottery', 'pottery', amp=.3, laenge=2, nr=1)
    S.effekt(b, wort('fortress', 70) - .3, 'wind desert', 'fortress', amp=.25, laenge=5, nr=1)
    S.effekt(b, wort('stone', 73) - .2, 'stone drop', 'stone', amp=.3, laenge=1.5, nr=3)
    S.effekt(b, wort('book', 78) - .2, 'page turn', 'book', amp=.3, laenge=2, nr=1)
    S.effekt(b, wort('book', 79) - .2, 'scroll unroll', 'book', amp=.3, laenge=2, nr=1)
    # Kapitel 7: Antwort, Glaube, Twist, Name
    for tok in ('valley', 'Philistines', 'Gath', 'slings', 'family'): S.ping(b, wort(tok, 82) - .2, .2, 880)
    S.effekt(b, T(87) - .2, 'boom low', 'twist', amp=.35, laenge=3)
    S.effekt(b, wort('destroyed', 88) - .2, 'big fire burning', 'destroyed', amp=.3, laenge=6)
    S.effekt(b, wort('trench', 89) - .3, 'stone scrape', 'trench', amp=.2, laenge=3, nr=2)
    S.effekt(b, wort('destroyed', 91) - .2, 'earthquake rumble', 'destroyed', amp=.3, laenge=3)
    S.effekt(b, wort('writer', 93) - .3, 'quill writing', 'writer', amp=.3, laenge=2.5)
    S.effekt(b, wort('retreat', 95) - .2, 'snow footsteps', 'retreat', amp=.3, laenge=4)
    S.wind(b, st(95, .6), DUR - st(95, .6), .15); S.ping(b, T(96) - .2, .35, 880)
    S.effekte_speichern(HERE)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
