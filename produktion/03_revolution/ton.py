"""Video 3 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), synthetisierte Geräusche.
Aufruf: python produktion/03_revolution/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(9, .6), 'hook', 60, 0),             # Flucht bei Nacht, Hauptfrage
    (st(9, .6), st(21, .6), 'ruhig', 120, 0),   # Kapitel 1: die Rechnung
    (st(21, .6), st(28, .6), 'traurig', 40, 0),  # Kapitel 2: Hagel, Hunger
    (st(28, .6), st(45, .6), 'spannung', 60, 0),  # Kapitel 3: Ballhaus, Bastille
    (st(45, .6), st(56, .6), 'ruhig', 400, 0),   # Kapitel 4: Rechte, Marsch nach Versailles
    (st(56, .6), st(68, .6), 'spannung', 300, 0),  # Kapitel 5: Flucht nach Varennes
    (st(68, .6), st(80, .6), 'antike', 120, -1),  # Kapitel 6: Krieg, Sturz, Terror
    (st(80, .6), st(87), 'traurig', 300, 0),     # Kapitel 7: Antwort
    (st(87), DUR + 1, 'hook', 400, 0),           # Twist, Ausblick
]


def marsch(b, a, dauer, amp, pan=0.):
    S.schritte(b, a, dauer, 1.9, amp, sand=False, menge=10, pan=pan)


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .45)
    for i in (9, 21, 28, 45, 56, 68, 80): S.dumpf(b, T(i) - .4, .9)
    # Einstieg: Nacht, Schritte, Kutsche wartet
    S.wind(b, 0, st(4, .5), .25); S.schritte(b, T(0) + .5, E(3) - T(0), 1.6, .4, menge=1, pan=-.2)
    S.knarren(b, T(2) + .2, .35, .5)
    # Ludwig XVI., Krone fällt, Rechnung
    S.dumpf(b, T(6) + 1.6, .5); S.papier(b, T(8), 1.2, .4); S.stempel(b, wort('nobody', 8) - .05, .9)
    # Kapitel 1: Schiffe, Zähler, Balken
    S.wasser(b, T(10), E(10) - T(10), .3); S.zaehler_ticks(b, T(11) - .1, T(11) + 2.1)
    S.zaehler_ticks(b, T(12) - .1, T(12) + 1.5, .16, .06)
    S.murmeln(b, T(13), E(13) - T(13), .25); S.zaehler_ticks(b, T(14) - .1, T(14) + 1.0, .14, .06)
    for tok in ('clergy', 'nobles', 'everyone'): S.dumpf(b, wort(tok, 16) - .2, .35)
    for k in range(4): S.tick(b, T(18) + k * .15, .15, 700, (k - 1.5) / 3)
    S.papier(b, T(19), 1.0, .3); S.wind(b, T(20), st(21, .6) - T(20) + 1, .45, .4)
    # Kapitel 2: Hagel, Winter, Brot
    S.wind(b, st(21, .6), st(23) - st(21, .6), .55, .5); S.knistern(b, T(21), E(21) - T(21) + 1, .5, 60, .1)
    S.zaehler_ticks(b, wort('price', 22), wort('price', 22) + 2.4, .14, .1)
    for k in range(10): S.ping(b, T(23) + k * .12, .1, 2200 + k * 60, (k - 4.5) / 6)
    S.murmeln(b, T(24) - .3, E(24) - T(24) + .6, .45)
    S.knistern(b, st(25), st(26) - st(25), .12, 8)
    S.murmeln(b, st(26), E(27) - st(26), .3); S.dumpf(b, wort('win', 27) - .1, .5)
    # Kapitel 3: Versammlung, verschlossene Tür, Schwur, Truppen, Bastille
    S.murmeln(b, T(29), E(29) - T(29), .35); S.knarren(b, T(30) + .2, .5, 0); S.dumpf(b, T(30) + .9, .6)
    S.murmeln(b, T(31) - .2, E(31) - T(31) + .6, .55)
    marsch(b, T(33) - .4, E(34) - T(33) + .8, .5); S.wind(b, st(32), st(35) - st(32), .15)
    marsch(b, st(35), st(37) - st(35), .45); S.murmeln(b, st(35), st(37) - st(35), .4)
    S.murmeln(b, st(37), E(41) - st(37), .45); S.zaehler_ticks(b, wort('hundred', 38) - .5, wort('hundred', 38) + 1.1)
    S.dumpf(b, T(39) - .3, .7); S.knistern(b, T(39) - .5, 3.0, .4, 40)
    S.ping(b, wort('7', 40) - .2, .3, 880); S.dumpf(b, wort('fallen', 41) - .1, .6)
    marsch(b, T(42), 4.0, .35, .3); S.stempel(b, T(44) - .05, .9)
    # Kapitel 4: Rechte, Marsch der Frauen, Tuilerien
    S.stempel(b, wort('privileges', 46) + .2, .8); S.papier(b, T(47) - .1, 1.4, .4)
    S.wind(b, st(49), st(53) - st(49), .3, .3); S.wasser(b, T(50) - .5, st(53) - T(50) + .5, .35, -.2)
    marsch(b, T(50), E(51) - T(50), .4); S.murmeln(b, T(51), E(52) - T(51) + .4, .45)
    S.murmeln(b, st(53), st(56, .6) - st(53), .25); S.dumpf(b, T(54) - .1, .5)
    # Kapitel 5: Flucht, Drouet, Varennes, Rückkehr
    S.ping(b, wort('fortress', 57) - .1, .3, 740); S.whoosh(b, T(58), 2.0, .3)
    S.schritte(b, T(58), E(58) - T(58), 2.6, .35, menge=2)
    S.wind(b, st(59), st(60) - st(59), .2); S.knarren(b, T(59) + .3, .3, -.3)
    S.papier(b, T(60) - .2, 1.0, .35)
    S.schritte(b, T(61), E(61) - T(61), 3.2, .45, menge=1, pan=.3); S.stempel(b, T(62) + .1, .7)
    S.wind(b, st(63), st(64) - st(63), .2); S.papier(b, T(64) - .1, 1.2, .35); S.stempel(b, T(65) - .05, .8)
    S.dumpf(b, T(67) - .1, .5)
    # Kapitel 6: Krieg, Manifest, Sturm, Prozess, Terror
    S.whoosh(b, wort('war', 69) - .1, 1.4, .35); S.ping(b, wort('Austria', 69) - .2, .25, 520)
    S.papier(b, T(71) - .2, 1.2, .35); S.stempel(b, wort('destroy', 71) - .1, .8)
    S.knistern(b, st(73), st(75) - st(73), .5, 34, .2); S.murmeln(b, st(73), E(73) - st(73), .55); marsch(b, st(73), E(73) - st(73), .4)
    S.stempel(b, wort('republic', 74) - .1, 1.0)
    S.murmeln(b, st(75), E(75) - st(75), .25); S.dumpf(b, T(76) - .1, .8); S.dumpf(b, T(77) - .1, .5)
    S.zaehler_ticks(b, wort('seventeen', 78) - .4, wort('seventeen', 78) + 1.6, .16, .06); S.wind(b, st(78), st(80, .6) - st(78), .2)
    # Kapitel 7: Antwort, Twist, Erbe, Ausblick
    for i in (82, 83, 84, 85): S.dumpf(b, T(i) - .1, .45)
    S.zaehler_ticks(b, T(86) - .1, T(86) + 1.6, .16, .1)
    S.dumpf(b, T(87) - .1, .6); S.ping(b, wort('crown', 88) + .9, .3, 990)
    for i, tok in enumerate(('Equal', 'power', 'metre')): S.ping(b, wort(tok, 91) - .2, .25, 660 + i * 110, (i - 1) * .4)
    S.wind(b, st(92, .6), DUR - st(92, .6), .15); S.ping(b, T(93) - .2, .35, 880)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
