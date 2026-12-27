"""Video 8 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), Effekte aus der CC0-Sammlung und synthetisierte Geräusche.
Aufruf: python produktion/08_mose/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

S.VIDEO = '08_mose'
T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(7, 1.0), 'hook', 60, 0),                  # Einstieg: Korb am Nil, Hauptfrage
    (st(7, 1.0), st(17, 1.0), 'antike', 120, 0),     # Kapitel 1: Ziegel und Stroh
    (st(17, 1.0), st(26, 1.0), 'ruhig', 120, 0),     # Kapitel 2: Fremde in Ägypten
    (st(26, 1.0), st(37, 1.0), 'antike', 260, 0),    # Kapitel 3: Der Korb, Sargon, der Name
    (st(37, 1.0), st(47, 1.0), 'spannung', 120, 0),  # Kapitel 4: Zehn Plagen, Ipuwer
    (st(47, 1.0), st(57, 1.0), 'ruhig', 300, 0),     # Kapitel 5: Welcher Pharao, Stele
    (st(57, 1.0), st(68, 1.0), 'spannung', 300, 0),  # Kapitel 6: Meer und Wüste
    (st(68, 1.0), st(79), 'traurig', 60, 0),         # Kapitel 7: Antwort
    (st(79), st(81, .6), 'ruhig', 420, 0),           # Pessach, Go down Moses
    (st(81, .6), DUR + 1, 'antike', 500, 0),         # Ausblick
]


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .4)
    for i in (7, 17, 26, 37, 47, 57, 68): S.dumpf(b, T(i) - .5, .9)
    # Einstieg: Nacht am Nil
    S.effekt(b, wort('Egypt', 0) - .3, 'night crickets', 'Egypt', amp=.2, laenge=8)
    S.effekt(b, wort('hidden', 1) - .3, 'heartbeat', 'hidden', amp=.2, laenge=4)
    S.effekt(b, wort('reeds', 3) - .3, 'river stream', 'reeds', amp=.25, laenge=5)
    S.effekt(b, wort('Nile', 3) - .2, 'splash', 'Nile', amp=.2, laenge=2)
    S.effekt(b, wort('Moses', 4) - .3, 'riser cinematic', 'Moses', amp=.2, laenge=4)
    S.effekt(b, wort('bricks', 6) - .2, 'brick', 'bricks', amp=.3, laenge=2)
    # Kapitel 1: Ziegel und Stroh
    S.effekt(b, wort('build', 7) - .3, 'stone scrape', 'build', amp=.25, laenge=3)
    S.effekt(b, wort('straw', 8) - .3, 'sweeping', 'straw', amp=.25, laenge=3)
    S.effekt(b, wort('pyramids', 9) - .3, 'rope pull', 'pyramids', amp=.25, laenge=3)
    S.effekt(b, wort('Pyramid', 10) - .3, 'wind desert', 'Pyramid', amp=.2, laenge=5)
    S.effekt(b, wort('tomb', 13) - .3, 'cave drips', 'tomb', amp=.2, laenge=4)
    S.effekt(b, wort('workers', 13) - .2, 'well bucket', 'workers', amp=.25, laenge=3)
    S.effekt(b, wort('bricks', 13) - .2, 'brick', 'bricks', amp=.25, laenge=2, nr=1)
    # Kapitel 2: Fremde in Ägypten
    S.effekt(b, wort('Nile', 17) - .3, 'river stream', 'Nile', amp=.2, laenge=4, nr=1)
    S.effekt(b, wort('visitors', 18) - .3, 'footsteps gravel', 'visitors', amp=.25, laenge=4)
    S.effekt(b, wort('pottery', 19) - .3, 'pottery', 'pottery', amp=.25, laenge=2)
    S.effekt(b, wort('papyrus', 20) - .3, 'scroll unroll', 'papyrus', amp=.3, laenge=3)
    S.effekt(b, wort('Shiphrah', 21) - .3, 'quill writing', 'Shiphrah', amp=.25, laenge=3)
    S.effekt(b, wort('person', 23) - .3, 'reverse whoosh', 'person', amp=.2, laenge=2)
    # Kapitel 3: Der Korb, Sargon, der Name
    S.effekt(b, wort('river', 26) - .3, 'splash', 'river', amp=.2, laenge=2, nr=1)
    S.effekt(b, wort('river', 28) - .3, 'ocean waves', 'river', amp=.15, laenge=4)
    S.effekt(b, wort('copy', 31) - .3, 'book pages', 'copy', amp=.3, laenge=2)
    S.effekt(b, wort('Egyptian', 33) - .3, 'singing bowl', 'Egyptian', amp=.2, laenge=3)
    S.effekt(b, wort('Pharaoh', 35) - .3, 'gong', 'Pharaoh', amp=.2, laenge=3)
    S.effekt(b, wort('disaster', 36) - .2, 'thunder', 'disaster', amp=.25, laenge=3)
    # Kapitel 4: Zehn Plagen, Ipuwer
    S.effekt(b, wort('blood', 37) - .2, 'sub drop', 'blood', amp=.25, laenge=2)
    S.effekt(b, wort('insects', 37) - .3, 'night crickets', 'insects', amp=.2, laenge=2.5, nr=1)
    S.effekt(b, wort('hail', 37) - .2, 'storm', 'hail', amp=.2, laenge=2.5)
    S.effekt(b, wort('firstborn', 38) - .3, 'tension drone', 'firstborn', amp=.2, laenge=4)
    S.effekt(b, wort('Ipuwer', 40) - .3, 'scroll unroll', 'Ipuwer', amp=.25, laenge=3, nr=1)
    S.effekt(b, wort('not', 42) - .1, 'hit deep', 'not', amp=.25, laenge=2)
    S.effekt(b, wort('stone', 45) - .3, 'stone scrape', 'stone', amp=.25, laenge=2.5, nr=1)
    # Kapitel 5: Welcher Pharao, Stele
    S.effekt(b, wort('Kings', 48) - .3, 'page turn', 'Kings', amp=.3, laenge=2)
    S.effekt(b, wort('city', 49) - .3, 'market crowd', 'city', amp=.15, laenge=4)
    S.effekt(b, wort('stone', 51) - .2, 'stone drop', 'stone', amp=.3, laenge=2.5)
    S.effekt(b, wort('ruins', 52) - .3, 'wind desert', 'ruins', amp=.2, laenge=4, nr=1)
    S.effekt(b, wort('Israel', 53) - .2, 'impact cinematic', 'Israel', amp=.2, laenge=2.5)
    # Kapitel 6: Meer und Wüste
    S.effekt(b, wort('men', 57) - .3, 'crowd murmur', 'men', amp=.15, laenge=4)
    S.effekt(b, wort('sea', 59) - .3, 'ocean waves', 'sea', amp=.25, laenge=5, nr=1)
    S.effekt(b, wort('wind', 61) - .3, 'wind howling', 'wind', amp=.25, laenge=5)
    S.effekt(b, wort('computer', 62) - .3, 'clock ticking', 'computer', amp=.2, laenge=3)
    S.effekt(b, wort('wind', 63) - .2, 'storm', 'wind', amp=.2, laenge=4, nr=1)
    S.effekt(b, wort('desert', 65) - .3, 'sandstorm', 'desert', amp=.2, laenge=4)
    S.effekt(b, wort('oasis', 65) - .2, 'camel', 'oasis', amp=.2, laenge=2.5)
    S.effekt(b, wort('archaeologists', 66) - .3, 'footsteps gravel', 'archaeologists', amp=.2, laenge=3, nr=1)
    # Kapitel 7: Antwort
    S.effekt(b, wort('villages', 69) - .3, 'rooster', 'villages', amp=.2, laenge=2.5)
    S.effekt(b, wort('hills', 69) - .2, 'sheep', 'hills', amp=.2, laenge=3)
    S.effekt(b, wort('pots', 70) - .3, 'pottery', 'pots', amp=.2, laenge=2, nr=1)
    S.effekt(b, wort('group', 72) - .3, 'footsteps stone', 'group', amp=.2, laenge=3)
    S.effekt(b, wort('story', 74) - .3, 'whisper crowd', 'story', amp=.15, laenge=3)
    S.effekt(b, wort('real', 77) - .3, 'riser cinematic', 'real', amp=.2, laenge=3, nr=1)
    S.effekt(b, wort('Passover', 79) - .3, 'candle', 'Passover', amp=.25, laenge=3)
    S.effekt(b, wort('sang', 80) - .3, 'choir hum', 'sang', amp=.2, laenge=4)
    S.effekt(b, wort('Sarajevo', 81) - .3, 'cobblestone street', 'Sarajevo', amp=.2, laenge=4)
    S.ping(b, T(82) - .2, .35, 880)
    S.effekte_speichern(HERE)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
