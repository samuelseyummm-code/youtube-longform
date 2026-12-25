"""Video 6 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), Effekte aus der CC0-Sammlung und synthetisierte Geräusche.
Aufruf: python produktion/06_pest/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

S.VIDEO = '06_pest'
T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(7, 1.0), 'hook', 30, 0),                  # Einstieg Messina, Hauptfrage
    (st(7, 1.0), st(16, 1.0), 'ruhig', 60, 0),       # Kapitel 1: Gräber, DNA, Tian Shan
    (st(16, 1.0), st(29, 1.0), 'antike', 100, 0),    # Kapitel 2: Seidenstraße, Caffa, Seeweg
    (st(29, 1.0), st(44, 1.0), 'spannung', 60, 0),   # Kapitel 3: Ausbreitung, Ratten, Oslo
    (st(44, 1.0), st(57, 1.0), 'traurig', 30, 0),    # Kapitel 4: Glaube, Schuld
    (st(57, 1.0), st(65, 1.0), 'antike', 260, 0),    # Kapitel 5: Quarantäne
    (st(65, 1.0), st(78, 1.0), 'ruhig', 240, 0),     # Kapitel 6: Überlebende
    (st(78, 1.0), st(88, .6), 'spannung', 300, 0),   # Kapitel 7: Antwort, Yersin
    (st(88, .6), DUR + 1, 'antike', 400, 0),         # Ausblick
]


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .4)
    for i in (7, 16, 29, 44, 57, 65, 78): S.dumpf(b, T(i) - .5, .9)
    # Einstieg: Hafen von Messina
    S.effekt(b, T(0) - .2, 'harbor ambience', 'harbour', amp=.3, laenge=8)
    S.effekt(b, wort('ships', 1) - .3, 'ship creaking', 'ships', amp=.3, laenge=4)
    S.effekt(b, wort('sailors', 1) - .3, 'seagulls', 'sailors', amp=.18, laenge=4)
    S.effekt(b, wort('die', 2) - .2, 'church bell', 'die', amp=.25, laenge=4)
    S.effekt(b, T(5) - .2, 'riser cinematic', 'reach', amp=.25, laenge=4)
    # Kapitel 1: Gräber, DNA, Berge
    S.effekt(b, wort('buried', 7) - .3, 'wind howling', 'buried', amp=.2, laenge=5)
    S.effekt(b, wort('gravestones', 8) - .3, 'stone scrape', 'gravestones', amp=.25, laenge=3)
    S.zaehler_ticks(b, T(10) - .1, T(10) + 1.0, .12, .08)
    S.effekt(b, wort('germ', 11) - .3, 'tension drone', 'germ', amp=.2, laenge=5)
    S.effekt(b, wort('marmots', 13) - .3, 'eagle', 'marmots', amp=.15, laenge=3)
    S.effekt(b, wort('kilometres', 14) - .4, 'map paper', 'kilometres', amp=.3, laenge=2.5)
    # Kapitel 2: Handel, Karawane, Caffa, Schiffe
    S.effekt(b, wort('Silk', 18) - .3, 'camel', 'Silk', amp=.25, laenge=3)
    S.effekt(b, wort('travelled', 18) - .3, 'wind desert', 'travelled', amp=.2, laenge=5)
    S.effekt(b, wort('besieging', 19) - .3, 'war drums', 'besieging', amp=.25, laenge=4)
    S.effekt(b, wort('writer', 20) - .3, 'quill writing', 'writer', amp=.3, laenge=3)
    S.effekt(b, wort('walls', 21) - .3, 'catapult', 'walls', amp=.25, laenge=2.5)
    S.effekt(b, wort('ships', 25) - .3, 'ocean waves', 'ships', amp=.25, laenge=5)
    S.effekt(b, wort('board', 25) - .3, 'rope creak', 'board', amp=.2, laenge=3)
    S.effekt(b, wort('chased', 27) - .3, 'crowd angry', 'chased', amp=.2, laenge=3)
    # Kapitel 3: Ausbreitung, Florenz, Ratten, Studie
    S.effekt(b, wort('Florence', 31) - .3, 'town bell', 'Florence', amp=.2, laenge=4)
    S.effekt(b, wort('writer', 32) - .3, 'candle', 'writer', amp=.2, laenge=4)
    S.effekt(b, wort('lost', 34) - .3, 'monastery bell', 'lost', amp=.2, laenge=4)
    S.effekt(b, wort('rats', 38) - .3, 'cave drips', 'rats', amp=.2, laenge=3)
    S.effekt(b, wort('ship', 39) - .3, 'harbor ambience', 'ship', amp=.2, laenge=4, nr=1)
    S.effekt(b, wort('records', 40) - .3, 'book pages', 'records', amp=.3, laenge=2.5)
    S.effekt(b, wort('computer', 41) - .3, 'typewriter', 'computer', amp=.15, laenge=2)
    # Kapitel 4: Himmel, Luft, Büßer, Schuld
    S.effekt(b, wort('report', 45) - .3, 'page turn', 'report', amp=.3, laenge=2)
    S.effekt(b, wort('sky', 46) - .3, 'night crickets', 'sky', amp=.2, laenge=5)
    S.effekt(b, wort('fires', 48) - .3, 'fire crackling', 'fires', amp=.3, laenge=5)
    S.effekt(b, wort('God', 49) - .3, 'monks chant', 'God', amp=.2, laenge=5)
    S.effekt(b, wort('public', 50) - .3, 'footsteps stone', 'public', amp=.2, laenge=4)
    S.effekt(b, wort('wells', 52) - .3, 'well bucket', 'wells', amp=.25, laenge=3)
    S.effekt(b, wort('Pope', 53) - .3, 'scroll unroll', 'Pope', amp=.3, laenge=2.5)
    S.effekt(b, wort('destroyed', 54) - .3, 'candle', 'destroyed', amp=.15, laenge=4, nr=1)
    # Kapitel 5: Ragusa, Quarantäne
    S.effekt(b, wort('Adriatic', 57) - .3, 'ocean waves', 'Adriatic', amp=.2, laenge=5, nr=1)
    S.effekt(b, wort('law', 58) - .3, 'gong', 'law', amp=.2, laenge=3)
    S.effekt(b, wort('island', 59) - .3, 'seagulls', 'island', amp=.2, laenge=4, nr=1)
    S.zaehler_ticks(b, wort('30', 59) - .2, wort('30', 59) + 1.2, .12, .08)
    S.effekt(b, wort('waiting', 60) - .3, 'clock ticking', 'waiting', amp=.2, laenge=3)
    S.effekt(b, wort('goods', 63) - .3, 'ship bell', 'goods', amp=.2, laenge=2.5)
    # Kapitel 6: Bauern, Lohn, Aufstand
    S.effekt(b, wort('peasant', 66) - .3, 'rooster', 'peasant', amp=.2, laenge=2.5)
    S.effekt(b, wort('land', 67) - .3, 'cattle', 'land', amp=.15, laenge=3)
    S.effekt(b, wort('ploughed', 69) - .3, 'forest birds', 'ploughed', amp=.2, laenge=4)
    S.effekt(b, wort('money', 70) - .2, 'coin drop', 'money', amp=.3, laenge=2)
    S.effekt(b, wort('parliament', 71) - .3, 'quill writing', 'parliament', amp=.25, laenge=3, nr=1)
    S.effekt(b, wort('wages', 74) - .3, 'coins', 'wages', amp=.25, laenge=2.5)
    S.effekt(b, wort('rebels', 75) - .3, 'riot crowd', 'rebels', amp=.25, laenge=4)
    S.effekt(b, wort('failed', 76) - .2, 'hit deep', 'failed', amp=.25, laenge=2)
    # Kapitel 7: Antwort, Yersin
    S.effekt(b, wort('trade', 79) - .3, 'map paper', 'trade', amp=.25, laenge=2.5, nr=1)
    S.effekt(b, wort('worth', 81) - .3, 'coins', 'worth', amp=.2, laenge=2, nr=1)
    S.effekt(b, wort('crack', 82) - .2, 'stone drop', 'crack', amp=.25, laenge=2)
    S.effekt(b, wort('Hong', 85) - .3, 'harbor ambience', 'Hong', amp=.15, laenge=3, nr=2)
    S.effekt(b, wort('microscope', 85) - .2, 'singing bowl', 'microscope', amp=.2, laenge=3)
    S.ping(b, wort('antibiotics', 87) - .2, .25, 880)
    S.wind(b, st(88, .6), DUR - st(88, .6), .12); S.ping(b, T(89) - .2, .35, 880)
    S.effekte_speichern(HERE)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
