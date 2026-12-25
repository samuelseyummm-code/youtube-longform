"""Video 6: The Black Death 1347 - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/06_pest/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import bild as K
from kit import mittelmeer as M
from kit.karte import Ansicht, ansicht_zw, teil
from kit.bild import (W, H, MX, MY, P, _p, Dyn, place, grund, kamera, sky, stars, ridge_pts, ridge, figur,
                      Particles, headline, unterzeile, etikett, kapitelkarte, zaehler, stempel,
                      sprite, put, fade, ease, ease3, mix, GLUT, KANTE, FENSTER, SIL, CREME, OCKER, GOLD, ROT, MOND)

HERE = os.path.dirname(os.path.abspath(__file__))
K.init(HERE)
T = lambda i: K.satz(i)[0]
E = lambda i: K.satz(i)[1]
wort = K.wort

# ---------- Farben Mittelalter 1347 (innerhalb der Marke) ----------
ABEND = [(0, (12, 13, 17)), (420, (33, 31, 34)), (640, (92, 62, 40)), (720, (120, 80, 44))]
NACHT = [(0, (8, 9, 13)), (420, (20, 21, 28)), (640, (36, 34, 40)), (720, (48, 42, 44))]
BERG = [(0, (14, 16, 22)), (360, (40, 42, 52)), (600, (110, 84, 64)), (720, (150, 104, 66))]
WUESTE = [(0, (20, 16, 18)), (360, (70, 50, 40)), (600, (170, 112, 60)), (720, (200, 140, 76))]
MORGEN = [(0, (18, 20, 28)), (380, (56, 54, 62)), (620, (150, 110, 74)), (720, (190, 140, 84))]
RAUCHIG = [(0, (14, 12, 12)), (380, (40, 30, 26)), (620, (100, 64, 40)), (720, (130, 84, 46))]
PAPIER, TINTE = (196, 182, 152), (52, 42, 34)
MEERC, MEER_HELL = (30, 38, 50), (64, 78, 94)
BLAU = (120, 150, 180)
PEST = (150, 60, 48)      # Ausbreitung auf Karten (gedecktes Rot, heller als ROT)


def st(i, vor=.35): return T(i) - vor


def dunkel_ueber(fr, k, a=150):
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(a * k))))


def _dunkel(warm=(30, 20, 12)):
    fr = Image.new('RGBA', (W, H), (18, 16, 18, 255))
    a = np.asarray(fr).astype(np.float32); a[..., :3] += M._noise()[..., None] * 8
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([360, 160, 1560, 1000], fill=255); g = g.filter(ImageFilter.GaussianBlur(160))
    a[..., :3] += (np.asarray(g, np.float32)[..., None] / 255) * np.array(warm); return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def label(fr, text, x, y, al, col=CREME, size=30):
    put(fr, sprite(((text, col),), K.SANS, size, 4), y, al, cx=x)


def wechsel(t, i, vor=.2):
    """True ab kurz vor Satz i (für Bildwechsel innerhalb einer Szene)."""
    return t >= T(i) - vor


# ===================== Figuren und Dinge =====================
def mensch(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, kleid='kittel', rim=None, hand=None):
    """Mittelalterliche Figur: kittel (Bauer), mantel (Kaufmann/Arzt, lang), kutte (Mönch, Kapuze), frau (langes Kleid, Kopftuch)."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, hand=hand, kilt=False, a=a, rim=rim)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    if kleid == 'kittel': dy.poly([F(-9, -78), F(9, -78), F(14, -30), F(-13, -30)], col, a)
    elif kleid in ('mantel', 'kutte', 'frau'): dy.poly([F(-10, -80), F(10, -80), F(17, -4), F(-16, -4)], col, a)
    if kleid == 'kutte': dy.poly([Hd(-11, 6), Hd(-10, -8), Hd(0, -14), Hd(10, -8), Hd(11, 6)], col, a)
    elif kleid == 'frau': dy.poly([Hd(-11, 8), Hd(-10, -6), Hd(0, -12), Hd(10, -6), Hd(8, 4)], col, a)
    elif kleid == 'mantel': dy.poly([Hd(-11, -4), Hd(11, -4), Hd(7, -14), Hd(-7, -14)], col, a)   # Kappe
    return hc


def schiff(dy, x, y, s, t=0., dirn=1, col=SIL, a=255, segel=(70, 60, 52), ruder=True):
    """Genuesische Galeere: langer flacher Rumpf, ein Mast mit Lateinersegel, Ruder. x = Mitte, y = Wasserlinie."""
    bob = math.sin(t * 1.3 + x * .01) * 3 * s
    F = lambda u, v: (x + dirn * u * s, y + v * s + bob)
    dy.poly([F(-130, -18), F(130, -18), F(150, -34), F(118, -8), F(-110, -6), F(-140, -26)], col, a)
    dy.line([F(10, -18), F(14, -150)], col, 3.6 * s, a)
    dy.poly([F(-70, -40), F(14, -150), F(80, -150 + 6), F(20, -60)], segel, a)
    dy.line([F(-74, -36), F(86, -158)], col, 2.2 * s, a)
    if ruder:
        for k in range(9):
            u = -90 + k * 22; w = math.sin(t * 2.2 + k * .3) * 6
            dy.line([F(u, -14), F(u - 10 + w, 10)], col, 1.8 * s, a)


def kogge(dy, x, y, s, t=0., dirn=1, col=SIL, a=255, segel=(70, 60, 52)):
    """Handelsschiff (Kogge): hoher runder Rumpf, Rahsegel, Kastelle."""
    bob = math.sin(t * 1.1 + x * .013) * 3 * s
    F = lambda u, v: (x + dirn * u * s, y + v * s + bob)
    dy.poly([F(-90, -40), F(90, -40), F(80, -4), F(-70, -2)], col, a)
    dy.poly([F(-96, -40), F(-60, -40), F(-60, -62), F(-92, -62)], col, a)
    dy.poly([F(56, -40), F(92, -40), F(96, -58), F(60, -58)], col, a)
    dy.line([F(0, -40), F(0, -190)], col, 4 * s, a)
    dy.poly([F(-54, -176), F(54, -176), F(60, -80), F(-60, -80)], segel, a)
    dy.line([F(-58, -178), F(58, -178)], col, 3 * s, a)


def ratte(dy, x, y, s, ph=0., dirn=1, col=SIL, a=255):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    w = math.sin(ph) * 3
    dy.poly([F(-30, -4), F(-24, -18), F(-4, -24), F(14, -20), F(26, -12), F(36, -8), F(30, -2), F(10, 0), F(-26, 0)], col, a)
    dy.circ(F(14, -22), 5 * s, col, a)
    dy.line([F(-28, -6), F(-50, -10 + w), F(-68, -2 - w), F(-80, -6)], col, 2.2 * s, a)
    for u in (-16, 16): dy.line([F(u, -2), F(u + w, 4)], col, 3 * s, a)


def kamel(dy, x, y, s, ph=0., dirn=1, col=SIL, a=255, last=True):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    for lx, off in ((-30, 0), (-20, math.pi), (24, math.pi), (34, 0)):
        sw = math.sin(ph + off) * 8
        dy.line([F(lx, -64), F(lx + sw * .4, -32), F(lx + sw, 0)], col, 5 * s, a)
    dy.poly([F(-42, -60), F(-30, -82), F(-10, -104), F(6, -88), F(18, -100), F(36, -84), F(44, -62), F(-38, -54)], col, a)
    dy.line([F(40, -72), F(58, -104), F(64, -124)], col, 9 * s, a)
    dy.poly([F(58, -130), F(82, -126), F(80, -116), F(62, -116)], col, a)
    if last: dy.poly([F(-24, -96), F(12, -98), F(16, -118), F(-20, -116)], mix(col, (90, 70, 50), .4), a)


def murmeltier(dy, x, y, s, col=SIL, a=255, ph=0.):
    F = lambda u, v: (x + u * s, y + v * s)
    k = math.sin(ph) * 2
    dy.poly([F(-16, 0), F(-20, -26), F(-14, -46), F(0, -54 + k), F(14, -46), F(20, -26), F(16, 0)], col, a)
    dy.circ(F(0, -60 + k), 11 * s, col, a)
    dy.line([F(-16, -2), F(-30, 4)], col, 5 * s, a)


def grabstein(dy, x, y, s, col=(70, 68, 66), a=255, schrift=(40, 38, 36), kreuz=True):
    F = lambda u, v: (x + u * s, y + v * s)
    pts = [F(-36, 0), F(-36, -80)] + [F(36 * math.cos(q), -80 - 36 * math.sin(q)) for q in np.linspace(math.pi, 0, 14)] + [F(36, -80), F(36, 0)]
    dy.poly(pts, col, a)
    if kreuz:
        dy.line([F(0, -104), F(0, -72)], schrift, 4 * s, a); dy.line([F(-12, -92), F(12, -92)], schrift, 4 * s, a)
    for i in range(3): dy.line([F(-22, -56 + i * 14), F(22 - (i % 2) * 10, -56 + i * 14)], schrift, 2.4 * s, a)


def zahn(dy, cx, cy, s, col=CREME, a=255):
    F = lambda u, v: (cx + u * s, cy + v * s)
    dy.poly([F(-40, -40), F(-20, -54), F(0, -46), F(20, -54), F(40, -40), F(38, -6), F(28, 20), F(22, 60), F(10, 64), F(4, 24),
             F(-4, 24), F(-10, 64), F(-22, 60), F(-28, 20), F(-38, -6)], col, a)


def helix(dy, cx, y0, y1, amp, t, a=230):
    for kk in range(2):
        ph = kk * math.pi
        dy.line([(cx + amp * math.sin(v / 60 + t * .8 + ph), v) for v in np.linspace(y0, y1, 60)], BLAU if kk else OCKER, 5, a)
    for v in np.linspace(y0 + 10, y1 - 10, 15):
        dy.line([(cx + amp * math.sin(v / 60 + t * .8), v), (cx + amp * math.sin(v / 60 + t * .8 + math.pi), v)], (90, 96, 104), 2, int(a * .85))


def bakterien(dy, cx, cy, r, t, n=14, col=(200, 120, 90), a=255, seed=5):
    rng = np.random.default_rng(seed)
    for i in range(n):
        q = rng.uniform(0, 6.28); d = r * math.sqrt(rng.uniform(0, 1)); an = rng.uniform(0, 3.14) + t * .2
        x = cx + d * math.cos(q) + 6 * math.sin(t + i); y = cy + d * math.sin(q) + 6 * math.cos(t * .8 + i)
        L = 22; dy.line([(x - L * math.cos(an), y - L * math.sin(an)), (x + L * math.cos(an), y + L * math.sin(an))], col, 12, a)


def pergament(dy, x0, y0, w, h, a=255, zeilen=9, start=0.3):
    dy.poly([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], PAPIER, a)
    dy.line([(x0 + 40, y0 + 130), (x0 + w - 40, y0 + 130)], TINTE, 3, a)
    for i in range(zeilen):
        y = y0 + h * start + i * 26
        if y > y0 + h - 30: break
        dy.line([(x0 + 40, y), (x0 + (w - 40 if i % 3 else w - 140), y)], mix(PAPIER, TINTE, .45), 3, a)


def muenze(dy, cx, cy, r, a=255):
    dy.circ((cx, cy), r, GOLD, a); dy.circ((cx, cy), r * .78, mix(GOLD, (255, 230, 160), .25), a)
    dy.line([(cx - r * .3, cy), (cx + r * .3, cy)], mix(GOLD, (0, 0, 0), .35), 3, a); dy.line([(cx, cy - r * .3), (cx, cy + r * .3)], mix(GOLD, (0, 0, 0), .35), 3, a)


def kerze(dy, x, y, s, t, a=255, seed=0):
    dy.poly([(x - 9 * s, y), (x + 9 * s, y), (x + 9 * s, y - 60 * s), (x - 9 * s, y - 60 * s)], (200, 190, 168), a)
    fl = 1 + .15 * math.sin(t * 9 + seed * 2.1)
    dy.poly([(x - 6 * s, y - 62 * s), (x, y - (62 + 26 * fl) * s), (x + 6 * s, y - 62 * s), (x, y - 56 * s)], (250, 180, 80), a)


