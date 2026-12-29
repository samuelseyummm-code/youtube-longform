"""Video 9 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), Effekte aus der CC0-Sammlung und synthetisierte Geräusche.
Aufruf: python produktion/09_sarajevo/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

S.VIDEO = '09_sarajevo'
T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(8, 1.0), 'hook', 60, 0),                  # Einstieg: Straßenecke, Wagen, Hauptfrage
    (st(8, 1.0), st(20, 1.0), 'ruhig', 200, 0),      # Kapitel 1: Der Thronfolger
    (st(20, 1.0), st(31, 1.0), 'spannung', 60, 0),   # Kapitel 2: Die Verschwörer
    (st(31, 1.0), st(43, 1.0), 'spannung', 200, 0),  # Kapitel 3: Die Bombe
    (st(43, 1.0), st(51, 1.0), 'ruhig', 360, 0),     # Kapitel 4: Rathaus, neuer Plan
    (st(51, 1.0), st(62), 'hook', 200, 0),           # Kapitel 5: Die falsche Abbiegung
    (st(62), st(77, 1.0), 'antike', 120, 0),         # 37 Tage, Kapitel 6
    (st(77, 1.0), st(89, 1.0), 'spannung', 380, 0),  # Kapitel 7: Die Kette
    (st(89, 1.0), st(96), 'traurig', 60, 0),         # Kapitel 8: Antwort
    (st(96), st(100, .6), 'traurig', 240, 0),        # Letztes Detail
    (st(100, .6), DUR + 1, 'antike', 500, 0),        # Ausblick
]


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .4)
    for i in (8, 20, 31, 43, 51, 64, 77, 89): S.dumpf(b, T(i) - .5, .9)
    # Einstieg: Sonntagmorgen, Straßenecke
    S.effekt(b, wort('Sunday', 0) - .4, 'church bell', 'Sunday', amp=.18, laenge=5)
    S.effekt(b, wort('shop', 1) - .3, 'cobblestone street', 'shop', amp=.2, laenge=6)
    S.effekt(b, wort('failed', 2) - .2, 'heartbeat', 'failed', amp=.2, laenge=4)
    S.effekt(b, wort('car', 3) - .3, 'steam engine', 'car', amp=.18, laenge=4)
    S.effekt(b, wort('war', 5) - .2, 'boom low', 'war', amp=.2, laenge=3, nr=1)
    S.effekt(b, wort('world', 6) - .1, 'impact cinematic', 'world', amp=.22, laenge=2.5)
    # Kapitel 1: Der Thronfolger
    S.effekt(b, wort('rule', 8) - .3, 'fanfare trumpet', 'rule', amp=.15, laenge=3)
    S.effekt(b, wort('court', 12) - .3, 'banquet', 'court', amp=.15, laenge=4)
    S.effekt(b, wort('events', 13) - .3, 'footsteps wood', 'events', amp=.2, laenge=3)
    S.effekt(b, wort('army', 15) - .3, 'marching army', 'army', amp=.18, laenge=4)
    S.effekt(b, wort('tyrant', 16) - .2, 'tension drone', 'tyrant', amp=.18, laenge=3)
    S.effekt(b, wort('dangerous', 18) - .2, 'sub drop', 'dangerous', amp=.2, laenge=2)
    # Kapitel 2: Die Verschwörer
    S.effekt(b, wort('Ottoman', 20) - .3, 'map paper', 'Ottoman', amp=.25, laenge=2.5)
    S.effekt(b, wort('made', 21) - .2, 'stone drop', 'made', amp=.2, laenge=2)
    S.effekt(b, wort('secret', 25) - .3, 'door creak', 'secret', amp=.2, laenge=2.5)
    S.effekt(b, wort('paths', 26) - .3, 'footsteps gravel', 'paths', amp=.2, laenge=3)
    S.effekt(b, wort('not', 28) - .1, 'hit deep', 'not', amp=.22, laenge=2)
    S.effekt(b, wort('river', 30) - .3, 'river stream', 'river', amp=.18, laenge=4)
    # Kapitel 3: Die Bombe
    S.effekt(b, wort('Quay', 31) - .3, 'crowd murmur', 'Quay', amp=.15, laenge=5)
    S.effekt(b, wort('lamp', 35) - .2, 'blacksmith anvil', 'lamp', amp=.15, laenge=1.5)
    S.effekt(b, wort('exploded', 37) - .1, 'boom low', 'exploded', amp=.3, laenge=3)
    S.effekt(b, wort('hurt', 38) - .3, 'crowd gasp', 'hurt', amp=.15, laenge=2.5)
    S.effekt(b, wort('jumped', 39) - .1, 'splash', 'jumped', amp=.25, laenge=2)
    S.effekt(b, wort('raced', 40) - .3, 'horse cart', 'raced', amp=.15, laenge=3)
    # Kapitel 4: Rathaus, neuer Plan
    S.effekt(b, wort('town', 43) - .3, 'town bell', 'town', amp=.15, laenge=3)
    S.effekt(b, wort('speech', 43) - .3, 'paper rustle', 'speech', amp=.2, laenge=2)
    S.effekt(b, wort('bombs', 44) - .2, 'crowd murmur', 'bombs', amp=.12, laenge=3, nr=1)
    S.effekt(b, wort('hospital', 45) - .3, 'footsteps stone', 'hospital', amp=.2, laenge=3)
    S.effekt(b, wort('plan', 46) - .3, 'map paper', 'plan', amp=.2, laenge=2, nr=1)
    S.effekt(b, wort('drivers', 49) - .1, 'sub drop', 'drivers', amp=.2, laenge=2, nr=1)
    # Kapitel 5: Die falsche Abbiegung
    S.effekt(b, wort('bridge', 51, 1) - .3, 'river stream', 'bridge', amp=.15, laenge=4, nr=1)
    S.effekt(b, wort('turned', 53) - .3, 'carriage wheels', 'turned', amp=.18, laenge=3)
    S.effekt(b, wort('braked', 55) - .2, 'rope creak', 'braked', amp=.18, laenge=2)
    S.effekt(b, wort('novel', 57) - .3, 'book pages', 'novel', amp=.25, laenge=2)
    S.effekt(b, wort('shots', 58) - .1, 'hit deep', 'shots', amp=.22, laenge=2, nr=1)
    S.effekt(b, wort('children', 60) - .3, 'heartbeat', 'children', amp=.15, laenge=4, nr=1)
    # 37 Tage, Kapitel 6
    S.effekt(b, wort('days', 63) - .2, 'old clock chime', 'days', amp=.18, laenge=3)
    S.effekt(b, wort('Vienna', 64) - .3, 'telegraph', 'Vienna', amp=.18, laenge=3)
    S.effekt(b, wort('support', 67) - .3, 'quill writing', 'support', amp=.2, laenge=2.5)
    S.effekt(b, wort('ultimatum', 69) - .3, 'typewriter', 'ultimatum', amp=.18, laenge=3)
    S.effekt(b, wort('wrote', 72) - .3, 'page turn', 'wrote', amp=.22, laenge=2)
    S.effekt(b, wort('declared', 74) - .2, 'war drums', 'declared', amp=.2, laenge=3)
    # Kapitel 7: Die Kette
    S.effekt(b, wort('chain', 76) - .2, 'chains rattle', 'chain', amp=.22, laenge=2.5)
    S.effekt(b, wort('army', 79) - .3, 'steam train', 'army', amp=.18, laenge=4)
    S.effekt(b, wort('alarm', 80) - .2, 'air raid siren', 'alarm', amp=.08, laenge=2.5)
    S.effekt(b, wort('plan', 81) - .3, 'map paper', 'plan', amp=.2, laenge=2, nr=2)
    S.effekt(b, wort('marched', 84) - .3, 'marching army', 'marched', amp=.2, laenge=4, nr=1)
    S.effekt(b, wort('Britain', 85) - .3, 'ship bell', 'Britain', amp=.18, laenge=2)
    S.effekt(b, wort('war', 87) - .2, 'cannon shot', 'war', amp=.12, laenge=3)
    # Kapitel 8: Antwort, letztes Detail
    S.effekt(b, wort('race', 90) - .3, 'factory machine', 'race', amp=.12, laenge=3)
    S.effekt(b, wort('sleepwalkers', 93) - .3, 'owl', 'sleepwalkers', amp=.15, laenge=2)
    S.effekt(b, wort('fuse', 95) - .2, 'fire crackling', 'fuse', amp=.2, laenge=3)
    S.effekt(b, wort('prison', 97) - .3, 'prison cell door', 'prison', amp=.2, laenge=2.5)
    S.effekt(b, wort('museum', 99) - .3, 'cathedral reverb', 'museum', amp=.15, laenge=3)
    S.effekt(b, wort('volcano', 100) - .3, 'volcano rumble', 'volcano', amp=.2, laenge=4)
    S.ping(b, T(101) - .2, .35, 880)
    S.effekte_speichern(HERE)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
