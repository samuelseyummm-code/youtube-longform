"""Video 11 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), Effekte aus der CC0-Sammlung und synthetisierte Geräusche.
Aufruf: python produktion/11_mauerfall/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

S.VIDEO = '11_mauerfall'
T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR
KAPS = R.KAPS

MUSIK = [
    (0, st(9, 1.0), 'hook', 140, 0),                   # Einstieg: Bornholmer Straße, Hauptfrage
    (st(9, 1.0), st(25, 1.0), 'spannung', 320, 0),     # Kapitel 1: Bau der Mauer
    (st(25, 1.0), st(37, 1.0), 'ruhig', 520, 0),       # Kapitel 2: Ungarn, Prag
    (st(37, 1.0), st(50, 1.0), 'spannung', 500, 0),    # Kapitel 3: Leipzig
    (st(50, 1.0), st(61, 1.0), 'ruhig', 760, 0),       # Kapitel 4: Der Zettel
    (st(61, 1.0), st(74, 1.0), 'hook', 330, 0),        # Kapitel 5: Pressekonferenz
    (st(74, 1.0), st(95, 1.0), 'spannung', 640, 0),    # Kapitel 6: Bornholmer Straße
    (st(95, 1.0), st(102), 'traurig', 420, 0),         # Kapitel 7: Antwort
    (st(102), st(104, .6), 'ruhig', 900, 0),           # Einheit, heute
    (st(104, .6), DUR + 1, 'antike', 520, 0),          # Ausblick Jericho
]


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .4)
    for i in KAPS: S.dumpf(b, T(i) - .5, .9)
    # Einstieg
    S.effekt(b, T(0) + .2, 'wind howling', 'night', amp=.12, laenge=6)
    S.effekt(b, wort('shouting', 1) - .3, 'crowd murmur', 'shouting', amp=.2, laenge=5)
    S.effekt(b, wort('weapons', 2) - .3, 'armor movement', 'weapons', amp=.18, laenge=2.5)
    S.effekt(b, wort('hours', 5) - .3, 'clock ticking', 'hours', amp=.15, laenge=3)
    S.effekt(b, wort('open', 6) - .2, 'heavy door', 'open', amp=.2, laenge=2.5)
    # Kapitel 1: Barbed Wire Sunday
    S.effekt(b, wort('soldiers', 9) - .3, 'marching army', 'soldiers', amp=.15, laenge=4)
    S.effekt(b, wort('wire', 9) - .2, 'chains rattle', 'wire', amp=.15, laenge=3)
    S.effekt(b, wort('concrete', 11) - .3, 'brick', 'concrete', amp=.2, laenge=2.5)
    S.effekt(b, wort('official', 14) - .3, 'typewriter', 'official', amp=.15, laenge=3)
    S.effekt(b, wort('watchtowers', 17) - .3, 'dog bark distant', 'watchtowers', amp=.1, laenge=3)
    S.effekt(b, wort('sand', 17) - .2, 'footsteps gravel', 'sand', amp=.15, laenge=3)
    S.effekt(b, wort('leader', 22) - .2, 'applause', 'leader', amp=.12, laenge=3)
    # Kapitel 2: The First Crack
    S.effekt(b, wort('Hungary', 25) - .3, 'map paper', 'Hungary', amp=.18, laenge=2.5)
    S.effekt(b, wort('fence', 27) - .2, 'chains rattle', 'fence', amp=.15, laenge=3, nr=1)
    S.effekt(b, wort('left', 29) - .2, 'running footsteps', 'left', amp=.15, laenge=3)
    S.effekt(b, wort('mud', 30) - .3, 'rain', 'mud', amp=.12, laenge=4)
    S.effekt(b, wort('leave', 31) - .2, 'crowd cheer', 'leave', amp=.15, laenge=4)
    S.effekt(b, wort('stayed', 35) - .2, 'whisper crowd', 'stayed', amp=.12, laenge=3)
    S.effekt(b, wort('church', 36) - .3, 'church bell', 'church', amp=.15, laenge=4)
    # Kapitel 3: We Are the People
    S.effekt(b, wort('prayers', 37) - .3, 'church ambience', 'prayers', amp=.15, laenge=4)
    S.effekt(b, wort('people', 38) - .3, 'crowd murmur', 'people', amp=.18, laenge=4, nr=1)
    S.effekt(b, wort('afraid', 39) - .2, 'heartbeat', 'afraid', amp=.15, laenge=3.5)
    S.effekt(b, wort('soldiers', 40) - .3, 'marching army', 'soldiers', amp=.15, laenge=3.5, nr=1)
    S.effekt(b, wort('Leipzig', 42) - .3, 'tension drone', 'Leipzig', amp=.15, laenge=3)
    S.effekt(b, wort('people', 43) - .5, 'riot crowd', 'people', amp=.12, laenge=3)
    S.effekt(b, wort('back', 44) - .3, 'footsteps stone', 'back', amp=.15, laenge=3)
    S.effekt(b, wort('paper', 49) - .3, 'paper rustle', 'paper', amp=.2, laenge=2)
    # Kapitel 4: The Note
    S.effekt(b, wort('published', 50) - .3, 'printing press', 'published', amp=.15, laenge=3)
    S.effekt(b, wort('rejected', 51) - .2, 'hit deep', 'rejected', amp=.2, laenge=2)
    S.effekt(b, wort('wrote', 52) - .2, 'quill writing', 'wrote', amp=.15, laenge=3)
    S.effekt(b, wort('morning', 56) - .3, 'clock ticking', 'morning', amp=.15, laenge=3, nr=1)
    S.effekt(b, wort('office', 57) - .3, 'wooden door knock', 'office', amp=.18, laenge=2)
    S.effekt(b, wort('note', 59) - .3, 'page turn', 'note', amp=.2, laenge=2)
    # Kapitel 5: The Press Conference
    S.effekt(b, wort('broadcast', 61) - .3, 'old radio', 'broadcast', amp=.12, laenge=3)
    S.effekt(b, wort('minutes', 63) - .3, 'old clock chime', 'minutes', amp=.12, laenge=3)
    S.effekt(b, wort('papers', 64) - .2, 'paper rustle', 'papers', amp=.2, laenge=2.5, nr=1)
    S.effekt(b, wort('immediately', 68) - .1, 'crowd gasp', 'immediately', amp=.12, laenge=2.5)
    S.effekt(b, wort('mistake', 69) - .2, 'sub drop', 'mistake', amp=.2, laenge=2.5)
    S.effekt(b, wort('closed', 72) - .3, 'heavy door', 'closed', amp=.18, laenge=2.5, nr=1)
    # Kapitel 6: Bornholmer Street
    S.effekt(b, wort('agency', 74) - .3, 'telegraph', 'agency', amp=.15, laenge=3)
    S.effekt(b, wort('news', 75) - .3, 'old radio', 'news', amp=.12, laenge=3, nr=1)
    S.effekt(b, wort('presenter', 77) - .3, 'gramophone crackle', 'presenter', amp=.1, laenge=3)
    S.effekt(b, wort('went', 79) - .3, 'footsteps stone', 'went', amp=.15, laenge=3, nr=1)
    S.effekt(b, wort('thousands', 82) - .3, 'market crowd', 'thousands', amp=.15, laenge=4)
    S.effekt(b, wort('stamped', 86) - .1, 'stone drop', 'stamped', amp=.15, laenge=1.5)
    S.effekt(b, wort('crush', 88) - .4, 'riser cinematic', 'crush', amp=.15, laenge=2.5)
    S.effekt(b, wort('gate', 91) - .4, 'gate wooden', 'gate', amp=.2, laenge=2.5)
    S.effekt(b, wort('walked', 92) - .3, 'crowd cheer', 'walked', amp=.18, laenge=5, nr=1)
    S.effekt(b, wort('midnight', 93) - .2, 'town bell', 'midnight', amp=.12, laenge=4)
    S.effekt(b, wort('Deutschmarks', 94) - .3, 'coins', 'Deutschmarks', amp=.15, laenge=2)
    # Kapitel 7: The Answer
    S.effekt(b, wort('spark', 96) - .2, 'fire crackling', 'spark', amp=.15, laenge=3)
    S.effekt(b, wort('fire', 98) - .2, 'big fire burning', 'fire', amp=.1, laenge=3)
    S.effekt(b, wort('shot', 101) - .2, 'singing bowl', 'shot', amp=.12, laenge=3)
    S.effekt(b, wort('united', 102) - .3, 'church bell', 'united', amp=.12, laenge=4, nr=1)
    S.effekt(b, wort('stones', 103) - .3, 'cobblestone street', 'stones', amp=.12, laenge=3)
    S.effekt(b, wort('Jericho', 105) - .3, 'fanfare trumpet', 'Jericho', amp=.12, laenge=3)
    S.effekt(b, wort('archaeologists', 106) - .3, 'wind desert', 'archaeologists', amp=.12, laenge=3)
    S.ping(b, T(107) - .2, .35, 880)
    S.effekte_speichern(HERE)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
