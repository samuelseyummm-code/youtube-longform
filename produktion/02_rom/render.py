"""Video 2: How Rome Ruled the World - Bildspur (Baukasten produktion/kit).
Aufruf: ~/Developer/whisperx-venv/bin/python produktion/02_rom/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import bild as K
from kit import mittelmeer as M
from kit.karte import Ansicht, ansicht_zw
from kit.bild import (W, H, MX, MY, P, _p, Dyn, place, grund, kamera, sky, glowlayer, stars, ridge_pts, ridge, figur,
                      Particles, headline, unterzeile, etikett, kapitelkarte, zaehler, stempel,
                      sprite, put, fade, ease, ease3, mix, SKY, GLUT, KANTE, SIL, VORN, CREME, OCKER, GOLD, ROT, MOND)

HERE = os.path.dirname(os.path.abspath(__file__))
K.init(HERE)
T = lambda i: K.satz(i)[0]
E = lambda i: K.satz(i)[1]
wort = K.wort

# ---------- Farben Rom (innerhalb der Marke) ----------
MARMOR_L, MARMOR_S = (150, 132, 112), (70, 60, 56)
ZIEGEL = (96, 56, 42)
STEIN = (72, 62, 56)
GRAS1, GRAS2 = (40, 40, 34), (52, 50, 40)
SCHNEE = (168, 166, 162)
TIBER = (40, 50, 62)
NACHT = [(0, (10, 11, 16)), (380, (24, 24, 32)), (620, (56, 44, 42)), (720, (90, 60, 42))]
FEUER = [(0, (14, 10, 12)), (380, (40, 22, 20)), (620, (120, 56, 30)), (720, (170, 80, 36))]
BLAU = (92, 124, 168)   # Karthago auf Karten


def st(i, vor=.35): return T(i) - vor


# ===================== Malwerkzeuge Rom =====================
def tempel(p, cx, base, w, h, col=MARMOR_L, schatten=MARMOR_S, n=6, kante=True):
    """Tempelfront: Stufen, Säulen, Giebel."""
    p.rect(cx - w / 2 - 14, base - 16, cx + w / 2 + 14, base, schatten)
    p.rect(cx - w / 2 - 6, base - 30, cx + w / 2 + 6, base - 16, mix(schatten, col, .4))
    top = base - 30 - h * .72
    for k in range(n):
        x = cx - w / 2 + 10 + k * (w - 20) / (n - 1)
        p.rect(x - w * .028, top, x + w * .028, base - 30, col)
        p.rect(x - w * .028 + w * .036, top, x + w * .028, base - 30, mix(col, schatten, .45))
    p.rect(cx - w / 2 - 6, top - h * .08, cx + w / 2 + 6, top, col)
    p.poly([(cx - w / 2 - 12, top - h * .08), (cx + w / 2 + 12, top - h * .08), (cx, top - h * .28)], mix(col, schatten, .2))
    if kante: p.line([(cx - w / 2 - 12, top - h * .08), (cx, top - h * .28), (cx + w / 2 + 12, top - h * .08)], KANTE, 2)


def huette(p, x, base, s, col=(30, 26, 26), dach=(44, 36, 30)):
    p.rect(x - 26 * s, base - 30 * s, x + 26 * s, base, col)
    p.poly([(x - 36 * s, base - 26 * s), (x, base - 62 * s), (x + 36 * s, base - 26 * s)], dach)
    p.rect(x - 7 * s, base - 20 * s, x + 7 * s, base, (14, 12, 12))


def stadt(p, base, seed, col=SIL, hoehe=1.0, x0=-MX, x1=W + MX):
    """Silhouette einer römischen Stadt: Häuser, Tempel, Bögen, Kuppel."""
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        typ = r.choice(['haus', 'haus', 'haus', 'tempel', 'bogen', 'turm'])
        if typ == 'haus':
            w = r.uniform(50, 110); h_ = r.uniform(40, 110) * hoehe
            p.rect(x, base - h_, x + w, base, col); p.poly([(x - 4, base - h_), (x + w / 2, base - h_ - 18), (x + w + 4, base - h_)], col)
        elif typ == 'tempel':
            w = r.uniform(120, 180); h_ = r.uniform(110, 160) * hoehe
            p.rect(x, base - h_ * .75, x + w, base, col); p.poly([(x - 6, base - h_ * .75), (x + w / 2, base - h_), (x + w + 6, base - h_ * .75)], col)
        elif typ == 'bogen':
            w = r.uniform(110, 160); h_ = r.uniform(90, 140) * hoehe
            p.rect(x, base - h_, x + w, base, col)
        else:
            w = r.uniform(40, 60); h_ = r.uniform(140, 200) * hoehe
            p.rect(x, base - h_, x + w, base, col)
        x += w + r.uniform(-6, 18)


def legionaer(dy, x, y, s, ph=0., dirn=1, pose='geh', col=SIL, a=255, schild=True, speer=True):
    """Römischer Soldat: Figur + Helmbusch + Rechteckschild + Speer."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, a=a)
    F = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    dy.poly([F(-8, -6), F(-2, -16), F(10, -14), F(9, -8)], col, a)                      # Helmbusch
    if schild:
        cx, cy = x + dirn * 14 * s, y - 52 * s
        dy.poly([(cx - 11 * s, cy - 26 * s), (cx + 11 * s, cy - 28 * s), (cx + 12 * s, cy + 24 * s), (cx - 10 * s, cy + 26 * s)], col, a)
    if speer:
        bx = x - dirn * 6 * s
        dy.line([(bx, y - 10 * s), (bx + dirn * 8 * s, y - 128 * s)], col, 2.6 * s, a)


def kolonne(dy, x0, y, s, n, t, dirn=1, abstand=30, reihen=1, col=SIL, a=255, tempo=4.0, seed=0, pose='geh'):
    r = np.random.default_rng(seed)
    for j in range(reihen):
        for i in range(n):
            x = x0 - dirn * (i * abstand + j * abstand * .5) * s
            legionaer(dy, x, y + j * 10 * s + r.uniform(-1, 1) * s, s * (1 - j * .05), t * tempo + i * 1.3 + j, dirn, pose, col, a)


def galeere(dy, x, y, s, t=0., col=(26, 22, 22), a=255, dirn=1, segel=True, ruder=True, schief=0.):
    """Kriegsschiff (Seitenansicht): Rumpf mit Rammsporn, Ruderreihe, Segel. schief: Neigung (gestrandet)."""
    c, sn = math.cos(schief), math.sin(schief)
    F = lambda u, v: (x + dirn * (u * c - v * sn) * s, y + (u * sn + v * c) * s)
    dy.poly([F(-170, -40), F(-150, 0), F(140, 0), F(176, 8), F(150, -22), F(160, -46), F(-150, -34), F(-190, -70), F(-176, -40)], col, a)
    dy.line([F(-150, -36), F(150, -36)], mix(col, KANTE, .35), 2 * s, a)
    if ruder:
        for k in range(12):
            u = -120 + k * 22; ph = math.sin(t * 3 + k * .2)
            dy.line([F(u, -14), F(u + 18 * ph, 26)], col, 2.4 * s, a)
    if segel:
        dy.line([F(0, -36), F(0, -190)], col, 4 * s, a)
        dy.poly([F(-70, -180), F(70, -180), F(64, -80), F(-64, -80)], (130, 112, 92), int(a * .92))


def elefant(dy, x, y, s, ph=0., col=SIL, a=255, dirn=1):
    """Elefant (gehend), Füße bei y."""
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    for k, (lx, off) in enumerate(((-34, 0), (-22, math.pi), (22, math.pi), (34, 0))):
        sw = math.sin(ph + off) * 7
        dy.line([F(lx, -52), F(lx + sw * .5, -26), F(lx + sw, 0)], col, 13 * s, a)
    dy.poly([F(-52, -54), F(-46, -86), F(-10, -100), F(30, -96), F(52, -78), F(54, -52), F(30, -40), F(-30, -40)], col, a)   # Rumpf
    dy.poly([F(46, -92), F(70, -100), F(84, -86), F(84, -62), F(70, -54), F(50, -62)], col, a)                              # Kopf
    tr = math.sin(ph * .5) * 4
    dy.line([F(82, -70), F(92, -48), F(92 + tr, -26), F(98 + tr, -18)], col, 7 * s, a)                                    # Rüssel
    dy.poly([F(52, -94), F(40, -92), F(36, -64), F(52, -60)], mix(col, (60, 54, 52), .4), a)                                # Ohr
    dy.line([F(-52, -76), F(-62, -60)], col, 3 * s, a)                                                                      # Schwanz


def muenze(dy, cx, cy, r, col, rand, a=255):
    dy.circ((cx, cy), r, rand, a); dy.circ((cx, cy), r * .9, col, a)
    # Profilkopf
    F = lambda u, v: (cx + u * r, cy + v * r)
    dy.poly([F(-.25, -.5), F(.12, -.55), F(.32, -.3), F(.3, .05), F(.42, .12), F(.28, .2), F(.3, .45), F(-.2, .5), F(-.35, .1)], mix(col, rand, .5), a)


def kranz(dy, cx, cy, r, col, a=255):
    """Lorbeerkranz (Kaiser)."""
    for side in (-1, 1):
        for k in range(6):
            ang = math.radians(200 + k * 22) if side < 0 else math.radians(-20 - k * 22)
            px, py = cx + math.cos(ang) * r, cy - math.sin(ang) * r
            dy.poly([(px - 6, py), (px, py - 10), (px + 6, py), (px, py + 6)], col, a)


def wolf(dy, x, y, s, col=SIL, a=255):
    F = lambda u, v: (x + u * s, y + v * s)
    dy.poly([F(-110, -60), F(-60, -84), F(40, -86), F(80, -96), F(100, -128), F(112, -118), F(118, -132), F(128, -110), F(150, -96),
             F(152, -86), F(124, -80), F(100, -62), F(70, -54), F(-70, -52), F(-120, -62)], col, a)
    for lx in (-90, -66, 60, 84): dy.line([F(lx, -58), F(lx + 2, 0)], col, 11 * s, a)
    dy.line([F(-110, -66), F(-150, -40), F(-160, -20)], col, 9 * s, a)
    for k in range(2): dy.circ(F(-20 + k * 46, -16), 14 * s, col, a); dy.circ(F(-2 + k * 46, -30), 10 * s, col, a)


