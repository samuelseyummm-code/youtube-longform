"""Video 1 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), synthetisierte Geräusche.
Aufruf: ~/Developer/whisperx-venv/bin/python produktion/01_pyramide/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR
starts = [s[0] for s in R.K.SZENEN]

MUSIK = [
    (0, st(4, .6), 'hook', 20, 0),
    (st(4, .6), st(12, .8), 'antike', 30, 0),
    (st(12, .8), st(23, .8), 'spannung', 20, 0),
    (st(23, .8), st(35, .5), 'antike', 200, -1),
    (st(35, .5), st(45, .8), 'ruhig', 60, 0),
    (st(45, .8), st(61, .8), 'spannung', 450, 0),
    (st(61, .8), st(76, .8), 'traurig', 400, 2),
    (st(76, .8), DUR + 1, 'hook', 300, 0),
]


def geraeusche(b):
    # Übergänge und Kapitelkarten
    for i, (a, fn, tr) in enumerate(R.K.SZENEN[1:], 1):
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .45)
    for i in (4, 12, 23, 35, 45, 61, 76): S.dumpf(b, T(i) - .4, .9)
    # Einstieg: Rampe, Ziehtrupp
    S.wind(b, 0, st(4, .6), .3); S.schleifen(b, 0, 22, .7, -.2); S.schritte(b, 0, 22, 1.7, .45, sand=True, menge=6, pan=-.2)
    S.murmeln(b, 0, 22, .12, .3)
    S.zaehler_ticks(b, wort('one', 0) - .1, wort('one', 0) + 1.5); S.zaehler_ticks(b, wort('two', 1) - .1, wort('two', 1) + 1.1)
    # Khufu, Plan
    S.wind(b, st(4, .6), st(12, .8) - st(4, .6), .18, .15)
    S.zaehler_ticks(b, wort('twenty', 6) - .1, wort('twenty', 6) + 1.1)
    S.zaehler_ticks(b, T(9) - .1, T(9) + 1.9, .18, .06)
    # Wüste: falsche Fährte
    S.wind(b, st(12, .8), st(14) - st(12, .8) + .5, .75, .4); S.schleifen(b, st(12, .8), st(14) - st(12, .8), .6, .1)
    S.schritte(b, st(12, .8), st(14) - st(12, .8), 1.5, .5, sand=True, menge=7)
    S.stempel(b, wort('most', 13), .9)
    # Steinbruch
    S.meissel(b, st(14), st(18) - st(14), 1.3, .55, menge=5); S.schritte(b, st(14), st(18) - st(14), 1.8, .25, menge=3, pan=.4)
    for tok in ('copper', 'wooden', 'stone'): S.ping(b, wort(tok, 15), .18, 660)
    S.wind(b, st(18), st(19) - st(18) + .5, .2)
    # Karte Ägypten
    S.ping(b, st(19) + .3, .35, 880, -.2); S.ping(b, wort('Tura', 19), .35, 990, .2); S.ping(b, wort('Aswan', 20), .35, 740, 0)
    # Höhle am Roten Meer
    S.wasser(b, st(23, .8), st(27) - st(23, .8), .35, .3); S.tropfen(b, st(23, .8) + 2, st(27) - st(23, .8) - 2, .12)
    S.knistern(b, T(24), st(27) - T(24), .25, 22, -.5)
    # Papyrus
    S.papier(b, T(27) - .5, 1.6, .9); S.papier(b, T(30), 1.0, .4, .3)
    # Boote
    S.wasser(b, st(32), st(35, .5) - st(32), .7, .2); S.ruder(b, st(32), st(35, .5) - st(32), .55, .5); S.wind(b, st(32), st(35, .5) - st(32), .15)
    S.stempel(b, wort('boat', 32) - .1, .8)
    # Karte Nil
    for k, n in enumerate(('ABUSIR', 'SAQQARA', 'DAHSHUR', 'LISHT')): S.ping(b, wort('pyramid', 40) - .2 + .25 * k / 10 * 10 * .1, .22, 700 + 60 * k)
    S.whoosh(b, wort('lost', 39) + .4, 2.4, .35)
    # Hafen
    S.wasser(b, st(42), st(45, .8) - st(42), .5); S.schritte(b, st(42), st(45, .8) - st(42), 1.6, .3, menge=4); S.murmeln(b, st(42), st(45, .8) - st(42), .2)
    # Rampen
    for i in (48, 49, 50): S.ping(b, T(i) - .2, .25, 520)
    # Hatnub
    S.wind(b, st(52), st(56) - st(52), .2); S.schleifen(b, st(52), st(56) - st(52), .35); S.schritte(b, st(52), st(56) - st(52), 1.2, .3, menge=6)
    for x in range(0, int(st(56) - st(52)) - 1, 3): S.knarren(b, st(52) + x + .5, .45, (-1) ** x * .4)
    # zurück nach Giza, Menge
    S.wind(b, st(56), st(61, .8) - st(56), .3); S.murmeln(b, T(59) - .5, st(61, .8) - T(59) + .5, .45)
    # Herodot, Mythos
    S.knistern(b, st(61, .8), st(63) - st(61, .8), .3, 20, .3); S.papier(b, T(62), 2.0, .15)
    x = st(63)
    while x < st(65) - .2: S.tick(b, x, .1, 1200, 0); x += 1 / 18
    S.stempel(b, wort('whip', 63) - .1, 1.0)
    # Arbeiterstadt
    S.knistern(b, st(65), st(70) - st(65), .35, 26, -.3); S.murmeln(b, st(65), st(70) - st(65), .4); S.schritte(b, st(65), st(70) - st(65), 1.7, .25, menge=5)
    for i, tok in enumerate(('bakeries', 'storerooms', 'houses')): S.ping(b, wort(tok, 66), .16, 660 + 40 * i)
    for i, tok in enumerate(('bread', 'beer', 'meat')): S.ping(b, wort(tok, 67), .16, 660 + 40 * i)
    # Zahlen
    S.zaehler_ticks(b, T(70) - .2, T(70) + .8, .14); S.ping(b, T(71) - .3, .2, 600); S.ping(b, T(72) - .2, .2, 640)
    # Kammer
    S.knistern(b, st(74), st(76, .8) - st(74), .4, 28, .2); S.tropfen(b, st(74), st(76, .8) - st(74), .1, .5)
    # Auflösung
    for i in (77, 78, 79, 80): S.ping(b, T(i) - .2, .3, 520 + (i - 77) * 70)
    S.zaehler_ticks(b, wort('three', 81) - .2, wort('three', 81) + 2.2, .18, .07)
    S.wind(b, st(82), st(84, .9) - st(82), .15); S.murmeln(b, T(83), st(84, .9) - T(83), .12)
    S.knistern(b, st(84, .9), DUR - st(84, .9), .2, 14); S.ping(b, T(85) - .3, .35, 880)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
