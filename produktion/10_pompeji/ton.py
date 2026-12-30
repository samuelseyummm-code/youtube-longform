"""Video 10 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), Effekte aus der CC0-Sammlung und synthetisierte Geräusche.
Aufruf: python produktion/10_pompeji/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

S.VIDEO = '10_pompeji'
T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(8, 1.0), 'hook', 60, 0),                  # Einstieg: Wolke, Bimsregen, Hauptfrage
    (st(8, 1.0), st(19, 1.0), 'antike', 200, 0),     # Kapitel 1: Stadt und Berg
    (st(19, 1.0), st(27, 1.0), 'ruhig', 120, 0),     # Kapitel 2: Die Warnung
    (st(27, 1.0), st(37, 1.0), 'spannung', 60, 0),   # Kapitel 3: Die Wolke, Rettung
    (st(37, 1.0), st(52, 1.0), 'spannung', 240, 0),  # Kapitel 4: Steine vom Himmel
    (st(52, 1.0), st(62, 1.0), 'hook', 220, 0),      # Kapitel 5: Fortune favours the bold
    (st(62, 1.0), st(77, 1.0), 'traurig', 60, 0),    # Kapitel 6: Die Glutwolke
    (st(77, 1.0), st(93, 1.0), 'ruhig', 380, 0),     # Kapitel 7: Woher wir es wissen
    (st(93, 1.0), st(100), 'traurig', 260, 0),       # Kapitel 8: Antwort
    (st(100), st(103, .6), 'antike', 420, 0),        # Vesuv heute
    (st(103, .6), DUR + 1, 'hook', 400, 0),          # Ausblick
]


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .4)
    for i in (8, 19, 27, 37, 52, 62, 77, 93): S.dumpf(b, T(i) - .5, .9)
    # Einstieg
    S.effekt(b, wort('town', 0) - .4, 'market crowd', 'town', amp=.16, laenge=6)
    S.effekt(b, wort('cloud', 1) - .3, 'volcano rumble', 'cloud', amp=.25, laenge=5)
    S.effekt(b, wort('stones', 2) - .2, 'stone drop', 'stones', amp=.2, laenge=3)
    S.effekt(b, wort('hours', 3) - .2, 'clock ticking', 'hours', amp=.15, laenge=3.5)
    S.effekt(b, wort('run', 4) - .2, 'running footsteps', 'run', amp=.18, laenge=2.5)
    S.effekt(b, wort('remains', 5) - .2, 'hit deep', 'remains', amp=.2, laenge=2)
    # Kapitel 1: Stadt und Berg
    S.effekt(b, wort('busy', 8) - .3, 'medieval market', 'busy', amp=.15, laenge=5)
    S.effekt(b, wort('bakeries', 9) - .3, 'grain mill', 'bakeries', amp=.15, laenge=3)
    S.effekt(b, wort('scratched', 10) - .2, 'stone scrape', 'scratched', amp=.18, laenge=2.5)
    S.effekt(b, wort('vineyards', 12) - .3, 'forest birds', 'vineyards', amp=.15, laenge=4)
    S.effekt(b, wort('Strabo', 16) - .3, 'scroll unroll', 'Strabo', amp=.22, laenge=2.5)
    S.effekt(b, wort('books', 17) - .3, 'book pages', 'books', amp=.22, laenge=2.5)
    # Kapitel 2: Die Warnung
    S.effekt(b, wort('earthquake', 19) - .3, 'earthquake rumble', 'earthquake', amp=.3, laenge=3.5)
    S.effekt(b, wort('damaged', 20) - .2, 'brick', 'damaged', amp=.2, laenge=2)
    S.effekt(b, wort('repairing', 21) - .3, 'wood chopping', 'repairing', amp=.15, laenge=3)
    S.effekt(b, wort('ignored', 22) - .1, 'tension drone', 'ignored', amp=.15, laenge=3)
    S.effekt(b, wort('shook', 24) - .2, 'earthquake rumble', 'shook', amp=.18, laenge=2.5, nr=1)
    S.effekt(b, wort('opened', 26) - .2, 'boom low', 'opened', amp=.28, laenge=3)
    # Kapitel 3: Die Wolke
    S.effekt(b, wort('Misenum', 28) - .3, 'harbor ambience', 'Misenum', amp=.15, laenge=5)
    S.effekt(b, wort('pine', 30) - .2, 'wind howling', 'pine', amp=.12, laenge=4)
    S.effekt(b, wort('fleet', 32) - .3, 'ship bell', 'fleet', amp=.15, laenge=2)
    S.effekt(b, wort('message', 34) - .3, 'wax seal', 'message', amp=.2, laenge=2)
    S.effekt(b, wort('boat', 35) - .3, 'ocean waves', 'boat', amp=.12, laenge=4)
    S.effekt(b, wort('rescue', 36) - .3, 'rowing oars', 'rescue', amp=.18, laenge=4)
    # Kapitel 4: Steine vom Himmel
    S.effekt(b, wort('wind', 38) - .2, 'wind desert', 'wind', amp=.15, laenge=4)
    S.effekt(b, wort('pumice', 39) - .2, 'stone drop', 'pumice', amp=.2, laenge=2, nr=1)
    S.effekt(b, wort('hour', 40) - .2, 'rain', 'hour', amp=.12, laenge=5)
    S.effekt(b, wort('lamps', 41) - .2, 'candle', 'lamps', amp=.18, laenge=2.5)
    S.effekt(b, wort('blocked', 44) - .2, 'horse cart', 'blocked', amp=.15, laenge=3)
    S.effekt(b, wort('storm', 45) - .2, 'storm', 'storm', amp=.12, laenge=3)
    S.effekt(b, wort('collapse', 48) - .1, 'impact cinematic', 'collapse', amp=.22, laenge=2.5)
    S.effekt(b, wort('leave', 50) - .2, 'footsteps gravel', 'leave', amp=.18, laenge=3)
    # Kapitel 5: Fortune favours the bold
    S.effekt(b, wort('coast', 52) - .3, 'ship creaking', 'coast', amp=.18, laenge=4)
    S.effekt(b, wort('stones', 53) - .2, 'fire crackling', 'stones', amp=.15, laenge=3)
    S.effekt(b, wort('bold', 55) - .1, 'gong', 'bold', amp=.15, laenge=3)
    S.effekt(b, wort('sailed', 56) - .3, 'sail flapping', 'sailed', amp=.18, laenge=3)
    S.effekt(b, wort('snoring', 57) - .2, 'night crickets', 'snoring', amp=.12, laenge=4)
    S.effekt(b, wort('pillows', 59) - .3, 'footsteps stone', 'pillows', amp=.15, laenge=3)
    S.effekt(b, wort('sea', 60) - .2, 'ocean waves', 'sea', amp=.18, laenge=4, nr=1)
    S.effekt(b, wort('boats', 61) - .3, 'whisper crowd', 'boats', amp=.12, laenge=4)
    # Kapitel 6: Die Glutwolke
    S.effekt(b, wort('collapsed', 63) - .2, 'sub drop', 'collapsed', amp=.22, laenge=2.5)
    S.effekt(b, wort('surge', 64) - .2, 'riser cinematic', 'surge', amp=.15, laenge=2.5)
    S.effekt(b, wort('horse', 66) - .3, 'horse gallop', 'horse', amp=.15, laenge=3)
    S.effekt(b, wort('night', 67) - .2, 'volcano rumble', 'night', amp=.22, laenge=4, nr=1)
    S.effekt(b, wort('heat', 68) - .2, 'big fire burning', 'heat', amp=.12, laenge=3)
    S.effekt(b, wort('morning', 69) - .3, 'rooster', 'morning', amp=.08, laenge=2)
    S.effekt(b, wort('beach', 73) - .3, 'seagulls', 'beach', amp=.08, laenge=3)
    S.effekt(b, wort('darkness', 75) - .3, 'heartbeat', 'darkness', amp=.15, laenge=3.5)
    S.effekt(b, wort('ash', 76) - .2, 'sandstorm', 'ash', amp=.12, laenge=4)
    # Kapitel 7: Woher wir es wissen
    S.effekt(b, wort('Tacitus', 79) - .3, 'quill writing', 'Tacitus', amp=.2, laenge=3)
    S.effekt(b, wort('letters', 80) - .3, 'page turn', 'letters', amp=.22, laenge=2)
    S.effekt(b, wort('layers', 82) - .3, 'paper rustle', 'layers', amp=.18, laenge=2)
    S.effekt(b, wort('dig', 84) - .2, 'sweeping', 'dig', amp=.18, laenge=3)
    S.effekt(b, wort('plaster', 87) - .3, 'pottery', 'plaster', amp=.18, laenge=2.5)
    S.effekt(b, wort('DNA', 89) - .2, 'singing bowl', 'DNA', amp=.12, laenge=3)
    S.effekt(b, wort('charcoal', 92) - .3, 'map paper', 'charcoal', amp=.18, laenge=2)
    # Kapitel 8: Antwort und heute
    S.effekt(b, wort('everyday', 94) - .3, 'cobblestone street', 'everyday', amp=.12, laenge=3)
    S.effekt(b, wort('fast', 96) - .2, 'whoosh', 'fast', amp=.18, laenge=2)
    S.effekt(b, wort('erupted', 100) - .3, 'thunder', 'erupted', amp=.12, laenge=3)
    S.effekt(b, wort('watch', 101) - .3, 'clock ticking', 'watch', amp=.12, laenge=3, nr=1)
    S.effekt(b, wort('buried', 102) - .3, 'stone scrape', 'buried', amp=.15, laenge=2.5, nr=1)
    S.effekt(b, wort('Berlin', 103) - .3, 'crowd cheer', 'Berlin', amp=.12, laenge=4)
    S.ping(b, T(104) - .2, .35, 880)
    S.effekte_speichern(HERE)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