def thron(p, cx, base, s=1.0, col=(54, 40, 30), kante=KANTE):
    p.rect(cx - 70 * s, base - 40 * s, cx + 70 * s, base, col)
    p.rect(cx - 60 * s, base - 260 * s, cx + 60 * s, base - 40 * s, mix(col, (0, 0, 0), .2))
    p.poly([(cx - 70 * s, base - 260 * s), (cx, base - 300 * s), (cx + 70 * s, base - 260 * s)], col)
    p.line([(cx - 70 * s, base - 260 * s), (cx, base - 300 * s), (cx + 70 * s, base - 260 * s)], kante, 2)
    p.rect(cx - 90 * s, base - 120 * s, cx - 64 * s, base, col); p.rect(cx + 64 * s, base - 120 * s, cx + 90 * s, base, col)


def krone(dy, cx, cy, s, col=OCKER, a=255):
    dy.poly([(cx - 14 * s, cy), (cx + 14 * s, cy), (cx + 16 * s, cy - 14 * s), (cx + 7 * s, cy - 6 * s), (cx, cy - 16 * s),
             (cx - 7 * s, cy - 6 * s), (cx - 16 * s, cy - 14 * s)], col, a)


# ===================== Ebenen =====================
def L_huegel():
    def hills(p):
        X, Y = ridge_pts(700, 40, 7, 6); ridge(p, X, Y, (34, 32, 34), mix((34, 32, 34), KANTE, .25), 1.2)
        p.poly([(-MX, 760), (250, 640), (560, 600), (820, 650), (1000, 760)], (42, 38, 38))   # Palatin
        p.line([(250, 640), (560, 600), (820, 650)], mix((42, 38, 38), KANTE, .4), 2)
        p.poly([(1050, 770), (1300, 650), (1560, 640), (W + MX, 720), (W + MX, 780)], (40, 36, 36))
    def huts(p):
        for k, x in enumerate((330, 420, 520, 610, 700)): huette(p, x, 640 - 30 * math.sin((x - 250) / 570 * math.pi) + 18, .9)
    def fluss(p):
        p.poly([(-MX, 800), (W + MX, 770), (W + MX, 860), (-MX, 890)], TIBER)
        p.line([(-MX, 800), (W + MX, 770)], (70, 82, 96), 2)
        p.poly([(-MX, 885), (W + MX, 855), (W + MX, H + MY), (-MX, H + MY)], VORN)
        for x in (980, 1020, 1060, 1100): p.ell(x, 818, 18, 6, (60, 66, 72))                   # Furt: Steine im Fluss
    return {'sky': sky(NACHT, [(1300, 660, 700, 150, GLUT, .55), (1700, 330, 160, 160, (160, 160, 158), .28)]),
            'mond': _p(lambda p: p.ell(1700, 330, 40, 40, MOND)), 'stars': stars(260, 21, 480),
            'hills': _p(hills), 'huts': _p(huts), 'fluss': _p(fluss),
            'feuer': glowlayer([(x, 620 - 30 * math.sin((x - 250) / 570 * math.pi), 40, 26, (240, 150, 70), .45) for x in (330, 520, 700)])}


def L_palast():
    def halle(p):
        p.rect(-MX, -MY, W + MX, H + MY, (20, 17, 18))
        for x in (300, 640, 1280, 1620):
            p.rect(x - 40, 120, x + 40, 860, (36, 30, 30)); p.rect(x - 52, 100, x + 52, 130, (44, 36, 34))
            p.line([(x + 38, 130), (x + 38, 860)], mix((36, 30, 30), KANTE, .3), 2)
        p.poly([(640, 140), (960, -40), (1280, 140)], (28, 24, 24))
        p.rect(-MX, 860, W + MX, H + MY, (30, 26, 26)); p.line([(-MX, 860), (W + MX, 860)], mix((30, 26, 26), KANTE, .35), 2)
        for k in range(14): p.line([(k * 160 - 100, 860), (k * 160 - 400, H + MY)], (36, 31, 30), 2)
    def apsis(p):
        p.ell(960, 360, 300, 300, (58, 46, 30)); p.ell(960, 360, 270, 270, (70, 54, 32))
        for k in range(18):
            ang = math.pi * (k / 17); p.line([(960, 360), (960 + 270 * math.cos(ang), 360 - 270 * math.sin(ang))], (86, 66, 36), 2)
        p.rect(660, 360, 1260, 860, (20, 17, 18))
        thron(p, 960, 860, 1.1)
    return {'halle': _p(halle), 'apsis': _p(apsis),
            'glanz': glowlayer([(960, 300, 380, 300, (230, 170, 80), .35), (960, 860, 500, 80, (230, 150, 70), .25)])}


def L_nachtrom():
    def s1(p): stadt(p, 760, 3, (30, 26, 28), .9)
    def s2(p):
        stadt(p, 860, 4, (18, 16, 18), 1.3)
        p.rect(-MX, 860, W + MX, H + MY, (14, 13, 15))
    return {'sky': sky(FEUER, [(900, 700, 1100, 220, (230, 110, 50), .55)]), 'stars': stars(120, 41, 380), 's1': _p(s1), 's2': _p(s2)}


def L_ruhig_rom():
    def s1(p): stadt(p, 760, 13, (34, 30, 32), .9)
    def s2(p):
        stadt(p, 860, 14, (20, 18, 20), 1.25); p.rect(-MX, 860, W + MX, H + MY, (16, 15, 17))
    return {'sky': sky(SKY, [(1200, 690, 900, 150, GLUT, .55), (520, 210, 140, 140, (160, 160, 158), .25)]),
            'mond': _p(lambda p: p.ell(520, 210, 36, 36, MOND)), 'stars': stars(240, 43, 450), 's1': _p(s1), 's2': _p(s2)}


def L_forum():
    def f(p):
        p.rect(-MX, 840, W + MX, H + MY, (34, 30, 30)); p.line([(-MX, 840), (W + MX, 840)], mix((34, 30, 30), KANTE, .35), 2)
        tempel(p, 960, 840, 760, 560)
        for x in (180, 1740): p.rect(x - 30, 380, x + 30, 840, MARMOR_S); p.rect(x - 40, 360, x + 40, 384, MARMOR_S)
    return {'sky': sky(SKY, [(960, 690, 1100, 160, GLUT, .6)]), 'stars': stars(200, 51, 420), 'forum': _p(f)}


def L_meer():
    def k(p):
        p.poly([(-MX, 700), (W + MX, 700), (W + MX, H + MY), (-MX, H + MY)], (24, 32, 42))
        for i in range(10): p.line([(-MX, 720 + i * 26), (W + MX, 718 + i * 26)], (32, 42, 54), 2)
        p.poly([(-MX, 880), (500, 820), (1100, 870), (1500, 830), (W + MX, 860), (W + MX, H + MY), (-MX, H + MY)], (60, 50, 42))
        p.line([(-MX, 880), (500, 820), (1100, 870), (1500, 830), (W + MX, 860)], (110, 96, 80), 2)
    return {'sky': sky(SKY, [(1300, 690, 900, 150, GLUT, .6)]), 'stars': stars(200, 61, 430), 'kueste': _p(k),
            'far': _p(lambda p: (lambda X, Y: ridge(p, X, Y, (34, 32, 34)))(*ridge_pts(705, 14, 62, 6)))}


def L_see():
    def k(p):
        p.poly([(-MX, 640), (W + MX, 640), (W + MX, H + MY), (-MX, H + MY)], (22, 30, 40))
        for i in range(16): p.line([(-MX, 660 + i * 28), (W + MX, 656 + i * 28)], (30, 40, 52), 2)
    return {'sky': sky(SKY, [(600, 640, 900, 140, GLUT, .5)]), 'stars': stars(180, 71, 400), 'see': _p(k)}


def L_alpen():
    def b(p, base, amp, seed, col, schnee):
        X, Y = ridge_pts(base, amp, seed, 7); ridge(p, X, Y, col, None)
        for x, y in zip(X, Y):
            if y < base - amp * .3: p.poly([(x - 60, y + 50), (x, y), (x + 60, y + 50), (x + 20, y + 36), (x - 20, y + 44)], schnee)
    return {'sky': sky([(0, (14, 16, 22)), (420, (40, 42, 52)), (720, (96, 90, 96))], [(1400, 300, 400, 300, (200, 200, 210), .2)]),
            'stars': stars(200, 81, 380),
            'a1': _p(lambda p: b(p, 520, 180, 82, (60, 62, 72), (150, 150, 156))),
            'a2': _p(lambda p: b(p, 700, 160, 83, (44, 44, 52), (124, 124, 130))),
            'hang': _p(lambda p: p.poly([(-MX, 980), (W + MX, 640), (W + MX, H + MY), (-MX, H + MY)], (36, 36, 42))),
            'fg': _p(lambda p: p.poly([(-MX, 1040), (800, 1000), (W + MX, 960), (W + MX, H + MY), (-MX, H + MY)], (20, 20, 24)))}


def L_feld():
    def f(p):
        X, Y = ridge_pts(720, 16, 91, 6); ridge(p, X, Y, (38, 34, 34), mix((38, 34, 34), KANTE, .2), 1.2)
        p.poly([(-MX, 760), (W + MX, 740), (W + MX, H + MY), (-MX, H + MY)], (30, 28, 28))
    def fg(p):
        p.poly([(-MX, 960), (600, 930), (1300, 960), (W + MX, 940), (W + MX, H + MY), (-MX, H + MY)], (18, 17, 19))
        for x, ang in ((300, .5), (720, -.7), (1180, .9), (1560, -.4)):   # umgestürzte Feldzeichen
            p.line([(x, 960), (x + 160 * math.cos(ang), 960 - 40 - 60 * abs(math.sin(ang)))], (60, 46, 36), 5)
            ex, ey = x + 160 * math.cos(ang), 960 - 40 - 60 * abs(math.sin(ang)); p.rect(ex - 18, ey - 14, ex + 18, ey + 14, (90, 40, 34))
    return {'sky': sky([(0, (14, 13, 16)), (420, (34, 30, 32)), (720, (90, 60, 44))], [(960, 720, 1100, 140, GLUT, .4)]),
            'feld': _p(f), 'fg': _p(fg)}


def L_lager():
    def zelte(p):
        X, Y = ridge_pts(740, 10, 95, 6); ridge(p, X, Y, (36, 32, 32))
        for k in range(9):
            x = 80 + k * 220; p.poly([(x - 60, 760), (x, 700), (x + 60, 760)], (52, 44, 38)); p.line([(x - 60, 760), (x, 700), (x + 60, 760)], mix((52, 44, 38), KANTE, .3), 1.5)
        p.poly([(-MX, 760), (W + MX, 760), (W + MX, H + MY), (-MX, H + MY)], (28, 26, 26))
        p.rect(840, 700, 1080, 760, (44, 38, 34)); p.line([(840, 700), (1080, 700)], KANTE, 2)            # Podest
    return {'sky': sky(SKY, [(960, 690, 1000, 150, GLUT, .55)]), 'stars': stars(200, 96, 430), 'zelte': _p(zelte)}


