"""Video 7 Tonspur: Stimme (Algenib), Musik (Pixabay, sounds/LIZENZEN.md), Effekte aus der CC0-Sammlung und synthetisierte Geräusche.
Aufruf: python produktion/07_konstantinopel/ton.py  ->  audio/mix.wav"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import render as R
from kit import ton as S

S.VIDEO = '07_konstantinopel'
T, E, wort, st, DUR = R.T, R.E, R.wort, R.st, R.K.DUR

MUSIK = [
    (0, st(8, 1.0), 'hook', 60, 0),                  # Einstieg: letzte Nacht, Hauptfrage
    (st(8, 1.0), st(22, 1.0), 'ruhig', 120, 0),      # Kapitel 1: Die Mauern
    (st(22, 1.0), st(36, 1.0), 'antike', 200, 0),    # Kapitel 2: Der Sultan, Orban
    (st(36, 1.0), st(47, .35), 'spannung', 120, 0),  # Kapitel 3: Kanonen
    (st(47, .35), st(60, 1.0), 'antike', 320, 0),    # Kapitel 4: Hafen, Schiffe über Land
    (st(60, 1.0), st(69, 1.0), 'spannung', 260, 0),  # Kapitel 5: Tunnel, Mond
    (st(69, 1.0), st(82, 1.0), 'hook', 200, 0),      # Kapitel 6: letzte Nacht
    (st(82, 1.0), st(92, .35), 'traurig', 60, 0),    # Kapitel 7: Antwort, Folgen
    (st(92, .35), st(95, .6), 'ruhig', 400, 0),      # Wendung: Mauern heute
    (st(95, .6), DUR + 1, 'antike', 500, 0),         # Ausblick
]


def geraeusche(b):
    for a, fn, tr in R.K.SZENEN[1:]:
        if tr and tr[0] in ('wipe', 'whip', 'iris'): S.whoosh(b, a + tr[1] * .4, .9, .4)
    for i in (8, 22, 36, 47, 60, 69, 82): S.dumpf(b, T(i) - .5, .9)
    # Einstieg: Nacht auf der Mauer, Lager draußen
    S.effekt(b, wort('night', 0) - .3, 'wind howling', 'night', amp=.2, laenge=8)
    S.effekt(b, wort('walls', 1) - .3, 'fire crackling', 'walls', amp=.2, laenge=5)
    S.effekt(b, wort('defenders', 2) - .3, 'sword draw', 'defenders', amp=.25, laenge=3)
    S.effekt(b, wort('army', 3) - .3, 'war drums', 'army', amp=.25, laenge=5)
    S.effekt(b, wort('waiting', 3) - .2, 'campfire', 'waiting', amp=.2, laenge=4)
    S.effekt(b, wort('morning', 5) - .3, 'riser cinematic', 'morning', amp=.25, laenge=4)
    # Kapitel 1: Die Mauern
    S.effekt(b, wort('Constantine', 8) - .3, 'church bell', 'Constantine', amp=.2, laenge=4)
    S.effekt(b, wort('water', 11) - .3, 'ocean waves', 'water', amp=.25, laenge=5)
    S.effekt(b, wort('Walls', 12) - .3, 'stone scrape', 'Walls', amp=.3, laenge=3)
    S.effekt(b, wort('Arabs', 14) - .3, 'arrow whoosh', 'Arabs', amp=.2, laenge=4)
    S.effekt(b, wort('failed', 14) - .1, 'hit deep', 'failed', amp=.25, laenge=2)
    S.effekt(b, wort('knights', 16) - .3, 'chainmail', 'knights', amp=.3, laenge=3)
    S.effekt(b, wort('harbour', 18) - .3, 'harbor ambience', 'harbour', amp=.25, laenge=5)
    S.effekt(b, wort('Ottoman', 21) - .3, 'battle horn', 'Ottoman', amp=.2, laenge=3)
    # Kapitel 2: Der Sultan, die Festung, Orban
    S.effekt(b, wort('sultan', 22) - .3, 'fanfare trumpet', 'sultan', amp=.2, laenge=3)
    S.effekt(b, wort('fortress', 26) - .3, 'brick', 'fortress', amp=.3, laenge=2.5)
    S.effekt(b, wort('ships', 27) - .3, 'ship creaking', 'ships', amp=.25, laenge=4)
    S.effekt(b, wort('guns', 27) - .2, 'cannon shot', 'guns', amp=.25, laenge=3)
    S.effekt(b, wort('Orban', 30) - .3, 'blacksmith anvil', 'Orban', amp=.3, laenge=3)
    S.effekt(b, wort('pay', 31) - .2, 'coin drop', 'pay', amp=.3, laenge=2)
    S.effekt(b, wort('sultan', 32) - .2, 'coins', 'sultan', amp=.3, laenge=2)
    S.effekt(b, wort('bronze', 33) - .3, 'big fire burning', 'bronze', amp=.25, laenge=4)
    S.effekt(b, wort('oxen', 35) - .3, 'cattle', 'oxen', amp=.25, laenge=3)
    S.effekt(b, wort('pull', 35) - .2, 'carriage wheels', 'pull', amp=.25, laenge=3)
    # Kapitel 3: Kanonen
    S.effekt(b, wort('siege', 36) - .3, 'marching army', 'siege', amp=.25, laenge=4, nr=1)
    S.effekt(b, wort('guns', 39) - .2, 'cannon shot', 'guns', amp=.35, laenge=3, nr=1)
    S.effekt(b, wort('towers', 40) - .2, 'stone drop', 'towers', amp=.3, laenge=2.5)
    S.effekt(b, wort('reload', 42) - .3, 'clock ticking', 'reload', amp=.25, laenge=3)
    S.effekt(b, wort('wood', 43) - .3, 'wood chopping', 'wood', amp=.25, laenge=3)
    S.effekt(b, wort('Genoa', 44) - .3, 'chainmail', 'Genoa', amp=.25, laenge=3, nr=1)
    S.effekt(b, wort('attacked', 45) - .3, 'sword clash', 'attacked', amp=.2, laenge=3)
    # Kapitel 4: Hafen, Kette, Schiffe über Land
    S.effekt(b, wort('chain', 49) - .3, 'chains rattle', 'chain', amp=.3, laenge=3)
    S.effekt(b, wort('ships', 51) - .3, 'sail flapping', 'ships', amp=.25, laenge=4)
    S.effekt(b, wort('fleet', 51) - .2, 'rowing oars', 'fleet', amp=.2, laenge=3)
    S.effekt(b, wort('defeat', 52) - .2, 'hit deep', 'defeat', amp=.25, laenge=2)
    S.effekt(b, wort('hill', 54) - .3, 'rope creak', 'hill', amp=.25, laenge=4)
    S.effekt(b, wort('oxen', 55) - .3, 'cattle', 'oxen', amp=.2, laenge=3, nr=1)
    S.effekt(b, wort('pulled', 55) - .2, 'rope pull', 'pulled', amp=.25, laenge=3)
    S.effekt(b, wort('harbour', 56) - .3, 'seagulls', 'harbour', amp=.2, laenge=4)
    # Kapitel 5: Tunnel, Erschöpfung, Mond
    S.effekt(b, wort('tunnels', 61) - .3, 'cave drips', 'tunnels', amp=.25, laenge=4)
    S.effekt(b, wort('digging', 62) - .3, 'stone scrape', 'digging', amp=.25, laenge=3, nr=1)
    S.effekt(b, wort('destroyed', 63) - .3, 'earthquake rumble', 'destroyed', amp=.25, laenge=3)
    S.effekt(b, wort('peace', 65) - .3, 'campfire', 'peace', amp=.2, laenge=4, nr=1)
    S.effekt(b, wort('moon', 67) - .3, 'owl', 'moon', amp=.2, laenge=3)
    S.effekt(b, wort('eclipse', 68) - .3, 'tension drone', 'eclipse', amp=.25, laenge=5)
    # Kapitel 6: Die letzte Nacht
    S.effekt(b, wort('midnight', 70) - .3, 'marching army', 'midnight', amp=.25, laenge=4)
    S.effekt(b, wort('attacked', 71) - .3, 'sword clash', 'attacked', amp=.2, laenge=4, nr=1)
    S.effekt(b, wort('Janissaries', 72) - .3, 'battle horn', 'Janissaries', amp=.25, laenge=3, nr=1)
    S.effekt(b, wort('wounded', 73) - .2, 'impact cinematic', 'wounded', amp=.25, laenge=2.5)
    S.effekt(b, wort('panic', 75) - .3, 'crowd gasp', 'panic', amp=.2, laenge=3)
    S.effekt(b, wort('gate', 76) - .3, 'door creak', 'gate', amp=.3, laenge=3)
    S.effekt(b, wort('flags', 78) - .3, 'crowd cheer', 'flags', amp=.15, laenge=4)
    S.effekt(b, wort('fallen', 81) - .2, 'church bell', 'fallen', amp=.2, laenge=4, nr=1)
    # Kapitel 7: Antwort, Folgen, heute
    S.effekt(b, wort('cannons', 84) - .3, 'boom low', 'cannons', amp=.25, laenge=2.5)
    S.effekt(b, wort('ships', 85) - .3, 'ship bell', 'ships', amp=.2, laenge=2.5)
    S.effekt(b, wort('panic', 87) - .3, 'heartbeat', 'panic', amp=.2, laenge=3)
    S.effekt(b, wort('church', 88) - .3, 'cathedral reverb', 'church', amp=.2, laenge=4)
    S.effekt(b, wort('Istanbul', 89) - .3, 'medieval market', 'Istanbul', amp=.2, laenge=4)
    S.effekt(b, wort('historians', 91) - .3, 'page turn', 'historians', amp=.3, laenge=2)
    S.effekt(b, wort('walk', 94) - .3, 'footsteps stone', 'walk', amp=.25, laenge=4)
    S.effekt(b, wort('Egypt', 95) - .3, 'wind desert', 'Egypt', amp=.2, laenge=5)
    S.ping(b, T(96) - .2, .35, 880)
    S.effekte_speichern(HERE)


if __name__ == '__main__':
    info = S.mischen(HERE, DUR, MUSIK, geraeusche, abstand_db=18.5)
    print(json.dumps(info, ensure_ascii=False))
