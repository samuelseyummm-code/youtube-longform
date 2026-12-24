"""Video 5 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), Effekte aus der CC0-Sammlung und synthetisierte Geräusche.
Aufruf: python produktion/05_napoleon/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

S.VIDEO = '05_napoleon'
T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(7, 1.0), 'hook', 30, 0),                  # Einstieg, Hauptfrage
    (st(7, 1.0), st(19, 1.0), 'antike', 60, 0),      # Kapitel 1: Übergang, Plan
    (st(19, 1.0), st(31, 1.0), 'spannung', 120, 0),  # Kapitel 2: leere Straße, Sturm, Hitze
    (st(31, 1.0), st(44, 1.0), 'ruhig', 200, 0),     # Kapitel 3: Krankheiten, DNA
    (st(44, 1.0), st(56, 1.0), 'spannung', 400, 0),  # Kapitel 4: Borodino
    (st(56, 1.0), st(71, 1.0), 'traurig', 60, 0),    # Kapitel 5: Moskau
    (st(71, 1.0), st(89, 1.0), 'spannung', 600, 0),  # Kapitel 6: Rückweg, Winter, Beresina
    (st(89, 1.0), st(102), 'ruhig', 400, 0),         # Kapitel 7: Minard, Antwort
    (st(102), DUR + 1, 'antike', 300, 0),            # Bulletin, Ausblick
]


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .4)
    for i in (7, 17, 31, 44, 56, 71, 89): S.dumpf(b, T(i) - .5, .9)
    # Einstieg: Marsch im Juni, Trommeln, Wind und Schnee der Legende
    S.effekt(b, wort('soldiers', 0) - .3, 'marching army', 'soldiers', amp=.3, laenge=6)
    S.effekt(b, wort('war', 1) - .2, 'war drums', 'war', amp=.25, laenge=4)
    S.effekt(b, wort('snowflake', 2) - .3, 'wind howling', 'snowflake', amp=.25, laenge=4)
    S.effekt(b, wort('winter', 3) - .4, 'blizzard', 'winter', amp=.3, laenge=6)
    S.effekt(b, T(4) - .2, 'riser cinematic', 'really', amp=.25, laenge=4)
    # Kapitel 1: Fluss, Heer, Plan
    S.effekt(b, wort('river', 7) - .3, 'river stream', 'river', amp=.25, laenge=5)
    S.effekt(b, wort('army', 8) - .3, 'marching army', 'army', amp=.25, laenge=4, nr=1)
    S.effekt(b, wort('trade', 13) - .3, 'ship bell', 'trade', amp=.2, laenge=2.5)
    S.effekt(b, wort('plan', 16) - .3, 'map paper', 'plan', amp=.3, laenge=2.5)
    # Kapitel 2: verbrannte Erde, Wagen, Gewitter, Pferde, Hitze
    S.effekt(b, wort('burned', 20) - .2, 'big fire burning', 'burned', amp=.3, laenge=6)
    S.effekt(b, wort('wagons', 23) - .3, 'horse cart', 'wagons', amp=.3, laenge=4)
    S.effekt(b, wort('thunderstorm', 24) - .3, 'thunder', 'thunderstorm', amp=.4, laenge=4)
    S.effekt(b, wort('mud', 24) - .5, 'rain', 'mud', amp=.25, laenge=7)
    S.effekt(b, wort('horses', 25) - .2, 'horse neigh', 'horses', amp=.25, laenge=2.5)
    S.effekt(b, wort('heat', 28) - .3, 'wind desert', 'heat', amp=.25, laenge=6)
    S.effekt(b, wort('marched', 29) - .2, 'footsteps gravel', 'marched', amp=.25, laenge=4)
    # Kapitel 3: Lager, Läuse, Wasser, Grab, Studie
    S.effekt(b, wort('slept', 33) - .3, 'campfire', 'slept', amp=.3, laenge=6)
    S.effekt(b, wort('fever', 34) - .2, 'heartbeat', 'fever', amp=.25, laenge=3)
    S.effekt(b, wort('water', 35) - .3, 'river stream', 'water', amp=.2, laenge=3, nr=1)
    S.effekt(b, wort('builders', 38) - .2, 'stone scrape', 'builders', amp=.25, laenge=3)
    S.zaehler_ticks(b, T(40) - .1, T(40) + 1.0, .12, .08)
    S.effekt(b, wort('study', 41) - .2, 'page turn', 'study', amp=.3, laenge=2)
    # Kapitel 4: Borodino
    S.effekt(b, wort('Borodino', 45) - .2, 'cannon shot', 'Borodino', amp=.35, laenge=3)
    S.effekt(b, wort('bloodiest', 47) - .3, 'distant battle', 'bloodiest', amp=.3, laenge=6)
    S.effekt(b, wort('killed', 48) - .2, 'musket shot', 'killed', amp=.25, laenge=2)
    S.zaehler_ticks(b, wort('30', 48) - .2, wort('30', 48) + 1.2, .12, .08)
    S.effekt(b, wort('numbers', 49) - .3, 'paper rustle', 'numbers', amp=.25, laenge=2)
    S.effekt(b, wort('road', 54) - .3, 'horse trot', 'road', amp=.3, laenge=4)
    # Kapitel 5: Moskau, Feuer, Kreml, Warten
    S.effekt(b, wort('rode', 56) - .2, 'horse trot', 'rode', amp=.3, laenge=4, nr=1)
    S.effekt(b, wort('Nobody', 58) - .2, 'wind howling', 'Nobody', amp=.2, laenge=4, nr=1)
    S.effekt(b, wort('fires', 60) - .3, 'fire crackling', 'fires', amp=.35, laenge=8)
    S.effekt(b, wort('burned', 62) - .3, 'big fire burning', 'burned', amp=.3, laenge=5, nr=1)
    S.effekt(b, wort('letters', 64) - .3, 'quill writing', 'letters', amp=.3, laenge=3)
    S.effekt(b, wort('weeks', 66) - .3, 'clock ticking', 'weeks', amp=.25, laenge=4)
    # Kapitel 6: Abmarsch, Malojaroslawez, Kosaken, Winter, Beresina
    S.effekt(b, wort('carts', 68) - .3, 'horse cart', 'carts', amp=.3, laenge=5, nr=1)
    S.effekt(b, wort('sunny', 69) - .3, 'forest birds', 'sunny', amp=.2, laenge=4)
    S.effekt(b, wort('fought', 73) - .2, 'cannon shot', 'fought', amp=.25, laenge=3, nr=1)
    S.effekt(b, wort('Cossacks', 78) - .3, 'cavalry charge', 'Cossacks', amp=.3, laenge=4)
    S.effekt(b, wort('Snow', 80) - .3, 'blizzard', 'Snow', amp=.3, laenge=8, nr=1)
    S.effekt(b, wort('burned', 82) - .3, 'fire crackling', 'burned', amp=.3, laenge=4, nr=1)
    S.effekt(b, wort('Berezina', 83) - .3, 'river stream', 'Berezina', amp=.25, laenge=5, nr=2)
    S.effekt(b, wort('built', 85) - .2, 'wood chopping', 'built', amp=.3, laenge=3)
    S.effekt(b, wort('sledge', 87) - .3, 'snow footsteps', 'sledge', amp=.3, laenge=3)
    # Kapitel 7: Minard, Antwort, Bulletin, Thron
    S.effekt(b, wort('charts', 90) - .3, 'map paper', 'charts', amp=.3, laenge=2.5, nr=1)
    S.effekt(b, wort('temperature', 96) - .3, 'wind howling', 'temperature', amp=.15, laenge=4, nr=2)
    for tok in ('hunger', 'heat', 'disease', 'distance'): S.ping(b, wort(tok, 99) - .2, .2, 880)
    S.effekt(b, wort('printed', 104) - .3, 'printing press', 'printed', amp=.3, laenge=3)
    S.effekt(b, wort('cold', 105) - .2, 'boom low', 'cold', amp=.3, laenge=3)
    S.effekt(b, wort('throne', 108) - .3, 'impact cinematic', 'throne', amp=.3, laenge=3)
    S.wind(b, st(109, .6), DUR - st(109, .6), .12); S.ping(b, T(110) - .2, .35, 880)
    S.effekte_speichern(HERE)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