def L_fluss():
    def u(p):
        X, Y = ridge_pts(700, 12, 101, 6); ridge(p, X, Y, (30, 30, 32))
        p.poly([(-MX, 760), (W + MX, 740), (W + MX, H + MY), (-MX, H + MY)], (30, 30, 30))
        p.poly([(640, H + MY), (860, 760), (980, 760), (1000, H + MY)], (36, 46, 58))
        p.line([(860, 760), (640, H + MY)], (70, 82, 96), 2); p.line([(980, 760), (1000, H + MY)], (70, 82, 96), 2)
    return {'sky': sky(NACHT, [(1100, 680, 900, 130, GLUT, .45), (1560, 300, 150, 150, (160, 160, 158), .3)]),
            'mond': _p(lambda p: p.ell(1560, 300, 38, 38, MOND)), 'stars': stars(260, 102, 470), 'ufer': _p(u)}


def L_senat():
    def h(p):
        p.rect(-MX, -MY, W + MX, H + MY, (22, 19, 20))
        for x in range(100, 1900, 260):
            p.rect(x - 34, 80, x + 34, 820, (40, 34, 34)); p.line([(x + 32, 80), (x + 32, 820)], mix((40, 34, 34), KANTE, .25), 2)
        for k in range(4): p.rect(-MX, 640 + k * 50, W + MX, 640 + k * 50 + 40, (32 + k * 3, 28 + k * 2, 28 + k * 2))  # Sitzreihen
        p.rect(-MX, 840, W + MX, H + MY, (30, 26, 26))
    return {'halle': _p(h), 'licht': glowlayer([(960, 500, 500, 360, (230, 160, 80), .28)])}


def L_strasse():
    def s(p):
        X, Y = ridge_pts(640, 20, 111, 6); ridge(p, X, Y, (40, 38, 38), mix((40, 38, 38), KANTE, .2), 1.2)
        p.poly([(-MX, 660), (W + MX, 650), (W + MX, H + MY), (-MX, H + MY)], GRAS1)
        p.poly([(940, 660), (980, 660), (1460, H + MY), (460, H + MY)], (70, 64, 60))
        for k in range(18):   # Pflastersteine (Fugen)
            f = (k / 18) ** 1.8; y = 660 + (H + MY - 660) * f; hw = 20 + 500 * f
            p.line([(960 - hw, y), (960 + hw, y)], (52, 48, 46), 1 + 3 * f)
        p.line([(940, 660), (460, H + MY)], (110, 96, 80), 2); p.line([(980, 660), (1460, H + MY)], (110, 96, 80), 2)
        for x0, sgn in ((900, -1), (1020, 1)):   # Zypressen entlang der Straße
            for k in range(7):
                f = (k / 7) ** 1.6; x = 960 + sgn * (60 + 700 * f); y = 660 + 380 * f; hh = 40 + 380 * f
                p.poly([(x - 8 - 22 * f, y), (x, y - hh), (x + 8 + 22 * f, y)], (22, 26, 22))
    return {'sky': sky(SKY, [(960, 640, 900, 140, GLUT, .6)]), 'stars': stars(160, 112, 400), 'land': _p(s)}


def L_wall():
    def w(p):
        X, Y = ridge_pts(700, 60, 121, 5); ridge(p, X, Y, (38, 40, 36), mix((38, 40, 36), KANTE, .2), 1.2)
        pts = [(x, y + 30) for x, y in zip(X, Y)]
        p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], GRAS1)
        p.line([(x, y - 14) for x, y in pts], (120, 110, 98), 34); p.line([(x, y - 31) for x, y in pts], (168, 150, 120), 4)
        for k in range(30, len(pts) - 1, 55): x, y = pts[k]; p.rect(x - 34, y - 96, x + 34, y - 20, (110, 100, 88)); p.line([(x - 34, y - 96), (x + 34, y - 96)], (168, 150, 120), 3)    # Kastelle
    return {'sky': sky([(0, (16, 18, 22)), (420, (40, 44, 50)), (720, (84, 80, 80))], [(1300, 640, 800, 150, (200, 160, 110), .35)]),
            'wall': _p(w)}


def _bg(fn, name): return K.layers(name, fn)


FUNKEN = Particles(70, 5, 1.8, 30, 10, 24, 120, col=(255, 160, 80), rise=True, blur=1)
SCHNEEF = Particles(120, 6, 1.6, 40, -30, 20, 90, col=(230, 230, 236), blur=1)
STAUB = Particles(60, 7, 1.5, 12, -8, 22, 70, col=(240, 190, 120), rise=True, blur=1)


# ===================== Karten-Hilfen =====================
WEG_117 = [(51.5, -0.12), (50.3, 2.8), (48.9, 2.3), (46.8, 4.8), (45.8, 4.8), (45.7, 6.8), (45.1, 7.7), (45.0, 9.7), (45.4, 12.4), (45.7, 13.6),
           (46.1, 14.5), (45.5, 18.7), (44.8, 20.5), (43.3, 21.9), (42.7, 23.3), (42.1, 24.7), (41.7, 26.6), (41.0, 28.9), (40.4, 30.5),
           (39.9, 32.9), (38.7, 34.9), (37.3, 34.9), (36.2, 36.15)]
RAUTE = lambda n: M.ORTE[n]


def ort(name, a, seite='r', col=OCKER, puls=None, label=None):
    return (name if label is None else label, M.ORTE[name], a, seite, col, puls)


# ===================== Szenen =====================
def s_hook(t, lt, D):
    """Satz 0-1: Reich 117, Weg Britannien - Syrien."""
    k = ease3((t - T(0)) / 6)
    v = ansicht_zw(Ansicht(46.0, 10.0, 34), Ansicht(43.0, 14.0, 26), k)
    w = ease((t - wort('walk', 0) + .3) / 3.4)
    geb = [(M.REICH_117, ROT, fade(t, T(1) - .3, 1e9, .8), None, .7)]
    lin = [(WEG_117, OCKER, 4, w, 1, True)]
    pk = [ort('LONDINIUM', fade(t, wort('Britain', 0) - .3, 1e9), 'u', CREME, None, 'BRITAIN'),
          ort('ANTIOCH', fade(t, wort('Syria', 0) - .3, 1e9), 'r', CREME, t if w >= 1 else None, 'SYRIA'),
          ort('ROME', fade(t, T(1), 1e9), 'r', OCKER, t)]
    fr = M.karte(v, geb, lin, pk)
    headline(fr, t, T(1) - .1, 1e9, 'AD 117', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(1) + .5, 1e9, 'ONE EMPIRE AROUND THE WHOLE MEDITERRANEAN', cy=255)
    return fr


def s_huetten(t, lt, D):
    """Satz 2-3: ein paar Hütten auf einem Hügel; Hauptfrage."""
    L = _bg(L_huegel, 'huegel')
    cam = kamera(lt, D, 1.25, 1.05, (-180, 40), (-40, 0))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08)
    place(fr, L['hills'], cam, .5); place(fr, L['feuer'], cam, .5, .6 + .3 * math.sin(t * 5)); place(fr, L['huts'], cam, .5)
    place(fr, L['fluss'], cam, 1.0)
    k = ease((t - T(3)) / 2.0)
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(140 * k))))
    headline(fr, t, T(3) - .1, 1e9, 'HOW DID ROME RISE,', size=84, cy=430, sp=8)
    headline(fr, t, wort('fall', 3) - .4, 1e9, (('AND WHY DID IT FALL', OCKER), ('?', CREME)), size=84, cy=540, sp=8)
    return fr


def _ravenna(t, lt, D, cam, junge=1.0, schatten=0.0, krone_weg=0.0, kiste=None):
    L = _bg(L_palast, 'palast')
    fr = grund(L['halle'], cam, .6); place(fr, L['apsis'], cam, .8); place(fr, L['glanz'], cam, .8, .8 + .2 * math.sin(t * 1.3))
    dy = Dyn()
    if junge > 0:
        (x, y), z = cam.scr(.8, 960, 820)
        hc = figur(dy, x, y, 1.6 * z, 'schreib', 0, 1, SIL, a=int(255 * junge), kilt=False)
        if krone_weg < 1: krone(dy, hc[0], hc[1] - 10 * z, 1.1 * z, OCKER, int(255 * junge * (1 - krone_weg)))
    if schatten > 0:
        (x, y), z = cam.scr(1.0, 1700 - 140 * ease(schatten), 1000)
        figur(dy, x, y, 5.4 * z, 'steh', 0, -1, (6, 6, 8), a=int(220 * min(1, schatten * 2)))
    if kiste is not None:
        (x, y), z = cam.scr(1.0, 960 + 1100 * ease(kiste), 980)
        dy.poly([(x - 90, y), (x + 90, y), (x + 90, y - 70), (x - 90, y - 70)], (70, 50, 34)); dy.line([(x - 90, y - 70), (x + 90, y - 70)], KANTE, 2)
        krone(dy, x, y - 74, 1.6, OCKER); dy.poly([(x - 60, y - 70), (x - 20, y - 110), (x + 30, y - 70)], ROT)
    dy.draw(fr)
    return fr


def s_ravenna(t, lt, D):
    """Satz 4-7: Ravenna 476, Junge auf dem Thron, Odoaker kommt."""
    cam = kamera(lt, D, 1.0, 1.12, (0, 20), (40, -10))
    sch = ease((t - wort('Odoacer', 6) + .4) / 2.5)
    fr = _ravenna(t, lt, D, cam, schatten=sch)
    headline(fr, t, wort('476', 4) - .3, E(4) + .3, 'AD 476', size=110, cy=170, sp=12)
    etikett(fr, t, T(5) + .1, E(5) + .3, 'RAVENNA, ITALY', 'CAPITAL OF THE WESTERN ROMAN EMPIRE')
    unterzeile(fr, t, wort('Romulus', 6) - .2, E(6) + .3, 'ROMULUS AUGUSTULUS', cy=170, col=CREME, size=40)
    unterzeile(fr, t, wort('Odoacer', 6) - .1, E(6) + .3, 'AND THE GENERAL ODOACER', cy=230, col=OCKER, size=30)
    k = ease((t - T(7) - .6) / 2.2)
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(170 * k))))
    zaehler(fr, t, T(7) + .2, 1e9, 1200, von=0, dauer=2.0, prefix='MORE THAN ', suffix=' YEARS BACK', size=72, cy=540)
    return fr


