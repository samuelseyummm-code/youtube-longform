"""Video 1: How Did They Build the Great Pyramid? - Bildspur (Baukasten produktion/kit).
Aufruf: ~/Developer/whisperx-venv/bin/python produktion/01_pyramide/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import bild as K
from kit import karte as KA
from kit.bild import (W, H, MX, MY, P, _p, Cam, Dyn, place, grund, kamera, sky, glowlayer, stars, ridge_pts, ridge, palm, figur,
                      zugmannschaft, schlitten, Particles, headline, unterzeile, etikett, kapitelkarte, zaehler, stempel, iconreihe,
                      sprite, put, fade, ease, ease3, mix, SKY, GLUT, KANTE, SIL, VORN, GEL1, GEL2, CREME, OCKER, GOLD, ROT, MOND)

HERE = os.path.dirname(os.path.abspath(__file__))
K.init(HERE)
T = lambda i: K.satz(i)[0]
E = lambda i: K.satz(i)[1]
wort = K.wort

# ---------- Farben Ägypten (innerhalb der Marke) ----------
SAND1, SAND2, SAND3 = (58, 46, 40), (74, 58, 46), (92, 70, 52)
STEIN_L, STEIN_S, STEIN_T = (110, 84, 60), (44, 36, 36), (132, 104, 74)
KALK_L, KALK_S = (190, 168, 132), (86, 72, 62)
LEHM = (66, 52, 42)
NACHT = [(0, (10, 11, 16)), (380, (26, 25, 32)), (620, (70, 50, 40)), (720, (112, 76, 46))]
MORGEN = [(0, (24, 26, 36)), (360, (70, 58, 58)), (620, (168, 112, 66)), (720, (214, 150, 84))]


# ===================== Malwerkzeuge Ägypten =====================
def pyr_geo(cx, base, hw, h, c=1.0):
    L, F, R = (cx - hw, base), (cx + hw * .18, base + hw * .07), (cx + hw, base - hw * .03)
    A = (cx + hw * .06, base - h)
    at = lambda q: (q[0] + (A[0] - q[0]) * c, q[1] + (A[1] - q[1]) * c)
    return dict(L=L, F=F, R=R, A=A, L2=at(L), F2=at(F), R2=at(R))


def pyramide(p, cx, base, hw, h, c=1.0, casing=False, rim=True, rampe=False, kurs=True):
    g = pyr_geo(cx, base, hw, h, c); L, F, R, A, L2, F2, R2 = g['L'], g['F'], g['R'], g['A'], g['L2'], g['F2'], g['R2']
    lit, sh = (KALK_L, KALK_S) if casing else (STEIN_L, STEIN_S)
    p.poly([L, F, F2, L2], lit); p.poly([F, R, R2, F2], sh)
    if c < 1:
        B2 = (L2[0] + R2[0] - F2[0], L2[1] + R2[1] - F2[1]); p.poly([L2, F2, R2, B2], STEIN_T)
    if kurs and not casing:
        n = int(46 * c)
        for k in range(1, n):
            f = k / 46; a1 = (L[0] + (A[0] - L[0]) * f, L[1] + (A[1] - L[1]) * f); b1 = (F[0] + (A[0] - F[0]) * f, F[1] + (A[1] - F[1]) * f)
            c1 = (R[0] + (A[0] - R[0]) * f, R[1] + (A[1] - R[1]) * f)
            p.line([a1, b1], mix(lit, (0, 0, 0), .22), 1.2); p.line([b1, c1], mix(sh, (0, 0, 0), .3), 1.2)
    if rim: p.line([L, L2] if c < 1 else [L, A], KANTE, 2.2); p.line([F, F2] if c < 1 else [F, A], mix(KANTE, lit, .5), 1.5)
    if rampe:
        top = ((L2[0] + F2[0]) / 2, (L2[1] + F2[1]) / 2)
        foot = (L[0] - hw * .95, base + 6)
        p.poly([foot, (foot[0] + 120, base + 16), (top[0] + 40, top[1] + 10), (top[0] - 20, top[1] - 4)], LEHM)
        p.line([foot, (top[0] - 20, top[1] - 4)], mix(LEHM, KANTE, .45), 2)
    return dict(L=L, F=F, R=R, A=A, L2=L2, F2=F2, R2=R2)


def rampe_pkt(geo, hw, base, u):
    """Punkt auf der Rampe (u=0 Fuß, 1 oben) in Design-Koordinaten."""
    L, F, L2, F2 = geo['L'], geo['F'], geo['L2'], geo['F2']
    top = ((L2[0] + F2[0]) / 2 + 10, (L2[1] + F2[1]) / 2 + 3); foot = (L[0] - hw * .95 + 60, base + 11)
    return (foot[0] + (top[0] - foot[0]) * u, foot[1] + (top[1] - foot[1]) * u)


def duenen(p, base, amp, seed, col, rim=None, n=9):
    X, Y = ridge_pts(base, amp, seed, n); ridge(p, X, Y, col, rim, 1.6); return X, Y


def boot(dy, x, y, s, col=(30, 24, 22), segel=True, last=True, dirn=1, a=255):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    dy.poly([F(-120, -18), F(-96, 4), F(96, 4), F(130, -26), F(110, -14), F(-104, -10)], col, a)
    if last:
        for u in (-62, -6, 50):
            dy.poly([F(u - 24, -14), F(u + 24, -14), F(u + 24, -46), F(u - 24, -46)], (124, 104, 80), a)
            dy.line([F(u - 24, -46), F(u + 24, -46)], KANTE, 1.4 * s, int(a * .8))
    if segel:
        dy.line([F(-20, -14), F(-20, -150)], col, 4 * s, a)
        dy.poly([F(-70, -140), F(30, -150), F(26, -58), F(-66, -54)], (150, 132, 108), int(a * .92))
    for i in range(3): dy.line([F(-100 + i * 16, -12), F(-128 + i * 16, 18)], col, 2.4 * s, a)


def ruderer(dy, x, y, s, t, dirn=1, n=3, a=255):
    for i in range(n): figur(dy, x + dirn * (70 - i * 34) * s, y - 14 * s, s * .62, 'zeig', 0, -dirn, a=a)


# ===================== Ebenen =====================
GIZA = dict(cx=1180, base=742, hw=430, h=560)


def L_giza():
    G = GIZA
    def pyr(p): pyramide(p, G['cx'], G['base'], G['hw'], G['h'], .62, rampe=True)
    def mid(p):
        X, Y = ridge_pts(760, 4, 3, 7); ridge(p, X, Y, SAND1, mix(SAND3, KANTE, .3), 1.4)
        for x, h_, sd in ((150, 170, 1), (232, 120, 2), (1830, 150, 3)): palm(p, x, 770, h_, VORN, sd, .2)
    return {'sky': sky(NACHT, [(500, 690, 900, 140, GLUT, .6), (1500, 160, 200, 200, (150, 150, 148), .25)]),
            'stars': stars(220, 4, 470),
            'far': _p(lambda p: (duenen(p, 705, 10, 8, (40, 34, 36)), pyramide(p, 340, 712, 120, 150, 1.0, rim=False, kurs=False),
                                 pyramide(p, 520, 716, 80, 98, 1.0, rim=False, kurs=False))),
            'pyr': _p(pyr), 'mid': _p(mid),
            'fg': _p(lambda p: (p.poly([(-MX, 990), (300, 960), (620, 1000), (1100, 1010), (1500, 985), (W + MX, 1000), (W + MX, H + MY), (-MX, H + MY)], VORN)))}


def L_plateau():
    def f(p):
        X, Y = ridge_pts(752, 3, 11, 6); ridge(p, X, Y, SAND1, mix(SAND3, KANTE, .25), 1.4)
    return {'sky': sky(NACHT, [(1250, 690, 800, 130, GLUT, .5), (1660, 330, 140, 140, (160, 160, 158), .32)]),
            'mond': _p(lambda p: p.ell(1660, 330, 40, 40, MOND)), 'stars': stars(260, 9, 500),
            'far': _p(lambda p: duenen(p, 712, 8, 12, (38, 33, 35))), 'mid': _p(f)}


def L_palast():
    def terr(p):
        p.poly([(-MX, 820), (W + MX, 820), (W + MX, H + MY), (-MX, H + MY)], VORN); p.line([(-MX, 820), (W + MX, 820)], mix(VORN, KANTE, .4), 2)
        for x in (120, 1720):   # Papyrussäulen
            p.rect(x - 34, 120, x + 34, 820, SIL)
            p.poly([(x - 34, 160), (x - 80, 70), (x - 70, 30), (x + 70, 30), (x + 80, 70), (x + 34, 160)], SIL)
            p.rect(x - 90, 10, x + 90, 32, SIL); p.line([(x + 33, 170), (x + 33, 815)], mix(SIL, KANTE, .35), 2)
        p.rect(-MX, -MY, W + MX, 12, SIL)
    def plateau(p):
        X, Y = ridge_pts(760, 3, 21, 6); ridge(p, X, Y, SAND1, mix(SAND3, KANTE, .25), 1.2)
        for k in range(7):   # Vermessungspflöcke mit Schnüren
            x = 700 + k * 90; p.rect(x - 2, 745 - 14, x + 2, 750, (120, 100, 80))
        p.line([(700, 738), (1240, 738)], (150, 122, 90), 1.2, 160)
    return {'sky': sky(NACHT, [(1100, 700, 900, 140, GLUT, .55), (1450, 200, 160, 160, (160, 160, 158), .3)]),
            'mond': _p(lambda p: p.ell(1450, 200, 40, 40, MOND)), 'stars': stars(240, 15, 520),
            'far': _p(lambda p: duenen(p, 720, 8, 22, (38, 33, 35))), 'plateau': _p(plateau),
            'glut': glowlayer([(960, 760, 420, 60, (236, 140, 60), .35)]), 'terr': _p(terr)}


def L_wueste():
    return {'sky': sky([(0, (12, 13, 19)), (500, (30, 30, 40)), (760, (62, 54, 58))], [(1400, 200, 160, 160, (170, 170, 168), .35)]),
            'mond': _p(lambda p: p.ell(1400, 200, 52, 52, MOND)), 'stars': stars(300, 31, 560),
            'd1': _p(lambda p: duenen(p, 640, 26, 32, (42, 38, 44), (90, 86, 92))),
            'd2': _p(lambda p: duenen(p, 735, 30, 33, (52, 46, 48), (110, 100, 98))),
            'd3': _p(lambda p: duenen(p, 840, 22, 34, (62, 52, 50), (130, 116, 108))),
            'fg': _p(lambda p: duenen(p, 1000, 30, 35, (30, 27, 30)))}


def L_bruch():
    def wand(p):
        # gestufter Steinbruch, Blöcke herausgeschnitten
        p.poly([(-MX, 470), (300, 450), (720, 470), (720, 600), (980, 600), (980, 700), (1240, 700), (1240, 820), (W + MX, 820),
                (W + MX, H + MY), (-MX, H + MY)], (70, 56, 46))
        for (x0, x1, y) in ((-MX, 720, 470), (720, 980, 600), (980, 1240, 700)):
            p.line([(x0, y), (x1, y)], KANTE, 2.2)
        for x in range(-100, 720, 92): p.line([(x, 480), (x + 6, 600)], (52, 42, 36), 2)
        for x in range(740, 980, 80): p.line([(x, 608), (x + 4, 700)], (52, 42, 36), 2)
        for y in (540, 600, 660, 720, 780, 840):
            p.line([(-MX, y), (720 - (0 if y < 600 else 0), y)], (60, 48, 40), 1.4)
        for bx in (760, 860): p.rect(bx, 560, bx + 70, 600, STEIN_L); p.line([(bx, 560), (bx + 70, 560)], KANTE, 1.5)
        p.poly([(-MX, 900), (W + MX, 880), (W + MX, H + MY), (-MX, H + MY)], (48, 40, 36))
    return {'sky': sky(NACHT, [(1300, 690, 800, 150, GLUT, .65)]), 'stars': stars(160, 41, 420),
            'pyr': _p(lambda p: pyramide(p, 1450, 730, 360, 470, .5, rampe=True)), 'wand': _p(wand)}


def L_hoehle():
    def kueste(p):
        p.poly([(-MX, 640), (W + MX, 640), (W + MX, H + MY), (-MX, H + MY)], (24, 30, 40))
        for k in range(26):
            y = 650 + k * k * .55; p.line([(1080 - 120 + k * 3, y), (1080 + 120 - k * 3, y)], (150, 146, 140), 1.2, int(160 * (1 - k / 26)))
    def fels(p):
        pts = [(-MX, 260), (140, 240), (380, 300), (560, 330), (760, 400), (900, 520), (980, 690), (1000, 760), (-MX, 820)]
        p.poly(pts + [(-MX, H + MY)], (62, 52, 46)); p.line(pts[:-1], mix((62, 52, 46), KANTE, .3), 2)
        for i, (x, y, w_, h_) in enumerate(((260, 560, 80, 110), (520, 600, 70, 90), (700, 640, 46, 60))):
            p.poly([(x - w_, y + h_ * .5), (x - w_ * .8, y - h_ * .2), (x - w_ * .3, y - h_ * .5), (x + w_ * .4, y - h_ * .45),
                    (x + w_ * .85, y - h_ * .1), (x + w_, y + h_ * .5)], (10, 10, 12))
        p.poly([(-MX, 820), (1000, 760), (1200, 800), (W + MX, 860), (W + MX, H + MY), (-MX, H + MY)], (40, 34, 32))
    return {'sky': sky([(0, (10, 12, 18)), (500, (24, 28, 38)), (640, (44, 46, 56))], [(1560, 360, 150, 150, (170, 170, 168), .4)]),
            'mond': _p(lambda p: p.ell(1560, 360, 40, 40, MOND)), 'stars': stars(260, 51, 600),
            'sinai': _p(lambda p: duenen(p, 630, 14, 52, (34, 34, 42))), 'meer': _p(kueste), 'fels': _p(fels),
            'licht': glowlayer([(260, 600, 110, 70, (236, 150, 70), .85), (260, 610, 40, 30, (255, 210, 130), .7)])}


def L_papyrus():
    r = np.random.default_rng(61)
    h_, w_ = 560, 1500
    base = np.full((h_, w_), 0., np.float32)
    for _ in range(900):
        y = r.integers(0, h_); base[y:y + r.integers(1, 3), :] += r.normal(0, 10)
    for _ in range(500):
        x = r.integers(0, w_); base[:, x:x + r.integers(1, 3)] += r.normal(0, 6)
    base += r.normal(0, 4, (h_, w_))
    col = np.dstack([168 + base, 142 + base * .9, 98 + base * .7]).clip(0, 255).astype(np.uint8)
    sheet = Image.fromarray(col).convert('RGBA')
    m = Image.new('L', (w_, h_), 0); d = ImageDraw.Draw(m)
    edge = [(x, 6 + r.normal(0, 4)) for x in range(0, w_ + 1, 30)] + [(w_ - 6 + r.normal(0, 5), y) for y in range(0, h_ + 1, 30)]
    edge += [(x, h_ - 6 + r.normal(0, 4)) for x in range(w_, -1, -30)] + [(6 + r.normal(0, 5), y) for y in range(h_, -1, -30)]
    d.polygon(edge, fill=255); sheet.putalpha(m.filter(ImageFilter.GaussianBlur(1.5)))
    canvas = Image.new('RGBA', (K.CW, K.CH), (0, 0, 0, 0)); canvas.alpha_composite(sheet, (K.CW // 2 - w_ // 2, K.CH // 2 - h_ // 2 - 40))
    return {'bg': sky([(0, (18, 16, 18)), (1080, (34, 28, 26))], [(960, 520, 900, 500, (80, 56, 40), .5)]), 'blatt': canvas}


SCHRIFT = None


def schrift_striche():
    """Abstrakte Schriftzeichen im Stil hieratischer Tinte (keine echte Inschrift): Zeilen von rechts nach links."""
    global SCHRIFT
    if SCHRIFT is None:
        r = np.random.default_rng(77); out = []
        x0, y0 = 960 + 640, 540 - 40 - 220
        for z in range(9):
            y = y0 + z * 50; x = x0
            while x > 960 - 650:
                w_ = r.uniform(14, 30); typ = r.integers(0, 5); rot = z in (0, 4) and x > x0 - 140
                out.append((z, x, y, w_, typ, rot, r.uniform(-1, 1))); x -= w_ + r.uniform(6, 16)
        SCHRIFT = out
    return SCHRIFT


def L_nil():
    def ufer_ost(p):   # Tura-Klippen (Osten) im Hintergrund
        pts = [(-MX, 560), (200, 520), (420, 500), (700, 515), (980, 470), (1250, 480), (1500, 500), (W + MX, 520)]
        p.poly(pts + [(W + MX, 640), (-MX, 640)], (92, 70, 56)); p.line(pts, mix((92, 70, 56), KANTE, .5), 2)
        for x in range(-100, W + MX, 70): p.line([(x, 520 + (x % 140) * .1), (x + 10, 630)], (78, 60, 50), 2)
    def wasser(p):
        p.poly([(-MX, 640), (W + MX, 640), (W + MX, 900), (-MX, 900)], (40, 44, 52))
        r = np.random.default_rng(81)
        for _ in range(140):
            y = r.uniform(650, 890); x = r.uniform(-MX, W + MX); L = r.uniform(20, 120) * (y - 600) / 300
            p.line([(x, y), (x + L, y)], (110, 100, 96), 1.2, int(r.uniform(40, 120)))
        p.soft(lambda d, to: d.rectangle(to([(1350, 650), (1550, 900)]), fill=255), 30, (230, 170, 100), 60)
    def ufer_west(p):
        p.poly([(-MX, 900), (W + MX, 880), (W + MX, H + MY), (-MX, H + MY)], (44, 38, 34))
        for x, h_, sd in ((80, 260, 1), (260, 200, 2), (1700, 280, 3), (1850, 210, 4)): palm(p, x, 920, h_, VORN, sd, .25)
    return {'sky': sky(MORGEN, [(1450, 600, 500, 200, (240, 190, 110), .7)]),
            'sonne': _p(lambda p: p.ell(1450, 520, 60, 60, (250, 214, 150))),
            'ost': _p(ufer_ost), 'wasser': _p(wasser), 'west': _p(ufer_west)}


def L_hafen():
    def becken(p):
        p.poly([(-MX, 800), (W + MX, 800), (W + MX, 950), (-MX, 950)], (40, 44, 52))
        r = np.random.default_rng(91)
        for _ in range(90):
            y = r.uniform(806, 945); x = r.uniform(-MX, W + MX); p.line([(x, y), (x + r.uniform(20, 90), y)], (110, 100, 96), 1.2, int(r.uniform(30, 100)))
        p.poly([(-MX, 790), (W + MX, 780), (W + MX, 806), (-MX, 812)], (84, 68, 54)); p.line([(-MX, 790), (W + MX, 780)], KANTE, 1.6)
        p.poly([(-MX, 950), (W + MX, 950), (W + MX, H + MY), (-MX, H + MY)], VORN)
    return {'sky': sky(NACHT, [(500, 640, 900, 150, GLUT, .7)]), 'stars': stars(200, 92, 300),
            'pyr': _p(lambda p: pyramide(p, 1000, 780, 640, 900, .58, rampe=True)), 'becken': _p(becken)}


def L_hatnub():
    def bruch(p):
        p.poly([(-MX, 300), (W + MX, 260), (W + MX, H + MY), (-MX, H + MY)], (78, 70, 66))
        p.poly([(560, 300), (1360, 280), (1300, 960), (620, 960)], (52, 46, 46))           # Schacht
        for y in range(330, 960, 48): p.line([(580 + (y - 300) * .06, y), (1340 - (y - 300) * .06, y)], (64, 58, 56), 1.4)
        # Rampe mit Treppen beidseits
        p.poly([(860, 960), (1060, 960), (1010, 300), (910, 300)], (104, 92, 82))
        for side, sx in ((-1, 820), (1, 1100)):
            for k in range(28):
                y = 960 - k * 24; x = sx + side * 0 - side * k * 1.1 + (0 if side < 0 else 0)
                xa = (860 - 40) + k * 1.45 if side < 0 else 1060 + 40 - k * 1.45
                p.rect(min(xa, xa + side * -40), y - 24, max(xa, xa + side * -40), y, mix((104, 92, 82), (0, 0, 0), .15 + .1 * (k % 2)))
                p.line([(min(xa, xa - side * 40), y - 24), (max(xa, xa - side * 40), y - 24)], mix(KANTE, (104, 92, 82), .5), 1.2)
        for k in range(6):   # Pfostenlöcher / Pfosten
            y = 900 - k * 110; xa = 845 + (960 - y) * .02; xb = 1075 - (960 - y) * .02
            for x in (xa, xb): p.rect(x - 7, y - 36, x + 7, y, (46, 34, 26)); p.ell(x, y - 36, 7, 3, (90, 70, 52))
        p.line([(560, 300), (1360, 280)], KANTE, 2)
    return {'sky': sky(NACHT, [(1500, 200, 700, 200, GLUT, .35)]), 'stars': stars(120, 93, 250), 'bruch': _p(bruch)}


def L_herodot():
    def raum(p):
        p.poly([(-MX, 820), (W + MX, 820), (W + MX, H + MY), (-MX, H + MY)], (36, 30, 30))
        for x in (260, 1660):
            p.rect(x - 44, 80, x + 44, 820, (48, 42, 42))
            for k in range(-3, 4): p.line([(x + k * 12, 100), (x + k * 12, 800)], (38, 34, 34), 2)
            p.rect(x - 70, 50, x + 70, 84, (54, 46, 46)); p.rect(x - 60, 800, x + 60, 830, (54, 46, 46))
        p.rect(-MX, -MY, W + MX, 52, (54, 46, 46))
        p.rect(880, 640, 1180, 670, (58, 46, 40)); p.rect(900, 670, 920, 820, (44, 36, 32)); p.rect(1140, 670, 1160, 820, (44, 36, 32))
        p.poly([(1060, 640), (1100, 600), (1110, 614), (1072, 640)], (40, 32, 28))     # Öllampe
    return {'bg': sky([(0, (16, 14, 16)), (1080, (40, 32, 28))], [(1090, 600, 520, 360, (150, 96, 50), .5)]), 'raum': _p(raum),
            'licht': glowlayer([(1098, 586, 200, 160, (240, 150, 70), .6), (1098, 590, 18, 26, (255, 220, 140), .95)])}


def L_stadt():
    def haeuser(p):
        X, Y = ridge_pts(800, 3, 101, 6); ridge(p, X, Y, SAND1, mix(SAND3, KANTE, .25), 1.2)
        r = np.random.default_rng(102)
        for reihe, (y, k) in enumerate(((760, .6), (820, .8), (900, 1.0))):
            x = -100 + reihe * 40
            while x < W + 80:
                w_ = r.uniform(110, 170) * k; h_ = r.uniform(60, 90) * k
                c = mix((70, 56, 46), (0, 0, 0), .15 * (2 - reihe))
                p.rect(x, y - h_, x + w_, y, c); p.line([(x, y - h_), (x + w_, y - h_)], mix(c, KANTE, .5), 1.4)
                if r.random() < .5: p.rect(x + w_ * .4, y - h_ * .55, x + w_ * .52, y - h_ * .25, (16, 14, 14))
                x += w_ + r.uniform(8, 22) * k
        for x in (620, 760): p.poly([(x - 40, 900), (x - 34, 846), (x, 830), (x + 34, 846), (x + 40, 900)], (82, 62, 48))   # Backöfen
    def graeber(p):
        for x, w_ in ((1480, 80), (1580, 60), (1660, 90), (1770, 70)):
            p.poly([(x, 740), (x + 8, 700), (x + w_ - 8, 700), (x + w_, 740)], (80, 66, 54)); p.line([(x + 8, 700), (x + w_ - 8, 700)], KANTE, 1.2)
    return {'sky': sky(NACHT, [(300, 690, 900, 150, GLUT, .55)]), 'stars': stars(160, 103, 380),
            'pyr': _p(lambda p: pyramide(p, 1350, 730, 380, 500, .72, rampe=True)), 'graeber': _p(graeber), 'haeuser': _p(haeuser),
            'ofen': glowlayer([(620, 880, 60, 40, (240, 140, 60), .8), (760, 880, 60, 40, (240, 140, 60), .8)])}


def L_kammer():
    r = np.random.default_rng(111)
    def wand(p):
        p.rect(-MX, -MY, W + MX, H + MY, (60, 50, 46))
        y = -MY
        while y < H + MY:
            hh = r.uniform(140, 210); x = -MX - r.uniform(0, 200)
            while x < W + MX:
                ww = r.uniform(260, 420); c = mix((86, 72, 62), (58, 48, 44), r.uniform(0, 1))
                p.rect(x + 3, y + 3, x + ww - 3, y + hh - 3, c); x += ww
            y += hh
    return {'wand': _p(wand)}


def L_morgen():
    def vorn(p):
        X, Y = ridge_pts(800, 4, 121, 6); ridge(p, X, Y, (84, 64, 50), mix((140, 104, 70), KANTE, .3), 1.4)
        for x, h_, sd in ((140, 240, 1), (1790, 260, 2)): palm(p, x, 820, h_, VORN, sd, .2)
        p.poly([(-MX, 960), (W + MX, 940), (W + MX, H + MY), (-MX, H + MY)], VORN)
    return {'sky': sky(MORGEN, [(560, 660, 600, 200, (250, 200, 120), .8)]), 'sonne': _p(lambda p: p.ell(560, 640, 64, 64, (252, 220, 160))),
            'far': _p(lambda p: (duenen(p, 735, 8, 122, (110, 82, 62)), pyramide(p, 1620, 742, 140, 170, 1.0, casing=True, kurs=False))),
            'pyr': _p(lambda p: pyramide(p, 1080, 790, 470, 610, 1.0, casing=True, kurs=False)), 'vorn': _p(vorn)}


def L_rom():
    def h(p):
        for k, (base, col) in enumerate(((640, (40, 36, 40)), (700, (50, 44, 44)))):
            X, Y = ridge_pts(base, 30, 131 + k, 7); ridge(p, X, Y, col, mix(col, KANTE, .3), 1.2)
        for x in range(300, 900, 70):   # Hütten
            p.poly([(x, 690), (x + 4, 660), (x + 24, 640), (x + 44, 660), (x + 48, 690)], (28, 24, 26))
        p.poly([(-MX, 760), (W + MX, 740), (W + MX, 860), (-MX, 880)], (36, 42, 52))
        p.poly([(-MX, 880), (W + MX, 860), (W + MX, H + MY), (-MX, H + MY)], VORN)
    return {'sky': sky(SKY, [(1300, 660, 600, 170, GLUT, .6)]), 'stars': stars(200, 133, 450), 'land': _p(h),
            'feuer': glowlayer([(x + 24, 680, 30, 20, (240, 150, 70), .5) for x in range(300, 900, 140)])}


def _bg(fn, name):
    return K.layers(name, fn)


SAND = Particles(110, 3, 1.5, 20, 60, 18, 90, col=(200, 170, 130), blur=1)
STAUB = Particles(70, 5, 1.6, 12, -8, 22, 80, col=(240, 190, 120), rise=True, blur=1)
GLUTP = Particles(40, 9, 1.4, 30, 8, 20, 120, col=(255, 180, 100), rise=True, blur=1)


# ===================== Szenen =====================
def s_hook(t, lt, D):
    """Satz 0-3: Rampe am Abend, Ziehtrupps."""
    L = _bg(L_giza, 'giza'); G = GIZA
    cam = kamera(lt, D, 1.0, 1.12, (-60, 10), (40, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05)
    place(fr, L['far'], cam, .25); place(fr, L['pyr'], cam, .5)
    geo = pyr_geo(G['cx'], G['base'], G['hw'], G['h'], .62)
    dy = Dyn()
    u = (.15 + lt * .006) % 1
    (sx, sy), z = cam.scr(.5, *rampe_pkt(geo, G['hw'], G['base'], u))
    (tx, ty), _ = cam.scr(.5, *rampe_pkt(geo, G['hw'], G['base'], 1))
    dyr = (ty - sy) / max(1, tx - sx)
    # Trupp auf der Rampe (klein): entlang der Steigung versetzt
    for i in range(6):
        fx = sx + (40 + i * 26) * z * .32; figur(dy, fx, sy + dyr * (fx - sx), .3 * z, 'zieh', t * 4 + i * 1.7, 1, SIL)
    schlitten(dy, sx, sy, .3 * z, 1, bw=60, bh=40)
    dy.draw(fr)
    place(fr, L['mid'], cam, .7)
    # Vordergrund-Trupp, zieht Block nach links
    dy = Dyn(); (bx, by), z = cam.scr(1.0, 1500 - lt * 26, 985)
    schlitten(dy, bx, by, 1.5 * z, -1); zugmannschaft(dy, bx - 120 * z, by, 1.5 * z, 5, t, -1, 40, seed=2)
    place(fr, L['fg'], cam, 1.0); dy.draw(fr)
    STAUB.draw(fr, t, .7)
    zaehler(fr, t, wort('one', 0) - .1, E(0) + .3, 146, von=0, dauer=1.6, suffix=' m', size=130, cy=180)
    unterzeile(fr, t, wort('one', 0) + .9, E(0) + .3, 'ORIGINAL HEIGHT OF THE GREAT PYRAMID', cy=270)
    zaehler(fr, t, wort('two', 1) - .1, E(1) + .5, 2.3, von=0, dauer=1.2, fmt='{:.1f}', suffix=' MILLION', size=110, cy=180)
    unterzeile(fr, t, wort('two', 1) + .6, E(1) + .5, 'STONE BLOCKS (ESTIMATE)', cy=265)
    # Vergessen: alles wird dunkler, Figuren verblassen
    k = ease((t - T(2)) / 3.5)
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(150 * k))))
    headline(fr, t, wort('story', 3) - .2, 1e9, 'HOW DID THEY BUILD', size=84, cy=430, sp=8)
    headline(fr, t, wort('story', 3) + .3, 1e9, (('THE GREAT PYRAMID', OCKER), ('?', CREME)), size=96, cy=540, sp=8)
    return fr


def s_khufu(t, lt, D):
    """Satz 4-7: König Khufu auf der Terrasse, Blick auf das leere Plateau."""
    L = _bg(L_palast, 'palast')
    cam = kamera(lt, D, 1.0, 1.1, (40, -10), (-30, 10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08)
    place(fr, L['far'], cam, .3); place(fr, L['plateau'], cam, .45); place(fr, L['glut'], cam, .45, .7 + .3 * math.sin(t * .8))
    place(fr, L['terr'], cam, 1.0)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 960, 822)
    figur(dy, x, y, 2.6 * z, 'steh', 0, 1, SIL, kopf='nemes'); dy.draw(fr)
    dy = Dyn(); (x2, y2), _ = cam.scr(1.0, 960 - 6, 822 - 230); dy.line([(x2 - 30 * z, y2), (x2 - 36 * z, y2 + 190 * z)], mix(SIL, KANTE, .5), 2 * z, 180); dy.draw(fr)
    kapitelkarte(fr, t, T(4) - .4, T(4) + 2.4, 1, "THE KING'S TOMB")
    unterzeile(fr, t, T(4) + 2.6, E(4) + .8, 'EGYPT  ·  AROUND 2560 BC', cy=170, size=40)
    headline(fr, t, wort('Khufu', 5) - .1, E(5) + .2, 'KHUFU', size=110, cy=170, sp=16)
    unterzeile(fr, t, wort('Khufu', 5) + .4, E(5) + .2, 'ALSO KNOWN AS CHEOPS', cy=258)
    zaehler(fr, t, wort('twenty', 6) - .1, E(7) - .6, 20, von=0, dauer=1.2, prefix='≈ ', suffix=' YEARS', size=100, cy=170)
    return fr


def s_plan(t, lt, D):
    """Satz 8-11: Plan als Bauzeichnung über dem Plateau."""
    L = _bg(L_plateau, 'plateau')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08)
    place(fr, L['far'], cam, .3); place(fr, L['mid'], cam, .5)
    k = ease((t - T(8) + .2) / 3.0)
    dy = Dyn(); (bx, by), z = cam.scr(.5, 960, 752); hw, h = 420 * z, 540 * z
    al = int(220 * fade(t, T(8) - .3, 1e9, .4, .1))
    for i in range(0, 13):   # Raster
        x = bx - hw * 1.3 + i * hw * 2.6 / 12; dy.line([(x, by), (x, by - h * 1.05)], (120, 100, 80), 1, int(al * .25 * k))
    pts = [(bx - hw, by), (bx, by - h), (bx + hw, by), (bx - hw, by)]
    seg = KA.teil(pts, k)
    if len(seg) > 1: dy.line(seg, OCKER, 3, al)
    for f in np.linspace(.1, .9, 9):
        if k > f + .05: dy.line([(bx - hw * (1 - f), by - h * f), (bx + hw * (1 - f), by - h * f)], OCKER, 1, int(al * .35))
    # Höhenmaß
    if t > T(10) - .2:
        kk = ease((t - T(10) + .2) / .8); xr = bx + hw + 60 * z
        dy.line([(xr, by), (xr, by - h * kk)], CREME, 2, al); dy.line([(xr - 12, by), (xr + 12, by)], CREME, 2, al)
        if kk > .98: dy.line([(xr - 12, by - h), (xr + 12, by - h)], CREME, 2, al)
    dy.draw(fr)
    if t > T(10): put(fr, sprite((('146 m', CREME),), K.SERIF, 44, 4), by - h / 2, fade(t, T(10) + .6, 1e9, .4, .1), cx=bx + hw + 130 * z)
    zaehler(fr, t, T(9) - .1, E(9) + .6, 2300000, dauer=2.0, prefix='≈ ', size=110, cy=160)
    unterzeile(fr, t, T(9) + .4, E(9) + .6, 'STONE BLOCKS', cy=250)
    headline(fr, t, wort('tallest', 10) - .2, E(10) + .4, 'TALLEST BUILDING ON EARTH', size=64, cy=160, sp=6)
    return fr


def s_wueste(t, lt, D):
    """Satz 12-13: falsche Fährte - Blöcke durch die endlose Wüste."""
    L = _bg(L_wueste, 'wueste')
    cam = kamera(lt, D, 1.04, 1.0, (60, 0), (-40, 0))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08)
    place(fr, L['d1'], cam, .25); place(fr, L['d2'], cam, .45)
    dy = Dyn(); (x, y), z = cam.scr(.45, 1400 - lt * 14, 760)
    schlitten(dy, x, y, .55 * z, -1); zugmannschaft(dy, x - 44 * z, y, .55 * z, 6, t, -1, 34, seed=4); dy.draw(fr)
    place(fr, L['d3'], cam, .7)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 1700 - lt * 30, 990)
    schlitten(dy, x, y, 1.6 * z, -1); zugmannschaft(dy, x - 130 * z, y, 1.6 * z, 4, t, -1, 40, seed=5); dy.draw(fr)
    place(fr, L['fg'], cam, 1.0)
    SAND.draw(fr, t, 1.0)
    kapitelkarte(fr, t, T(12) - .5, T(12) + 2.2, 2, 'THE STONE')
    stempel(fr, t, wort('most', 13), 1e9, 'NOT QUITE', cx=700, cy=330, size=96)
    return fr


def s_bruch(t, lt, D):
    """Satz 14-17: Steinbruch direkt neben der Baustelle."""
    L = _bg(L_bruch, 'bruch')
    cam = kamera(lt, D, 1.0, 1.1, (-40, 0), (60, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05)
    place(fr, L['pyr'], cam, .4); place(fr, L['wand'], cam, .8)
    dy = Dyn()
    for i, (u, v, s) in enumerate(((120, 470, .8), (300, 470, .8), (520, 470, .8), (800, 600, .9), (1050, 700, 1.0), (1150, 700, 1.0))):
        (x, y), z = cam.scr(.8, u, v); figur(dy, x, y, s * z, 'hau', t * (5.2 + i * .3) + i * 2, 1 if i % 2 else -1, SIL)
    for i in range(3):
        (x, y), z = cam.scr(.8, 1500 + i * 120 - lt * 18, 900); figur(dy, x, y, 1.4 * z, 'trag', t * 4.5 + i, -1, SIL)
    dy.draw(fr)
    STAUB.draw(fr, t, 1.0)
    etikett(fr, t, wort('quarry', 14) - .2, E(14) + .5, 'QUARRY AT GIZA', 'RIGHT NEXT TO THE BUILDING SITE')
    iconreihe(fr, t, [('meissel', 'COPPER CHISELS', wort('copper', 15) - .1), ('keil', 'WOODEN WEDGES', wort('wooden', 15) - .1),
                      ('hammer', 'STONE HAMMERS', wort('stone', 15) - .1)], cy=190, s=1.3, b=E(15) + 1.0, abstand=430)
    headline(fr, t, T(17) - .1, 1e9, (('BUT NOT ALL OF IT', OCKER),), size=70, cy=180, sp=6)
    return fr


V_AEG = KA.Ansicht(27.3, 31.6, 115)
V_GIZA = KA.Ansicht(29.955, 31.21, 2600)


def s_verkleidung(t, lt, D):
    """Satz 18: die fertige Pyramide mit glänzender Verkleidung aus weißem Kalkstein."""
    L = _bg(L_morgen, 'morgen')
    cam = kamera(lt, D, 1.12, 1.02, (40, -30), (0, 0))
    fr = grund(L['sky'], cam, .05); place(fr, L['sonne'], cam, .06); place(fr, L['far'], cam, .25); place(fr, L['pyr'], cam, .45)
    place(fr, L['vorn'], cam, 1.0)
    headline(fr, t, wort('shining', 18) - .2, 1e9, 'A SHINING WHITE SHELL', size=72, cy=170, sp=6)
    unterzeile(fr, t, wort('limestone', 18) - .1, 1e9, 'CASING STONES OF FINE LIMESTONE', cy=255)
    return fr


def s_karte_aeg(t, lt, D):
    """Satz 18-22: Karte - Giza, Tura, Assuan."""
    a = T(18) - .4
    if t < T(19) - .3: v = KA.ansicht_zw(KA.Ansicht(29.7, 31.3, 700), V_AEG, 0)
    if True:
        k1 = ease3((t - (T(19) - .5)) / 1.6); k2 = ease3((t - (T(20) - .3)) / 2.0); k3 = ease3((t - (T(21) - .2)) / 2.2)
        v = KA.ansicht_zw(KA.Ansicht(29.9, 31.2, 900), KA.Ansicht(29.95, 31.21, 3000), k1)
        if k2 > 0: v = KA.ansicht_zw(v, V_AEG, k2)
        if k3 > 0: v = KA.ansicht_zw(v, V_GIZA, k3)
    puls = t
    pk = [('GIZA', KA.ORTE['GIZA'], fade(t, a, 1e9, .5), 'l', OCKER, puls)]
    pk.append(('TURA', KA.ORTE['TURA'], fade(t, wort('Tura', 19) - .2, 1e9, .5), 'r', CREME, None))
    pk.append(('ASWAN', KA.ORTE['ASWAN'], fade(t, wort('Aswan', 20) - .2, T(21) + .5, .5), 'r', CREME, puls))
    lin = []
    if t > T(19): lin.append(([KA.ORTE['TURA'], (29.95, 31.25), KA.ORTE['GIZA']], OCKER, 3, ease((t - T(19) - .6) / 1.2), 1, False))
    if t > T(20): lin.append((KA.NIL[4:-2], OCKER, 4, ease((t - wort('Aswan', 20)) / 2.0), fade(t, T(20), T(21) + .4, .3), True))
    fr = KA.karte(v, lin, pk)
    unterzeile(fr, t, wort('Tura', 19), T(20) - .3, 'FINE WHITE LIMESTONE  ·  EAST BANK', cy=170)
    unterzeile(fr, t, wort('Aswan', 20) + .4, T(21) - .3, 'GRANITE  ·  ROUGHLY 700 KM TO THE SOUTH', cy=170)
    headline(fr, t, T(21) - .1, 1e9, 'SEVERAL TONNES', size=72, cy=160, sp=6)
    headline(fr, t, T(22) - .1, 1e9, (('?', OCKER),), size=150, cy=560, sp=0)
    return fr


def s_hoehle(t, lt, D):
    """Satz 23-26: Höhle am Roten Meer, Wadi al-Jarf."""
    L = _bg(L_hoehle, 'hoehle')
    cam = kamera(lt, D, 1.0, 1.14, (120, -20), (-160, 40))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .07)
    place(fr, L['sinai'], cam, .2); place(fr, L['meer'], cam, .35); place(fr, L['fels'], cam, .8)
    fl = .65 + .35 * (.5 + .5 * math.sin(t * 7.1) * math.sin(t * 2.7))
    place(fr, L['licht'], cam, .8, fade(t, T(24), 1e9, 1.5) * fl)
    dy = Dyn(); (x, y), z = cam.scr(.8, 300, 655); figur(dy, x, y, 1.1 * z, 'zeig', 0, -1, SIL, kilt=False); dy.draw(fr)
    kapitelkarte(fr, t, T(23) - .5, T(23) + 2.2, 3, "MERER'S DIARY")
    etikett(fr, t, wort('2013', 24) - .2, E(24) + .6, 'WADI AL-JARF  ·  2013', 'ANCIENT HARBOUR ON THE RED SEA')
    etikett(fr, t, T(25) + .2, E(25) + .4, "PIERRE TALLET'S TEAM", 'FRENCH EGYPTOLOGIST')
    headline(fr, t, wort('oldest', 26) - .2, 1e9, 'THE OLDEST INSCRIBED PAPYRI', size=60, cy=160, sp=6)
    unterzeile(fr, t, wort('oldest', 26) + .4, 1e9, 'EVER FOUND', cy=235)
    return fr


def s_papyrus(t, lt, D):
    """Satz 27-31: Tagebuch des Merer (Schrift abstrakt)."""
    L = _bg(L_papyrus, 'papyrus')
    cam = kamera(lt, D, 1.0, 1.08, (0, 10), (0, -10))
    fr = grund(L['bg'], cam, .3)
    k_auf = ease((t - T(27) + .4) / 1.4)
    if k_auf > 0:
        bl = L['blatt']
        if k_auf < 1:
            m = Image.new('L', bl.size, 0); w_ = int(bl.width * (.5 + .5 * k_auf)); x0 = (bl.width - w_) // 2
            ImageDraw.Draw(m).rectangle([x0, 0, x0 + w_, bl.height], fill=255); bl = bl.copy(); bl.putalpha(ImageChops_mul(bl.getchannel('A'), m))
        place(fr, bl, cam, 1.0, min(1, k_auf * 2))
        dy = Dyn(); prog = (t - T(27)) / max(1, E(31) - T(27))
        for (z_, x, y, w_, typ, rot, j) in schrift_striche():
            f = (z_ + (960 + 640 - x) / 1300) / 9
            if f > prog * 1.25: continue
            (sx, sy), zz = cam.scr(1.0, x, y); col = (130, 40, 30) if rot else (34, 26, 22); a = 220
            if typ == 0: dy.line([(sx, sy - 14 * zz), (sx - w_ * .3 * zz, sy + 14 * zz)], col, 3.2 * zz, a)
            elif typ == 1: dy.line([(sx, sy), (sx - w_ * zz, sy - 4 * zz + j * 4)], col, 3 * zz, a)
            elif typ == 2: dy.line([(sx, sy - 12 * zz), (sx - w_ * .5 * zz, sy), (sx - w_ * zz, sy - 10 * zz)], col, 2.8 * zz, a)
            elif typ == 3: dy.circ((sx - w_ * .5 * zz, sy), 4 * zz, col, a)
            else: dy.line([(sx, sy + 10 * zz), (sx - w_ * .4 * zz, sy - 12 * zz), (sx - w_ * zz, sy + 4 * zz)], col, 2.6 * zz, a)
        dy.draw(fr)
    headline(fr, t, wort('Merer', 28) - .1, E(29) + .4, 'MERER', size=110, cy=150, sp=18)
    unterzeile(fr, t, wort('Merer', 28) + .3, E(28) + .2, 'INSPECTOR', cy=240)
    unterzeile(fr, t, wort('two', 29) - .1, E(29) + .4, 'LEADER OF ABOUT 200 MEN', cy=240)
    headline(fr, t, wort('Tura', 30) - .2, E(30) + .5, (('TURA', CREME), ('  →  ', OCKER), ('GIZA', CREME)), size=80, cy=150, sp=8)
    unterzeile(fr, t, T(31), 1e9, 'THE ONLY RECORD OF ITS KIND', cy=160, col=CREME)
    return fr


def ImageChops_mul(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)


def s_boote(t, lt, D):
    """Satz 32-34: Boote mit Kalksteinblöcken auf dem Nil."""
    L = _bg(L_nil, 'nil')
    cam = kamera(lt, D, 1.05, 1.0, (-50, -10), (50, 0))
    fr = grund(L['sky'], cam, .05); place(fr, L['sonne'], cam, .06)
    place(fr, L['ost'], cam, .3); place(fr, L['wasser'], cam, .55)
    dy = Dyn()
    for i, (u, v, s, sp) in enumerate(((300, 700, .55, 24), (900, 740, .7, 30), (1500, 800, 1.0, 38))):
        x0 = (u + lt * sp) % (W + 500) - 250; (x, y), z = cam.scr(.55, x0, v + 3 * math.sin(t * 1.3 + i))
        boot(dy, x, y, s * z); ruderer(dy, x, y, s * z, t)
    dy.draw(fr)
    place(fr, L['west'], cam, 1.0)
    stempel(fr, t, wort('boat', 32) - .1, E(32) + .8, 'BY BOAT', cy=300, size=110, col=OCKER, winkel=-5)
    etikett(fr, t, wort('crew', 33) - .1, E(33) + .3, 'TURA  →  GIZA', 'BY RIVER, CANAL AND HARBOUR')
    headline(fr, t, wort('round', 34) - .2, 1e9, 'ROUND TRIP: A FEW DAYS', size=64, cy=160, sp=6)
    return fr


V_AHR = KA.Ansicht(29.74, 31.20, 1500)


def s_karte_nil(t, lt, D):
    """Satz 35-41: heutiger Nil weit weg, verlorener Ahramat-Arm."""
    sat = ease((t - T(39)) / 2.0)
    v = KA.ansicht_zw(KA.Ansicht(29.95, 31.2, 4200), V_AHR, ease3((t - (T(38) + 1.0)) / 3.0))
    pk = [('GIZA', KA.ORTE['GIZA'], 1, 'l', OCKER, t if t < T(38) else None)]
    for n in ('ABUSIR', 'SAQQARA', 'DAHSHUR', 'LISHT'):
        pk.append((n, KA.ORTE[n], fade(t, wort('pyramid', 40) - .2 + .25 * list(KA.ORTE).index(n) / 10, 1e9, .4), 'l', OCKER, None))
    lin = []
    if t > T(36) and t < T(38) + .8:   # Abstand Pyramiden - Nil
        k = ease((t - wort('several', 36)) / .8); y = KA.ORTE['GIZA'][0]
        lin.append(([(y, 31.138), (y, 31.138 + (31.232 - 31.138) * k)], CREME, 3, 1, fade(t, T(36), T(38) + .8, .3), False))
    if t > T(39):
        lin.append((KA.AHRAMAT[::-1], (110, 170, 220), 5, ease((t - wort('lost', 39)) / 2.6), 1, True))
    fr = KA.karte(v, lin, pk, satellit=sat)
    kapitelkarte(fr, t, T(35) - .4, T(35) + 2.0, 4, 'THE LOST RIVER')
    if T(36) < t < T(38) + .8:
        x, y = v.xy(KA.ORTE['GIZA'][0], 31.185); put(fr, sprite((('SEVERAL KM', CREME),), K.SANS, 30, 4), y - 40, fade(t, wort('several', 36) + .5, T(38) + .8, .3, .3), cx=x)
        x2, y2 = v.xy(29.92, 31.29); put(fr, sprite((('NILE TODAY', (150, 180, 200)),), K.SANS, 28, 4), y2, fade(t, T(36), T(38) + .8, .3, .3), cx=x2 + 40, links=True)
    headline(fr, t, T(37) - .1, T(38) - .1, (('?', OCKER),), size=150, cy=560, sp=0)
    etikett(fr, t, wort('Ghoneim', 38) - .3, E(38) + .4, 'EMAN GHONEIM ET AL.', 'GEOLOGISTS  ·  STUDY PUBLISHED 2024')
    unterzeile(fr, t, T(39) + .1, E(39) + .2, 'SATELLITE IMAGES  ·  SOIL CORES', cy=170, col=CREME)
    if t > wort('Ahramat', 41) - .3:
        x, y = v.xy(29.66, 31.32); al = fade(t, wort('Ahramat', 41) - .3, 1e9, .4)
        put(fr, sprite((('AHRAMAT BRANCH', (150, 196, 230)),), K.SANS, 34, 5), y, al, cx=x + 20, links=True)
        put(fr, sprite((('AHRAMAT = "PYRAMIDS" IN ARABIC', OCKER),), K.SANS, 24, 4), y + 42, fade(t, wort('Arabic', 41) - .2, 1e9, .4), cx=x + 20, links=True)
    return fr


def s_hafen(t, lt, D):
    """Satz 42-44: Boote im Hafen am Fuß der Pyramide, Blick nach oben."""
    L = _bg(L_hafen, 'hafen')
    up = ease3((t - T(44) + .3) / 2.4)
    cam = Cam(1.0 + .08 * ease(lt / D) + .1 * up, -20 + 30 * ease(lt / D), 40 - 260 * up)
    fr = grund(L['sky'], cam, .1); place(fr, L['stars'], cam, .1); place(fr, L['pyr'], cam, .5)
    place(fr, L['becken'], cam, .9)
    dy = Dyn()
    for i, (u, s) in enumerate(((420, .8), (1180, .9))):
        (x, y), z = cam.scr(.9, u + (1 - ease(lt / 3)) * 300 * (1 if i else .5), 860 + 3 * math.sin(t * 1.2 + i)); boot(dy, x, y, s * z, segel=False)
    for i in range(4):
        (x, y), z = cam.scr(.9, 600 + i * 150 + ((lt * 20 + i * 70) % 160), 790); figur(dy, x, y, .8 * z, 'trag' if i % 2 else 'geh', t * 4 + i, 1, SIL)
    dy.draw(fr)
    headline(fr, t, wort('lifting', 44) - .2, 1e9, 'LIFTING THEM UP', size=84, cy=180, sp=8)
    return fr


def s_rampen(t, lt, D):
    """Satz 45-51: Rampentheorien als Bauzeichnung."""
    fr = Image.new('RGBA', (W, H), (16, 15, 17, 255))
    dy = Dyn(); bx, by, hw, h = 960, 800, 470, 600
    for i in range(30): dy.line([(0, 140 + i * 30), (W, 140 + i * 30)], (34, 32, 34), 1)
    for i in range(66): dy.line([(i * 30, 140), (i * 30, H)], (34, 32, 34), 1)
    dy.poly([(bx - hw, by), (bx, by - h), (bx + hw, by)], (46, 40, 38)); dy.line([(bx - hw, by), (bx, by - h), (bx + hw, by), (bx - hw, by)], CREME, 2.4)
    dy.line([(bx - hw - 200, by), (bx + hw + 200, by)], (120, 108, 96), 2)
    sel = None
    if t >= wort('straight', 48) - .3: sel = 1
    if t >= T(49) - .2: sel = 2
    if t >= T(50) - .2: sel = 3
    if t >= T(51) - .1: sel = 4
    def straight(k, a):
        pts = [(bx - hw - 900 * .9, by), (bx - hw * .35, by - h * .62)]
        dy.poly([pts[0], KA.teil(pts, k)[-1], (KA.teil(pts, k)[-1][0], by)], (120, 90, 56), int(a * .55)); dy.line(KA.teil(pts, k), OCKER, 4, a)
    def spiral(k, a):
        pts = []
        for f in np.linspace(0, .85, 5):
            hwf = hw * (1 - f); pts += [(bx - hwf, by - h * f), (bx + hwf * .98, by - h * (f + .085))]
        dy.line(KA.teil(pts, k), OCKER, 4, a)
    def innen(k, a):
        pts = []
        for f in np.linspace(.05, .75, 5):
            hwf = hw * (1 - f) * .82; pts += [(bx - hwf, by - h * f), (bx + hwf, by - h * (f + .07))]
        dy.line(KA.teil(pts, k), OCKER, 3, a);
        for q in KA.teil(pts, k)[1:-1]: dy.circ(q, 6, OCKER, a)
    a_alle = fade(t, T(51) - .1, 1e9, .4)
    for n, fn in ((1, straight), (2, spiral), (3, innen)):
        if sel is None: continue
        if sel == n: fn(ease((t - (wort('straight', 48) - .3 if n == 1 else T(47 + n) - .2)) / 1.2), 255)
        elif sel == 4: fn(1, int(110 * a_alle))
    dy.line([(bx + 30, by - h * .98), (bx + 30, by - h * .02)], (90, 84, 80), 1)
    dy.draw(fr)
    kapitelkarte(fr, t, T(45) - .4, T(45) + 2.0, 5, 'THE RAMPS')
    iconreihe(fr, t, [('stein', 'MUD BRICK', wort('mud', 46) - .1), ('stein', 'RUBBLE', wort('rubble', 46) - .1), ('stein', 'EARTH', wort('earth', 46) - .1)],
              cy=110, s=.7, b=E(46) + .6, abstand=300)
    lab = {1: 'THEORY 1  ·  STRAIGHT RAMP', 2: 'THEORY 2  ·  WRAPPED AROUND', 3: 'THEORY 3  ·  INSIDE THE PYRAMID'}
    for n in (1, 2, 3):
        a = (wort('straight', 48) - .3) if n == 1 else T(47 + n) - .2
        b = (T(49) - .3) if n == 1 else (T(50) - .3 if n == 2 else T(51) - .3)
        unterzeile(fr, t, a, b, lab[n], cy=170, size=40)
    headline(fr, t, T(51) - .1, 1e9, 'EACH THEORY HAS PROBLEMS', size=60, cy=170, sp=6)
    if t > wort('what', 47) - .2 and t < wort('straight', 48) - .3: headline(fr, t, wort('what', 47) - .2, wort('straight', 48) - .3, (('?', OCKER),), size=120, cy=170, sp=0)
    return fr


def s_hatnub(t, lt, D):
    """Satz 52-55: Hatnub, steile Rampe mit Treppen und Pfosten."""
    L = _bg(L_hatnub, 'hatnub')
    cam = kamera(lt, D, 1.0, 1.12, (0, 40), (0, -40))
    fr = grund(L['sky'], cam, .1); place(fr, L['stars'], cam, .1); place(fr, L['bruch'], cam, .9)
    u = .12 + .5 * ease(lt / D)
    dy = Dyn()
    (x0, y0), z = cam.scr(.9, 960, 960 - u * 640)
    schlitten(dy, x0, y0, 1.1 * z, 1, block=(170, 160, 146), bw=70, bh=50)
    # Seile laufen um Pfosten oben, Männer auf beiden Treppen ziehen
    for side in (-1, 1):
        (px, py), _ = cam.scr(.9, 960 + side * 112 - side * (960 - (960 - u * 640 - 200)) * .02, 960 - u * 640 - 200)
        dy.line([(x0, y0 - 40 * z), (px, py - 30 * z)], (110, 90, 66), 2.2 * z)
        for i in range(3):
            fy = 960 - u * 640 - 120 - i * 70; (fx, fyy), _ = cam.scr(.9, 960 + side * (150 - i * 3), fy)
            figur(dy, fx, fyy, .8 * z, 'zieh', t * 3.4 + i * 1.3, side, SIL, hand=(fx - side * -20 * z, fyy - 40 * z))
            dy.line([(px, py - 30 * z), (fx - side * -20 * z, fyy - 40 * z)], (110, 90, 66), 2 * z)
    dy.draw(fr)
    etikett(fr, t, wort('Hatnub', 52) - .5, E(52) + .6, 'HATNUB  ·  FOUND 2018', 'ALABASTER QUARRY')
    iconreihe(fr, t, [('rampe', 'STEEP RAMP', wort('steep', 53) - .1), ('stein', 'STAIRS ON BOTH SIDES', wort('stairs', 53) - .1),
                      ('meissel', 'POST HOLES', wort('post', 53) - .1)], cy=170, b=E(53) + .5, abstand=420)
    unterzeile(fr, t, T(54), E(54) + .3, 'ROPES AROUND POSTS MULTIPLY THE PULL', cy=170, col=CREME, size=38)
    if t > T(55) - .3:
        al = fade(t, T(55) - .3, 1e9, .4); dy = Dyn(); cx, cy = 330, 560
        dy.line([(cx - 150, cy - 50), (cx + 150, cy - 50), (cx + 180, cy), (cx + 150, cy + 50), (cx - 150, cy + 50), (cx - 180, cy), (cx - 150, cy - 50)], OCKER, 5, int(255 * al))
        dy.line([(cx + 196, cy - 48), (cx + 196, cy + 48)], OCKER, 5, int(255 * al))
        for i, g in enumerate((0, 3, 1, 2)):
            gx = cx - 110 + i * 72
            if g == 0: dy.circ((gx, cy), 18, CREME, int(230 * al))
            elif g == 1: dy.line([(gx - 18, cy + 20), (gx, cy - 22), (gx + 18, cy + 20)], CREME, 6, int(230 * al))
            elif g == 2: dy.line([(gx - 20, cy), (gx + 20, cy)], CREME, 8, int(230 * al)); dy.circ((gx, cy - 16), 8, CREME, int(230 * al))
            else: dy.line([(gx, cy - 24), (gx, cy + 24)], CREME, 7, int(230 * al))
        dy.draw(fr)
        unterzeile(fr, t, T(55) - .1, 1e9, "KHUFU'S NAME", cy=650, size=30, cx=330)
        unterzeile(fr, t, T(55) - .1, 1e9, '(CARTOUCHE, SIMPLIFIED)', cy=690, size=22, cx=330, col=CREME)
    return fr


def s_frage(t, lt, D):
    """Satz 56-60: zurück nach Giza, offene Frage, Menschenmenge."""
    L = _bg(L_giza, 'giza'); G = GIZA
    pan = ease3((t - T(59) + .5) / 3.0)
    cam = Cam(1.05 + .2 * pan, -40 + 20 * pan, -10 + 110 * pan)
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['far'], cam, .25); place(fr, L['pyr'], cam, .5)
    place(fr, L['mid'], cam, .7)
    dy = Dyn(); r = np.random.default_rng(9)
    n = int(60 * pan)
    for i in range(n):
        u = 80 + (i * 37) % 1800; v = 930 + (i * 13) % 90; (x, y), z = cam.scr(1.0, u + math.sin(t * .4 + i) * 6, v)
        figur(dy, x, y, (1.0 + .4 * ((v - 930) / 90)) * z, 'geh' if i % 3 else 'steh', t * 3 + i, 1 if i % 2 else -1, SIL)
    place(fr, L['fg'], cam, 1.0); dy.draw(fr)
    headline(fr, t, T(56) - .1, E(57) + .3, (('GIZA', CREME), ('?', OCKER)), size=110, cy=170, sp=10)
    unterzeile(fr, t, T(57) - .1, E(57) + .3, 'NOT PROVEN YET', cy=262)
    headline(fr, t, wort('people', 59) - .2, E(60) + .4, 'PEOPLE', size=110, cy=170, sp=18)
    return fr


def s_herodot(t, lt, D):
    """Satz 61-63: Herodot schreibt; die Sklaven-Legende."""
    L = _bg(L_herodot, 'herodot')
    cam = kamera(lt, D, 1.0, 1.1, (-20, 0), (40, 0))
    fr = grund(L['bg'], cam, .3); place(fr, L['raum'], cam, 1.0)
    place(fr, L['licht'], cam, 1.0, .75 + .25 * math.sin(t * 9) * math.sin(t * 3.3))
    dy = Dyn(); (x, y), z = cam.scr(1.0, 820, 820); figur(dy, x, y, 2.4 * z, 'schreib', 0, 1, SIL, kilt=False)
    dy.line([cam.scr(1.0, 880, 640)[0], cam.scr(1.0, 1040, 640)[0]], (190, 170, 130), 5 * z); dy.draw(fr)
    kapitelkarte(fr, t, T(61) - .5, T(61) + 1.8, 6, 'THE BUILDERS')
    etikett(fr, t, wort('Herodotus', 62) - .2, wort('wrote', 62) - .2, 'HERODOTUS', 'GREEK WRITER  ·  5TH CENTURY BC')
    zaehler(fr, t, wort('hundred', 62) - .3, E(62) + .6, 100000, dauer=1.0, size=120, cy=170)
    unterzeile(fr, t, wort('hundred', 62) + .2, E(62) + .6, 'WORKERS, ACCORDING TO HERODOTUS', cy=262)
    return fr


def s_mythos(t, lt, D):
    """Satz 63-64: Filmstreifen mit Klischee, Stempel MYTH."""
    fr = Image.new('RGBA', (W, H), (14, 13, 15, 255))
    dy = Dyn(); off = (lt * 90) % 380
    for i in range(-1, 7):
        x = i * 380 - off; dy.poly([(x, 300), (x + 360, 300), (x + 360, 700), (x, 700)], (40, 34, 32))
        for k in range(8): dy.poly([(x + 10 + k * 45, 315), (x + 35 + k * 45, 315), (x + 35 + k * 45, 335), (x + 10 + k * 45, 335)], (14, 13, 15))
        for k in range(8): dy.poly([(x + 10 + k * 45, 665), (x + 35 + k * 45, 665), (x + 35 + k * 45, 685), (x + 10 + k * 45, 685)], (14, 13, 15))
        dy.poly([(x + 20, 350), (x + 340, 350), (x + 340, 650), (x + 20, 650)], (96, 80, 62))
        for j in range(3): figur(dy, x + 90 + j * 70, 630, 1.1, 'zieh', i + j, -1, (40, 32, 28), hand=(x + 60 + j * 70, 580))
    dy.draw(fr)
    stempel(fr, t, wort('whip', 63) - .1, 1e9, 'MYTH', cy=500, size=150)
    unterzeile(fr, t, T(63) + .2, wort('whip', 63) - .2, 'THE MOVIE VERSION', cy=200, col=CREME, size=40)
    unterzeile(fr, t, T(64) - .2, 1e9, 'THE EVIDENCE SAYS OTHERWISE', cy=200, col=OCKER, size=40)
    return fr


def s_stadt(t, lt, D):
    """Satz 64-69: Arbeiterstadt mit Bäckereien, Gräber nahe der Pyramide."""
    L = _bg(L_stadt, 'stadt')
    pan = ease3((t - T(68) + .3) / 2.6)
    cam = Cam(1.0 + .05 * ease(lt / D) + .12 * pan, -40 + 360 * pan, -40 * pan)
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['pyr'], cam, .35); place(fr, L['graeber'], cam, .4)
    place(fr, L['haeuser'], cam, .8); place(fr, L['ofen'], cam, .8, .7 + .3 * math.sin(t * 6) * math.sin(t * 2.1))
    dy = Dyn()
    for i in range(7):
        u = (200 + i * 270 + lt * (14 if i % 2 else -12)) % 2100 - 100; (x, y), z = cam.scr(.8, u, 920)
        figur(dy, x, y, 1.05 * z, 'trag' if i % 3 == 0 else 'geh', t * 4 + i, 1 if i % 2 else -1, SIL)
    dy.draw(fr)
    GLUTP.draw(fr, t, .5)
    etikett(fr, t, wort('Lehner', 65) - .3, E(65) + .5, 'MARK LEHNER  ·  ZAHI HAWASS', "THE PYRAMID BUILDERS' TOWN AT GIZA")
    iconreihe(fr, t, [('ofen', 'BAKERIES', wort('bakeries', 66) - .1), ('speicher', 'STOREROOMS', wort('storerooms', 66) - .1),
                      ('haus', 'HOUSES', wort('houses', 66) - .1)], cy=190, b=E(66) + .5)
    iconreihe(fr, t, [('brot', 'BREAD', wort('bread', 67) - .1), ('krug', 'BEER', wort('beer', 67) - .1), ('fleisch', 'MEAT', wort('meat', 67) - .1)],
              cy=190, b=E(67) + .5)
    etikett(fr, t, wort('tombs', 68) - .2, E(69) + .5, 'WORKERS\' TOMBS', 'NEAR THE KING\'S PYRAMID')
    return fr


def s_zahlen(t, lt, D):
    """Satz 70-73: Zahlen und zwei Gruppen von Arbeitern."""
    fr = Image.new('RGBA', (W, H), (16, 15, 17, 255))
    dy = Dyn(); x0, x1 = 420, 1500; sk = (x1 - x0) / 100000
    k1 = ease((t - T(70) + .2) / 1.0); k2 = ease((t - wort('twenty', 70)) / 1.2)
    a_bar = fade(t, T(70) - .3, E(70) + 1.2, .3, .4)
    if a_bar > 0:
        al = int(255 * a_bar)
        dy.poly([(x0, 420), (x0 + 100000 * sk * k1, 420), (x0 + 100000 * sk * k1, 480), (x0, 480)], (70, 60, 58), al)
        dy.poly([(x0, 600), (x0 + 20000 * sk * k2, 600), (x0 + 20000 * sk * k2, 660), (x0, 660)], OCKER, al)
        dy.poly([(x0 + 20000 * sk * k2, 600), (x0 + 30000 * sk * k2, 600), (x0 + 30000 * sk * k2, 660), (x0 + 20000 * sk * k2, 660)], mix(OCKER, (16, 15, 17), .45), al)
        dy.draw(fr)
        put(fr, sprite((('HERODOTUS', (150, 140, 130)),), K.SANS, 30, 4), 390, a_bar, cx=x0, links=True)
        put(fr, sprite((('100,000', (150, 140, 130)),), K.SERIF, 44, 4), 450, a_bar * k1, cx=x0 + 100000 * sk + 30, links=True)
        put(fr, sprite((("TODAY'S ESTIMATE", OCKER),), K.SANS, 30, 4), 570, a_bar * k2, cx=x0, links=True)
        put(fr, sprite((('20,000 – 30,000', CREME),), K.SERIF, 44, 4), 630, a_bar * k2, cx=x0 + 30000 * sk + 30, links=True)
        unterzeile(fr, t, T(70) - .2, E(70) + 1.2, 'WORKERS AT ANY ONE TIME', cy=230, col=CREME, size=40)
    # Zwei Gruppen
    ga = fade(t, T(71) - .3, 1e9, .4)
    if ga > 0:
        dy = Dyn(); K.icon(dy, 'kalender', 640, 500, 1.6, OCKER, int(255 * ga)); K.icon(dy, 'leute', 640, 500, .7, CREME, int(255 * ga))
        gb = fade(t, T(72) - .2, 1e9, .4)
        if gb > 0: K.icon(dy, 'kalender_teil', 1280, 500, 1.6, OCKER, int(255 * gb)); K.icon(dy, 'leute', 1280, 500, .7, CREME, int(255 * gb))
        dy.draw(fr)
        put(fr, sprite((('SKILLED BUILDERS', CREME),), K.SANS, 34, 4), 650, ga, cx=640)
        put(fr, sprite((('ALL YEAR', OCKER),), K.SANS, 28, 4), 695, ga, cx=640)
        if gb > 0:
            put(fr, sprite((('FARMERS', CREME),), K.SANS, 34, 4), 650, gb, cx=1280)
            put(fr, sprite((('IN SHIFTS (LIKELY)', OCKER),), K.SANS, 28, 4), 695, gb, cx=1280)
    headline(fr, t, T(73) - .1, 1e9, 'PROUD OF THEIR WORK', size=70, cy=200, sp=6)
    return fr


def s_kammer(t, lt, D):
    """Satz 74-75: Kammer im Inneren, gemalte Mannschaftsnamen."""
    L = _bg(L_kammer, 'kammer')
    cam = kamera(lt, D, 1.0, 1.15, (-60, 20), (40, -10))
    fr = grund(L['wand'], cam, 1.0)
    lx, ly = 760 + 60 * math.sin(t * .7), 520
    a = np.asarray(fr).astype(np.float32)
    g = np.exp(-(((K.xx_ - lx) / 720) ** 2 + ((K.yy_ - ly) / 520) ** 2))[..., None]
    fl = .9 + .1 * math.sin(t * 11) * math.sin(t * 3.7)
    a[..., :3] = a[..., :3] * (.18 + .95 * g * fl) + np.array([60, 30, 6]) * g * fl * .6
    fr = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    k = ease((t - T(74) - .8) / 3.0)
    dy = Dyn(); r = np.random.default_rng(4)
    for i in range(int(16 * k)):   # rote Ockerzeichen (abstrakt)
        (x, y), z = cam.scr(1.0, 420 + i * 70, 380 + 40 * math.sin(i * 1.7))
        dy.line([(x, y), (x + r.uniform(-14, 14) * z, y + r.uniform(30, 60) * z)], (150, 50, 36), 7 * z, 200)
        if i % 3 == 0: dy.circ((x + 10 * z, y - 18 * z), 8 * z, (150, 50, 36), 200)
    dy.draw(fr)
    if t > T(75) - .3:
        al = fade(t, T(75) - .3, 1e9, .6)
        put(fr, sprite((('"THE COMPANIONS OF KHUFU"', (186, 70, 50)),), K.SERIF, 78, 6), 640, al, dy=(1 - al) * 10)
        put(fr, sprite((('NAME OF A WORK GANG, PAINTED INSIDE THE PYRAMID', CREME),), K.SANS, 28, 4), 730, al)
    etikett(fr, t, T(74) + .2, E(74) + .4, 'RELIEVING CHAMBERS', 'ABOVE THE KING\'S CHAMBER')
    return fr


def s_antwort(t, lt, D):
    """Satz 76-80: Auflösung, vier Punkte über der fertigen Pyramide."""
    L = _bg(L_morgen, 'morgen')
    cam = kamera(lt, D, 1.0, 1.08, (60, 0), (-40, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['sonne'], cam, .06); place(fr, L['far'], cam, .25); place(fr, L['pyr'], cam, .45)
    place(fr, L['vorn'], cam, 1.0)
    fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(110 * fade(t, T(77) - .4, 1e9, .6)))))
    kapitelkarte(fr, t, T(76) - .5, T(76) + 1.8, 7, 'THE ANSWER')
    items = [('stein', 'STONE CUT RIGHT ON SITE', 77), ('boot', 'FINE STONE BY BOAT', 78), ('rampe', 'RAMPS, ROPES, SLEDGES', 79),
             ('leute', 'SKILLED, FED, ORGANISED WORKERS', 80)]
    for i, (ic, lab, s) in enumerate(items):
        al = fade(t, T(s) - .2, 1e9, .4)
        if al <= 0: continue
        y = 300 + i * 125; up = (1 - ease((t - T(s) + .2) / .5)) * 16
        dy = Dyn(); dy.circ((470, y + up), 40, (30, 26, 26), int(230 * al)); K.icon(dy, ic, 470, y + up, .5, OCKER, int(255 * al)); dy.draw(fr)
        put(fr, sprite(((f'{i + 1}', OCKER), ('  ' + lab, CREME)), K.SANS, 44, 4), y + up, al, cx=540, links=True)
    return fr


def s_zeitstrahl(t, lt, D):
    """Satz 81: 3.800 Jahre höchstes Bauwerk, dann Lincoln Cathedral."""
    fr = Image.new('RGBA', (W, H), (16, 15, 17, 255))
    dy = Dyn(); x0, x1, y = 380, 1480, 700
    k = ease((t - T(81) - .3) / 3.2)
    dy.line([(x0, y), (x1, y)], (80, 74, 70), 3)
    dy.line([(x0, y), (x0 + (x1 - x0) * k, y)], OCKER, 6)
    for xx in (x0, x1): dy.line([(xx, y - 14), (xx, y + 14)], CREME, 3)
    # Höhenvergleich
    sc = 2.0; a2 = fade(t, wort('cathedral', 81) - .3, 1e9, .4)
    dy.poly([(x0 - 120, y - 40), (x0, y - 40 - 146 * sc), (x0 + 120, y - 40)], (150, 126, 96))
    if a2 > 0:
        bx = x1; dy.poly([(bx - 70, y - 40), (bx - 70, y - 40 - 80 * sc), (bx - 10, y - 40 - 90 * sc), (bx - 4, y - 40 - 160 * sc), (bx + 4, y - 40 - 160 * sc),
                          (bx + 10, y - 40 - 90 * sc), (bx + 70, y - 40 - 80 * sc), (bx + 70, y - 40)], mix((16, 15, 17), (150, 140, 130), a2))
    dy.line([(x0 - 200, y - 40 - 146 * sc), (x1 + 120, y - 40 - 146 * sc)], (110, 100, 90), 1, int(160 * fade(t, T(81), 1e9, .4)))
    dy.draw(fr)
    put(fr, sprite((('c. 2560 BC', CREME),), K.SANS, 32, 4), y + 50, 1, cx=x0)
    put(fr, sprite((('146 m', CREME),), K.SERIF, 40, 4), y - 40 - 146 * sc - 40, 1, cx=x0)
    if a2 > 0:
        put(fr, sprite((('AROUND AD 1300', CREME),), K.SANS, 32, 4), y + 50, a2, cx=x1)
        put(fr, sprite((('LINCOLN CATHEDRAL, ENGLAND', OCKER),), K.SANS, 26, 4), y + 92, a2, cx=x1)
        put(fr, sprite((('≈ 160 m', CREME),), K.SERIF, 40, 4), y - 40 - 160 * sc - 40, a2, cx=x1)
    zaehler(fr, t, wort('three', 81) - .2, 1e9, 3800, dauer=2.4, prefix='≈ ', suffix=' YEARS', size=96, cy=170)
    unterzeile(fr, t, wort('three', 81) + .6, 1e9, 'THE TALLEST BUILDING ON EARTH', cy=255, col=CREME)
    return fr


def s_licht(t, lt, D):
    """Satz 82-83: Sonnenaufgang, Arbeiter kommen ins Licht."""
    L = _bg(L_morgen, 'morgen')
    cam = kamera(lt, D, 1.06, 1.0, (0, 10), (0, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['sonne'], cam, .06); place(fr, L['far'], cam, .25); place(fr, L['pyr'], cam, .45)
    place(fr, L['vorn'], cam, 1.0)
    k = ease((t - T(83)) / 3.5)
    dy = Dyn()
    for i in range(9):
        (x, y), z = cam.scr(1.0, 360 + i * 150, 905 + (i % 2) * 10); figur(dy, x, y, 1.5 * z, 'steh', 0, 1 if i < 4 else -1, mix(SIL, (120, 92, 66), k))
    dy.draw(fr)
    headline(fr, t, T(82) - .1, T(83) - .3, (('KHUFU', CREME), ('?', OCKER)), size=100, cy=170, sp=12)
    unterzeile(fr, t, T(83) + .2, 1e9, 'THE DIARY OF MERER  ·  THE PAINTED GANG NAMES', cy=170, col=CREME, size=36)
    return fr


def s_ausblick(t, lt, D):
    """Satz 84-85: nächstes Video (Rom), Abo-Hinweis."""
    L = _bg(L_rom, 'rom')
    cam = kamera(lt, D, 1.0, 1.08, (-30, 0), (30, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['land'], cam, .6)
    place(fr, L['feuer'], cam, .6, .7 + .3 * math.sin(t * 5))
    headline(fr, t, T(84) - .2, T(85) - .2, (('NEXT  ', OCKER), ('ROME', CREME)), size=110, cy=180, sp=14)
    unterzeile(fr, t, T(84) + .5, T(85) - .2, 'FROM A VILLAGE ON THE TIBER TO AN EMPIRE', cy=275, col=CREME)
    al = fade(t, T(85) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(120 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
def st(i, vor=.35): return T(i) - vor


K.SZENEN = [
    (0, s_hook, None),
    (st(4, .6), s_khufu, ('dunkel', 1.0)),
    (st(8), s_plan, ('fade', .8)),
    (st(12, .8), s_wueste, ('wipe', .6)),
    (st(14), s_bruch, ('whip', .5)),
    (st(18), s_verkleidung, ('fade', .8)),
    (st(19), s_karte_aeg, ('iris', .8)),
    (st(23, .8), s_hoehle, ('dunkel', 1.0)),
    (st(27), s_papyrus, ('fade', .8)),
    (st(32), s_boote, ('wipe', .6)),
    (st(35, .5), s_karte_nil, ('iris', .8)),
    (st(42), s_hafen, ('wipe', .6)),
    (st(45, .8), s_rampen, ('dunkel', 1.0)),
    (st(52), s_hatnub, ('wipe', .6)),
    (st(56), s_frage, ('whip', .5)),
    (st(61, .8), s_herodot, ('dunkel', 1.0)),
    (st(63), s_mythos, ('whip', .5)),
    (st(65), s_stadt, ('wipe', .6)),
    (st(70), s_zahlen, ('fade', .7)),
    (st(74), s_kammer, ('dunkel', .9)),
    (st(76, .8), s_antwort, ('iris', .9)),
    (st(81), s_zeitstrahl, ('fade', .7)),
    (st(82), s_licht, ('fade', .9)),
    (st(84, .9), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('giza', L_giza), ('palast', L_palast), ('plateau', L_plateau), ('wueste', L_wueste), ('bruch', L_bruch), ('hoehle', L_hoehle),
                 ('papyrus', L_papyrus), ('nil', L_nil), ('hafen', L_hafen), ('hatnub', L_hatnub), ('herodot', L_herodot), ('stadt', L_stadt),
                 ('kammer', L_kammer), ('morgen', L_morgen), ('rom', L_rom)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