def schreiber(fr, t, x=640, a=1.0):
    """Schreiber am Pult bei Kerzenlicht (Chronist), x = Mitte des Pults."""
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - 330, 420, x + 330, 900], fill=(240, 150, 70, int(110 * a)))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    dy = Dyn(); A = int(255 * a)
    dy.poly([(x - 40, 760), (x + 170, 740), (x + 170, 756), (x - 40, 776)], (40, 32, 28), A)     # schräges Pult
    dy.line([(x + 10, 772), (x + 10, 880)], (40, 32, 28), 10, A); dy.line([(x + 150, 752), (x + 150, 880)], (40, 32, 28), 10, A)
    dy.poly([(x + 20, 760), (x + 120, 748), (x + 120, 752), (x + 20, 764)], PAPIER, A)
    kerze(dy, x + 140, 745, .8, t, A)
    mensch(dy, x - 70, 880, 3.0, 'steh', 0, 1, (14, 12, 14), A, kleid='mantel')
    dy.line([(x - 50, 690), (x + 40, 740)], (14, 12, 14), 16, A)                                  # Arm zur Feder
    dy.draw(fr)


RAUCH = Particles(46, 10, 28, 18, 14, 30, 24, col=(120, 110, 104), blur=10, rise=True)
FUNKEN = Particles(70, 6, 1.8, 34, 10, 24, 120, col=(255, 160, 80), rise=True, blur=1)
STAUB = Particles(60, 5, 2.4, 10, 26, 30, 60, col=(210, 170, 120), blur=2)
NEBEL = Particles(30, 11, 60, 4, 10, 20, 18, col=(150, 150, 160), blur=24)
GLIMMER = Particles(50, 13, 1.6, 6, 4, 10, 90, col=(230, 200, 140), blur=1)


# ===================== Ebenen =====================
def _meer(p, y0=760, col=MEERC):
    p.rect(-MX, y0, W + MX, H + MY, col)
    r = np.random.default_rng(int(y0))
    for _ in range(90):
        x = r.uniform(-MX, W + MX); y = r.uniform(y0 + 8, H + MY); w = r.uniform(30, 120) * (y - y0 + 40) / 300
        p.line([(x, y), (x + w, y)], MEER_HELL, 1.5, int(r.uniform(40, 120)))


def _haeuser(p, x0, x1, base, hmin, hmax, col, seed, fenster=0.0, turm=()):
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        w = r.uniform(50, 110); h = r.uniform(hmin, hmax)
        p.rect(x, base - h, x + w, base, col); p.poly([(x - 6, base - h), (x + w / 2, base - h - w * .45), (x + w + 6, base - h)], col)
        if fenster and r.random() < .6: p.rect(x + w * .35, base - h * .6, x + w * .55, base - h * .6 + 14, FENSTER, int(170 * fenster))
        x += w + r.uniform(0, 8)
    for cx, h, w in turm:
        p.rect(cx - w / 2, base - h, cx + w / 2, base, col); p.poly([(cx - w * .7, base - h), (cx, base - h - w * 1.6), (cx + w * .7, base - h)], col)


def L_hafen():
    def f(p):
        X, Y = ridge_pts(600, 30, 21, 9); ridge(p, X, Y, (40, 34, 34), mix((40, 34, 34), KANTE, .2), 1.2)   # Berge Siziliens
        _haeuser(p, 900, 2000, 740, 40, 90, (26, 22, 24), 4, 1.0, turm=((1240, 200, 44), (1580, 160, 36)))
        p.rect(840, 740, W + MX, 770, (30, 26, 26))   # Kai
        _meer(p, 760)
    return {'sky': sky(ABEND, [(500, 640, 900, 200, GLUT, .55)]), 'land': _p(f), 'stars': stars(90, 4, 380)}


def L_feld():
    def f(p):
        X, Y = ridge_pts(700, 16, 31, 9); ridge(p, X, Y, (44, 40, 40), mix((44, 40, 40), KANTE, .25), 1.2)
        pts = [(-MX, 790), (600, 776), (1300, 788), (W + MX, 778)]
        p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], (58, 48, 40))
        for y in range(800, 1000, 18): p.line([(-MX, y), (W + MX, y - 10)], (82, 66, 44), 2)
        r = np.random.default_rng(3)
        for x in (220, 520, 1500, 1720):   # Bäume
            h = r.uniform(80, 120); p.rect(x - 5, 780 - h * .4, x + 5, 782, (24, 20, 20)); p.ell(x, 780 - h * .6, h * .4, h * .35, (26, 22, 22))
        _haeuser(p, 1050, 1350, 776, 30, 50, (30, 26, 26), 8, .8, turm=((1200, 110, 30),))
    return {'sky': sky(MORGEN, [(960, 700, 900, 180, (240, 180, 110), .6)]), 'land': _p(f)}


def L_friedhof():
    def f(p):
        for k, (base, amp, col) in enumerate(((520, 70, (54, 58, 70)), (640, 40, (36, 36, 44)))):
            X, Y = ridge_pts(base, amp, 40 + k, 11); ridge(p, X, Y, col, mix(col, (200, 200, 214), .35 if k == 0 else .1), 2)
        p.poly([(-MX, 800), (W + MX, 790), (W + MX, H + MY), (-MX, H + MY)], (30, 28, 30))
    return {'sky': sky(NACHT, [(1500, 300, 160, 160, MOND, .35)]), 'land': _p(f), 'stars': stars(240, 9, 560)}


def L_berge():
    def f(p):
        r = np.random.default_rng(2)
        for k, (base, amp, col) in enumerate(((430, 110, (78, 76, 86)), (560, 60, (52, 48, 54)), (660, 30, (38, 34, 36)))):
            X, Y = ridge_pts(base, amp, 50 + k, 9 + k * 2); ridge(p, X, Y, col, mix(col, (230, 220, 220), .45 if k == 0 else .15), 2)
            if k == 0:   # Schneekappen
                for i in range(0, len(X) - 1, 3):
                    if Y[i] < base - 40: p.line([(X[i], Y[i]), (X[i + 1], Y[i + 1] + 6)], (200, 200, 210), 5, 160)
        p.poly([(-MX, 760), (W + MX, 750), (W + MX, 830), (-MX, 840)], (48, 60, 76))   # See Issyk-Kul
        for _ in range(40):
            x = r.uniform(-MX, W + MX); y = r.uniform(762, 830); p.line([(x, y), (x + r.uniform(20, 80), y)], (90, 104, 120), 1.5, 120)
        p.poly([(-MX, 830), (W + MX, 840), (W + MX, H + MY), (-MX, H + MY)], (44, 40, 36))
    return {'sky': sky(BERG, [(1200, 640, 900, 200, (230, 160, 90), .5)]), 'land': _p(f)}


def L_wueste():
    def f(p):
        for k, (base, amp, col) in enumerate(((700, 30, (96, 70, 50)), (770, 20, (120, 86, 58)))):
            X, Y = ridge_pts(base, amp, 60 + k, 7); ridge(p, X, Y, col, mix(col, KANTE, .3), 2)
        p.poly([(-MX, 900), (W + MX, 880), (W + MX, H + MY), (-MX, H + MY)], (80, 58, 42))
    return {'sky': sky(WUESTE, [(1500, 650, 300, 120, (255, 200, 130), .7)]), 'land': _p(f)}


def L_meer():
    def f(p): _meer(p, 720)
    return {'sky': sky(ABEND, [(1300, 650, 900, 160, GLUT, .5)]), 'land': _p(f), 'stars': stars(60, 8, 360)}


def L_florenz():
    def f(p):
        X, Y = ridge_pts(640, 18, 71, 9); ridge(p, X, Y, (44, 38, 36), mix((44, 38, 36), KANTE, .2), 1.2)
        col = (26, 22, 24)
        _haeuser(p, -MX, W + MX, 800, 40, 100, col, 12, .9)
        # Domkuppel und Turm
        p.rect(860, 600, 1100, 800, col); p.ell(980, 600, 112, 120, col); p.rect(966, 452, 994, 490, col); p.poly([(960, 452), (980, 420), (1000, 452)], col)
        p.rect(1180, 470, 1230, 800, col); p.rect(1172, 462, 1238, 476, col)
        p.rect(560, 520, 600, 800, col); p.poly([(552, 520), (580, 470), (608, 520)], col)
        p.poly([(-MX, 800), (W + MX, 796), (W + MX, H + MY), (-MX, H + MY)], (34, 30, 30))
    return {'sky': sky(ABEND, [(960, 650, 900, 180, GLUT, .5)]), 'land': _p(f), 'stars': stars(80, 12, 400)}


def L_gasse():
    def f(p):
        col = (28, 24, 26)
        for x, w, h in ((-MX, 300, 560), (240, 240, 480), (1380, 260, 500), (1620, 400, 580)):   # Häuserfronten links/rechts
            p.rect(x, 860 - h, x + w, 860, col); p.poly([(x - 10, 860 - h), (x + w / 2, 860 - h - 110), (x + w + 10, 860 - h)], col)
            for k in range(2): p.rect(x + 40 + k * (w - 120), 860 - h + 120, x + 80 + k * (w - 120), 860 - h + 170, FENSTER, 150)
            p.line([(x, 860 - h + 220), (x + w, 860 - h + 220)], (40, 34, 32), 6); p.line([(x + w / 2, 860 - h), (x + w / 2, 860)], (40, 34, 32), 6)
        _haeuser(p, 520, 1400, 820, 120, 220, (36, 30, 30), 33, .7, turm=((960, 340, 60),))
        p.poly([(-MX, 860), (W + MX, 860), (W + MX, H + MY), (-MX, H + MY)], (36, 32, 32))
        r = np.random.default_rng(5)
        for _ in range(60): x = r.uniform(-MX, W + MX); y = r.uniform(880, H + MY); p.ell(x, y, 14, 5, (46, 40, 38))
    return {'sky': sky(RAUCHIG, [(960, 600, 700, 220, (220, 120, 60), .5)]), 'land': _p(f)}


def L_ragusa():
    def f(p):
        X, Y = ridge_pts(560, 40, 81, 9); ridge(p, X, Y, (40, 36, 38), mix((40, 36, 38), KANTE, .2), 1.2)
        col = (26, 22, 24)
        p.poly([(-MX, 780), (-MX, 640), (200, 600), (980, 610), (1060, 780)], (32, 28, 28))   # Felsen
        _haeuser(p, 120, 960, 640, 40, 90, col, 21, 1.0, turm=((420, 180, 40), (760, 150, 34)))
        p.rect(80, 600, 1000, 640, col, 0)
        for x in range(100, 980, 60): p.rect(x, 610, x + 34, 650, col)   # Stadtmauer mit Zinnen
        p.rect(90, 640, 990, 780, col)
        p.rect(60, 560, 150, 780, col); p.rect(900, 540, 1000, 780, col)   # Türme
        _meer(p, 780)
        p.ell(1520, 790, 200, 24, (34, 30, 32)); p.poly([(1360, 790), (1460, 740), (1600, 734), (1690, 790)], (34, 30, 32))   # Insel
    return {'sky': sky(ABEND, [(1500, 640, 800, 180, GLUT, .55)]), 'land': _p(f), 'stars': stars(70, 6, 360)}


def L_dorf():
    def f(p):
        X, Y = ridge_pts(680, 20, 91, 9); ridge(p, X, Y, (46, 44, 44), mix((46, 44, 44), KANTE, .2), 1.2)
        pts = [(-MX, 780), (700, 770), (1300, 784), (W + MX, 774)]
        p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], (62, 52, 40))
        for i, y in enumerate(range(796, 1000, 22)): p.line([(-MX, y), (W + MX, y - 14)], (88, 72, 46) if i % 2 else (70, 58, 42), 6)
        _haeuser(p, 200, 760, 776, 30, 46, (30, 26, 26), 41, .8, turm=((480, 130, 34),))
    return {'sky': sky(MORGEN, [(1400, 690, 900, 160, (240, 180, 110), .55)]), 'land': _p(f)}


def L_london():
    def f(p):
        col = (26, 22, 24)
        X, Y = ridge_pts(720, 12, 95, 9); ridge(p, X, Y, (40, 36, 36))
        _haeuser(p, 700, W + MX, 760, 50, 110, col, 51, .9, turm=((1300, 380, 50), (1650, 220, 70)))
        p.rect(1610, 560, 1690, 760, col)
        p.poly([(-MX, 760), (W + MX, 756), (W + MX, H + MY), (-MX, H + MY)], (40, 34, 30))
    return {'sky': sky(ABEND, [(1300, 650, 900, 200, GLUT, .55)]), 'land': _p(f)}


def L_nacht():
    def f(p):
        X, Y = ridge_pts(800, 20, 99, 9); ridge(p, X, Y, (22, 20, 24), mix((22, 20, 24), (120, 120, 140), .3), 1.5)
        _haeuser(p, 300, 1600, 830, 40, 100, (16, 14, 16), 61, .6, turm=((800, 230, 46),))
        p.poly([(-MX, 830), (W + MX, 830), (W + MX, H + MY), (-MX, H + MY)], (18, 16, 18))
    return {'sky': sky(NACHT, []), 'land': _p(f), 'stars': stars(320, 17, 700)}