def s_legende(t, lt, D):
    """Satz 8-10: Kapitel 1, Legende von Romulus und Remus."""
    L = _bg(L_huegel, 'huegel')
    cam = kamera(lt, D, 1.0, 1.06, (40, 0), (-20, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08)
    place(fr, L['hills'], cam, .5); place(fr, L['fluss'], cam, 1.0)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 960, 885); wolf(dy, x, y, 1.6 * z, SIL); dy.draw(fr)
    kapitelkarte(fr, t, T(8) - .4, T(8) + 2.2, 1, 'THE VILLAGE')
    headline(fr, t, wort('Romulus', 9) - .2, E(10) + .3, 'ROMULUS & REMUS', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('753', 9) - .2, E(10) + .3, 'FOUNDED ROME IN 753 BC, SAYS THE LEGEND', cy=255)
    stempel(fr, t, T(10) - .05, E(10) + .4, 'LEGEND', cy=520, size=110)
    return fr


def s_pfosten(t, lt, D):
    """Satz 11-13: Pfostenlöcher auf dem Palatin, Hütte wird rekonstruiert."""
    fr = Image.new('RGBA', (W, H), (40, 36, 34, 255))
    a = np.asarray(fr).astype(np.float32); a[..., :3] += M._noise()[..., None] * 14; fr = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    cx, cy, rx, ry = 960, 600, 430, 250
    dy = Dyn()
    n = 14
    for k in range(n):
        ang = 2 * math.pi * k / n; al = fade(t, T(12) - .2 + k * .12, 1e9, .25)
        if al > 0: dy.circ((cx + rx * math.cos(ang), cy + ry * math.sin(ang)), 22, (18, 15, 15), int(255 * al))
    dy.circ((cx, cy), 26, (18, 15, 15), int(255 * fade(t, T(12) + 1.6, 1e9)))
    kk = ease((t - T(13) + .2) / 2.0)
    if kk > 0:
        pts = [(cx + rx * math.cos(2 * math.pi * j / 60), cy + ry * math.sin(2 * math.pi * j / 60)) for j in range(int(60 * kk) + 1)]
        if len(pts) > 1: dy.line(pts, OCKER, 4)
        dy.poly([(cx - 30, cy + ry - 6), (cx + 30, cy + ry - 6), (cx + 30, cy + ry + 6), (cx - 30, cy + ry + 6)], OCKER, int(255 * kk))
    dy.draw(fr)
    etikett(fr, t, T(11) - .2, T(13) - .2, 'PALATINE HILL, ROME', 'POSTHOLES OF IRON AGE HUTS')
    zaehler(fr, t, max(T(13) + .1, wort('three', 13) - .3), 1e9, 2800, dauer=1.4, prefix='≈ ', suffix=' YEARS OLD', size=80, cy=170)
    return fr


