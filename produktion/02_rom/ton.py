"""Video 2 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), synthetisierte Geräusche.
Aufruf: ~/Developer/whisperx-venv/bin/python produktion/02_rom/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(8, .5), 'hook', 120, 0),
    (st(8, .5), st(17, .5), 'antike', 60, -1),
    (st(17, .5), st(38), 'ruhig', 200, 0),
    (st(38), st(56, .5), 'spannung', 120, 0),
    (st(56, .5), st(68, .5), 'antike', 300, -1),
    (st(68, .5), st(76, .5), 'ruhig', 500, 0),
    (st(76, .5), st(93, .5), 'traurig', 100, 2),
    (st(93, .5), DUR + 1, 'hook', 400, 0),
]


def marsch(b, a, dauer, amp, pan=0.):
    S.schritte(b, a, dauer, 1.9, amp, sand=False, menge=10, pan=pan)


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .45)
    for i in (8, 17, 38, 56, 68, 76, 93): S.dumpf(b, T(i) - .4, .9)
    # Einstieg: Karte, Weg Britannien-Syrien
    S.ping(b, wort('Britain', 0) - .1, .3, 740, -.4); S.ping(b, wort('Syria', 0) - .1, .3, 990, .4)
    S.whoosh(b, wort('walk', 0), 3.2, .3)
    S.wind(b, st(2, .5), st(4, .6) - st(2, .5), .3); S.knistern(b, st(2, .5), st(4, .6) - st(2, .5), .2, 20)
    # Ravenna: Halle, Schritte des Generals
    S.wind(b, st(4, .6), st(8, .5) - st(4, .6), .12, .05)
    S.schritte(b, wort('Odoacer', 6) - .3, 2.6, 1.2, .5, menge=1, pan=.5)
    S.zaehler_ticks(b, T(7) + .2, T(7) + 2.2, .16, .05)
    # Legende, Palatin, Furt
    S.wind(b, st(8, .5), st(11) - st(8, .5), .25); S.stempel(b, T(10) - .05, .9)
    for k in range(14): S.tick(b, T(12) - .2 + k * .12, .12, 900, 0)
    S.zaehler_ticks(b, max(T(13) + .1, wort('three', 13) - .3), max(T(13) + .1, wort('three', 13) - .3) + 1.4)
    S.wasser(b, st(14), st(17, .5) - st(14), .35, .2); S.wind(b, st(14), st(17, .5) - st(14), .2)
    S.schritte(b, T(16) - 1, st(17, .5) - T(16) + 1, 1.6, .3, menge=3, pan=-.2)
    # Republik: Krone fällt, Senat murmelt
    S.dumpf(b, wort('threw', 18) + 1.0, .5); S.murmeln(b, wort('council', 20) - .2, E(21) - wort('council', 20) + .4, .3)
    # Gallier: Feuer, Gold
    S.knistern(b, st(22), st(26) - st(22), .5, 34, .2); S.wind(b, st(22), st(26) - st(22), .25)
    for k in range(6): S.ping(b, T(24) + .2 + k * .14, .12, 2600 + k * 90, -.3)
    S.stempel(b, T(27) - .05, 1.0)
    # Verbündete: Pings, Fluss der Soldaten
    for k in range(8): S.ping(b, T(31) - .1 + k * .06, .1, 660 + k * 30)
    marsch(b, T(32), E(34) - T(32), .18)
    # Straße
    marsch(b, st(35), st(37) - st(35), .5); S.wind(b, st(35), st(37) - st(35), .15)
    # Karte Italien/Karthago
    S.ping(b, T(37) + .1, .3, 880); S.ping(b, T(38) + 2.0, .3, 620, .3)
    # Flotte: Meer, Werft, Enterbrücke
    S.wasser(b, st(39), st(43) - st(39), .6, .1); S.wind(b, st(39), st(43) - st(39), .2)
    S.meissel(b, T(41), E(41) - T(41) + .5, 1.6, .35, menge=4)
    S.ruder(b, st(42), st(43) - st(42), .5, .5); S.knarren(b, wort('bridge', 42) + .2, .6, .2); S.dumpf(b, wort('bridge', 42) + 1.1, .9)
    # Karten Sizilien, Route
    S.ping(b, T(43) + .3, .3, 700); S.whoosh(b, T(45), 1.3, .3); S.stempel(b, T(46) - .05, .5)
    # Alpen: Wind, Schnee, Marsch
    S.whoosh(b, T(47) - .2, 2.6, .35); S.wind(b, T(47) + 2.4, st(48) - T(47) - 2.4, .8, .45); marsch(b, T(47) + 2.6, st(48) - T(47) - 2.6, .35)
    # Cannae: Stille, Wind
    S.wind(b, st(48), st(52) - st(48), .45, .3); S.stempel(b, T(51) - .05, 1.0)
    marsch(b, T(53), E(53) - T(53) + .4, .3)
    S.ping(b, wort('202', 54) - .2, .3, 760)
    # General, Rubikon, Senat
    S.murmeln(b, st(56, .5), st(58) - st(56, .5), .35); S.wind(b, st(56, .5), st(58) - st(56, .5), .15)
    S.wasser(b, st(58), st(61) - st(58), .45, .1); marsch(b, st(58), st(61) - st(58), .45)
    S.murmeln(b, st(61), wort('killed', 61) - st(61) + .3, .45); S.dumpf(b, wort('killed', 61) + .2, .8)
    S.knistern(b, st(64), st(68, .5) - st(64), .15, 12)
    # Straßennetz, Wall, Bürgerrecht
    S.zaehler_ticks(b, wort('eighty', 70) - .3, wort('eighty', 70) + 1.3)
    S.wind(b, st(71), st(72) - st(71), .5, .35)
    S.ping(b, wort('Spain', 74) - .2, .25, 880, -.4); S.ping(b, wort('Syria', 74) - .2, .25, 990, .4)
    # Risse, Kaiser, Münzen
    S.stempel(b, wort('lazy', 77) + .3, .8); S.knarren(b, T(78) + .2, .5, 0)
    for k in range(24): S.tick(b, T(79) + k * .11, .1, 1400, (k % 8 - 3.5) / 5)
    S.zaehler_ticks(b, T(79) - .1, T(79) + 2.5, .12, .1)
    for k in range(5): S.ping(b, T(81) + .4 + k * .5, .12, 2400 - k * 300)
    # Teilung, 410, Ravenna
    S.ping(b, T(83) + .4, .3, 520); S.ping(b, T(84) - .2, .3, 990, .4)
    S.knistern(b, st(86), st(88) - st(86), .55, 36); S.wind(b, st(86), st(88) - st(86), .3)
    S.zaehler_ticks(b, max(E(86) + .5, wort('eight', 87) - .3), max(E(86) + .5, wort('eight', 87) - .3) + 1.6)
    S.schritte(b, T(89) + .4, 2.0, 1.0, .4, menge=1, pan=.3); S.schleifen(b, T(91), 3.2, .3, .5)
    # Antwort, Twist, Erbe
    for k, tok in enumerate(('Civil', 'weak', 'long')): S.dumpf(b, wort(tok, 97) - .1, .5)
    S.zaehler_ticks(b, T(100) - .1, T(100) + 2.6, .14, .07)
    S.wind(b, st(101), DUR - st(101), .12); S.ping(b, T(104) - .2, .35, 880)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