def _bg(fn, name): return K.layers(name, fn)


def bild(L, cam, stars_=True):
    fr = grund(L['sky'], cam, .05)
    if stars_ and 'stars' in L: place(fr, L['stars'], cam, .05)
    place(fr, L['land'], cam, .6)
    return fr


# ===================== Karten =====================
ORTE = {'MESSINA': (38.19, 15.55), 'ISSYK-KUL': (42.45, 77.2), 'CAFFA': (45.03, 35.38), 'CONSTANTINOPLE': (41.01, 28.98),
        'MARSEILLE': (43.3, 5.37), 'GENOA': (44.41, 8.93), 'PISA': (43.72, 10.40), 'FLORENCE': (43.77, 11.25), 'PARIS': (48.86, 2.35),
        'WEYMOUTH': (50.61, -2.45), 'LONDON': (51.5, -0.12), 'RAGUSA': (42.65, 18.09), 'VENICE': (45.44, 12.33), 'SARAI': (48.6, 45.6)}
ISSYK = [[(42.75, 76.2), (42.8, 77.5), (42.6, 78.4), (42.25, 78.3), (42.15, 77.2), (42.4, 76.3)]]
ARABISCH = [[(25.4, 56.4), (25.3, 57.5), (25.2, 61.5), (24.8, 66.6), (23.6, 68.3), (20.0, 72.8), (10, 76), (10, 50), (20.0, 58.0), (22.6, 59.8), (24.5, 57.0)]]
ARAL = [[(46.6, 59.0), (46.8, 61.4), (45.4, 61.8), (44.0, 61.0), (43.8, 59.0), (45.2, 58.4)]]
BALKASCH = [[(46.9, 74.0), (46.6, 76.5), (46.2, 79.0), (45.9, 78.6), (46.3, 76.2), (46.6, 74.2)]]
MONGOLEN = [[(56.0, 28.0), (60.0, 52.0), (56.0, 75.0), (52.0, 100.0), (50.0, 125.0), (40.0, 125.0), (25.0, 110.0), (26.0, 70.0), (30.0, 60.0),
             (30.0, 48.0), (36.0, 40.0), (41.0, 41.0), (44.5, 37.0), (45.5, 31.0), (48.0, 26.0)]]
SEIDENSTRASSE = [(34.3, 108.9), (36.1, 103.8), (39.7, 98.5), (40.1, 94.7), (42.9, 89.2), (43.8, 87.6), (43.5, 80.8), (42.6, 78.0), (42.85, 74.6),
                 (42.3, 69.6), (41.3, 64.4), (41.55, 60.63), (44.5, 55.0), (47.1, 51.9), (48.6, 45.6), (47.2, 39.4), (45.6, 36.4), (45.03, 35.38)]
SEEWEG = [(45.03, 35.38), (44.0, 33.0), (42.0, 29.6), (41.15, 29.08), (41.0, 28.98), (40.75, 28.2), (40.35, 26.6), (40.05, 26.15), (39.0, 25.6),
          (37.4, 24.6), (36.3, 23.0), (36.1, 21.6), (36.9, 18.0), (38.0, 15.7), (38.19, 15.6)]
NACH_MARSEILLE = [(38.19, 15.6), (38.6, 14.2), (40.6, 11.0), (42.5, 8.0), (43.2, 5.4)]
V_WELT = Ansicht(45.0, 48.0, 27)
V_ASIEN = Ansicht(42.8, 75.5, 120)
V_SCHWARZ = Ansicht(44.5, 32.0, 90)
V_SUED = Ansicht(41.0, 24.0, 58)
V_EUROPA = Ansicht(44.0, 8.5, 50)
V_EUROPA_N = Ansicht(49.5, 9.0, 36)
V_ADRIA = Ansicht(42.6, 16.0, 150)


def ort(name, a, seite='r', col=OCKER, puls=None, lab=None):
    return (name if lab is None else lab, ORTE[name], a, seite, col, puls)


def seen():
    return [(ARABISCH, MEERC, 1.6, None, 0), (ARAL, (40, 52, 66), 1.6, None, 0), (BALKASCH, (40, 52, 66), 1.6, None, 0),
            (ISSYK, (40, 52, 66), 1.6, None, 0)]


def pfeil_ende(fr, v, pts, k, col, a=1.0, gr=20):
    q = teil([v.xy(*p) for p in pts], k)
    if len(q) < 2 or a <= 0: return
    (x0, y0), (x1, y1) = q[-2], q[-1]
    if math.dist((x0, y0), (x1, y1)) < 1e-3 and len(q) > 2: x0, y0 = q[-3]
    an = math.atan2(y1 - y0, x1 - x0)
    dy = Dyn(); dy.poly([(x1 + gr * math.cos(an), y1 + gr * math.sin(an)), (x1 + gr * .8 * math.cos(an + 2.3), y1 + gr * .8 * math.sin(an + 2.3)),
                         (x1 + gr * .8 * math.cos(an - 2.3), y1 + gr * .8 * math.sin(an - 2.3))], col, int(255 * a)); dy.draw(fr)


def welle(fr, v, quellen, t, a=1.0):
    """Ausbreitung: weiche rote Flecken um erreichte Orte; quellen = [(lat, lon, t_start, radius_px)]."""
    if a <= 0: return
    m = Image.new('L', (W // 4, H // 4), 0); d = ImageDraw.Draw(m)
    for lat, lon, ts, rmax in quellen:
        if t < ts: continue
        r = rmax * ease((t - ts) / 1.6) / 4; x, y = v.xy(lat, lon); x /= 4; y /= 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    land = M.landmaske(v, 1).resize((W, H))
    m = Image.fromarray((np.asarray(m, np.float32) * np.asarray(land, np.float32) / 255 * .45 * a).astype(np.uint8))
    lay = Image.new('RGBA', (W, H), PEST + (0,)); lay.putalpha(m); fr.alpha_composite(lay)


# ===================== Szenen =====================
def s_hook(t, lt, D):
    """Satz 0-2: Oktober 1347, Hafen von Messina; 12 Galeeren vom Schwarzen Meer, Seeleute krank oder tot; in 4 Jahren stirbt etwa 1 von 3 Menschen in Europa."""
    L = _bg(L_hafen, 'hafen')
    cam = kamera(lt, D, 1.12, 1.02, (60, 20), (-20, 0))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(6):
        (x, y), z = cam.scr(.75, -200 + k * 150 + 70 * (t - T(0)), 770 + (k % 2) * 14)
        schiff(dy, x, y, .55 * z * (1 + (k % 3) * .08), t + k, 1, (16, 14, 16))
    (x, y), z = cam.scr(.9, 300 + 50 * (t - T(0)), 850); schiff(dy, x, y, 1.3 * z, t, 1, SIL, segel=(60, 50, 44))
    dy.draw(fr)
    NEBEL.draw(fr, t, .7, flick=False)
    etikett(fr, t, T(0) - .1, wort('12', 1) - .35, 'MESSINA, SICILY', 'OCTOBER 1347')
    headline(fr, t, wort('12', 1) - .2, E(1) + .2, (('12 SHIPS ', OCKER), ('FROM THE BLACK SEA', CREME)), size=76, cy=170, sp=6)
    unterzeile(fr, t, wort('sick', 1) - .3, E(1) + .2, 'MANY SAILORS SICK OR DEAD', cy=255, col=CREME)
    a = fade(t, T(2) - .25, 1e9)
    if a > 0:
        dunkel_ueber(fr, a, 175)
        g = ease((t - wort('die', 2) + .2) / .8)
        dy = Dyn()
        for k in range(3):
            al = a * (1 - .8 * g) if k == 2 else a
            mensch(dy, 760 + k * 200, 760, 2.8, 'steh', 0, 1, mix(CREME, (0, 0, 0), .12), int(255 * al), ('kittel', 'frau', 'mantel')[k])
        dy.draw(fr)
        headline(fr, t, T(2) - .1, 1e9, (('ABOUT ', CREME), ('1 IN 3', OCKER), (' WILL DIE', CREME)), size=84, cy=170, sp=8)
        unterzeile(fr, t, T(2) + .2, 1e9, 'IN EUROPE  ·  WITHIN 4 YEARS', cy=255, col=CREME)
    return fr


def s_frage(t, lt, D):
    """Satz 3-6: Das Seltsame: Überlebende haben es danach oft besser. Hauptfrage: Wie kam die Krankheit nach Europa, warum änderte sie so viel? 9 Jahre zurück, weit im Osten."""
    L = _bg(L_feld, 'feld')
    cam = kamera(lt, D, 1.0, 1.07, (0, 0), (0, -20))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(1.0, 760, 900); mensch(dy, x, y, 2.6 * z, 'steh', 0, 1, SIL, rim=KANTE)
    (x, y), z = cam.scr(1.0, 900, 905); mensch(dy, x, y, 2.4 * z, 'steh', 0, -1, SIL, kleid='frau', rim=KANTE)
    dy.draw(fr)
    GLIMMER.draw(fr, t, .6)
    headline(fr, t, T(3) - .1, E(3) + .2, 'THE STRANGE PART', size=90, cy=170, sp=10)
    headline(fr, t, T(4) - .1, E(4) + .3, (('LIFE GETS ', CREME), ('BETTER', OCKER), ('?', CREME)), size=96, cy=170, sp=10)
    unterzeile(fr, t, T(4) + .2, E(4) + .3, 'FOR MANY OF THE SURVIVORS', cy=255, col=CREME)
    dunkel_ueber(fr, ease((t - T(5) + .2) / .8), 170)
    headline(fr, t, T(5) - .1, 1e9 if t < T(6) - .2 else E(5) + .3, (('HOW DID IT REACH EUROPE', CREME), ('?', OCKER)), size=72, cy=420, sp=6)
    headline(fr, t, wort('why', 5) - .2, 1e9 if t < T(6) - .2 else E(5) + .3, (('WHY DID IT CHANGE SO MUCH', CREME), ('?', OCKER)), size=72, cy=540, sp=6)
    headline(fr, t, T(6) - .1, 1e9, (('9 YEARS ', OCKER), ('EARLIER', CREME)), size=100, cy=470, sp=12)
    unterzeile(fr, t, wort('valley', 6) - .3, 1e9, 'A VALLEY FAR AWAY IN THE EAST', cy=570, col=CREME)
    return fr


def s_issyk(t, lt, D):
    """Satz 7: Kapitel 1, 1338/39 am Issyk-Kul (Kirgistan): eine kleine christliche Gemeinde begräbt ungewöhnlich viele Tote."""
    k = ease3((t - T(7) - .4) / 3.2)
    v = ansicht_zw(V_WELT, V_ASIEN, k)
    a = fade(t, wort('Issyk-Kul', 7) - .4, 1e9)
    pk = [ort('ISSYK-KUL', a, 'u', OCKER, t, 'LAKE ISSYK-KUL')]
    tx = [('KYRGYZSTAN', (41.3, 74.5), fade(t, wort('Kyrgyzstan', 7) - .3, 1e9), CREME, 30), ('TIAN SHAN', (41.6, 79.6), a * k, (170, 160, 150), 24)]
    fr = M.karte(v, seen(), (), pk, texte=tx)
    kapitelkarte(fr, t, T(7) - .9, T(7) + 1.3, 1, 'THE SOURCE')
    headline(fr, t, T(7) + 1.4, 1e9, '1338 – 1339', size=100, cy=170, sp=12)
    unterzeile(fr, t, wort('Christian', 7) - .3, 1e9, 'A SMALL CHRISTIAN COMMUNITY  ·  MANY DEAD', cy=255, col=CREME)
    return fr


def s_grab(t, lt, D):
    """Satz 8-9: Auf Grabsteinen steht: gestorben an einer Seuche. Begann hier der Schwarze Tod?"""
    L = _bg(L_friedhof, 'friedhof')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (30, 20))
    fr = bild(L, cam)
    dy = Dyn()
    for k, (u, v_, s) in enumerate(((420, 880, 1.6), (700, 860, 1.3), (1000, 900, 2.0), (1300, 866, 1.4), (1560, 890, 1.7))):
        (x, y), z = cam.scr(.9, u, v_); grabstein(dy, x, y, s * z, (74, 72, 72) if k != 2 else (96, 92, 88))
    dy.draw(fr)
    NEBEL.draw(fr, t, 1.0, flick=False)
    headline(fr, t, T(8) - .1, E(8) + .3, (('"DIED OF A ', CREME), ('PESTILENCE', OCKER), ('"', CREME)), size=80, cy=170, sp=8)
    unterzeile(fr, t, T(8) + .4, E(8) + .3, 'WRITTEN ON GRAVESTONES  ·  IN SYRIAC', cy=255, col=CREME)
    headline(fr, t, T(9) - .1, 1e9, (('THE START OF THE BLACK DEATH', CREME), ('?', OCKER)), size=70, cy=170, sp=6)
    return fr


def s_dna(t, lt, D):
    """Satz 10-12: 2022 testen Forscher Zähne auf alte DNA; Erreger Yersinia pestis; Vorfahr der Pest, die später Millionen tötet."""
    fr = _dunkel((20, 26, 34))
    dy = Dyn()
    if t < T(11) - .2:
        zahn(dy, 700, 560, 3.0, (220, 212, 196)); helix(dy, 1220, 360, 780, 190, t)
        dy.draw(fr)
        label(fr, 'TEETH', 700, 830, 1, OCKER, 32); label(fr, 'VERY OLD DNA', 1220, 830, 1, OCKER, 32)
    else:
        k = ease((t - T(11) + .2) / .8)
        dy.circ((960, 560), 250, (34, 30, 32), int(240 * k))
        dy.line([(960 + 256 * math.cos(q), 560 + 256 * math.sin(q)) for q in np.linspace(0, 6.3, 80)], OCKER, 5, int(255 * k))
        bakterien(dy, 960, 560, 190, t, a=int(255 * k)); dy.draw(fr)
        label(fr, 'BACTERIUM  ·  ENLARGED, SIMPLIFIED', 960, 860, k, (170, 160, 140), 24)
    headline(fr, t, T(10) - .1, E(10) + .3, '2022', size=110, cy=170, sp=14)
    unterzeile(fr, t, wort('teeth', 10) - .3, E(10) + .3, 'SCIENTISTS TEST THE TEETH OF THE DEAD', cy=255, col=CREME)
    headline(fr, t, T(11) - .1, E(11) + .3, 'YERSINIA PESTIS', size=96, cy=170, sp=10, col=OCKER)
    unterzeile(fr, t, T(11) + .3, E(11) + .3, 'THE GERM THAT CAUSES PLAGUE', cy=255, col=CREME)
    headline(fr, t, T(12) - .1, 1e9, 'THE ANCESTOR', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(12) + .3, 1e9, 'OF THE PLAGUE THAT LATER KILLED MILLIONS IN EUROPE', cy=255, col=CREME)
    return fr


def s_tianshan(t, lt, D):
    """Satz 13: Der Erreger lebt noch heute in wilden Murmeltieren im Tian Shan."""
    L = _bg(L_berge, 'berge')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-40, -10))
    fr = bild(L, cam)
    dy = Dyn()
    for k, (u, s) in enumerate(((620, 2.6), (800, 2.1), (1380, 2.8))):
        (x, y), z = cam.scr(1.0, u, 900 + k * 6); murmeltier(dy, x, y, s * z, SIL, ph=t * 2 + k)
    dy.draw(fr)
    headline(fr, t, T(13) - .1, 1e9, 'TIAN SHAN', size=110, cy=170, sp=14)
    unterzeile(fr, t, wort('marmots', 13) - .4, 1e9, 'THE GERM STILL LIVES IN WILD MARMOTS', cy=255, col=CREME)
    return fr