def s_furt(t, lt, D):
    """Satz 14-16: Warum hier? Hügel, Furt, Salzhändler."""
    L = _bg(L_huegel, 'huegel')
    cam = kamera(lt, D, 1.08, 1.0, (60, -10), (-40, 10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08)
    place(fr, L['hills'], cam, .5); place(fr, L['feuer'], cam, .5, .6 + .3 * math.sin(t * 5)); place(fr, L['huts'], cam, .5)
    place(fr, L['fluss'], cam, 1.0)
    dy = Dyn()
    if t > T(16) - 1:
        for i in range(3):
            (x, y), z = cam.scr(1.0, 900 + (t - T(16)) * 50 - i * 80, 840 + i * 6)
            figur(dy, x, y, 1.3 * z, 'trag', t * 4 + i * 2, 1, SIL)
    dy.draw(fr)
    headline(fr, t, T(14) - .1, E(14) + .2, 'WHY HERE?', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('hills', 15) - .1, wort('place', 15), 'HILLS: EASY TO DEFEND', cy=170, col=CREME, size=40)
    unterzeile(fr, t, wort('place', 15), E(15) + .2, 'A PLACE TO CROSS THE TIBER', cy=170, col=CREME, size=40)
    unterzeile(fr, t, T(16) - .1, 1e9, 'TRADERS CARRYING SALT', cy=170, col=CREME, size=40)
    return fr


def s_republik(t, lt, D):
    """Satz 17-21: Könige, Vertreibung 509 v. Chr., Konsuln und Senat."""
    L = _bg(L_forum, 'forum')
    cam = kamera(lt, D, 1.0, 1.08, (0, 10), (0, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['forum'], cam, .7)
    dy = Dyn()
    gone = ease((t - wort('threw', 18) + .1) / 1.6)
    (x, y), z = cam.scr(1.0, 960, 1000)
    if gone < 1:
        hc = figur(dy, x - 300 * gone, y, 2.8 * z, 'steh' if gone == 0 else 'geh', t * 3, -1 if gone else 1, SIL, a=int(255 * (1 - gone)))
        krone(dy, hc[0], hc[1] - 18 * z, 1.4 * z, OCKER, int(255 * (1 - ease(gone * 2))))
    if gone > .4:
        fall = ease((t - wort('threw', 18)) / 1.2); krone(dy, x + 40 * z, y - 290 * z + 270 * z * fall, 1.4 * z, OCKER, int(255 * (1 - ease((t - E(19)) / 1))))
    ak = fade(t, T(20) - .2, 1e9, .6)
    if ak > 0:
        for sx in (-1, 1):
            (fx, fy), z2 = cam.scr(1.0, 960 + sx * 260, 1000); figur(dy, fx, fy, 2.6 * z2, 'steh', 0, -sx, SIL, a=int(255 * ak))
        sk = fade(t, wort('council', 20) - .2, 1e9, .6)
        for i in range(13):
            ang = math.pi * (i / 12); (fx, fy), z3 = cam.scr(.9, 960 - 620 * math.cos(ang), 860 - 90 * math.sin(ang))
            figur(dy, fx, fy, 1.4 * z3, 'steh', 0, 1, (24, 22, 24), a=int(255 * sk))
    dy.draw(fr)
    kapitelkarte(fr, t, T(17) - .4, T(17) + 2.2, 2, 'THE REPUBLIC')
    headline(fr, t, wort('509', 18) - .2, E(18) + .2, '509 BC', size=100, cy=170, sp=12)
    headline(fr, t, T(19) - .1, E(19) + .2, 'NO MORE KINGS', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('two', 20) - .1, wort('council', 20) - .1, 'TWO CONSULS  ·  CHOSEN EVERY YEAR', cy=170, col=CREME, size=40)
    unterzeile(fr, t, wort('council', 20) - .1, E(20) + .3, 'THE SENATE GIVES ADVICE', cy=170, col=CREME, size=40)
    headline(fr, t, T(21) - .1, 1e9, 'THE ROMAN REPUBLIC', size=90, cy=170, sp=8)
    unterzeile(fr, t, T(21) + .5, 1e9, 'SPQR  ·  THE SENATE AND PEOPLE OF ROME', cy=255)
    return fr


def s_gallier(t, lt, D):
    """Satz 22-25: Gallier plündern Rom, Gold."""
    L = _bg(L_nachtrom, 'nachtrom')
    cam = kamera(lt, D, 1.0, 1.1, (-40, 0), (30, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    FUNKEN.draw(fr, t, .9)
    k = fade(t, T(24) - .2, E(24) + .4, .5)
    if k > 0:   # Waage mit Gold
        dy = Dyn(); cx, cy = 960, 560
        dy.line([(cx, cy - 180), (cx, cy + 120)], CREME, 6, int(255 * k)); dy.line([(cx - 220, cy - 150), (cx + 220, cy - 130)], CREME, 6, int(255 * k))
        for sx, yy in ((-220, -150), (220, -130)):
            dy.line([(cx + sx, cy + yy), (cx + sx - 70, cy + yy + 120)], CREME, 2, int(255 * k)); dy.line([(cx + sx, cy + yy), (cx + sx + 70, cy + yy + 120)], CREME, 2, int(255 * k))
            dy.poly([(cx + sx - 90, cy + yy + 120), (cx + sx + 90, cy + yy + 120), (cx + sx + 60, cy + yy + 150), (cx + sx - 60, cy + yy + 150)], CREME, int(255 * k))
        for j in range(6): dy.circ((cx - 250 + j * 12, cy - 40 - (j % 2) * 14), 20, OCKER, int(255 * k))
        dy.draw(fr)
    headline(fr, t, wort('390', 23) - .2, E(23) + .3, '≈ 390 BC', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('Gauls', 23) - .1, E(23) + .3, 'THE GAULS SACK ROME', cy=255)
    unterzeile(fr, t, T(24), E(24) + .3, 'GOLD TO MAKE THEM LEAVE  ·  ACCORDING TO ROMAN WRITERS', cy=170, col=CREME, size=34)
    k2 = ease((t - T(25) + .1) / 1)
    if k2 > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(150 * k2))))
    headline(fr, t, T(25) - .1, 1e9, 'HOW DID THIS CITY', size=84, cy=440, sp=8)
    headline(fr, t, wort('ruling', 25) - .4, 1e9, (('END UP RULING ITALY', OCKER), ('?', CREME)), size=84, cy=550, sp=8)
    return fr


def s_falsch(t, lt, D):
    """Satz 26-28: falsche Fährte - Rom gewann jede Schlacht?"""
    L = _bg(L_feld, 'feld')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (-20, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['feld'], cam, .5); place(fr, L['fg'], cam, 1.0)
    headline(fr, t, wort('Rome', 26) - .2, 1e9, (('ROME WON EVERY BATTLE', CREME), ('?', OCKER)), size=80, cy=170, sp=6)
    stempel(fr, t, T(27) - .05, 1e9, 'NO', cy=500, size=150)
    unterzeile(fr, t, T(28) - .1, 1e9, 'ROME LOST MANY BATTLES', cy=255, size=40)
    return fr


RING = [(math.cos(2 * math.pi * k / 8 - math.pi / 2), math.sin(2 * math.pi * k / 8 - math.pi / 2)) for k in range(8)]
STAEDTE = ['ETRUSCANS', 'SAMNITES', 'LATINS', 'GREEKS', 'UMBRIANS', 'VOLSCI', 'SABINES', 'CAMPANIANS']


def _bund(fr, t, rot, verb, buerger=-1, flow=-1, alle_hell=0):
    cx, cy, R = 960, 575, 255
    dy = Dyn()
    for k, (ux, uy) in enumerate(RING):
        x, y = cx + R * ux * 1.35, cy + R * uy
        if verb > 0: dy.line([(x, y), (cx, cy)], OCKER, 3, int(200 * verb))
        col = mix(ROT, OCKER, verb) if rot > 0 else (70, 64, 60)
        dy.circ((x, y), 46, (14, 12, 12), 255); dy.circ((x, y), 40, col, int(255 * max(rot, .3)))
        if buerger >= 0 and k % 3 == 0: dy.circ((x, y), 54, CREME, int(160 * buerger)); dy.circ((x, y), 48, (14, 12, 12), int(255 * buerger)); dy.circ((x, y), 40, col, 255)
        if flow >= 0:
            for j in range(3):
                f = ((flow * .45 + j / 3 + k * .07) % 1); px, py = x + (cx - x) * f, y + (cy - y) * f
                dy.circ((px, py), 7, CREME, int(220 * math.sin(f * math.pi)))
    dy.circ((cx, cy), 82, (14, 12, 12), 255); dy.circ((cx, cy), 74, ROT, 255)
    dy.draw(fr)
    put(fr, sprite((('ROME', CREME),), K.SERIF, 40, 6), cy, 1)
    for k, (ux, uy) in enumerate(RING):
        x, y = cx + R * ux * 1.35, cy + R * uy
        put(fr, sprite(((STAEDTE[k], CREME),), K.SANS, 22, 3), y + (66 if uy > .5 else -66 if uy < -.5 else 0), .85, cx=x + (0 if abs(ux) < .5 else 118 * (1 if ux > 0 else -1)))


def _dunkel():
    fr = Image.new('RGBA', (W, H), (18, 16, 18, 255))
    a = np.asarray(fr).astype(np.float32); a[..., :3] += M._noise()[..., None] * 8
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([360, 160, 1560, 1000], fill=255); g = g.filter(ImageFilter.GaussianBlur(160))
    a[..., :3] += (np.asarray(g, np.float32)[..., None] / 255) * np.array([30, 20, 12]); return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def s_verbuendete(t, lt, D):
    """Satz 29-34: Besiegte werden Verbündete."""
    fr = _dunkel()
    rot = ease((t - T(30) + .3) / .8); verb = ease((t - T(31) + .1) / .8)
    _bund(fr, t, rot, verb, buerger=ease((t - T(33)) / .8) if t > T(33) - .1 else -1, flow=(t - T(32)) if t > T(32) else -1)
    headline(fr, t, wort('real', 29) - .2, E(29) + .2, 'THE REAL TRICK', size=90, cy=150, sp=10)
    unterzeile(fr, t, T(30) - .1, E(30) + .1, 'DEFEATED CITIES WERE NOT WIPED OUT', cy=150, col=CREME, size=40)
    headline(fr, t, wort('allies', 31) - .3, E(31) + .3, 'THEY BECAME ALLIES', size=84, cy=150, sp=8, col=OCKER)
    unterzeile(fr, t, T(32) - .1, E(32) + .2, 'OWN LEADERS  ·  BUT SOLDIERS FOR ROME', cy=150, col=CREME, size=40)
    unterzeile(fr, t, T(33) - .1, E(33) + .2, 'SOME BECAME ROMAN CITIZENS', cy=150, col=CREME, size=40)
    headline(fr, t, T(34) - .1, 1e9, (('EVERY ENEMY = ', CREME), ('MORE SOLDIERS', OCKER)), size=72, cy=150, sp=6)
    return fr


def s_strasse(t, lt, D):
    """Satz 35-36: Via Appia, Legion marschiert."""
    L = _bg(L_strasse, 'strasse')
    cam = kamera(lt, D, 1.0, 1.1, (0, 10), (0, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['land'], cam, .9)
    dy = Dyn()
    for i in range(16):   # Kolonne läuft in die Tiefe
        f = ((i / 16) + lt * .035) % 1; f2 = 1 - f; d = f2 ** 1.8
        y = 660 + (H - 660 + 40) * d; z = .2 + 2.2 * d
        for sx in (-1, 1):
            (x, yy), _ = cam.scr(.9, 960 + sx * 60 * z, y)
            legionaer(dy, x, yy, z * .9, t * 4 + i, 1 if sx > 0 else -1, 'geh', SIL)
    dy.draw(fr)
    unterzeile(fr, t, T(35) - .1, E(35) + .3, 'ROADS TO MOVE SOLDIERS FAST', cy=170, col=CREME, size=40)
    etikett(fr, t, wort('Via', 36) - .2, 1e9, 'VIA APPIA  ·  STARTED 312 BC', 'ROME TO CAPUA, LATER TO BRUNDISIUM')
    return fr


def s_italien(t, lt, D):
    """Satz 37-38: Italien um 270 v. Chr., dann Karthago (Kapitel 3)."""
    k = ease3((t - T(38) - 1.4) / 2.6)
    v = ansicht_zw(Ansicht(41.6, 13.6, 105), Ansicht(39.0, 8.0, 52), k)
    geb = [(M.ITALIEN_270, ROT, fade(t, T(37) - .3, 1e9, .8), None, .8),
           (M.KARTHAGO_264, BLAU, fade(t, T(38) + 1.8, 1e9, .8), None, .8)]
    lin = [(M.VIA_APPIA, OCKER, 3, ease((t - T(37) + .3) / 1.5), fade(t, T(37) - .3, T(38) + 1.8), False)]
    pk = [ort('ROME', 1, 'l', OCKER, t), ort('CARTHAGE', fade(t, T(38) + 2.0, 1e9), 'r', BLAU, t)]
    fr = M.karte(v, geb, lin, pk)
    headline(fr, t, T(37) - .1, T(38) - .3, '≈ 270 BC', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(37) + .4, T(38) - .3, 'ROME CONTROLS MOST OF ITALY', cy=255)
    kapitelkarte(fr, t, T(38) - .4, T(38) + 1.9, 3, 'CARTHAGE')
    headline(fr, t, T(38) + 2.1, 1e9, (('CARTHAGE', mix(BLAU, CREME, .5)),), size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('richer', 38) + .2 if wort('richer', 38) > T(38) + 2.3 else T(38) + 2.4, 1e9, 'RICHER  ·  RULED THE WAVES', cy=255, col=CREME)
    return fr


def s_flotte(t, lt, D):
    """Satz 39-41: fast keine Kriegsschiffe, gestrandetes Schiff, 100 Schiffe."""
    L = _bg(L_meer, 'meer')
    cam = kamera(lt, D, 1.0, 1.1, (40, 0), (-30, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['far'], cam, .3); place(fr, L['kueste'], cam, .8)
    dy = Dyn()
    if t < T(41) - .2:
        (x, y), z = cam.scr(.8, 1150, 860); galeere(dy, x, y, 1.6 * z, 0, (30, 24, 22), 255, -1, segel=False, ruder=False, schief=-.12)
        if t > T(40):
            for i in range(4):
                (fx, fy), z2 = cam.scr(1.0, 520 + i * 90, 900); figur(dy, fx, fy, 1.6 * z2, 'zeig' if i % 2 else 'steh', 0, 1, SIL)
    else:
        n = int(min(1, max(0, (t - T(41) + .2) / 3.2)) * 20) + 1
        for i in range(n):
            col, row = i % 5, i // 5
            (x, y), z = cam.scr(.8, 260 + col * 350 + row * 70, 730 + row * 62); galeere(dy, x, y, (.42 + row * .08) * z, t + i, (30, 24, 22), 255, 1, segel=False, ruder=True)
    dy.draw(fr)
    unterzeile(fr, t, T(39) - .1, E(39) + .3, 'ROME: ALMOST NO WARSHIPS', cy=170, col=CREME, size=40)
    unterzeile(fr, t, T(40) - .1, E(40) + .3, 'A STRANDED CARTHAGINIAN WARSHIP', cy=170, col=CREME, size=40)
    zaehler(fr, t, wort('hundred', 41) - .2, 1e9, 100, dauer=2.0, prefix='≈ ', suffix=' WARSHIPS', size=96, cy=170)
    unterzeile(fr, t, wort('two', 41) - .2, 1e9, 'IN ROUGHLY TWO MONTHS  ·  ACCORDING TO ANCIENT WRITERS', cy=255)
    return fr


def s_corvus(t, lt, D):
    """Satz 42: Enterbrücke mit Dorn."""
    L = _bg(L_see, 'see')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['see'], cam, .8)
    dy = Dyn(); bob = math.sin(t * 1.4) * 4
    (x1, y1), z = cam.scr(.9, 640, 760 + bob); galeere(dy, x1, y1, 1.5 * z, t, (30, 24, 22), 255, 1, segel=False)
    (x2, y2), _ = cam.scr(.9, 1340, 770 - bob); galeere(dy, x2, y2, 1.5 * z, t + 1, (22, 26, 34), 255, -1, segel=False)
    k = ease((t - wort('bridge', 42) + .1) / 1.2)
    px, py = x1 + 150 * z, y1 - 60 * z                              # Drehpunkt am Mast
    ang = math.radians(80 - 72 * k); L_ = 330 * z
    ex, ey = px + L_ * math.cos(ang), py - L_ * math.sin(ang)
    dy.line([(px, py), (ex, ey)], (110, 90, 66), 16 * z); dy.line([(px, py - 8 * z), (ex, ey - 8 * z)], KANTE, 2 * z)
    dy.poly([(ex - 8 * z, ey), (ex + 8 * z, ey), (ex + 2 * z, ey + 34 * z)], CREME)            # Dorn
    if k >= 1:
        for i in range(3):
            f = ((t - wort('bridge', 42) - 1.2) * .5 + i / 3) % 1; fx = px + (ex - px) * f; fy = py + (ey - py) * f
            legionaer(dy, fx, fy - 8 * z, .7 * z, t * 4 + i, 1, 'geh', SIL)
    dy.draw(fr)
    headline(fr, t, wort('boarding', 42) - .3, 1e9, 'A BOARDING BRIDGE', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('spike', 42) - .2, 1e9, 'THE "CORVUS"  ·  A SEA BATTLE FOUGHT LIKE ONE ON LAND', cy=255)
    return fr


def s_sizilien(t, lt, D):
    """Satz 43-44: Sieg 241 v. Chr., Hannibal."""
    v = ansicht_zw(Ansicht(38.5, 12.0, 70), Ansicht(39.0, 6.0, 52), ease3((t - T(44)) / 2.4))
    geb = [(M.ITALIEN_270, ROT, 1, None, .6), (M.KARTHAGO_264[:1] + M.KARTHAGO_264[3:], BLAU, 1, None, .6),
           (M.KARTHAGO_264[1:3], mix(BLAU, ROT, ease((t - T(43)) / 1.2)), 1, None, .6),
           ([[(38.4, 12.0), (38.4, 15.8), (36.5, 15.8), (36.5, 12.0)]], ROT, ease((t - T(43)) / 1.2), None, .6)]
    pk = [ort('ROME', 1, 'l', OCKER, None), ort('CARTHAGE', 1, 'r', BLAU, t if t > T(44) else None)]
    fr = M.karte(v, geb, [], pk)
    headline(fr, t, T(43) - .1, E(43) + .2, '241 BC', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(43) + .4, E(43) + .2, 'ROME WINS THE FIRST WAR  ·  SICILY BECOMES ROMAN', cy=255)
    headline(fr, t, wort('Hannibal', 44) - .3, 1e9, 'HANNIBAL', size=110, cy=170, sp=16)
    unterzeile(fr, t, wort('Hannibal', 44) + .3, 1e9, 'GENERAL OF CARTHAGE', cy=255)
    return fr


def s_route(t, lt, D):
    """Satz 45-46: 218 v. Chr., nicht über das Meer."""
    v = ansicht_zw(Ansicht(40.0, 5.5, 48), Ansicht(42.0, 6.5, 56), ease3((t - T(45)) / 6))
    geb = [(M.ROM_133[:3], ROT, 1, None, .6), ([M.KARTHAGO_264[0], M.KARTHAGO_264[3], [(40.0, -6.0), (41.0, 0.5), (38.0, 0.2), (37.0, -6.0)]], BLAU, 1, None, .6)]
    see = [(36.85, 10.33), (38.5, 11.5), (40.5, 12.8)]
    lin = [(see, CREME, 3, ease((t - T(45)) / 1.2), fade(t, T(45), E(46) + .3), False)]
    pk = [ort('NEW CARTHAGE', 1, 'u', BLAU, None, 'SPAIN'), ort('CARTHAGE', 1, 'r', BLAU, None), ort('ROME', 1, 'r', OCKER, None)]
    fr = M.karte(v, geb, lin, pk)
    k = fade(t, T(46) - .1, 1e9)
    if k > 0:   # rotes X über dem Seeweg
        mx, my = v.xy(38.8, 11.7); dy = Dyn()
        dy.line([(mx - 40, my - 40), (mx + 40, my + 40)], (200, 60, 46), 10, int(255 * k)); dy.line([(mx - 40, my + 40), (mx + 40, my - 40)], (200, 60, 46), 10, int(255 * k)); dy.draw(fr)
    headline(fr, t, wort('218', 45) - .3, 1e9, '218 BC', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(46) - .1, 1e9, 'NOT BY SEA', cy=255, size=40)
    return fr


def s_alpen(t, lt, D):
    """Satz 47: Marsch über die Alpen mit Elefanten (Karte, dann Berge)."""
    if t < T(47) + 2.6:
        v = ansicht_zw(Ansicht(42.0, 6.5, 56), Ansicht(43.0, 7.5, 62), ease3((t - T(47)) / 2.6))
        lin = [(M.HANNIBAL, OCKER, 4, ease((t - T(47) + .4) / 2.6), 1, True)]
        geb = [(M.ROM_133[:3], ROT, 1, None, .6)]
        fr = M.karte(v, geb, lin, [ort('NEW CARTHAGE', 1, 'u', BLAU, None, 'SPAIN'), ort('ROME', 1, 'r', OCKER, None), ('ALPS', (45.6, 7.4), fade(t, T(47) + .8, 1e9), 'o', CREME, None)])
        unterzeile(fr, t, T(47) - .1, 1e9, 'SPAIN  →  OVER THE ALPS  →  ITALY', cy=170, col=CREME, size=40)
        return fr
    L = _bg(L_alpen, 'alpen')
    lt2 = t - T(47) - 2.6
    cam = kamera(lt2, 6, 1.0, 1.08, (-20, 0), (20, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['a1'], cam, .2); place(fr, L['a2'], cam, .35)
    place(fr, L['hang'], cam, .7)
    dy = Dyn()
    for i in range(7):
        u = ((i / 7) + lt2 * .025) % 1; x = -100 + u * 2100; y = 980 - (x + MX) / (W + 2 * MX) * 340
        (sx, sy), z = cam.scr(.7, x, y)
        if i % 2 == 0: elefant(dy, sx, sy, .9 * z, t * 2.5 + i, SIL)
        else: legionaer(dy, sx, sy, .8 * z, t * 4 + i, 1, 'geh', SIL, schild=False)
    dy.draw(fr)
    place(fr, L['fg'], cam, 1.0); SCHNEEF.draw(fr, t, .8)
    unterzeile(fr, t, T(47) + 2.6, 1e9, 'SOLDIERS, HORSES AND WAR ELEPHANTS', cy=170, col=CREME, size=40)
    return fr


def s_cannae(t, lt, D):
    """Satz 48-51: Cannae 216 v. Chr.; gibt Rom auf?"""
    L = _bg(L_feld, 'feld')
    cam = kamera(lt, D, 1.08, 1.0, (30, -10), (-30, 10))
    fr = grund(L['sky'], cam, .05); place(fr, L['feld'], cam, .5); place(fr, L['fg'], cam, 1.0)
    STAUB.draw(fr, t, .5)
    etikett(fr, t, wort('Cannae', 48) - .2, E(48) + .2, 'CANNAE, SOUTHERN ITALY  ·  216 BC', 'HANNIBAL DESTROYS A HUGE ROMAN ARMY')
    unterzeile(fr, t, T(49) + .1, E(49) + .3, "ONE OF ROME'S WORST DEFEATS", cy=170, col=CREME, size=44)
    headline(fr, t, T(50) - .1, 1e9, (('GIVE UP', CREME), ('?', OCKER)), size=110, cy=170, sp=12)
    stempel(fr, t, T(51) - .05, 1e9, 'NO', cy=540, size=150)
    return fr


def s_treue(t, lt, D):
    """Satz 52-53: Verbündete bleiben treu, neue Heere."""
    fr = _dunkel()
    _bund(fr, t, 1, 1, flow=(t - T(52)))
    headline(fr, t, T(52) - .1, E(52) + .3, 'REMEMBER THE ALLIES?', size=84, cy=150, sp=8)
    unterzeile(fr, t, T(53) - .1, 1e9, 'MOST STAYED LOYAL  ·  NEW ARMIES', cy=150, col=CREME, size=40)
    return fr


def s_zama(t, lt, D):
    """Satz 54-55: Zama 202 v. Chr., Rom stärkste Macht."""
    k = ease3((t - T(55) + .3) / 2.6)
    v = ansicht_zw(Ansicht(38.5, 9.5, 60), Ansicht(39.5, 14.0, 34), k)
    geb = [(M.ROM_133, ROT, fade(t, T(55) - .3, 1e9, .8), None, .7), (M.ROM_133[:3], ROT, 1, None, .6),
           ([M.KARTHAGO_264[0]], BLAU, 1 - ease((t - T(55)) / 1), None, .6)]
    pk = [ort('ZAMA', fade(t, wort('202', 54) - .2, E(54) + .4), 'l', OCKER, t), ort('CARTHAGE', 1, 'r', BLAU, None), ort('ROME', 1, 'r', OCKER, None)]
    fr = M.karte(v, geb, [], pk)
    headline(fr, t, wort('202', 54) - .3, E(54) + .2, '202 BC', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('Scipio', 54) - .3, E(54) + .2, 'SCIPIO BEATS HANNIBAL AT ZAMA', cy=255)
    headline(fr, t, T(55) - .1, 1e9, 'THE STRONGEST POWER', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(55) + .5, 1e9, 'ROMAN LANDS AROUND 133 BC', cy=255)
    return fr


def s_general(t, lt, D):
    """Satz 56-57: Kapitel 4, Generäle mit treuen Soldaten."""
    L = _bg(L_lager, 'lager')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['zelte'], cam, .7)
    dy = Dyn()
    (gx, gy), z = cam.scr(.7, 960, 700); hc = legionaer(dy, gx, gy, 2.0 * z, 0, 1, 'zeig', SIL, schild=False, speer=False)
    dy.poly([(gx - 10 * z, gy - 130 * z), (gx - 46 * z, gy - 20 * z), (gx - 10 * z, gy - 30 * z)], ROT)                   # Umhang
    for j in range(2):
        for i in range(12):
            (x, y), z2 = cam.scr(1.0, 140 + i * 150 + j * 70, 1010 + j * 40); legionaer(dy, x, y, (1.6 + j * .2) * z2, 0, 1 if x < gx else -1, 'steh', (16, 15, 17))
    dy.draw(fr)
    kapitelkarte(fr, t, T(56) - .4, T(56) + 2.3, 4, 'FROM REPUBLIC TO EMPEROR')
    unterzeile(fr, t, T(57) - .1, 1e9, 'GENERALS: RICH AND FAMOUS', cy=170, col=CREME, size=40)
    unterzeile(fr, t, wort('loyal', 57) - .2, 1e9, 'SOLDIERS LOYAL TO THEM, NOT TO THE REPUBLIC', cy=240)
    return fr


def s_rubikon(t, lt, D):
    """Satz 58-60: Caesar überschreitet den Rubikon."""
    L = _bg(L_fluss, 'fluss')
    cam = kamera(lt, D, 1.0, 1.1, (-30, 0), (30, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08); place(fr, L['ufer'], cam, .9)
    dy = Dyn()
    for i in range(14):
        x = 200 + ((lt * 60 + i * 120) % 1600); (sx, sy), z = cam.scr(.9, x, 900 + (i % 2) * 30)
        legionaer(dy, sx, sy, 1.3 * z, t * 4 + i, 1, 'geh', SIL)
    dy.draw(fr)
    etikett(fr, t, wort('49', 58) - .2, E(58) + .2, 'THE RUBICON  ·  49 BC', 'BORDER OF ITALY')
    unterzeile(fr, t, T(59) + .1, E(59) + .3, 'AGAINST THE LAW  →  CIVIL WAR', cy=170, col=CREME, size=44)
    headline(fr, t, T(60) - .1, 1e9, 'DICTATOR FOR LIFE', size=90, cy=170, sp=8)
    unterzeile(fr, t, T(60) + .3, 1e9, 'JULIUS CAESAR', cy=255)
    return fr


def s_senat(t, lt, D):
    """Satz 61-63: 44 v. Chr., Senatoren töten Caesar (nur angedeutet: Licht erlischt)."""
    L = _bg(L_senat, 'senat')
    cam = kamera(lt, D, 1.0, 1.06, (0, 10), (0, -10))
    aus = ease((t - wort('killed', 61) - .2) / 1.4)
    fr = grund(L['halle'], cam, .7); place(fr, L['licht'], cam, .7, 1 - .7 * aus)
    dy = Dyn()
    for i in range(10):
        (x, y), z = cam.scr(1.0, 400 + i * 120, 960 + (i % 2) * 10); figur(dy, x, y, 2.0 * z, 'steh', 0, 1 if i < 5 else -1, (14, 13, 15))
    (x, y), z = cam.scr(1.0, 960, 930)
    if aus < 1:
        figur(dy, x, y, 2.4 * z, 'steh', 0, 1, mix((130, 40, 34), (14, 13, 15), aus), a=int(255 * (1 - aus * .7)))
    dy.draw(fr)
    if aus > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (4, 4, 6, int(110 * aus))))
    headline(fr, t, wort('44', 61) - .3, E(61) + .3, '44 BC', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(62) - .1, E(62) + .2, 'THEY WANTED TO SAVE THE REPUBLIC', cy=170, col=CREME, size=40)
    headline(fr, t, T(63) - .1, 1e9, 'INSTEAD, THEY ENDED IT', size=84, cy=170, sp=8, col=OCKER)
    return fr


def s_augustus(t, lt, D):
    """Satz 64-67: Augustus, erster Kaiser, Pax Romana."""
    L = _bg(L_forum, 'forum')
    cam = kamera(lt, D, 1.12, 1.0, (0, -30), (0, 10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['forum'], cam, .6)
    fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, 110)))
    dy = Dyn(); (x, y), z = cam.scr(1.0, 960, 1040)
    dy.poly([(x - 150 * z, y), (x + 150 * z, y), (x + 120 * z, y - 120 * z), (x - 120 * z, y - 120 * z)], (60, 52, 48))       # Sockel
    hc = figur(dy, x, y - 120 * z, 4.0 * z, 'zeig', 0, 1, (120, 108, 96), kilt=False)
    kranz(dy, hc[0], hc[1] - 4 * z, 34 * z, OCKER, int(255 * fade(t, T(66) - .2, 1e9)))
    dy.draw(fr)
    headline(fr, t, wort('Augustus', 64) - .3, E(64) + .3, 'AUGUSTUS', size=110, cy=170, sp=16)
    unterzeile(fr, t, wort('27', 64) - .3, E(64) + .3, '27 BC  ·  BORN OCTAVIAN, ADOPTED BY CAESAR', cy=255)
    unterzeile(fr, t, T(65) - .1, E(65) + .2, 'NEVER CALLED HIMSELF KING', cy=170, col=CREME, size=44)
    headline(fr, t, T(66) - .1, E(66) + .3, "ROME'S FIRST EMPEROR", size=84, cy=170, sp=8)
    headline(fr, t, wort('Pax', 67) - .3, 1e9, 'PAX ROMANA', size=100, cy=170, sp=14)
    unterzeile(fr, t, wort('Pax', 67) + .2, 1e9, 'ABOUT 200 YEARS OF RELATIVE PEACE', cy=255)
    return fr