def s_distanz(t, lt, D):
    """Satz 14-15: Messina ist über 5000 km entfernt. Wie überquert ein Erreger einen halben Kontinent?"""
    v = ansicht_zw(V_ASIEN, V_WELT, ease3((t - T(14) + .3) / 1.8))
    k = ease((t - wort('Messina', 14)) / 1.8)
    pk = [ort('ISSYK-KUL', 1, 'u', OCKER, None, 'ISSYK-KUL'), ort('MESSINA', fade(t, wort('Messina', 14) - .2, 1e9), 'u', CREME, t, 'MESSINA')]
    fr = M.karte(v, seen(), [([ORTE['ISSYK-KUL'], (46.0, 46.0), ORTE['MESSINA']], CREME, 3, k, .8, False)], pk)
    zaehler(fr, t, wort('5', 14) - .2, 1e9, 5000, 0, 1.4, '{:,.0f}', size=100, cy=170, suffix=' KM+')
    unterzeile(fr, t, T(14) + .2, E(14) + .3, 'STRAIGHT LINE  ·  ROUGHLY', cy=255, col=CREME)
    unterzeile(fr, t, T(15) - .1, 1e9, 'HOW DID A GERM CROSS HALF A CONTINENT?', cy=255, col=OCKER, size=36)
    return fr


def s_mongolen(t, lt, D):
    """Satz 16-17: Kapitel 2, die Antwort ist Handel. Mongolische Herrscher von China bis zum Schwarzen Meer."""
    v = Ansicht(44.0, 62.0, 22)
    a = fade(t, T(17) - .2, 1e9)
    k = ease((t - T(16)) / 3.0)
    tx = [('MONGOL RULERS', (47.5, 72.0), a, (230, 150, 130), 32), ('CHINA', (35.5, 102.0), a, CREME, 26), ('BLACK SEA', (43.3, 34.5), a, (150, 170, 190), 20)]
    fr = M.karte(v, seen() + [(MONGOLEN, PEST, a, None, .6)], [(SEIDENSTRASSE, OCKER, 5, k, .9, True)], [ort('CAFFA', fade(t, T(16), 1e9) * k, 'l', CREME, None, '')], texte=tx)
    kapitelkarte(fr, t, T(16) - .9, T(16) + 1.3, 2, 'THE ROAD WEST')
    headline(fr, t, T(16) + 1.4, E(16) + .3, 'TRADE', size=110, cy=170, sp=16, col=OCKER)
    headline(fr, t, T(17) - .1, 1e9, 'THE 1300s', size=100, cy=170, sp=12)
    unterzeile(fr, t, wort('China', 17) - .3, 1e9, 'FROM CHINA TO THE BLACK SEA', cy=255, col=CREME)
    return fr


def s_karawane(t, lt, D):
    """Satz 18: Händler mit Seide und Gewürzen auf der Seidenstraße; mit den Waren reisen Ratten, Flöhe und kranke Menschen."""
    L = _bg(L_wueste, 'wueste')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (60, 0))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(6):
        (x, y), z = cam.scr(.8, -100 + k * 230 + 40 * lt, 900); kamel(dy, x, y, 1.3 * z, t * 4 + k * .9, 1, SIL)
        if k % 2: mensch(dy, x + 120 * z, y, 1.2 * z, 'geh', t * 4 + k, 1, SIL, kleid='mantel')
    a = fade(t, wort('rats', 18) - .3, 1e9)
    if a > 0:
        for k in range(3): (x, y), z = cam.scr(.8, 300 + k * 330 + 90 * (t - T(18)), 940); ratte(dy, x, y, .9 * z, t * 10 + k, 1, (14, 12, 14), int(255 * a))
    dy.draw(fr)
    STAUB.draw(fr, t, 1.0, flick=False)
    headline(fr, t, T(18) - .1, wort('rats', 18) - .1, 'THE SILK ROAD', size=100, cy=170, sp=12)
    unterzeile(fr, t, wort('silk', 18) - .3, wort('rats', 18) - .1, 'SILK AND SPICES', cy=255, col=CREME)
    headline(fr, t, wort('rats', 18) - .1, 1e9, (('RATS  ·  FLEAS  ·  ', OCKER), ('SICK PEOPLE', CREME)), size=76, cy=170, sp=6)
    unterzeile(fr, t, wort('rats', 18) + .4, 1e9, 'TRAVELLED WITH THE GOODS', cy=255, col=CREME)
    return fr


def s_caffa(t, lt, D):
    """Satz 19: 1346 erreicht die Pest das mongolische Heer vor Caffa (Krim), einer Handelsstadt der Genuesen."""
    k = ease3((t - T(19)) / 2.6)
    v = ansicht_zw(V_WELT, V_SCHWARZ, k)
    a = fade(t, wort('Caffa', 19) - .3, 1e9)
    pk = [ort('CAFFA', a, 'r', OCKER, t, 'CAFFA')]
    tx = [('CRIMEA', (45.9, 33.2), a, CREME, 24), ('BLACK SEA', (43.2, 33.5), fade(t, T(19), 1e9), (150, 170, 190), 26)]
    fr = M.karte(v, seen() + [(MONGOLEN, PEST, .5 * (1 - k * .4), None, .4)], [(SEIDENSTRASSE, OCKER, 5, 1, .8 - .45 * k, True)], pk, texte=tx)
    headline(fr, t, T(19) - .1, 1e9, '1346', size=110, cy=170, sp=14)
    unterzeile(fr, t, wort('besieging', 19) - .3, 1e9, 'THE MONGOL ARMY BESIEGES CAFFA  ·  A TOWN OF GENOA', cy=255, col=CREME)
    return fr


def s_mussis(t, lt, D):
    """Satz 20-21: Gabriele de Mussis erzählt: Leichen über die Mauern geworfen, die Genuesen fliehen per Schiff (nur Mauer und Wurfmaschine, keine Leichen gezeigt)."""
    fr = _dunkel((36, 26, 16))
    if t < T(21) - .2:
        schreiber(fr, t, 640)
        dy = Dyn(); pergament(dy, 1000, 330, 560, 520); dy.draw(fr)
        put(fr, sprite((('HISTORIA DE MORBO', TINTE),), K.SERIF, 34, 3, shadow=False), 385, 1, cx=1280)
        put(fr, sprite((('PIACENZA  ·  AROUND 1348', mix(TINTE, PAPIER, .3)),), K.SANS, 20, 3, shadow=False), 428, 1, cx=1280)
        headline(fr, t, T(20) - .1, 1e9, 'GABRIELE DE MUSSIS', size=84, cy=170, sp=8)
        unterzeile(fr, t, T(20) + .4, 1e9, 'AN ITALIAN WRITER  ·  A FAMOUS STORY', cy=255, col=CREME)
        return fr
    L = _bg(L_hafen, 'hafen')
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (20, 0))
    fr = bild(L, cam)
    dy = Dyn()
    dy.poly([(-10, 860), (1150, 860), (1150, 1090), (-10, 1090)], (26, 22, 22))
    dy.poly([(-10, 860), (-10, 520), (60, 500), (60, 470), (110, 470), (110, 500), (520, 500), (520, 470), (570, 470), (570, 500), (640, 520), (640, 860)], (22, 20, 22))
    k = (t * .5) % 1; arm = -1.1 + 1.4 * ease(min(1, k / .3))   # Wurfmaschine (Trebuchet) vor der Mauer
    dy.poly([(860, 860), (1000, 860), (930, 690)], SIL); px, py = 930, 700
    dy.line([(px - 140 * math.cos(arm), py + 140 * math.sin(arm)), (px + 90 * math.cos(arm), py - 90 * math.sin(arm))], SIL, 10)
    for i in range(3): schiff(dy, 1300 + i * 200 + 80 * (t - T(21)), 800 + i * 8, .7, t + i, 1, (16, 14, 16))
    dy.draw(fr)
    headline(fr, t, T(21) - .1, 1e9, 'HIS STORY', size=96, cy=170, sp=12)
    unterzeile(fr, t, T(21) + .2, wort('Genoese', 21) - .3, 'PLAGUE VICTIMS THROWN OVER THE WALLS', cy=255, col=CREME)
    unterzeile(fr, t, wort('Genoese', 21) - .3, 1e9, 'THE GENOESE FLEE HOME BY SHIP', cy=255, col=CREME)
    return fr


def s_zweifel(t, lt, D):
    """Satz 22-24: Klingt nach der perfekten Antwort. Aber Historiker zweifeln: De Mussis war wohl nie selbst in Caffa."""
    fr = _dunkel((30, 24, 18))
    dy = Dyn(); pergament(dy, 660, 330, 600, 520); dy.draw(fr)
    put(fr, sprite((('DE MUSSIS', TINTE),), K.SERIF, 48, 3, shadow=False), 392, 1, cx=960)
    headline(fr, t, T(22) - .1, E(22) + .2, (('THE PERFECT ANSWER', CREME), ('?', OCKER)), size=90, cy=170, sp=10)
    headline(fr, t, T(23) - .1, 1e9, 'HISTORIANS DOUBT IT', size=90, cy=170, sp=10)
    stempel(fr, t, T(24) - .1, 1e9, 'NEVER IN CAFFA?', cy=600, size=74)
    unterzeile(fr, t, T(24) + .4, 1e9, 'HE PROBABLY STAYED AT HOME IN ITALY', cy=255, col=CREME)
    return fr


def s_schiff(t, lt, D):
    """Satz 25: Viele Forscher: die Pest reiste einfach mit normalen Handelsschiffen, mit Ratten und Flöhen an Bord."""
    L = _bg(L_meer, 'meer')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (-50, 0))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(.9, 700 + 30 * lt, 800); kogge(dy, x, y, 2.4 * z, t, 1, SIL, segel=(64, 54, 46))
    (x2, y2), z2 = cam.scr(.6, 1500 + 20 * lt, 740); kogge(dy, x2, y2, .9 * z2, t + 2, 1, (20, 18, 20))
    a = fade(t, wort('rats', 25) - .3, 1e9)
    if a > 0:
        for k in range(2): ratte(dy, x - 120 + k * 100 + 20 * math.sin(t + k), y - 100 + math.sin(t * 1.1 + x * .013) * 7, 1.1, t * 8 + k, 1 - 2 * k, (40, 34, 34), int(255 * a))
    dy.draw(fr)
    headline(fr, t, T(25) - .1, 1e9, 'NORMAL TRADING SHIPS', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('rats', 25) - .3, 1e9, 'WITH RATS AND FLEAS ON BOARD', cy=255, col=CREME)
    return fr


def s_seeweg(t, lt, D):
    """Satz 26-28: Sommer 1347 Konstantinopel, im Oktober Messina; die Leute jagen die Schiffe aus dem Hafen. Zu spät, die Krankheit wird schneller als je zuvor."""
    v = ansicht_zw(V_SCHWARZ, V_SUED, ease3((t - T(26)) / 2.4))
    k = ease((t - T(26) - .2) / 3.6)
    k2 = ease((t - T(27) - .2) / 2.2)
    pk = [ort('CAFFA', 1, 'r', CREME, None, 'CAFFA'), ort('CONSTANTINOPLE', fade(t, wort('Constantinople', 26) - .3, 1e9), 'o', CREME, None, 'CONSTANTINOPLE'),
          ort('MESSINA', fade(t, wort('Messina', 26) - .3, 1e9), 'l', OCKER, t, 'MESSINA')]
    fr = M.karte(v, [], [(SEEWEG, OCKER, 5, k, 1, True), (NACH_MARSEILLE, PEST, 5, k2 * .35, fade(t, T(27), 1e9), True)], pk)
    pfeil_ende(fr, v, SEEWEG, k, OCKER)
    headline(fr, t, T(26) - .1, E(26) + .3, 'SUMMER 1347', size=100, cy=170, sp=12)
    unterzeile(fr, t, wort('October', 26) - .3, E(26) + .3, 'OCTOBER: MESSINA', cy=255, col=CREME)
    headline(fr, t, T(27) - .1, E(27) + .3, 'CHASED OUT OF THE HARBOUR', size=76, cy=170, sp=6)
    headline(fr, t, T(28) - .1, 1e9, (('TOO ', CREME), ('LATE', OCKER)), size=110, cy=170, sp=14)
    return fr


AUSBREITUNG = [  # (Ort-Schlüssel, Satz, Wort, Beschriftung, Seite)
    ('MESSINA', None, None, 'MESSINA  ·  OCT 1347', 'u'),
    ('MARSEILLE', 29, 'Marseille', 'MARSEILLE  ·  NOV 1347', 'l'),
    ('GENOA', 30, 'Genoa', 'GENOA, PISA  ·  JAN 1348', 'o'),
    ('PISA', 30, 'Pisa', '', 'l'),
    ('FLORENCE', 31, 'Florence', 'FLORENCE  ·  MAR 1348', 'r'),
    ('PARIS', 35, 'Paris', 'PARIS  ·  SUMMER 1348', 'r'),
    ('WEYMOUTH', 35, 'England', 'SOUTH ENGLAND  ·  1348', 'l'),
    ('LONDON', 36, 'London', 'LONDON', 'r'),
]


def _ausbreitung(t, v, nur_bis=None, nord=False):
    pk, qu = [], []
    for key, si, tok, lab, seite in AUSBREITUNG:
        ts = T(0) - 10 if si is None else wort(tok, si) - .3
        if nur_bis is not None and si is not None and si > nur_bis: continue
        if nord and si is None: continue
        if nord and si < 35: lab = ''
        a = fade(t, ts, 1e9)
        pk.append(ort(key, a, seite, OCKER if t - ts < 2.0 else CREME, t if t - ts < 2.0 else None, lab)); qu.append((*ORTE[key], ts, 160))
    return pk, qu


def s_ausbreitung(t, lt, D):
    """Satz 29-31: Kapitel 3, November 1347 Marseille; Januar 1348 Genua und Pisa; März Florenz."""
    v = ansicht_zw(V_SUED, V_EUROPA, ease3((t - T(29) + .9) / 2.0))
    pk, qu = _ausbreitung(t, v, nur_bis=31)
    fr = M.karte(v, [], [], [])
    welle(fr, v, qu, t)
    fr = _punkte(fr, v, pk)
    kapitelkarte(fr, t, T(29) - .9, T(29) + 1.1, 3, 'THE SPREAD')
    headline(fr, t, T(29) + 1.2, E(29) + .2, 'NOVEMBER 1347', size=96, cy=170, sp=12)
    headline(fr, t, T(30) - .1, E(30) + .2, 'JANUARY 1348', size=96, cy=170, sp=12)
    headline(fr, t, T(31) - .1, 1e9, 'MARCH 1348', size=96, cy=170, sp=12)
    return fr


def _punkte(fr, v, pk):
    """Ortspunkte auf eine fertige Karte setzen (ohne neue Karte)."""
    for name, ll, al, seite, col, puls in pk:
        if al <= 0: continue
        x, y = v.xy(*ll); dy = Dyn()
        if puls is not None and puls >= 0:
            k = (puls % 1.6) / 1.6; dy.circ((x, y), 10 + 26 * k, col, int(120 * (1 - k) * al))
        dy.circ((x, y), 11, (14, 12, 12), int(255 * al)); dy.circ((x, y), 7.5, col, int(255 * al)); dy.draw(fr)
        if not name: continue
        spr = sprite(((name, CREME),), K.SANS, 26, 4)
        if seite == 'r': put(fr, spr, y, al, cx=x + 24, links=True)
        elif seite == 'l': put(fr, spr, y, al, cx=x - 24 - (spr.width - 80), links=True)
        elif seite == 'o': put(fr, spr, y - 38, al, cx=x)
        else: put(fr, spr, y + 40, al, cx=x)
    return fr


def s_florenz(t, lt, D):
    """Satz 32-34: Boccaccio beschreibt schmerzhafte Schwellungen (Beulen, buboes): Beulenpest. Florenz verliert vielleicht mehr als die Hälfte."""
    L = _bg(L_florenz, 'florenz')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -30))
    fr = bild(L, cam)
    a = fade(t, T(32) - .3, E(33) + .2)
    if a > 0:
        dunkel_ueber(fr, a, 215)
        schreiber(fr, t, 860, a)
        etikett(fr, t, T(32) - .2, wort('buboes', 32) - .45, 'GIOVANNI BOCCACCIO', 'THE DECAMERON  ·  FLORENCE')
    headline(fr, t, wort('buboes', 32) - .3, E(32) + .3, 'BUBOES', size=110, cy=170, sp=16, col=OCKER)
    unterzeile(fr, t, wort('buboes', 32) - .1, E(32) + .3, 'PAINFUL SWELLINGS  ·  BOCCACCIO, DECAMERON', cy=255, col=CREME)
    headline(fr, t, T(33) - .1, E(33) + .3, 'BUBONIC PLAGUE', size=100, cy=170, sp=12)
    b = fade(t, T(34) - .2, 1e9)
    if b > 0:
        dy = Dyn()
        for k in range(10):
            g = ease((t - T(34) - .3 - k * .08) / .8) if k >= 4 else 0
            mensch(dy, 600 + k * 80, 940, 1.6, 'steh', 0, 1, mix(CREME, (0, 0, 0), .15), int(255 * b * (1 - .8 * g)), ('kittel', 'frau')[k % 2])
        dy.draw(fr)
        headline(fr, t, T(34) - .1, 1e9, (('MORE THAN ', CREME), ('HALF', OCKER), ('?', CREME)), size=96, cy=170, sp=10)
        unterzeile(fr, t, T(34) + .3, 1e9, "FLORENCE'S PEOPLE  ·  IN A FEW MONTHS  ·  ESTIMATE", cy=255, col=CREME)
    return fr


def s_norden(t, lt, D):
    """Satz 35-36: Sommer 1348 Paris und Südküste Englands; Ende 1349 London, deutsche Länder, Norwegen."""
    v = ansicht_zw(V_EUROPA, V_EUROPA_N, ease3((t - T(35)) / 2.6))
    pk, qu = _ausbreitung(t, v, nord=True)
    extra = []
    for lab, ll, tok in (('GERMAN LANDS', (51.5, 12.0), 'German'), ('NORWAY', (60.8, 9.0), 'Norway')):
        ts = wort(tok, 36) - .3; extra.append((lab, ll, fade(t, ts, 1e9))); qu.append((*ll, ts, 230))
    fr = M.karte(v, [], [], [])
    welle(fr, v, qu, t)
    for lab, ll, al in extra:
        x, y = v.xy(*ll); label(fr, lab, x, y, al, CREME, 26)
    fr = _punkte(fr, v, pk)
    etikett(fr, t, T(35) - .1, E(35) + .2, 'SUMMER 1348', 'PARIS AND SOUTH ENGLAND')
    etikett(fr, t, T(36) - .1, 1e9, 'END OF 1349', 'LONDON, GERMAN LANDS, NORWAY')
    return fr


def s_ratten(t, lt, D):
    """Satz 37-39: Wie konnte sich eine Krankheit so schnell ausbreiten? Lange schien die Antwort einfach: Hausratten; ihre Flöhe tragen den Erreger."""
    L = _bg(L_hafen, 'hafen')
    cam = kamera(lt, D, 1.15, 1.25, (200, 60), (260, 80))
    fr = bild(L, cam)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([400, 640, 1520, 1000], fill=(240, 160, 80, 90)); fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    dy = Dyn()
    dy.poly([(-10, 880), (W + 10, 872), (W + 10, H), (-10, H)], (30, 24, 22))   # Kai
    dy.line([(-10, 880), (W + 10, 872)], mix((30, 24, 22), KANTE, .4), 3)
    for x in (360, 1500):   # Fässer
        dy.poly([(x - 50, 880), (x + 50, 880), (x + 60, 820), (x + 50, 760), (x - 50, 760), (x - 60, 820)], (18, 14, 14))
        dy.line([(x - 58, 800), (x + 58, 800)], mix((18, 14, 14), KANTE, .5), 3)
    dy.line([(1560, 860), (1900, 700)], (18, 14, 14), 6)   # Festmacherleine
    a = fade(t, wort('rats', 38) - .3, 1e9)
    for k in range(4):
        x = (500 + k * 300 + 120 * (t - T(37))) % (W + 200) - 100
        ratte(dy, x, 874, 3.2, t * 10 + k, 1, SIL, int(255 * a))
    dy.draw(fr)
    headline(fr, t, T(37) - .1, E(37) + .3, (('WHY SO FAST', CREME), ('?', OCKER)), size=100, cy=170, sp=12)
    headline(fr, t, T(38) - .1, 1e9, (('BLACK RATS', OCKER), ('?', CREME)), size=110, cy=170, sp=14)
    unterzeile(fr, t, T(39) - .1, 1e9, 'ON EVERY SHIP  ·  THEIR FLEAS CAN CARRY THE GERM', cy=255, col=CREME)
    return fr