def s_netz(t, lt, D):
    """Satz 68-70: Kapitel 5, Straßennetz."""
    v = ansicht_zw(Ansicht(42.0, 12.0, 30), M.V_REICH, ease3(lt / 10))
    geb = [(M.REICH_117, ROT, .8, None, .5)]
    kw = ease((t - T(69) + .2) / 3.2)
    lin = [(s, OCKER, 3, kw, 1, True) for s in M.STRASSEN] + [(M.VIA_APPIA, OCKER, 3, kw, 1, True)]
    fr = M.karte(v, geb, lin, [ort('ROME', 1, 'r', OCKER, t)])
    kapitelkarte(fr, t, T(68) - .4, T(68) + 2.2, 5, 'HOLDING IT TOGETHER')
    headline(fr, t, T(69) - .1, E(69) + .3, '1  ·  ROADS', size=84, cy=170, sp=8)
    zaehler(fr, t, wort('eighty', 70) - .3, 1e9, 80000, dauer=1.6, suffix='+ KM', size=96, cy=170)
    unterzeile(fr, t, wort('paved', 70) - .2, 1e9, 'OF PAVED ROADS', cy=255)
    return fr


def s_wall(t, lt, D):
    """Satz 71: Heer und Grenzen, Hadrianswall."""
    L = _bg(L_wall, 'wall')
    cam = kamera(lt, D, 1.0, 1.1, (-40, 0), (40, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['wall'], cam, .9)
    X, Y = ridge_pts(700, 60, 121, 5)
    dy = Dyn()
    for k in (100, 112, 190):
        (x, y), z = cam.scr(.9, X[k], Y[k] + 30 - 30); legionaer(dy, x, y, 1.2 * z, 0, 1, 'steh', SIL)
    dy.draw(fr)
    headline(fr, t, T(71) - .1, wort("Hadrian's", 71) - .2, '2  ·  THE ARMY', size=84, cy=170, sp=8)
    etikett(fr, t, wort("Hadrian's", 71) + .2, 1e9, "HADRIAN'S WALL, BRITAIN", 'BUILT FROM AD 122')
    return fr


def s_buerger(t, lt, D):
    """Satz 72-74: Recht und Bürgerrecht, 212."""
    v = M.V_REICH
    gk = ease((t - T(73)) / 1.5)
    geb = [(M.REICH_117, mix(ROT, OCKER, gk), 1, None, .6)]
    pk = []
    if t > T(74) - .3:
        pk = [ort('TARRACO', fade(t, wort('Spain', 74) - .3, 1e9), 'u', CREME, t, 'SPAIN'), ort('ANTIOCH', fade(t, wort('Syria', 74) - .3, 1e9), 'u', CREME, t, 'SYRIA')]
    tx = [('"I AM ROMAN"', (43.4, 1.0), fade(t, wort('Roman', 74) - .3, 1e9), CREME, 26), ('"I AM ROMAN"', (38.7, 36.6), fade(t, wort('Roman', 74) - .1, 1e9), CREME, 26)]
    fr = M.karte(v, geb, [], pk, texte=tx)
    headline(fr, t, T(72) - .1, E(72) + .3, '3  ·  LAW & CITIZENSHIP', size=80, cy=170, sp=8)
    headline(fr, t, wort('212', 73) - .3, 1e9, 'AD 212', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('212', 73) + .3, 1e9, 'ALMOST EVERY FREE PERSON BECOMES A ROMAN CITIZEN', cy=255)
    return fr


def s_maximum(t, lt, D):
    """Satz 75: größte Ausdehnung 117."""
    v = ansicht_zw(Ansicht(41, 15, 24), Ansicht(40.5, 15, 27), ease3(lt / 4))
    fr = M.karte(v, [(M.REICH_117, ROT, 1, None, 1)], [], [ort('ROME', 1, 'r', OCKER, t)])
    headline(fr, t, T(75) - .1, 1e9, 'AD 117  ·  TRAJAN', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(75) + .5, 1e9, 'THE EMPIRE AT ITS LARGEST', cy=255)
    return fr


def s_risse(t, lt, D):
    """Satz 76-78: Kapitel 6, falsche Fährten zum Untergang."""
    L = _bg(L_forum, 'forum')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['forum'], cam, .7)
    k = ease((t - T(78)) / 2.5)
    if k > 0:   # Riss durch die Tempelfront
        pts = [(980, 260), (940, 360), (1000, 470), (950, 580), (1010, 700), (970, 840)]
        q = [(x, y) for x, y in pts[:max(2, int(len(pts) * k) + 1)]]
        dy = Dyn(); dy.line(q, (12, 10, 10), 6); dy.draw(fr)
    kapitelkarte(fr, t, T(76) - .4, T(76) + 2.2, 6, 'THE CRACKS')
    unterzeile(fr, t, T(77) - .1, E(77) + .3, 'ONE BIG DISASTER?  ·  LAZY ROMANS?', cy=170, col=CREME, size=44)
    stempel(fr, t, wort('lazy', 77) + .3, E(77) + .3, 'TOO SIMPLE', cy=520, size=100)
    headline(fr, t, T(78) - .1, 1e9, 'THE REAL STORY IS SLOWER', size=80, cy=170, sp=8)
    return fr