def s_oslo(t, lt, D):
    """Satz 40-43: 2018 vergleichen Forscher aus Oslo Sterberegister aus 9 Städten; Modelle: Menschenflöhe und Kleiderläuse passen besser als Ratten. Umstritten. 1348 wusste niemand davon."""
    fr = _dunkel((24, 24, 32))
    a = fade(t, T(40) - .2, 1e9)
    dy = Dyn()
    for i in range(9):   # 9 Städte als kleine Kurven
        x0 = 300 + i * 150; base = 760
        al = a * fade(t, T(40) + .2 + i * .08, 1e9)
        dy.line([(x0, base), (x0 + 110, base)], (90, 86, 84), 2, int(200 * al))
        pts = [(x0 + u, base - 120 * math.exp(-((u - 50) / 22) ** 2)) for u in range(0, 111, 5)]
        dy.line(pts, CREME, 3, int(230 * al))
        if t > T(41):
            g = ease((t - T(41) - i * .05) / .8)
            rat = [(x0 + u, base - 90 * math.exp(-((u - 40) / 36) ** 2)) for u in range(0, 111, 5)]
            hum = [(x0 + u, base - 115 * math.exp(-((u - 50) / 24) ** 2)) for u in range(0, 111, 5)]
            dy.line(rat, (160, 160, 176), 3, int(220 * g * al)); dy.line(hum, OCKER, 4, int(240 * g * al))
    dy.draw(fr)
    if t > T(41):
        g = fade(t, T(41), 1e9)
        label(fr, 'DEATHS IN EACH CITY', 520, 830, g, CREME, 22); label(fr, 'MODEL: RATS', 960, 830, g, (170, 170, 186), 22); label(fr, 'MODEL: HUMAN FLEAS AND LICE', 1400, 830, g, OCKER, 22)
    else:
        label(fr, '9 EUROPEAN CITIES  ·  DEATH RECORDS', 960, 820, a, CREME, 26)
    headline(fr, t, T(40) - .1, E(40) + .3, '2018', size=110, cy=170, sp=14)
    unterzeile(fr, t, wort('Oslo', 40) - .3, E(40) + .3, 'SCIENTISTS IN OSLO', cy=255, col=CREME)
    headline(fr, t, T(41) - .1, E(41) + .3, 'HUMAN FLEAS AND BODY LICE', size=76, cy=170, sp=6, col=OCKER)
    unterzeile(fr, t, T(41) + .3, E(41) + .3, 'FROM PERSON TO PERSON  ·  A BETTER FIT THAN RATS', cy=255, col=CREME)
    headline(fr, t, T(42) - .1, E(42) + .3, 'STILL DEBATED', size=100, cy=170, sp=12)
    b = fade(t, T(43) - .2, 1e9)
    if b > 0:
        dunkel_ueber(fr, b, 200)
        headline(fr, t, T(43) - .1, 1e9, (('IN 1348: ', OCKER), ('NO IDEA', CREME)), size=100, cy=170, sp=12)
    return fr


def s_himmel(t, lt, D):
    """Satz 44-46: Kapitel 4, was glaubten sie? Oktober 1348: Ärzte der Universität Paris schreiben für den König; sie beschuldigen den Himmel: Saturn, Jupiter, Mars 1345."""
    L = _bg(L_nacht, 'nacht')
    cam = kamera(lt, D, 1.0, 1.06, (0, 30), (0, -10))
    fr = bild(L, cam)
    dy = Dyn()
    pl = [('Saturn', 'SATURN', (760, 420), 26, (210, 190, 140)), ('Jupiter', 'JUPITER', (960, 380), 32, (230, 210, 180)), ('Mars', 'MARS', (1160, 430), 20, (210, 110, 80))]
    labs = []
    for tok, lab, (x, y), r, col in pl:
        al = fade(t, wort(tok, 46) - .3, 1e9) if t > T(46) - .5 else .0
        if al <= 0: continue
        dy.circ((x, y), r * 2.4, col, int(40 * al)); dy.circ((x, y), r, col, int(255 * al)); labs.append((lab, x, y + r + 40, al))
    dy.draw(fr)
    for lab, x, y, al in labs: label(fr, lab, x, y, al, CREME, 26)
    if t > wort('1345', 46) - .3:
        dy = Dyn(); a = fade(t, wort('1345', 46) - .3, 1e9)
        dy.line([(760, 420), (960, 380), (1160, 430)], OCKER, 2, int(180 * a)); dy.draw(fr)
    kapitelkarte(fr, t, T(44) - .9, T(44) + 1.3, 4, 'WHAT THEY BELIEVED')
    headline(fr, t, T(44) + 1.4, E(44) + .3, (('WHAT WAS KILLING THEM', CREME), ('?', OCKER)), size=80, cy=170, sp=8)
    headline(fr, t, T(45) - .1, E(45) + .3, 'OCTOBER 1348', size=100, cy=170, sp=12)
    unterzeile(fr, t, wort('doctors', 45) - .3, E(45) + .3, 'DOCTORS OF THE UNIVERSITY OF PARIS  ·  A REPORT FOR THE KING', cy=255, col=CREME, size=30)
    headline(fr, t, T(46) - .1, 1e9, 'THEY BLAMED THE SKY', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('1345', 46) - .3, 1e9, 'A MEETING OF 3 PLANETS IN 1345', cy=255, col=CREME)
    return fr


def s_luft(t, lt, D):
    """Satz 47-48: Das habe die Luft vergiftet; also trugen die Leute duftende Kräuter und machten Feuer, um die Luft zu reinigen."""
    L = _bg(L_gasse, 'gasse')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (30, -10))
    fr = bild(L, cam)
    RAUCH.draw(fr, t, .8 + .4 * fade(t, wort('fires', 48) - .3, 1e9), flick=False)
    dy = Dyn()
    if t > T(48) - .3:
        for x in (700, 1240):
            (sx, sy), z = cam.scr(.8, x, 900)
            for q in range(5):
                fl = 46 + 22 * math.sin(t * 8 + q * 1.7 + x)
                dy.poly([(sx - 40 + q * 18, sy), (sx - 30 + q * 18, sy - fl * z), (sx - 20 + q * 18, sy)], (240, 150, 60), 230)
    (x, y), z = cam.scr(1.0, 900 + 60 * lt, 905); hc = mensch(dy, x, y, 2.5 * z, 'geh', t * 4, 1, SIL, kleid='mantel', rim=KANTE)
    if t > wort('herbs', 48) - .3:
        dy.circ((hc[0] + 40 * z, hc[1] + 90 * z), 16 * z, (80, 110, 60))
    dy.draw(fr)
    FUNKEN.draw(fr, t, fade(t, wort('fires', 48) - .3, 1e9))
    headline(fr, t, T(47) - .1, E(47) + .3, (('POISONED ', CREME), ('AIR', OCKER)), size=100, cy=170, sp=12)
    unterzeile(fr, t, T(47) + .3, E(47) + .3, 'CALLED "MIASMA" BY DOCTORS', cy=255, col=CREME)
    headline(fr, t, T(48) - .1, 1e9, 'HERBS AND FIRES', size=100, cy=170, sp=12)
    unterzeile(fr, t, wort('clean', 48) - .4, 1e9, 'TO CLEAN THE AIR', cy=255, col=CREME)
    return fr


def s_busse(t, lt, D):
    """Satz 49-50: Andere glaubten an eine Strafe Gottes; Geißler zogen umher und geißelten sich öffentlich (nur Prozession gezeigt)."""
    L = _bg(L_gasse, 'gasse')
    cam = kamera(lt, D, 1.06, 1.0, (40, 0), (-40, 0))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(9):
        (x, y), z = cam.scr(.9, -100 + k * 150 + 60 * lt, 920 + (k % 2) * 10)
        hc = mensch(dy, x, y, 1.8 * z, 'geh', t * 3 + k, 1, SIL, kleid='kutte')
        if k % 4 == 0:
            dy.line([(hc[0] + 18 * z, hc[1] - 10 * z), (hc[0] + 18 * z, hc[1] - 130 * z)], SIL, 4 * z)
            dy.line([(hc[0] + 4 * z, hc[1] - 104 * z), (hc[0] + 32 * z, hc[1] - 104 * z)], SIL, 4 * z)
    dy.draw(fr)
    RAUCH.draw(fr, t, .4, flick=False)
    headline(fr, t, T(49) - .1, E(49) + .3, (("GOD'S PUNISHMENT", CREME), ('?', OCKER)), size=90, cy=170, sp=10)
    headline(fr, t, T(50) - .1, 1e9, 'FLAGELLANTS', size=110, cy=170, sp=14, col=OCKER)
    unterzeile(fr, t, T(50) + .3, 1e9, 'THEY WHIPPED THEMSELVES IN PUBLIC TO ASK FOR FORGIVENESS', cy=255, col=CREME, size=30)
    return fr


def s_schuld(t, lt, D):
    """Satz 51-54: Man suchte Schuldige: Jüdische Gemeinden wurden fälschlich der Brunnenvergiftung beschuldigt. Papst Clemens VI.: eine Lüge, Juden starben auch. Trotzdem wurden Juden getötet, Gemeinden zerstört (Gedenken mit Kerzen, keine Gewalt gezeigt)."""
    if t < T(53) - .2:
        L = _bg(L_nacht, 'nacht')
        cam = kamera(lt, D, 1.0, 1.05, (0, 0), (0, -10))
        fr = bild(L, cam)
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([660, 560, 1260, 960], fill=(120, 110, 130, 70)); fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
        dy = Dyn()   # Brunnen: runder Steinkranz, Pfosten, Dach, Eimer
        dy.poly([(850, 900), (1070, 900), (1070, 790), (850, 790)], (58, 54, 54))
        for i in range(3): dy.line([(850, 812 + i * 30), (1070, 812 + i * 30)], (44, 40, 40), 3)
        dy.line([(850, 790), (1070, 790)], (84, 78, 76), 8)
        dy.line([(872, 790), (872, 640)], (36, 30, 28), 12); dy.line([(1048, 790), (1048, 640)], (36, 30, 28), 12)
        dy.poly([(830, 650), (1090, 650), (960, 580)], (36, 30, 28))
        dy.line([(872, 680), (1048, 680)], (36, 30, 28), 6); dy.line([(960, 680), (960, 740)], (90, 84, 80), 2)
        dy.poly([(944, 740), (976, 740), (972, 766), (948, 766)], (70, 60, 52)); dy.draw(fr)
        headline(fr, t, T(51) - .1, E(51) + .3, 'LOOKING FOR SOMEONE TO BLAME', size=64, cy=170, sp=5)
        headline(fr, t, T(52) - .1, 1e9, 'A FALSE ACCUSATION', size=90, cy=170, sp=10)
        unterzeile(fr, t, T(52) + .3, 1e9, 'JEWISH COMMUNITIES WERE BLAMED FOR POISONING WELLS', cy=255, col=CREME, size=30)
        return fr
    fr = _dunkel((34, 26, 16))
    if t < T(54) - .2:
        dy = Dyn(); pergament(dy, 660, 330, 600, 540)
        dy.circ((960, 790), 36, ROT); dy.draw(fr)
        put(fr, sprite((('POPE CLEMENT VI', TINTE),), K.SERIF, 44, 3, shadow=False), 385, 1, cx=960)
        put(fr, sprite((('AVIGNON  ·  1348', mix(TINTE, PAPIER, .3)),), K.SANS, 22, 3, shadow=False), 428, 1, cx=960)
        c = fade(t, wort('lie', 53) - .3, 1e9)
        put(fr, sprite((('"A LIE"', ROT),), K.SERIF, 70, 3, shadow=False), 580, c, cx=960)
        put(fr, sprite((('JEWS DIED OF THE PLAGUE TOO', TINTE),), K.SANS, 26, 3, shadow=False), 670, fade(t, wort('Jews', 53) - .3, 1e9), cx=960)
        headline(fr, t, T(53) - .1, 1e9, 'THE POPE SAID: A LIE', size=90, cy=170, sp=10)
        return fr
    dy = Dyn()
    for k in range(7): kerze(dy, 660 + k * 100, 820 + (k % 2) * 16, 1.4, t, seed=k)
    dy.draw(fr)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([560, 600, 1360, 920], fill=(240, 160, 70, 60)); fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
    headline(fr, t, T(54) - .1, 1e9, 'WHOLE COMMUNITIES DESTROYED', size=64, cy=170, sp=5)
    unterzeile(fr, t, T(54) + .4, 1e9, 'MANY JEWISH PEOPLE WERE MURDERED  ·  1348 – 1351', cy=255, col=CREME)
    return fr


def s_nichts(t, lt, D):
    """Satz 55-56: Nichts davon konnte die Krankheit stoppen. Gab es etwas, das wirklich half?"""
    L = _bg(L_gasse, 'gasse')
    cam = kamera(lt, D, 1.1, 1.0, (0, -20), (0, 0))
    fr = bild(L, cam)
    dunkel_ueber(fr, 1, 120)
    NEBEL.draw(fr, t, 1.2, flick=False)
    headline(fr, t, T(55) - .1, E(55) + .3, 'NOTHING STOPPED IT', size=96, cy=170, sp=10)
    headline(fr, t, T(56) - .1, 1e9, (('ANYTHING THAT WORKED', CREME), ('?', OCKER)), size=84, cy=170, sp=8)
    return fr


def s_adria(t, lt, D):
    """Satz 57: Kapitel 5, eine Antwort kam aus Ragusa (heute Dubrovnik) an der Adria."""
    k = ease3((t - T(57) - .3) / 3.0)
    v = ansicht_zw(V_EUROPA, V_ADRIA, k)
    a = fade(t, wort('Ragusa', 57) - .3, 1e9)
    pk = [ort('RAGUSA', a, 'r', OCKER, t, 'RAGUSA (DUBROVNIK)')]
    tx = [('ADRIATIC SEA', (42.9, 15.2), fade(t, wort('Adriatic', 57) - .3, 1e9), (150, 170, 190), 24)]
    fr = M.karte(v, [], [], pk, texte=tx)
    kapitelkarte(fr, t, T(57) - .9, T(57) + 1.3, 5, 'QUARANTINE')
    headline(fr, t, max(T(57) + 1.4, wort('Ragusa', 57) - .3), 1e9, 'RAGUSA', size=110, cy=170, sp=14)
    unterzeile(fr, t, wort('Dubrovnik', 57) - .3, 1e9, 'TODAY: DUBROVNIK, CROATIA', cy=255, col=CREME)
    return fr


def s_ragusa(t, lt, D):
    """Satz 58-59: Juli 1377 neues Gesetz: Schiffe und Reisende aus Pestgebieten warten 30 Tage auf einer Insel vor der Stadt."""
    L = _bg(L_ragusa, 'ragusa')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (80, -10))
    fr = bild(L, cam)
    dy = Dyn()
    k = ease((t - T(59)) / 3.0)
    (x, y), z = cam.scr(.6, 1900 - 300 * k, 812); kogge(dy, x, y, 1.1 * z, t, -1, SIL)
    dy.draw(fr)
    etikett(fr, t, T(58) - .1, wort('law', 58) - .45, 'RAGUSA', 'JULY 1377')
    headline(fr, t, wort('law', 58) - .3, E(58) + .3, 'A NEW LAW', size=100, cy=170, sp=12)
    zaehler(fr, t, wort('30', 59) - .2, 1e9, 30, 0, 1.2, '{:,.0f}', size=110, cy=170, suffix=' DAYS', col=OCKER)
    unterzeile(fr, t, wort('island', 59) - .3, 1e9, 'WAITING ON A NEARBY ISLAND', cy=255, col=CREME)
    return fr


def s_quaranta(t, lt, D):
    """Satz 60-61: Später 40 Tage; italienisch quaranta, daher das Wort Quarantäne."""
    fr = _dunkel((30, 24, 18))
    dy = Dyn()
    n = 40; a = fade(t, T(60) - .2, 1e9) * (1 - fade(t, T(61) - .3, 1e9, .5))
    filled = 30 + int(10 * ease((t - T(60) - .2) / 1.6))
    for i in range(n):
        r, c = divmod(i, 10); x = 600 + c * 80; y = 420 + r * 80
        col = OCKER if i >= 30 else CREME
        dy.poly([(x, y), (x + 60, y), (x + 60, y + 60), (x, y + 60)], col if i < filled else (50, 46, 44), int(220 * a))
    dy.draw(fr)
    headline(fr, t, T(60) - .1, E(60) + .3, (('LATER: ', CREME), ('40 DAYS', OCKER)), size=100, cy=170, sp=12)
    b = fade(t, T(61) - .2, 1e9)
    if b > 0:
        dunkel_ueber(fr, b, 210)
        headline(fr, t, wort('quaranta', 61) - .3, 1e9, (('QUARANTA', OCKER),), size=110, cy=420, sp=14)
        unterzeile(fr, t, wort('quaranta', 61) - .1, 1e9, 'ITALIAN FOR 40', cy=520, col=CREME)
        headline(fr, t, wort('quarantine', 61) - .3, 1e9, 'QUARANTINE', size=110, cy=680, sp=14)
        dy = Dyn(); al = fade(t, wort('quarantine', 61) - .3, 1e9); dy.line([(960, 560), (960, 600)], OCKER, 4, int(255 * al)); dy.poly([(946, 598), (974, 598), (960, 616)], OCKER, int(255 * al)); dy.draw(fr)
    return fr


def s_abstand(t, lt, D):
    """Satz 62-64: Sie kannten keine Keime, aber sie merkten: die Krankheit kam mit Menschen und Waren. Zurück zum seltsamsten Teil."""
    L = _bg(L_ragusa, 'ragusa')
    cam = kamera(lt, D, 1.05, 1.0, (60, 0), (0, 0))
    fr = bild(L, cam)
    dy = Dyn(); (x, y), z = cam.scr(.6, 1500, 812); kogge(dy, x, y, 1.0 * z, t, -1, SIL)
    if t > T(63) - .2:
        for k in range(3): mensch(dy, x - 60 * z + k * 50 * z, y - 30 * z, .8 * z, 'steh', 0, -1, (20, 18, 20), kleid='mantel')
    dy.draw(fr)
    headline(fr, t, T(62) - .1, E(62) + .3, 'NO IDEA ABOUT GERMS', size=90, cy=170, sp=10)
    headline(fr, t, T(63) - .1, E(63) + .3, 'BUT THEY NOTICED', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(63) + .4, E(63) + .3, 'THE DISEASE CAME WITH PEOPLE AND GOODS', cy=255, col=CREME)
    b = fade(t, T(64) - .2, 1e9)
    if b > 0:
        dunkel_ueber(fr, b, 190)
        headline(fr, t, T(64) - .1, 1e9, 'THE STRANGEST PART', size=96, cy=170, sp=12, col=OCKER)
    return fr


def s_bauer(t, lt, D):
    """Satz 65-66: Kapitel 6, warum ging es Überlebenden besser? Stell dir vor, du bist 1350 ein Bauer in England."""
    L = _bg(L_dorf, 'dorf')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-50, -10))
    fr = bild(L, cam)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 1100, 905); mensch(dy, x, y, 2.8 * z, 'steh', 0, -1, SIL, rim=KANTE)
    dy.line([(x - 40 * z, y - 2), (x - 30 * z, y - 150 * z)], SIL, 5 * z); dy.draw(fr)
    kapitelkarte(fr, t, T(65) - .9, T(65) + 1.3, 6, 'THE SURVIVORS')
    headline(fr, t, T(65) + 1.4, E(65) + .3, (('WHY BETTER', CREME), ('?', OCKER)), size=100, cy=170, sp=12)
    etikett(fr, t, T(66) - .1, 1e9, 'ENGLAND, 1350', 'YOU ARE A PEASANT')
    return fr


def s_arbeit(t, lt, D):
    """Satz 67-70: Vorher viele Menschen, wenig Land, Arbeit billig. Jetzt fast die Hälfte weg; Felder müssen gepflügt werden; also mehr Lohn fordern oder zu einem besseren Herrn gehen."""
    L = _bg(L_dorf, 'dorf')
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (30, 0))
    fr = bild(L, cam)
    dy = Dyn()
    if t < T(69) - .2:
        g = ease((t - T(68) - .2) / 1.0)
        for k in range(14):
            weg = k % 2 == 1 and k != 13
            al = 1 - .85 * g if weg else 1
            (x, y), z = cam.scr(1.0, 280 + k * 105, 895 + (k % 3) * 8); mensch(dy, x, y, 1.7 * z, 'steh', 0, 1 - 2 * (k % 2), SIL, int(255 * al), ('kittel', 'frau')[k % 2])
    else:
        for i, u in enumerate((560, 1240)):   # zwei Bauern mit Hacke auf dem weiten Feld
            (x, y), z = cam.scr(1.0, u, 900); mensch(dy, x, y, 2.4 * z, 'hau', t * 3.2 + i * 2, 1 - 2 * i, SIL)
        if t > T(70) - .2:
            for i in range(3):
                kk = ease((t - T(70) - i * .25) / .6); muenze(dy, 820 + i * 140, 600 - 40 * kk, 52, int(255 * kk))
    dy.draw(fr)
    headline(fr, t, T(67) - .1, E(67) + .3, 'BEFORE: CHEAP WORKERS', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(67) + .3, E(67) + .3, 'MANY PEOPLE  ·  NOT ENOUGH LAND', cy=255, col=CREME)
    headline(fr, t, T(68) - .1, E(68) + .3, (('NOW: ALMOST ', CREME), ('HALF', OCKER), (' GONE', CREME)), size=84, cy=170, sp=8)
    unterzeile(fr, t, T(68) + .3, E(68) + .3, 'IN MANY VILLAGES', cy=255, col=CREME)
    headline(fr, t, T(69) - .1, E(69) + .3, 'FAR FEWER HANDS', size=96, cy=170, sp=10)
    headline(fr, t, T(70) - .1, 1e9, (('ASK FOR ', CREME), ('MORE MONEY', OCKER)), size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('move', 70) - .3, 1e9, 'OR MOVE TO A LORD WHO PAYS BETTER', cy=255, col=CREME)
    return fr


def s_gesetz(t, lt, D):
    """Satz 71-74: 1351 Statute of Labourers: Löhne wie 1346. Hat es gewirkt? Ein paar Jahre gebremst, dann brachen Herren selbst das Gesetz, auf Dauer stiegen die Löhne (schematische Linie)."""
    fr = _dunkel((32, 26, 18))
    if t < T(72) - .2:
        dy = Dyn(); pergament(dy, 660, 330, 600, 540); dy.draw(fr)
        put(fr, sprite((('STATUTE OF LABOURERS', TINTE),), K.SERIF, 30, 2, shadow=False), 385, 1, cx=960)
        put(fr, sprite((('ENGLISH PARLIAMENT  ·  1351', mix(TINTE, PAPIER, .3)),), K.SANS, 22, 3, shadow=False), 428, 1, cx=960)
        c = fade(t, wort('wages', 71) - .3, 1e9)
        put(fr, sprite((('WAGES AS IN 1346', ROT),), K.SERIF, 50, 3, shadow=False), 600, c, cx=960)
        headline(fr, t, T(71) - .1, 1e9, '1351', size=110, cy=170, sp=14)
        unterzeile(fr, t, T(71) + .4, 1e9, 'A LAW TO KEEP WAGES DOWN', cy=255, col=CREME)
        return fr
    # schematische Lohnlinie
    dy = Dyn(); x0, x1, yb = 420, 1500, 800
    dy.line([(x0, yb), (x1, yb)], (110, 104, 98), 3); dy.line([(x0, yb), (x0, 400)], (110, 104, 98), 3)
    lvl = 680
    dy.line([(x0 + i, lvl) for i in range(0, x1 - x0, 24)][::1], ROT, 2, 200)
    k = ease((t - T(73) + .2) / (E(74) - T(73) + .4))
    pts = []
    for u in np.linspace(0, 1, 60):
        if u > k: break
        y = lvl - (0 if u < .3 else 230 * ((u - .3) / .7) ** 1.3)
        pts.append((x0 + u * (x1 - x0), y))
    if len(pts) > 1: dy.line(pts, OCKER, 6)
    dy.draw(fr)
    label(fr, 'WAGE LIMIT (1346 LEVEL)', 1300, lvl + 34, fade(t, T(72), 1e9), (200, 120, 100), 22)
    label(fr, 'REAL WAGES  ·  SCHEMATIC', 600, 850, fade(t, T(73) - .2, 1e9), CREME, 22)
    headline(fr, t, T(72) - .1, E(72) + .3, (('DID IT WORK', CREME), ('?', OCKER)), size=100, cy=170, sp=12)
    headline(fr, t, T(73) - .1, E(73) + .3, 'FOR A FEW YEARS', size=96, cy=170, sp=10)
    headline(fr, t, T(74) - .1, 1e9, (('IN THE LONG RUN: ', CREME), ('WAGES ROSE', OCKER)), size=76, cy=170, sp=6)
    unterzeile(fr, t, T(74) + .3, 1e9, 'MANY LORDS BROKE THEIR OWN LAW', cy=255, col=CREME)
    return fr


def s_aufstand(t, lt, D):
    """Satz 75-77: Ärger über solche Regeln: Bauernaufstand 1381, Tausende ziehen nach London. Der Aufstand scheitert, doch in den nächsten 100 Jahren stirbt die Leibeigenschaft in England langsam aus."""
    L = _bg(L_london, 'london')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (40, -10))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(16):
        (x, y), z = cam.scr(.9, -300 + k * 85 + 55 * lt, 900 + (k % 3) * 12)
        hc = mensch(dy, x, y, 1.5 * z, 'geh', t * 4 + k, 1, SIL)
        if k % 5 == 0:
            dy.line([(hc[0] + 10, hc[1] + 10), (hc[0] + 14, hc[1] - 110 * z)], SIL, 3 * z)
            dy.poly([(hc[0] + 14, hc[1] - 110 * z), (hc[0] + 70 * z, hc[1] - 100 * z), (hc[0] + 14, hc[1] - 80 * z)], ROT)
    dy.draw(fr)
    headline(fr, t, T(75) - .1, E(75) + .3, "1381: THE PEASANTS' REVOLT", size=76, cy=170, sp=6)
    unterzeile(fr, t, wort('London', 75) - .4, E(75) + .3, 'THOUSANDS OF REBELS MARCH ON LONDON', cy=255, col=CREME)
    headline(fr, t, T(76) - .1, E(76) + .3, 'THE REVOLT FAILED', size=96, cy=170, sp=10)
    b = fade(t, T(77) - .2, 1e9)
    if b > 0:
        dunkel_ueber(fr, b, 170)
        headline(fr, t, T(77) - .1, 1e9, (('SERFDOM ', OCKER), ('SLOWLY DIED OUT', CREME)), size=84, cy=170, sp=8)
        unterzeile(fr, t, wort('tied', 77) - .4, 1e9, "PEASANTS TIED TO THEIR LORD'S LAND  ·  NEXT 100 YEARS", cy=255, col=CREME, size=30)
    return fr