def s_kaiser(t, lt, D):
    """Satz 79-80: über 20 Kaiser in rund 50 Jahren."""
    fr = _dunkel(); dy = Dyn()
    n = 24; dunkel = ease((t - T(80)) / 2)
    for i in range(n):
        al = fade(t, T(79) + i * .11, 1e9, .2)
        if al <= 0: continue
        x = 330 + (i % 8) * 180; y = 440 + (i // 8) * 190
        col = mix((150, 136, 120), (50, 46, 44), dunkel if i % 5 != 0 else dunkel * .4)
        dy.circ((x, y - 20), 34, col, int(255 * al)); dy.poly([(x - 50, y + 60), (x - 40, y + 20), (x + 40, y + 20), (x + 50, y + 60)], col, int(255 * al))
        kranz(dy, x, y - 30, 38, OCKER, int(200 * al))
    dy.draw(fr)
    zaehler(fr, t, T(79) - .1, 1e9, 20, dauer=2.6, suffix='+ EMPERORS', size=90, cy=170)
    unterzeile(fr, t, wort('fifty', 79) - .2, 1e9, 'IN ABOUT 50 YEARS  ·  AD 235–284', cy=255)
    return fr


def s_muenze(t, lt, D):
    """Satz 81-82: weniger Silber in den Münzen."""
    fr = _dunkel(); dy = Dyn()
    k = ease((t - T(81) - .5) / (E(82) - T(81)))
    col = mix((190, 192, 198), (150, 98, 60), k); rand = mix((120, 122, 128), (100, 62, 40), k)
    muenze(dy, 700, 600, 210, col, rand)
    x0, y0 = 1080, 800
    for j, (lab, v) in enumerate((('AD 50', .95), ('AD 200', .5), ('AD 250', .4), ('AD 270', .04))):   # Silberanteil grob
        h_ = 380 * v * ease((t - T(81) - j * .5) / .8)
        dy.poly([(x0 + j * 160, y0), (x0 + j * 160 + 100, y0), (x0 + j * 160 + 100, y0 - h_), (x0 + j * 160, y0 - h_)], (180, 182, 190) if j < 3 else (150, 98, 60))
    dy.line([(x0 - 20, y0), (x0 + 640, y0)], CREME, 2)
    dy.draw(fr)
    for j, lab in enumerate(('AD 50', 'AD 200', 'AD 250', 'AD 270')):
        put(fr, sprite(((lab, CREME),), K.SANS, 24, 3), y0 + 34, fade(t, T(81) + j * .5, 1e9), cx=x0 + j * 160 + 50)
    put(fr, sprite((('SILVER IN THE COIN (ROUGH)', OCKER),), K.SANS, 22, 3), y0 + 80, fade(t, T(81) + .5, 1e9), cx=x0 + 290)
    headline(fr, t, T(81) - .1, E(81) + .3, 'LESS AND LESS SILVER', size=84, cy=170, sp=8)
    headline(fr, t, wort('270', 82) - .3, 1e9, '≈ AD 270', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('270', 82) + .3, 1e9, 'ALMOST NO SILVER LEFT  ·  PRICES GO UP', cy=255)
    return fr


def s_teilung(t, lt, D):
    """Satz 83-85: Teilung 395, Ost reicher, West längste Grenzen."""
    v = M.V_REICH
    k = ease((t - T(83) - .4) / 1.2)
    w_rand = .6 + .9 * fade(t, T(85) - .1, 1e9) * (.6 + .4 * math.sin(t * 4))
    geb = [(M.REICH_117, mix(ROT, ROT, 1), 1, M.WEST_395, w_rand), (M.REICH_117, mix(ROT, OCKER, k), 1, M.OST_395, .6)]
    lin = [(M.GRENZE_395, CREME, 3, k, 1, False)]
    pk = [ort('ROME', 1, 'r', OCKER, None), ort('CONSTANTINOPLE', fade(t, T(84) - .3, 1e9), 'r', OCKER, t)]
    tx = [('WEST', (44.5, 2.0), k, CREME, 40), ('EAST', (38.5, 33.0), k, CREME, 40)]
    fr = M.karte(v, geb, lin, pk, texte=tx)
    headline(fr, t, wort('395', 83) - .3, E(83) + .3, 'AD 395', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('395', 83) + .3, E(83) + .3, 'THE EMPIRE IS SPLIT FOR GOOD', cy=255)
    unterzeile(fr, t, T(84) - .1, E(84) + .3, 'THE EAST: RICHER', cy=170, col=CREME, size=44)
    unterzeile(fr, t, T(85) - .1, 1e9, 'THE WEST: POORER, WITH THE LONGEST BORDERS', cy=170, col=CREME, size=40)
    return fr


def s_410(t, lt, D):
    """Satz 86-87: Plünderung Roms 410."""
    L = _bg(L_nachtrom, 'nachtrom')
    cam = kamera(lt, D, 1.0, 1.12, (30, 0), (-30, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    FUNKEN.draw(fr, t + 40, 1.0)
    etikett(fr, t, wort('410', 86) - .3, E(86) + .2, 'ROME  ·  AD 410', 'VISIGOTHS UNDER ALARIC SACK THE CITY')
    zaehler(fr, t, max(E(86) + .5, wort('eight', 87) - .3), 1e9, 800, dauer=1.6, prefix='FIRST TIME IN ≈ ', suffix=' YEARS', size=72, cy=170)
    return fr


def s_ravenna2(t, lt, D):
    """Satz 88-92: zurück in Ravenna, 476."""
    cam = kamera(lt, D, 1.12, 1.0, (40, -10), (0, 20))
    weg = ease((t - T(89) - .6) / 1.6); kiste = ((t - T(91)) / 3.5) if t > T(91) else None
    fr = _ravenna(t, lt, D, cam, junge=1 - weg, schatten=1.0 if t < T(91) else 1 - ease((t - T(91)) / 1.5), krone_weg=1 if t > T(91) else 0, kiste=kiste)
    headline(fr, t, T(88) - .1, E(88) + .3, 'RAVENNA  ·  AD 476', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('removed', 89) - .3, E(89) + .3, 'ODOACER REMOVES THE BOY EMPEROR', cy=170, col=CREME, size=40)
    unterzeile(fr, t, T(90) - .1, E(90) + .3, 'HE DOES NOT BECOME EMPEROR HIMSELF', cy=170, col=CREME, size=40)
    unterzeile(fr, t, T(91) - .1, E(91) + .3, 'ROBES AND CROWN  →  CONSTANTINOPLE', cy=170, col=CREME, size=40)
    headline(fr, t, T(92) - .1, 1e9, 'NO EMPEROR IN THE WEST', size=84, cy=170, sp=8, col=OCKER)
    return fr


def s_antwort(t, lt, D):
    """Satz 93-97: Kapitel 7, Antwort auf die Hauptfrage."""
    fr = _dunkel()
    kapitelkarte(fr, t, T(93) - .4, T(93) + 2.0, 7, 'THE ANSWER')
    # Kette: Feinde -> Verbündete -> Römer
    a = fade(t, T(94) - .1, E(94) + .4, .4)
    if a > 0:
        for j, (txt, col) in enumerate((('ENEMIES', ROT), ('ALLIES', OCKER), ('ROMANS', CREME))):
            al = a * ease((t - T(94) - j * .7) / .5)
            put(fr, sprite(((txt, col),), K.SERIF, 70, 6), 470, al, cx=440 + j * 520)
            if j: put(fr, sprite((('→', CREME),), K.SANS, 60, 0), 470, al, cx=(0, 690, 1225)[j])
        ak = a * ease((t - wort('roads', 94) + .2) / .5)
        put(fr, sprite((('ROADS  ·  SOLDIERS  ·  LAW', OCKER),), K.SANS, 44, 8), 640, ak)
    headline(fr, t, T(95) - .1, E(95) + .3, (('AND WHY DID IT FALL', CREME), ('?', OCKER)), size=84, cy=500, sp=8)
    unterzeile(fr, t, T(96) - .1, E(96) + .3, 'NOT IN ONE DAY  ·  NOT FOR ONE REASON', cy=500, col=CREME, size=48)
    b = fade(t, T(97) - .1, 1e9, .4)
    if b > 0:
        for j, (txt, tok) in enumerate((('CIVIL WARS', 'Civil'), ('WEAK MONEY', 'weak'), ('LONG BORDERS', 'long'))):
            put(fr, sprite(((txt, OCKER),), K.SERIF, 64, 6), 420 + j * 110, b * ease((t - wort(tok, 97) + .2) / .4))
        put(fr, sprite((('THE WEST BROKE PIECE BY PIECE  ·  OVER ≈ 200 YEARS', CREME),), K.SANS, 32, 5), 800, b * ease((t - wort('piece', 97) + .2) / .5))
    return fr


def s_twist(t, lt, D):
    """Satz 98-100: der Osten bestand bis 1453."""
    v = ansicht_zw(M.V_REICH, Ansicht(38.5, 28.0, 34), ease3((t - T(99)) / 3))
    dim = ease((t - T(99)) / 1.5)
    geb = [(M.REICH_117, mix(ROT, (60, 50, 46), dim), 1 - .6 * dim, M.WEST_395, .3), (M.REICH_117, OCKER, 1, M.OST_395, .3 + .6 * dim)]
    pk = [ort('CONSTANTINOPLE', 1, 'r', OCKER, t if t > T(99) else None)]
    fr = M.karte(v, geb, [], pk)
    headline(fr, t, T(98) - .1, E(98) + .3, 'THE TWIST', size=100, cy=170, sp=14, col=OCKER)
    unterzeile(fr, t, T(99) - .1, E(99) + .2, 'HALF OF THE EMPIRE DID NOT FALL', cy=170, col=CREME, size=44)
    zaehler(fr, t, T(100) - .1, 1e9, 1453, von=476, dauer=2.6, fmt='{:.0f}', prefix='476  →  ', size=90, cy=170)
    unterzeile(fr, t, wort('thousand', 100) - .2, 1e9, 'THE EASTERN ROMAN EMPIRE  ·  ALMOST 1,000 MORE YEARS', cy=255)
    return fr


def s_erbe(t, lt, D):
    """Satz 101-102: Rom lebt weiter: Recht, Kalender, Wörter."""
    L = _bg(L_ruhig_rom, 'ruhigrom')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    for j, (titel, sub, tok) in enumerate((('LAW', 'MANY LEGAL IDEAS', 'laws'), ('CALENDAR', 'JULY · AUGUST', 'calendar'), ('LATIN', 'THOUSANDS OF ENGLISH WORDS', 'Latin'))):
        al = fade(t, wort(tok, 101) - .3, E(101) + .6)
        put(fr, sprite(((titel, OCKER),), K.SERIF, 70, 8), 400, al, cx=420 + j * 540)
        put(fr, sprite(((sub, CREME),), K.SANS, 28, 4), 480, al * ease((t - wort(tok, 101)) / .6), cx=420 + j * 540)
    headline(fr, t, T(102) - .1, 1e9, 'ROME FELL SLOWLY.', size=100, cy=450, sp=10)
    return fr


def s_ausblick(t, lt, D):
    """Satz 103-104: nächstes Video (Französische Revolution), Abo-Hinweis."""
    L = _bg(L_ruhig_rom, 'ruhigrom')
    cam = kamera(lt, D, 1.0, 1.08, (-30, 0), (30, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, 90)))
    headline(fr, t, T(103) - .2, E(103) + .3, (('NEXT  ', OCKER), ('THE FRENCH REVOLUTION', CREME)), size=80, cy=180, sp=8)
    unterzeile(fr, t, wort('kingdom', 103) - .2, E(103) + .3, 'A KINGDOM FALLS IN JUST A FEW YEARS', cy=270, col=CREME)
    al = fade(t, T(104) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(120 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
K.SZENEN = [
    (0, s_hook, None),
    (st(2, .5), s_huetten, ('dunkel', .9)),
    (st(4, .6), s_ravenna, ('dunkel', 1.0)),
    (st(8, .5), s_legende, ('fade', .9)),
    (st(11), s_pfosten, ('wipe', .6)),
    (st(14), s_furt, ('fade', .8)),
    (st(17, .5), s_republik, ('dunkel', 1.0)),
    (st(22), s_gallier, ('wipe', .6)),
    (st(26), s_falsch, ('whip', .5)),
    (st(29), s_verbuendete, ('fade', .7)),
    (st(35), s_strasse, ('wipe', .6)),
    (st(37), s_italien, ('iris', .8)),
    (st(39), s_flotte, ('wipe', .6)),
    (st(42), s_corvus, ('fade', .7)),
    (st(43), s_sizilien, ('iris', .8)),
    (st(45), s_route, ('fade', .6)),
    (st(47), s_alpen, ('fade', .5)),
    (st(48), s_cannae, ('dunkel', .9)),
    (st(52), s_treue, ('fade', .7)),
    (st(54), s_zama, ('iris', .8)),
    (st(56, .5), s_general, ('dunkel', 1.0)),
    (st(58), s_rubikon, ('wipe', .6)),
    (st(61), s_senat, ('dunkel', .8)),
    (st(64), s_augustus, ('fade', .9)),
    (st(68, .5), s_netz, ('dunkel', 1.0)),
    (st(71), s_wall, ('wipe', .6)),
    (st(72), s_buerger, ('iris', .7)),
    (st(75), s_maximum, ('fade', .6)),
    (st(76, .5), s_risse, ('dunkel', 1.0)),
    (st(79), s_kaiser, ('fade', .6)),
    (st(81), s_muenze, ('wipe', .6)),
    (st(83), s_teilung, ('iris', .8)),
    (st(86), s_410, ('dunkel', .8)),
    (st(88), s_ravenna2, ('fade', .8)),
    (st(93, .5), s_antwort, ('dunkel', 1.0)),
    (st(98), s_twist, ('iris', .8)),
    (st(101), s_erbe, ('fade', .8)),
    (st(103, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('huegel', L_huegel), ('palast', L_palast), ('nachtrom', L_nachtrom), ('ruhigrom', L_ruhig_rom), ('forum', L_forum),
                 ('meer', L_meer), ('see', L_see), ('alpen', L_alpen), ('feld', L_feld), ('lager', L_lager), ('fluss', L_fluss),
                 ('senat', L_senat), ('strasse', L_strasse), ('wall', L_wall)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