def s_antwort_karte(t, lt, D):
    """Satz 78-79: Kapitel 7, die Antwort: ab ca. 1338 in Zentralasien, mongolische Handelswege und italienische Schiffe tragen sie nach Westen."""
    v = ansicht_zw(V_WELT, Ansicht(45.0, 40.0, 30), ease3(lt / D))
    k1 = ease((t - wort('trade', 79) + .3) / 2.0); k2 = ease((t - wort('ships', 79) + .3) / 2.0)
    pk = [ort('ISSYK-KUL', fade(t, wort('1338', 79) - .3, 1e9), 'u', OCKER, t, '1338'), ort('CAFFA', k1, 'r', CREME, None, 'CAFFA'),
          ort('MESSINA', k2, 'u', CREME, None, 'MESSINA')]
    fr = M.karte(v, seen(), [(SEIDENSTRASSE[8:], OCKER, 5, k1, 1, True), (SEEWEG, OCKER, 5, k2, 1, True), (NACH_MARSEILLE, PEST, 5, k2, .9, True)], pk)
    kapitelkarte(fr, t, T(78) - .9, T(78) + 1.6, 7, 'THE ANSWER')
    headline(fr, t, T(79) - .1, 1e9, 'TRADE CARRIED IT WEST', size=84, cy=170, sp=8)
    return fr


def s_antwort(t, lt, D):
    """Satz 80-82: Etwa ein Drittel Europas starb, manche sagen die Hälfte oder mehr. Weil so viele starben, war die Arbeit jedes Überlebenden mehr wert: mehr Lohn, besseres Essen, die alte Ordnung bekommt Risse."""
    fr = _dunkel((30, 22, 16))
    dy = Dyn()
    if t < T(81) - .2:
        for k in range(12):
            g = ease((t - T(80) - .3) / 1.0)
            tot = k % 3 == 0 or (k in (1, 7) and t > wort('half', 80) - .2)
            al = 1 - .8 * g if tot else 1
            mensch(dy, 430 + k * 96, 820, 2.2, 'steh', 0, 1, mix(CREME, (0, 0, 0), .15), int(255 * al), ('kittel', 'frau', 'mantel')[k % 3])
        dy.draw(fr)
        headline(fr, t, T(80) - .1, 1e9, (('ABOUT ', CREME), ('1 IN 3', OCKER)), size=100, cy=170, sp=12)
        unterzeile(fr, t, wort('half', 80) - .3, 1e9, 'SOME HISTORIANS SAY HALF OR MORE', cy=255, col=CREME)
        return fr
    if t < T(82) - .2:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); k = ease((t - T(81)) / 1.5)
        ImageDraw.Draw(g).ellipse([960 - 260, 420, 960 + 260, 900], fill=(240, 170, 80, int(120 * k))); fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
        mensch(dy, 960, 860, 3.6, 'steh', 0, 1, SIL, kleid='kittel', rim=KANTE)
        for i in range(3): muenze(dy, 860 + i * 100, 420 - 20 * k, 36, int(255 * fade(t, T(81) + .4 + i * .2, 1e9)))
    items = [('muenze', 'BETTER PAY', wort('pay', 82) - .3), ('brot', 'BETTER FOOD', wort('ate', 82) - .3), ('riss', 'OLD ORDER CRACKS', wort('crack', 82) - .3)]
    for i, (ic, lab, te) in enumerate(items):
        al = fade(t, te, 1e9)
        if al <= 0: continue
        x = 560 + i * 400; up = (1 - ease((t - te) / .5)) * 14
        if ic == 'muenze': muenze(dy, x, 560 + up, 60, int(255 * al))
        elif ic == 'brot': dy.poly([(x - 70, 600 + up), (x - 60, 550 + up), (x - 24, 522 + up), (x + 24, 522 + up), (x + 60, 550 + up), (x + 70, 600 + up)], (190, 150, 96), int(255 * al))
        else:
            dy.poly([(x - 60, 620 + up), (x - 60, 500 + up), (x + 60, 500 + up), (x + 60, 620 + up)], (90, 84, 80), int(255 * al))
            dy.line([(x - 6, 500 + up), (x + 12, 540 + up), (x - 10, 572 + up), (x + 8, 620 + up)], (18, 16, 18), 5, int(255 * al))
        label(fr, lab, x, 690 + up, al, OCKER, 30)
    dy.draw(fr)
    headline(fr, t, T(81) - .1, E(81) + .3, 'EVERY SURVIVOR WAS WORTH MORE', size=62, cy=170, sp=5)
    unterzeile(fr, t, T(81) + .4, E(81) + .3, 'BECAUSE SO MANY HAD DIED', cy=255, col=CREME)
    return fr


def s_yersin(t, lt, D):
    """Satz 83-87: Noch eine Wendung: die Pest verschwand nie ganz. 1894 Hongkong: Alexandre Yersin sieht den Erreger im Mikroskop; daher Yersinia pestis. Heute heilbar mit Antibiotika, wenn früh behandelt."""
    fr = _dunkel((22, 26, 32))
    dy = Dyn()
    if t < T(85) - .2:
        headline(fr, t, T(83) - .1, E(83) + .3, 'ONE MORE TWIST', size=100, cy=170, sp=12, col=OCKER)
        headline(fr, t, T(84) - .1, 1e9, 'IT NEVER FULLY DISAPPEARED', size=80, cy=170, sp=8)
        k = fade(t, T(83) - .1, 1e9)
        dy.circ((960, 590), 230, (34, 30, 32), int(220 * k))
        dy.line([(960 + 236 * math.cos(q), 590 + 236 * math.sin(q)) for q in np.linspace(0, 6.3, 80)], OCKER, 5, int(255 * k))
        bakterien(dy, 960, 590, 170, t, n=12, a=int(220 * fade(t, T(84) - .2, 1e9))); dy.draw(fr)
        return fr
    if t < T(87) - .2:
        # Mikroskop
        dy.poly([(560, 840), (820, 840), (800, 800), (580, 800)], (70, 66, 64))
        dy.line([(690, 800), (690, 600), (760, 520)], (80, 76, 72), 22); dy.line([(740, 520), (800, 420)], (100, 96, 90), 30)
        dy.poly([(600, 700), (740, 700), (740, 690), (600, 690)], (90, 86, 82))
        mensch(dy, 420, 860, 3.4, 'steh', 0, 1, SIL, kleid='mantel', rim=KANTE)
        k = fade(t, wort('microscope', 85) - .6, 1e9)
        dy.circ((1300, 560), 230, (34, 30, 32), int(240 * k))
        dy.line([(1300 + 236 * math.cos(q), 560 + 236 * math.sin(q)) for q in np.linspace(0, 6.3, 80)], OCKER, 5, int(255 * k))
        bakterien(dy, 1300, 560, 170, t, a=int(255 * k)); dy.draw(fr)
        headline(fr, t, T(85) - .1, E(85) + .3, 'HONG KONG, 1894', size=96, cy=170, sp=10)
        unterzeile(fr, t, wort('Alexandre', 85) - .3, E(85) + .3, 'DOCTOR ALEXANDRE YERSIN', cy=255, col=CREME)
        headline(fr, t, T(86) - .1, 1e9, (('YERSIN', OCKER), ('IA PESTIS', CREME)), size=96, cy=170, sp=10)
        unterzeile(fr, t, T(86) + .3, 1e9, 'NAMED AFTER HIM', cy=255, col=CREME)
        return fr
    for k in range(5):   # Kapseln
        x = 640 + k * 160; y = 580 + (k % 2) * 30; ang = .5 if k % 2 else -.4
        c, sn = math.cos(ang), math.sin(ang)
        p0 = (x - 40 * c, y - 40 * sn); p1 = (x + 40 * c, y + 40 * sn)
        dy.line([p0, (x, y)], OCKER, 44, int(255 * fade(t, T(87) - .1 + k * .1, 1e9))); dy.line([(x, y), p1], CREME, 44, int(255 * fade(t, T(87) - .1 + k * .1, 1e9)))
        dy.circ(p0, 22, OCKER, int(255 * fade(t, T(87) - .1 + k * .1, 1e9))); dy.circ(p1, 22, CREME, int(255 * fade(t, T(87) - .1 + k * .1, 1e9)))
    dy.draw(fr)
    headline(fr, t, T(87) - .1, 1e9, 'TODAY: CURABLE', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(87) + .3, 1e9, 'WITH ANTIBIOTICS  ·  IF TREATED EARLY', cy=255, col=CREME)
    return fr


def s_ausblick(t, lt, D):
    """Satz 88-89: Nächstes Video: Fall von Konstantinopel 1453; Abo-Hinweis."""
    fr = _dunkel((26, 20, 24))
    dy = Dyn()
    dy.poly([(300, 860), (300, 640), (1620, 640), (1620, 860)], (20, 18, 20))   # Landmauern
    for x in range(300, 1620, 60): dy.poly([(x, 640), (x, 612), (x + 30, 612), (x + 30, 640)], (20, 18, 20))
    for x in (420, 760, 1160, 1500): dy.poly([(x - 50, 860), (x - 50, 560), (x + 50, 560), (x + 50, 860)], (20, 18, 20))
    dy.circ((960, 520), 110, (22, 20, 22)); dy.poly([(850, 640), (1070, 640), (1070, 520), (850, 520)], (22, 20, 22))
    dy.draw(fr)
    headline(fr, t, T(88) - .2, E(88) + .3, (('NEXT  ', OCKER), ('CONSTANTINOPLE', CREME)), size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('1453', 88) - .4, E(88) + .3, 'THE CITY THAT HAD STOOD FOR 1000 YEARS  ·  1453', cy=255, col=CREME)
    al = fade(t, T(89) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(215 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
K.SZENEN = [
    (0, s_hook, None),
    (st(3, .5), s_frage, ('dunkel', .9)),
    (st(7, 1.0), s_issyk, ('dunkel', 1.0)),
    (st(8), s_grab, ('fade', .7)),
    (st(10), s_dna, ('wipe', .6)),
    (st(13), s_tianshan, ('fade', .7)),
    (st(14), s_distanz, ('fade', .7)),
    (st(16, 1.0), s_mongolen, ('dunkel', 1.0)),
    (st(18), s_karawane, ('wipe', .6)),
    (st(19), s_caffa, ('fade', .7)),
    (st(20), s_mussis, ('iris', .8)),
    (st(22), s_zweifel, ('wipe', .6)),
    (st(25), s_schiff, ('fade', .7)),
    (st(26), s_seeweg, ('fade', .7)),
    (st(29, 1.0), s_ausbreitung, ('dunkel', 1.0)),
    (st(32), s_florenz, ('iris', .8)),
    (st(35), s_norden, ('fade', .7)),
    (st(37), s_ratten, ('wipe', .6)),
    (st(40), s_oslo, ('fade', .7)),
    (st(44, 1.0), s_himmel, ('dunkel', 1.0)),
    (st(47), s_luft, ('fade', .7)),
    (st(49), s_busse, ('wipe', .6)),
    (st(51), s_schuld, ('fade', .7)),
    (st(55), s_nichts, ('fade', .7)),
    (st(57, 1.0), s_adria, ('dunkel', 1.0)),
    (st(58), s_ragusa, ('iris', .8)),
    (st(60), s_quaranta, ('wipe', .6)),
    (st(62), s_abstand, ('fade', .7)),
    (st(65, 1.0), s_bauer, ('dunkel', 1.0)),
    (st(67), s_arbeit, ('fade', .7)),
    (st(71), s_gesetz, ('wipe', .6)),
    (st(75), s_aufstand, ('fade', .7)),
    (st(78, 1.0), s_antwort_karte, ('dunkel', 1.0)),
    (st(80), s_antwort, ('fade', .7)),
    (st(83), s_yersin, ('wipe', .6)),
    (st(88, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('hafen', L_hafen), ('feld', L_feld), ('friedhof', L_friedhof), ('berge', L_berge), ('wueste', L_wueste), ('meer', L_meer),
                 ('florenz', L_florenz), ('gasse', L_gasse), ('ragusa', L_ragusa), ('dorf', L_dorf), ('london', L_london), ('nacht', L_nacht)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
