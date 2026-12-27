"""Video 8: Moses and the Exodus - What Do Historians Know? - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/08_mose/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import bild as K
from kit import karte as KA
from kit.karte import Ansicht, ansicht_zw
from kit.bild import (W, H, MX, MY, P, _p, Dyn, place, grund, kamera, sky, stars, ridge_pts, ridge, figur, palm,
                      Particles, headline, unterzeile, etikett, kapitelkarte, zaehler, stempel,
                      sprite, put, fade, ease, ease3, mix, GLUT, KANTE, FENSTER, SIL, CREME, OCKER, GOLD, ROT, MOND)

HERE = os.path.dirname(os.path.abspath(__file__))
K.init(HERE)
T = lambda i: K.satz(i)[0]
E = lambda i: K.satz(i)[1]
wort = K.wort

# ---------- Farben (innerhalb der Marke) ----------
NACHT = [(0, (8, 9, 13)), (420, (20, 21, 28)), (640, (36, 34, 40)), (720, (48, 42, 44))]
ABEND = [(0, (12, 13, 17)), (420, (33, 31, 34)), (640, (92, 62, 40)), (720, (120, 80, 44))]
MORGEN = [(0, (18, 20, 28)), (380, (56, 54, 62)), (620, (150, 110, 74)), (720, (190, 140, 84))]
HITZE = [(0, (30, 24, 22)), (360, (86, 62, 44)), (600, (176, 118, 64)), (720, (204, 146, 80))]
STURM = [(0, (10, 11, 15)), (380, (28, 30, 36)), (620, (60, 56, 58)), (720, (80, 70, 62))]
PAPIER, TINTE = (196, 182, 152), (52, 42, 34)
WAND, WAND2 = (178, 150, 106), (160, 132, 92)        # Grabwand (Putz)
FARBE_R, FARBE_D = (128, 62, 40), (44, 34, 28)        # Malerei: rotbraun, dunkel
WASSERC, WASSER_H = (28, 36, 48), (64, 78, 94)
SCHILF = (30, 34, 26)
LEHM = (112, 80, 54)
STEIN = (72, 66, 62)


def st(i, vor=.35): return T(i) - vor


def dunkel_ueber(fr, k, a=150):
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(a * k))))


def _dunkel(warm=(30, 20, 12)):
    fr = Image.new('RGBA', (W, H), (18, 16, 18, 255))
    a = np.asarray(fr).astype(np.float32); a[..., :3] += KA._noise()[..., None] * 8
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([360, 160, 1560, 1000], fill=255); g = g.filter(ImageFilter.GaussianBlur(160))
    a[..., :3] += (np.asarray(g, np.float32)[..., None] / 255) * np.array(warm); return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def label(fr, text, x, y, al, col=CREME, size=30):
    put(fr, sprite(((text, col),), K.SANS, size, 4), y, al, cx=x)


def glow(fr, x, y, rx, ry, col, a, blur=60):
    if a <= 0: return
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - rx, y - ry, x + rx, y + ry], fill=col + (int(255 * min(1, a)),))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))


def kopfband(fr, a=110):
    """Dunkles Band oben, damit Überschriften auf Karten und hellen Flächen lesbar bleiben."""
    g = np.zeros((H, W), np.float32); y = np.arange(H)[:, None]
    g[:] = np.clip(1 - (y - 210) / 140, 0, 1) * a
    lay = Image.new('RGBA', (W, H), (8, 8, 10, 0)); lay.putalpha(Image.fromarray(g.astype(np.uint8))); fr.alpha_composite(lay)


def pfeil(fr, p0, p1, col=OCKER, a=1.0, w=8, gr=26):
    if a <= 0: return
    an = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    dy = Dyn(); dy.line([p0, (p1[0] - gr * .6 * math.cos(an), p1[1] - gr * .6 * math.sin(an))], col, w, int(255 * a))
    dy.poly([(p1[0] + gr * .2 * math.cos(an), p1[1] + gr * .2 * math.sin(an)), (p1[0] - gr * math.cos(an - .5), p1[1] - gr * math.sin(an - .5)),
             (p1[0] - gr * math.cos(an + .5), p1[1] - gr * math.sin(an + .5))], col, int(255 * a)); dy.draw(fr)


def karte_rahmen(fr, x0, y0, x1, y1, col, a):
    dy = Dyn(); A = int(255 * a)
    for p0, p1 in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): dy.line([p0, p1], col, 3, A)
    dy.draw(fr)


# ===================== Figuren und Dinge =====================
def mensch(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, kleid='kittel', rim=None, hand=None):
    """kittel (Arbeiter), mantel (langes Gewand), schleier (Frau mit Kopftuch), pharao (Nemes + Gewand), prinzessin, stab (Hirte mit Stab)."""
    kopf = 'nemes' if kleid == 'pharao' else 'rund'
    hc = figur(dy, x, y, s, pose, ph, dirn, col, hand=hand, kilt=kleid == 'kittel', a=a, rim=rim, kopf=kopf)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    if kleid in ('mantel', 'schleier', 'pharao', 'prinzessin', 'stab'):
        dy.poly([F(-10, -80), F(10, -80), F(18, -4), F(-17, -4)], col, a)
    if kleid == 'schleier':
        dy.poly([Hd(-11, -6), Hd(0, -12), Hd(10, -6), Hd(12, 14), Hd(-14, 22)], col, a)
    if kleid == 'prinzessin':
        dy.poly([Hd(-10, -4), Hd(10, -4), Hd(14, 16), Hd(-16, 16)], col, a)        # Perücke
        dy.line([Hd(-9, -9), Hd(9, -9)], GOLD, 2.4 * s, a)
    if kleid == 'pharao':
        dy.poly([Hd(-4, -10), Hd(0, -20), Hd(4, -10)], GOLD, a)
    if kleid == 'stab':
        dy.line([F(18, 0), F(22, -112), F(30, -122), F(36, -114)], col, 3.2 * s, a)
    return hc


def schilf(dy, x, base, h, t, col=SCHILF, a=255, seed=0, n=7, breite=60):
    r = np.random.default_rng(seed)
    for k in range(n):
        xx = x + r.uniform(-breite / 2, breite / 2); hh = h * r.uniform(.6, 1.1); sw = math.sin(t * 1.1 + k + seed) * hh * .05
        dy.line([(xx, base), (xx + sw * .4, base - hh * .5), (xx + sw, base - hh)], col, max(1.5, h / 70), a)
        if k % 3 == 0: dy.poly([(xx + sw - 3, base - hh), (xx + sw + 3, base - hh), (xx + sw + 2, base - hh - h * .12), (xx + sw - 2, base - hh - h * .12)], col, a)


def korb(dy, x, y, s, a=255, col=(122, 92, 54)):
    """Schilfkorb mit Deckel, x = Mitte, y = Unterkante (Wasserlinie)."""
    dy.poly([(x - 46 * s, y - 26 * s), (x + 46 * s, y - 26 * s), (x + 38 * s, y), (x - 38 * s, y)], col, a)
    dy.poly([(x - 44 * s, y - 26 * s), (x - 30 * s, y - 40 * s), (x + 30 * s, y - 40 * s), (x + 44 * s, y - 26 * s)], mix(col, (0, 0, 0), .25), a)
    for k in range(5):
        dy.line([(x - 40 * s + k * 20 * s, y - 24 * s), (x - 34 * s + k * 18 * s, y - 2 * s)], mix(col, (0, 0, 0), .35), 1.6 * s, a)


def esel(dy, x, y, s, ph=0., dirn=1, col=SIL, a=255):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    for lx, off in ((-22, 0), (-14, math.pi), (16, math.pi), (24, 0)):
        sw = math.sin(ph + off) * 5
        dy.line([F(lx, -30), F(lx + sw * .4, -15), F(lx + sw, 0)], col, 4.4 * s, a)
    dy.poly([F(-32, -26), F(-30, -50), F(-10, -56), F(22, -54), F(34, -42), F(30, -24), F(-10, -22)], col, a)
    dy.poly([F(22, -50), F(34, -70), F(44, -72), F(58, -50), F(54, -42), F(44, -48), F(32, -40)], col, a)
    dy.line([F(42, -62), F(40, -80)], col, 3 * s, a); dy.line([F(46, -62), F(48, -80)], col, 3 * s, a)
    dy.line([F(-30, -42), F(-38, -26)], col, 2.4 * s, a)


def ziegelstapel(dy, x, y, s, n=4, col=LEHM, a=255, reihen=3):
    for r_ in range(reihen):
        for k in range(n - r_):
            x0 = x + (k + r_ * .5) * 34 * s; y0 = y - (r_ + 1) * 15 * s
            dy.poly([(x0, y0), (x0 + 31 * s, y0), (x0 + 31 * s, y0 + 13 * s), (x0, y0 + 13 * s)], mix(col, (0, 0, 0), .08 * (r_ % 2)), a)


def stele(dy, cx, base, w, h, col=STEIN, a=255, zeilen=16, rillen=(92, 84, 78)):
    """Stele mit rundem Kopf und eingeritzten Zeilen."""
    r = w / 2
    pts = [(cx - r, base), (cx - r, base - h + r)] + [(cx - r * math.cos(q), base - h + r - r * .5 * math.sin(q)) for q in np.linspace(0, math.pi, 20)] + [(cx + r, base)]
    dy.poly(pts, col, a)
    for i in range(zeilen):
        y = base - h + r * .9 + i * (h - r * 1.2) / zeilen
        dy.line([(cx - r + 28, y), (cx + r - (28 if i % 4 else 110), y)], rillen, 3, a)


def rolle(dy, x0, y0, w, h, a=255, zeilen=10, col=PAPIER, start=.22, spalten=1):
    dy.poly([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], col, a)
    for xx in (x0, x0 + w): dy.poly([(xx - 14, y0 - 10), (xx + 14, y0 - 10), (xx + 14, y0 + h + 10), (xx - 14, y0 + h + 10)], mix(col, (0, 0, 0), .3), a)
    sw = w / spalten
    for c in range(spalten):
        for i in range(zeilen):
            y = y0 + h * start + i * (h * (1 - start - .08)) / zeilen
            dy.line([(x0 + c * sw + 40, y), (x0 + c * sw + (sw - 40 if i % 3 else sw - 110), y)], mix(col, TINTE, .5), 3, a)


def tafel(dy, cx, cy, w, h, a=255, col=(120, 96, 70)):
    """Tontafel mit Keilschrift-Andeutung."""
    dy.poly([(cx - w / 2 + 14, cy - h / 2), (cx + w / 2 - 14, cy - h / 2), (cx + w / 2, cy - h / 2 + 14), (cx + w / 2, cy + h / 2 - 14),
             (cx + w / 2 - 14, cy + h / 2), (cx - w / 2 + 14, cy + h / 2), (cx - w / 2, cy + h / 2 - 14), (cx - w / 2, cy - h / 2 + 14)], col, a)
    r = np.random.default_rng(5)
    for i in range(9):
        y = cy - h / 2 + 30 + i * (h - 50) / 9; x = cx - w / 2 + 26
        while x < cx + w / 2 - 30:
            dy.poly([(x, y), (x + 10, y + 4), (x, y + 8)], mix(col, (0, 0, 0), .45), a); x += r.uniform(14, 26)


def pyramide(dy, cx, base, b, h, col, a=255, licht=None):
    dy.poly([(cx - b / 2, base), (cx, base - h), (cx + b / 2, base)], col, a)
    if licht: dy.poly([(cx, base - h), (cx + b / 2, base), (cx + b * .18, base)], licht, a)


RAUCH = Particles(30, 10, 28, 14, 10, 30, 22, col=(120, 110, 104), blur=10, rise=True)
STAUB = Particles(60, 5, 2.4, 10, 26, 30, 60, col=(210, 170, 120), blur=2)
NEBEL = Particles(30, 11, 60, 4, 10, 20, 18, col=(150, 150, 160), blur=24)
GLIMMER = Particles(50, 13, 1.6, 6, 4, 10, 90, col=(230, 200, 140), blur=1)
GISCHT = Particles(80, 21, 2.0, 8, 160, 20, 80, col=(190, 200, 210), blur=1)
SAND = Particles(70, 23, 1.8, 6, 120, 16, 70, col=(220, 180, 130), blur=1)
HAGEL = Particles(90, 31, 2.2, 520, 30, 2, 120, col=(200, 206, 214), blur=0)


# ===================== Ebenen =====================
def _wasser(p, y0=760, col=WASSERC, hell=WASSER_H, n=90):
    p.rect(-MX, y0, W + MX, H + MY, col)
    r = np.random.default_rng(int(y0) + 3)
    for _ in range(n):
        x = r.uniform(-MX, W + MX); y = r.uniform(y0 + 8, H + MY); w = r.uniform(30, 120) * (y - y0 + 40) / 300
        p.line([(x, y), (x + w, y)], hell, 1.5, int(r.uniform(40, 120)))


def _schilf_statisch(p, x0, x1, base, h, col, seed, dichte=.5):
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        hh = h * r.uniform(.5, 1.1); lean = r.uniform(-.12, .12) * hh
        p.line([(x, base), (x + lean * .5, base - hh * .5), (x + lean, base - hh)], col, r.uniform(1.6, 3.2))
        if r.random() < .3: p.ell(x + lean, base - hh - 8, 3, 10, col)
        x += r.uniform(3, 12) / dichte


def L_nil_nacht():
    def f(p):
        X, Y = ridge_pts(700, 10, 7, 9); ridge(p, X, Y, (26, 26, 32), mix((26, 26, 32), (140, 140, 160), .2), 1.2)
        for k, x in enumerate((180, 420, 1240, 1500, 1760)): palm(p, x, 712, 150 + 30 * (k % 2), (16, 16, 20), seed=k, lean=.15 * (1 if k % 2 else -1))
        p.rect(-MX, 712, W + MX, 742, (20, 20, 24))
        _wasser(p, 742)
        _schilf_statisch(p, -MX, 520, 880, 200, (14, 16, 14), 3, .9)
        _schilf_statisch(p, 1450, W + MX, 900, 220, (14, 16, 14), 4, .9)
        p.poly([(-MX, 900), (380, 880), (700, 930), (W + MX, 960), (W + MX, H + MY), (-MX, H + MY)], (18, 18, 18))
    return {'sky': sky(NACHT, [(1450, 250, 140, 140, MOND, .35)]), 'land': _p(f), 'stars': stars(240, 9, 600)}


def L_nil_tag():
    def f(p):
        X, Y = ridge_pts(690, 14, 17, 9); ridge(p, X, Y, (84, 66, 50), mix((84, 66, 50), KANTE, .25), 1.2)
        for k, x in enumerate((140, 380, 1300, 1560, 1800)): palm(p, x, 708, 160 + 26 * (k % 2), (34, 30, 26), seed=k + 3, lean=.12 * (1 if k % 2 else -1))
        p.rect(-MX, 708, W + MX, 740, (60, 52, 40))
        _wasser(p, 740, (40, 56, 66), (110, 130, 140))
        _schilf_statisch(p, -MX, 420, 870, 210, (40, 46, 30), 13, .9)
        _schilf_statisch(p, 1500, W + MX, 890, 200, (40, 46, 30), 14, .9)
        p.poly([(-MX, 905), (500, 892), (900, 930), (W + MX, 950), (W + MX, H + MY), (-MX, H + MY)], (62, 54, 40))
    return {'sky': sky(MORGEN, [(960, 640, 900, 160, (240, 180, 110), .55)]), 'land': _p(f)}


def L_ziegelei():
    def f(p):
        X, Y = ridge_pts(650, 18, 21, 9); ridge(p, X, Y, (70, 54, 42), mix((70, 54, 42), KANTE, .25), 1.2)
        # halbfertige Stadtmauer in der Ferne
        p.rect(980, 610, 1760, 690, (58, 44, 36))
        for x in range(980, 1760, 40): p.rect(x, 596, x + 22, 610, (58, 44, 36))
        p.rect(1300, 560, 1380, 690, (54, 40, 34)); p.rect(1560, 520, 1600, 690, (40, 34, 30))
        for k in range(4): p.line([(1560 + k * 10, 520), (1520 + k * 30, 690)], (40, 34, 30), 3)   # Gerüst
        p.poly([(-MX, 690), (W + MX, 680), (W + MX, H + MY), (-MX, H + MY)], (96, 70, 48))
        r = np.random.default_rng(8)
        for row in range(6):   # Ziegel trocknen in Reihen
            y = 740 + row * 30; sc = .7 + row * .08
            for k in range(26):
                x = -60 + k * 80 * sc + (row % 2) * 30
                p.rect(x, y, x + 46 * sc, y + 14 * sc, (130, 96, 64), int(200 + r.uniform(0, 55)))
    return {'sky': sky(HITZE, [(1500, 300, 160, 160, (255, 220, 150), .55)]), 'land': _p(f)}


def L_wueste():
    def f(p):
        for k, (base, amp, col) in enumerate(((680, 30, (96, 70, 50)), (760, 20, (120, 86, 58)))):
            X, Y = ridge_pts(base, amp, 60 + k, 7); ridge(p, X, Y, col, mix(col, KANTE, .3), 2)
        p.poly([(-MX, 880), (W + MX, 860), (W + MX, H + MY), (-MX, H + MY)], (84, 60, 42))
    return {'sky': sky(HITZE, [(1500, 640, 320, 120, (255, 200, 130), .7)]), 'land': _p(f)}


def L_pyramide():
    def f(p):
        X, Y = ridge_pts(760, 8, 31, 9); ridge(p, X, Y, (80, 60, 44), mix((80, 60, 44), KANTE, .3), 1.5)
        p.poly([(560, 770), (1060, 330), (1560, 770)], (52, 40, 34)); p.poly([(1060, 330), (1560, 770), (1220, 770)], (78, 58, 42))
        p.poly([(1500, 772), (1700, 600), (1900, 772)], (46, 36, 30)); p.poly([(1700, 600), (1900, 772), (1760, 772)], (66, 50, 38))
        p.poly([(-MX, 770), (W + MX, 766), (W + MX, H + MY), (-MX, H + MY)], (92, 68, 46))
    return {'sky': sky(ABEND, [(1100, 640, 900, 180, GLUT, .55)]), 'land': _p(f)}


def L_wand():
    """Grabwand mit Putz, Farbbändern oben und unten (für Malereien)."""
    def f(p):
        p.rect(-MX, -MY, W + MX, H + MY, WAND)
        r = np.random.default_rng(3)
        for _ in range(500):
            x, y = r.uniform(-MX, W + MX), r.uniform(300, H + MY); rr = r.uniform(4, 30)
            p.ell(x, y, rr, rr * .7, WAND2, int(r.uniform(10, 40)))
        p.rect(-MX, -MY, W + MX, 300, (28, 24, 22))
        for _ in range(120):
            x, y = r.uniform(-MX, W + MX), r.uniform(-MY, 290); rr = r.uniform(6, 30)
            p.ell(x, y, rr, rr * .6, (36, 31, 28), int(r.uniform(30, 90)))
        for y0, col in ((300, (40, 64, 80)), (316, FARBE_R), (870, FARBE_R), (886, (40, 64, 80))):
            p.rect(-MX, y0, W + MX, y0 + 12, col, 210)
        for _ in range(16):   # Risse
            x, y = r.uniform(-MX, W + MX), r.uniform(330, 860)
            p.line([(x, y), (x + r.uniform(-60, 60), y + r.uniform(20, 90)), (x + r.uniform(-90, 90), y + r.uniform(80, 160))], (130, 104, 72), 1.6, 160)
    return {'sky': _p(lambda p: None), 'land': _p(f)}


def L_palast():
    def f(p):
        p.rect(-MX, -MY, W + MX, H + MY, (22, 18, 16))
        for x in (140, 520, 1400, 1780):   # Säulen
            p.rect(x - 56, 120, x + 56, 860, (36, 30, 26)); p.rect(x - 76, 90, x + 76, 130, (40, 34, 30))
            p.poly([(x - 76, 90), (x - 96, 40), (x + 96, 40), (x + 76, 90)], (40, 34, 30))
            for k in range(5): p.line([(x - 40 + k * 20, 140), (x - 40 + k * 20, 850)], (30, 26, 22), 2)
        p.rect(-MX, 860, W + MX, H + MY, (34, 28, 24))
        p.rect(820, 760, 1100, 860, (44, 36, 30))     # Thronpodest
        p.glow(960, 500, 520, 360, (120, 80, 44), 90, 120)
    return {'sky': _p(lambda p: None), 'land': _p(f)}


def L_meer():
    def f(p):
        X, Y = ridge_pts(690, 8, 41, 9); ridge(p, X, Y, (30, 30, 36), mix((30, 30, 36), (150, 150, 170), .2), 1.2)
        _wasser(p, 700, (24, 30, 40), (70, 84, 100), 140)
        _schilf_statisch(p, -MX, 600, 900, 160, (14, 16, 14), 23, .8)
        _schilf_statisch(p, 1380, W + MX, 910, 180, (14, 16, 14), 24, .8)
        p.poly([(-MX, 915), (500, 900), (1000, 930), (W + MX, 925), (W + MX, H + MY), (-MX, H + MY)], (20, 20, 22))
    return {'sky': sky(STURM, [(1300, 660, 900, 140, (150, 120, 90), .4)]), 'land': _p(f), 'stars': stars(90, 19, 400)}


def L_huegel():
    def f(p):
        for k, (base, amp, col) in enumerate(((560, 50, (50, 48, 46)), (650, 40, (60, 56, 48)), (760, 30, (72, 64, 50)))):
            X, Y = ridge_pts(base, amp, 70 + k, 9); ridge(p, X, Y, col, mix(col, KANTE, .25 if k == 0 else .12), 1.4)
        p.poly([(-MX, 860), (W + MX, 850), (W + MX, H + MY), (-MX, H + MY)], (64, 58, 44))
        r = np.random.default_rng(12)
        for _ in range(40):   # Ölbäume
            x = r.uniform(-MX, W + MX); y = r.uniform(790, 900)
            p.line([(x, y), (x, y - 18)], (34, 30, 26), 3); p.ell(x, y - 26, 16, 11, (44, 52, 38))
    return {'sky': sky(MORGEN, [(1400, 600, 900, 200, (240, 180, 110), .5)]), 'land': _p(f)}


def L_stube():
    def f(p):
        p.rect(-MX, -MY, W + MX, H + MY, (20, 16, 14))
        p.rect(-MX, 720, W + MX, H + MY, (30, 24, 20))
        p.rect(1500, 260, 1700, 520, (34, 28, 26)); p.rect(1516, 276, 1684, 504, (12, 14, 20))   # Fenster mit Nacht
        p.line([(1600, 276), (1600, 504)], (34, 28, 26), 6); p.line([(1516, 390), (1684, 390)], (34, 28, 26), 6)
        p.rect(420, 700, 1500, 730, (52, 40, 30)); p.rect(460, 730, 490, 860, (40, 30, 24)); p.rect(1430, 730, 1460, 860, (40, 30, 24))  # Tisch
    return {'sky': _p(lambda p: None), 'land': _p(f), 'stars': stars(30, 5, 200)}


def L_stadt1914():
    def f(p):
        r = np.random.default_rng(14); x = -MX
        while x < W + MX:
            w = r.uniform(110, 200); h = r.uniform(180, 320)
            p.rect(x, 760 - h, x + w, 760, (28, 26, 30))
            for yy in range(int(760 - h + 30), 730, 50):
                for xx in range(int(x + 20), int(x + w - 20), 40):
                    if r.random() < .5: p.rect(xx, yy, xx + 16, yy + 26, FENSTER, 110)
            x += w + r.uniform(4, 16)
        p.rect(-MX, 760, W + MX, H + MY, (40, 36, 34))
        p.rect(-MX, 840, W + MX, 846, (70, 62, 54))
    return {'sky': sky(MORGEN, [(960, 640, 900, 180, (240, 180, 110), .5)]), 'land': _p(f)}


def _bg(fn, name): return K.layers(name, fn)


def bild(L, cam, stars_=True):
    fr = grund(L['sky'], cam, .05)
    if stars_ and 'stars' in L: place(fr, L['stars'], cam, .05)
    place(fr, L['land'], cam, .6)
    return fr


# ===================== Karten =====================
ORTE = {'AVARIS': (30.79, 31.82), 'PI-RAMESSES': (30.80, 31.83), 'THEBES': (25.70, 32.64), 'BENI HASAN': (27.93, 30.88),
        'KADESH BARNEA': (30.65, 34.42), 'JERUSALEM': (31.78, 35.23), 'GIZA': (29.98, 31.13), 'MEMPHIS': (29.85, 31.25)}
TOTES_MEER = [(31.78, 35.50), (31.75, 35.58), (31.45, 35.60), (31.10, 35.48), (31.05, 35.40), (31.30, 35.38), (31.60, 35.45)]
JORDAN = [(33.0, 35.60), (32.75, 35.58), (32.4, 35.56), (32.0, 35.54), (31.78, 35.54)]
SINAI_ROUTE = [(30.75, 31.95), (30.55, 32.35), (30.25, 32.55), (29.9, 32.75), (29.4, 33.2), (28.9, 33.6), (28.55, 33.95), (29.2, 34.2), (29.9, 34.3), (30.65, 34.42)]
V_LAND = Ansicht(30.9, 33.3, 255)          # Delta, Sinai, Kanaan
V_DELTA = Ansicht(30.75, 31.7, 620)
PELUSISCH = [(30.25, 31.22), (30.5, 31.5), (30.78, 31.78), (30.95, 32.1), (31.04, 32.54)]   # alter östlicher Nilarm, schematisch
V_AEGYPTEN = Ansicht(28.4, 32.6, 150)


def ort(name, a, seite='r', col=OCKER, puls=None, lab=None):
    return (name if lab is None else lab, ORTE[name], a, seite, col, puls)


def karte(v, linien=(), punkte=(), texte=(), meer_extra=1.0):
    fr = KA.karte(v, linien, (), hinweis=True)
    dy = Dyn()
    dy.poly([v.xy(*q) for q in TOTES_MEER], KA.MEER, int(255 * meer_extra)); dy.line([v.xy(*q) for q in JORDAN], KA.FLUSS, 3, int(255 * meer_extra))
    dy.draw(fr)
    for txt, ll, al, col, size in texte:
        x, y = v.xy(*ll); label(fr, txt, x, y, al, col, size)
    # Punkte erst nach den Texten, damit nichts überdeckt wird
    fr2 = KA.karte(v, (), punkte, hinweis=False) if False else None
    for name, ll, al, seite, col, puls in punkte:
        if al <= 0: continue
        x, y = v.xy(*ll); d2 = Dyn()
        if puls is not None and puls >= 0:
            k = (puls % 1.6) / 1.6; d2.circ((x, y), 10 + 26 * k, col, int(120 * (1 - k) * al))
        d2.circ((x, y), 11, (14, 12, 12), int(255 * al)); d2.circ((x, y), 7.5, col, int(255 * al)); d2.draw(fr)
        spr = sprite(((name, CREME),), K.SANS, 30, 4)
        if seite == 'r': put(fr, spr, y, al, cx=x + 26, links=True)
        elif seite == 'l': put(fr, spr, y, al, cx=x - 26 - (spr.width - 80), links=True)
        elif seite == 'o': put(fr, spr, y - 40, al, cx=x)
        else: put(fr, spr, y + 42, al, cx=x)
    return fr


def zeitleiste_bc(fr, t, a, marken, x0=260, x1=1660, y=600, von=2700, bis=1100, schritt=100, k=1.0):
    """BC-Zeitleiste (links alt, rechts jünger). marken: [(jahr_bc, text, t_ein, farbe, oben)]."""
    if a <= 0: return None
    X = lambda j: x0 + (von - j) / (von - bis) * (x1 - x0)
    dy = Dyn(); dy.line([(x0, y), (x0 + (x1 - x0) * k, y)], (120, 110, 96), 4, int(255 * a))
    for j in range(von - von % schritt, bis - 1, -schritt):
        if x0 <= X(j) <= x0 + (x1 - x0) * k: dy.line([(X(j), y - 8), (X(j), y + 8)], (120, 110, 96), 2, int(200 * a))
    dy.draw(fr)
    for jahr, text, te, col, oben in marken:
        al = a * fade(t, te, 1e9, .4)
        if al <= 0: continue
        dy = Dyn(); dy.circ((X(jahr), y), 12, col, int(255 * al)); dy.line([(X(jahr), y), (X(jahr), y + (-60 if oben else 60))], col, 3, int(255 * al)); dy.draw(fr)
        label(fr, f'{jahr} BC', X(jahr), y + (-140 if oben else 140), al, col, 40)
        label(fr, text, X(jahr), y + (-96 if oben else 96), al, CREME, 24)
    return X


# ===================== Szenen =====================
def s_hook(t, lt, D):
    """Satz 0-3: Ägypten, laut Bibel; Mutter versteckt ihr Baby 3 Monate; Befehl des Pharao; Korb aus Schilf am Nil."""
    L = _bg(L_nil_nacht, 'nil_nacht')
    cam = kamera(lt, D, 1.12, 1.0, (60, 30), (-20, 0))
    fr = bild(L, cam)
    dy = Dyn()
    k3 = ease((t - T(3) - .3) / 3.0) if t > T(3) else 0
    (x, y), z = cam.scr(.6, 820 + 160 * k3, 905 - 20 * k3)
    mensch(dy, x, y, 2.6 * z, 'geh' if 0 < k3 < 1 else 'steh', t * 3, 1, (10, 10, 12), kleid='schleier', rim=KANTE)
    ka = fade(t, T(3) + .4, 1e9)
    (bx, by), bz = cam.scr(.6, 1110 + 60 * k3, 900 + 10 * k3)
    if ka > 0: korb(dy, bx, by, 1.4 * bz, int(255 * ka))
    schilf(dy, 1260, 960, 260, t, (12, 14, 12), seed=2, n=12, breite=200)
    dy.draw(fr)
    NEBEL.draw(fr, t, .55, flick=False)
    etikett(fr, t, T(0) - .1, E(0) + .4, 'EGYPT', 'ACCORDING TO THE BIBLE')
    headline(fr, t, T(1) + .2, E(1) + .2, (('HIDDEN FOR ', CREME), ('3 MONTHS', OCKER)), size=92, cy=170, sp=8)
    unterzeile(fr, t, wort('Pharaoh', 1) - .2, E(1) + .2, "PHARAOH'S ORDER: NO HEBREW BOY MAY LIVE", cy=255, col=CREME)
    headline(fr, t, T(3) - .1, 1e9, 'A BASKET OF REEDS', size=92, cy=170, sp=8)
    return fr


def s_korb(t, lt, D):
    """Satz 4-6: Das Baby wird Mose; Hauptfrage: Gab es den Exodus, was fanden Archäologen? Wir beginnen bei den Ziegeln."""
    L = _bg(L_nil_nacht, 'nil_nacht')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (120, 30))
    fr = bild(L, cam)
    dy = Dyn()
    (bx, by), bz = cam.scr(.6, 1000 + 18 * lt, 860 + math.sin(t * 1.4) * 3)
    korb(dy, bx, by, 1.5 * bz)
    schilf(dy, 1300, 990, 300, t, (12, 14, 12), seed=5, n=14, breite=260)
    schilf(dy, 520, 1000, 260, t, (12, 14, 12), seed=6, n=10, breite=200)
    dy.draw(fr)
    glow(fr, bx, by - 30, 90, 40, (240, 180, 110), .12, 30)
    headline(fr, t, T(4) - .1, E(4) + .3, 'MOSES', size=120, cy=170, sp=16)
    unterzeile(fr, t, T(4) + .6, E(4) + .3, 'THE MAN WHO LEADS HIS PEOPLE OUT OF SLAVERY', cy=255, col=OCKER)
    dunkel_ueber(fr, ease((t - T(5) + .2) / .8), 170)
    headline(fr, t, T(5) - .1, E(5) + .3, (('DID THE ', CREME), ('EXODUS', OCKER), (' REALLY HAPPEN?', CREME)), size=68, cy=440, sp=6)
    unterzeile(fr, t, wort('archaeologists', 5) - .2, E(5) + .3, 'AND WHAT HAVE ARCHAEOLOGISTS FOUND IN EGYPT?', cy=530, col=CREME, size=36)
    headline(fr, t, T(6) - .1, 1e9, (('START WITH THE ', CREME), ('BRICKS', OCKER)), size=84, cy=470, sp=8)
    return fr


def s_ziegel(t, lt, D):
    """Satz 7-8: Kapitel 1. Pharao macht die Hebräer zu Sklaven, Städte Pitom und Ramses; Ziegel aus Lehm und Stroh, jeden Tag gleich viele."""
    L = _bg(L_ziegelei, 'ziegelei')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (40, -10))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(5):   # Arbeiter: tragen, formen
        (x, y), z = cam.scr(.6, 240 + k * 300, 880 + (k % 2) * 20)
        pose = 'trag' if k % 2 == 0 else 'hau'
        mensch(dy, x, y, 1.9 * z, pose, t * (3 if pose == 'trag' else 2.2) + k, 1 if k % 3 else -1, SIL, kleid='kittel')
        (zx, zy), _ = cam.scr(.6, 300 + k * 300, 885 + (k % 2) * 20); ziegelstapel(dy, zx, zy, 1.2 * z, 3, reihen=2)
    dy.draw(fr)
    STAUB.draw(fr, t, .5)
    kapitelkarte(fr, t, T(7) - .9, T(7) + 1.3, 1, 'BRICKS AND STRAW')
    kopfband(fr, 90)
    headline(fr, t, T(7) + 1.4, E(7) + .3, (('PITHOM', OCKER), (' AND ', CREME), ('RAMESES', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, T(7) + 1.8, E(7) + .3, '2 CITIES BUILT BY HEBREW SLAVES, SAYS EXODUS', cy=255, col=CREME)
    headline(fr, t, T(8) - .1, 1e9, (('MUD', CREME), (' + ', OCKER), ('STRAW', CREME)), size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('every', 8) - .2, 1e9, 'THE SAME NUMBER OF BRICKS EVERY DAY', cy=255, col=OCKER)
    return fr


def s_pyramide(t, lt, D):
    """Satz 9-10: Falsche Fährte: Sklaven bauten die Pyramiden? Große Pyramide um 2560 v. Chr., über 1000 Jahre vor jedem Datum für Mose."""
    if t < T(10) - .1:
        L = _bg(L_pyramide, 'pyramide')
        cam = kamera(lt, T(10) - T(9) + .4, 1.0, 1.06, (0, 0), (30, -10))
        fr = bild(L, cam)
        dy = Dyn()
        for k in range(9):
            (x, y), z = cam.scr(.6, 300 + k * 50 + 10 * lt, 840 + (k % 3) * 6)
            mensch(dy, x, y, 1.1 * z, 'zieh', t * 4 + k * 1.7, 1, SIL, kleid='kittel', hand=(x + 30 * z, y - 40 * z))
        dy.draw(fr)
        kopfband(fr, 70)
        headline(fr, t, T(9) - .1, 1e9, (('BUILT BY ', CREME), ('HEBREW SLAVES', OCKER), ('?', CREME)), size=84, cy=170, sp=8)
        unterzeile(fr, t, T(9) + .5, 1e9, 'A VERY POPULAR IDEA', cy=255, col=CREME)
        return fr
    fr = _dunkel((30, 22, 16))
    X = zeitleiste_bc(fr, t, 1, [(2560, 'GREAT PYRAMID FINISHED', T(10) + .1, OCKER, True),
                                 (1446, 'EARLIEST DATE FOR MOSES', wort('thousand', 10) - .1, CREME, False)],
                      k=ease((t - T(10) + .1) / 1.0), von=2700, bis=1100)
    a = fade(t, wort('thousand', 10) + .3, 1e9)
    if a > 0 and X:
        dy = Dyn(); y = 800
        dy.line([(X(2560), y), (X(2560), y + 30)], OCKER, 3, int(255 * a)); dy.line([(X(1446), y), (X(1446), y + 30)], OCKER, 3, int(255 * a))
        dy.line([(X(2560), y + 30), (X(1446), y + 30)], OCKER, 3, int(255 * a)); dy.draw(fr)
        label(fr, 'MORE THAN 1,000 YEARS', (X(2560) + X(1446)) / 2, y + 80, a, OCKER, 34)
    headline(fr, t, T(10) - .1, 1e9, 'THE TIMES DO NOT MATCH', size=84, cy=170, sp=8)
    return fr


def _wandfigur(dy, x, y, s, pose, ph, dirn, col=FARBE_R, a=255, kleid='kittel'):
    mensch(dy, x, y, s, pose, ph, dirn, col, a, kleid=kleid)


def s_rekhmire(t, lt, D):
    """Satz 11-16: Gab es fremde Ziegelmacher? Ja: Grab des Rechmire (um 1450 v. Chr.), Malerei mit fremden Arbeitern, Aufseher mit Stock.
    Zeigt keine Hebräer, beweist die Bibel nicht; aber die Arbeit gab es. Woher kamen die Fremden?"""
    L = _bg(L_wand, 'wand')
    cam = kamera(lt, D, 1.04, 1.0, (-40, 0), (40, 0))
    fr = bild(L, cam, False)
    dy = Dyn(); A = int(255 * fade(t, T(11) - .4, 1e9, .6))
    base = 820
    # Wasserbecken links
    (px, py), z = cam.scr(.6, 260, base); dy.poly([(px - 110 * z, py - 70 * z), (px + 110 * z, py - 70 * z), (px + 110 * z, py), (px - 110 * z, py)], (52, 88, 110), A)
    figs = [(420, 'trag', 1, 'kittel'), (640, 'hau', 1, 'kittel'), (860, 'hau', -1, 'kittel'), (1080, 'trag', 1, 'kittel'), (1520, 'steh', -1, 'mantel')]
    for k, (u, pose, dirn, kl) in enumerate(figs):
        (x, y), z = cam.scr(.6, u, base)
        col = FARBE_D if kl == 'mantel' else (FARBE_R if k % 2 == 0 else (150, 96, 60))
        mensch(dy, x, y, 3.0 * z, pose, .8 + k * .9 + .15 * math.sin(t * .6 + k), dirn, col, A, kleid=kl)
        if kl == 'mantel':   # Stock des Aufsehers
            dy.line([(x - 30 * z, y - 190 * z), (x - 70 * z, y - 10 * z)], FARBE_D, 4 * z, A)
    for k, u in enumerate((1180, 1290)):
        (x, y), z = cam.scr(.6, u, base); ziegelstapel(dy, x, y, 1.6 * z, 4 - k, col=(110, 74, 50), a=A, reihen=3 - k)
    # Hieroglyphenzeilen (angedeutet)
    r = np.random.default_rng(4)
    for col_ in range(10):
        (x, y), z = cam.scr(.6, 380 + col_ * 110, 360)
        for row in range(4):
            yy = y + row * 34 * z
            if r.random() < .5: dy.circ((x, yy + 10 * z), 8 * z, FARBE_D, int(A * .6))
            else: dy.poly([(x - 10 * z, yy), (x + 10 * z, yy), (x + 4 * z, yy + 22 * z), (x - 4 * z, yy + 22 * z)], FARBE_D, int(A * .6))
    dy.draw(fr)
    headline(fr, t, T(11) - .1, E(11) + .3, (('FOREIGN BRICKMAKERS', CREME), ('?', OCKER)), size=84, cy=170, sp=8)
    headline(fr, t, T(12) - .1, E(12) + .3, (('THERE WERE', OCKER), ('.', CREME)), size=96, cy=170, sp=10)
    etikett(fr, t, T(13) - .1, E(13) + .3, 'TOMB OF REKHMIRE', 'THEBES  ·  AROUND 1450 BC')
    headline(fr, t, T(14) - .1, E(14) + .3, 'NO HEBREWS  ·  NO PROOF', size=84, cy=170, sp=8)
    headline(fr, t, T(15) - .1, E(15) + .3, (('BUT THE WORK ', CREME), ('WAS REAL', OCKER)), size=88, cy=170, sp=8)
    headline(fr, t, T(16) - .1, 1e9, (('WHERE DID THEY ', CREME), ('COME FROM', OCKER), ('?', CREME)), size=76, cy=170, sp=8)
    label(fr, 'PAINTING: SIMPLIFIED REDRAWING', 1680, 930 - 40, .7 * fade(t, T(13), 1e9), (90, 70, 50), 18)
    return fr


def s_kanaan(t, lt, D):
    """Satz 17: Kapitel 2. Wenn in Kanaan der Regen ausblieb, gingen Menschen nach Ägypten, wo der Nil die Felder nährte."""
    v = ansicht_zw(V_LAND, Ansicht(30.85, 33.0, 270), ease3(lt / max(D, 1)))
    k = ease((t - T(17) - 1.4) / 2.2) if t > T(17) + 1.4 else 0
    p0, p1 = v.xy(31.45, 34.95), v.xy(30.85, 32.15)
    fr = karte(v, texte=[('CANAAN', (31.2, 35.15), fade(t, T(17) + .6, 1e9), OCKER, 34), ('EGYPT', (29.75, 31.2), fade(t, T(17) + .6, 1e9), OCKER, 34),
                         ('NILE DELTA', (30.55, 30.75), fade(t, T(17) + 1.2, 1e9), CREME, 24), ('SINAI', (29.6, 33.8), fade(t, T(17) + 1.2, 1e9), CREME, 24),
                         ('MEDITERRANEAN SEA', (31.85, 32.6), .7, (120, 130, 150), 24)])
    if k > 0: pfeil(fr, p0, (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k), OCKER, 1, 7, 24)
    kopfband(fr)
    kapitelkarte(fr, t, T(17) - .9, T(17) + 1.3, 2, 'STRANGERS IN EGYPT')
    headline(fr, t, T(17) + 1.4, 1e9, (('NO RAIN?  ', CREME), ('GO TO EGYPT', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, wort('Nile', 17) - .3, 1e9, 'THE NILE FLOODED THE FIELDS EVERY YEAR', cy=255, col=CREME)
    return fr


def s_benihasan(t, lt, D):
    """Satz 18: Beni Hasan um 1890 v. Chr.: Besucher aus dem Osten mit bunten Kleidern und Eseln."""
    L = _bg(L_wand, 'wand')
    cam = kamera(lt, D, 1.0, 1.04, (-30, 0), (30, 0))
    fr = bild(L, cam, False)
    dy = Dyn(); A = int(255 * fade(t, T(18) - .4, 1e9, .6))
    farben = [(150, 60, 40), (40, 80, 110), (170, 130, 50), (120, 50, 70), (60, 100, 70)]
    for k in range(6):
        (x, y), z = cam.scr(.6, 300 + k * 230, 820)
        mensch(dy, x, y, 2.6 * z, 'geh', 1.2 + k * .5 + .1 * math.sin(t * .5), 1, FARBE_D, A, kleid='mantel')
        dy.poly([(x - 16 * z, y - 200 * z), (x + 18 * z, y - 200 * z), (x + 30 * z, y - 30 * z), (x - 26 * z, y - 30 * z)], farben[k % 5], int(A * .9))
        if k in (1, 4):
            (ex, ey), ez = cam.scr(.6, 300 + k * 230 + 110, 820); esel(dy, ex, ey, 2.4 * ez, .5 + k, 1, (70, 58, 48), A)
    dy.draw(fr)
    etikett(fr, t, T(18) - .1, 1e9, 'TOMB AT BENI HASAN', 'AROUND 1890 BC')
    headline(fr, t, wort('visitors', 18) - .3, 1e9, (('VISITORS FROM ', CREME), ('THE EAST', OCKER)), size=64, cy=170, sp=6, cx=1230)
    label(fr, 'PAINTING: SIMPLIFIED REDRAWING', 1680, 890, .7 * fade(t, T(18), 1e9), (90, 70, 50), 18)
    return fr


def s_avaris(t, lt, D):
    """Satz 19: Avaris im Nildelta: Häuser, Gräber, Keramik im Stil Kanaans."""
    v = ansicht_zw(Ansicht(30.7, 32.6, 320), V_DELTA, ease3((t - T(19) + .2) / 2.0))
    fr = karte(v, linien=[(PELUSISCH, KA.FLUSS, 3, 1.0, .8, False)], punkte=[ort('AVARIS', fade(t, T(19) + .6, 1e9), 'r', OCKER, t)],
               texte=[('NILE DELTA', (30.45, 31.0), .8, CREME, 26), ('ANCIENT BRANCH', (30.93, 32.28), .7, (150, 160, 175), 20)])
    kopfband(fr)
    items = [('HOUSES', wort('houses', 19) - .2), ('GRAVES', wort('graves', 19) - .2), ('POTTERY FROM CANAAN', wort('pottery', 19) - .2)]
    for i, (lab, te) in enumerate(items):
        al = fade(t, te, 1e9)
        if al <= 0: continue
        x = 960 + (i - 1) * 500; y = 820
        dy = Dyn(); dy.poly([(x - 235, y - 44), (x + 235, y - 44), (x + 235, y + 44), (x - 235, y + 44)], (20, 18, 18), int(200 * al)); dy.draw(fr)
        label(fr, lab, x, y, al, OCKER if i == 2 else CREME, 27)
    headline(fr, t, T(19) - .1, 1e9, 'AVARIS', size=110, cy=170, sp=14)
    unterzeile(fr, t, T(19) + .6, 1e9, 'A CITY WHERE MANY NEWCOMERS LIVED', cy=255, col=OCKER)
    return fr


def s_papyrus(t, lt, D):
    """Satz 20-25: Papyrus um 1740 v. Chr.: 95 Diener, Dutzende mit Namen aus Kanaan; ein Name oft als Schifra gelesen (falsche Fährte).
    Aber: ein Name, keine Person, ca. 300 Jahre zu früh. Menschen aus Kanaan lebten in Ägypten, Mose nicht bewiesen. Und der Korb?"""
    fr = _dunkel((30, 24, 16))
    dy = Dyn()
    x0, y0, w, h = 420, 340, 1080, 520
    rolle(dy, x0, y0, w, h, 255, zeilen=12, spalten=2, start=.1)
    dy.draw(fr)
    # Markierte Zeilen: Namen aus Kanaan
    sw = w / 2
    hl = fade(t, wort('dozens', 20) - .2, 1e9)
    if hl > 0:
        dy = Dyn(); r = np.random.default_rng(2)
        for c in range(2):
            for i in range(12):
                if r.random() < .45:
                    y = y0 + h * .1 + i * (h * .82) / 12
                    dy.line([(x0 + c * sw + 36, y), (x0 + c * sw + sw - 60, y)], OCKER, 10, int(110 * hl))
        dy.draw(fr)
    sh = fade(t, T(21) - .1, 1e9)
    if sh > 0:
        y = y0 + h * .1 + 5 * (h * .82) / 12
        dy = Dyn(); dy.line([(x0 + 30, y - 18), (x0 + sw - 40, y - 18), (x0 + sw - 40, y + 18), (x0 + 30, y + 18), (x0 + 30, y - 18)], OCKER, 4, int(255 * sh)); dy.draw(fr)
        dy = Dyn(); dy.line([(x0 - 40, y), (x0 + 26, y)], OCKER, 3, int(255 * sh)); dy.draw(fr)
        label(fr, 'SHIPHRAH?', x0 - 160, y, sh, OCKER, 32)
    a_early = fade(t, T(23) - .1, E(24) + .3)
    if a_early > 0:
        dunkel_ueber(fr, a_early, 120)
    headline(fr, t, T(20) - .1, E(20) + .3, (('95', OCKER), (' SERVANTS', CREME)), size=96, cy=170, sp=10)
    unterzeile(fr, t, T(20) + .5, E(20) + .3, 'PAPYRUS  ·  ABOUT 1740 BC  ·  DOZENS WITH NAMES FROM CANAAN', cy=255, col=CREME)
    headline(fr, t, T(21) - .1, E(21) + .3, (('SHIPHRAH', OCKER), (': A HEBREW MIDWIFE', CREME)), size=76, cy=170, sp=6)
    unterzeile(fr, t, T(21) + .8, E(21) + .3, 'IN THE BOOK OF EXODUS', cy=255, col=CREME)
    headline(fr, t, T(22) - .1, E(22) + .3, 'A PERFECT MATCH?', size=96, cy=170, sp=10)
    headline(fr, t, T(23) - .1, E(23) + .3, (('A NAME, ', CREME), ('NOT A PERSON', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, wort('hundred', 23) - .3, E(23) + .3, 'ABOUT 300 YEARS BEFORE EVEN THE EARLIEST DATE FOR MOSES', cy=255, col=CREME)
    headline(fr, t, T(24) - .1, E(24) + .3, (('PEOPLE FROM CANAAN: ', CREME), ('YES', OCKER)), size=80, cy=170, sp=6)
    unterzeile(fr, t, wort('prove', 24) - .3, E(24) + .3, 'MOSES AMONG THEM: NOT PROVEN', cy=255, col=OCKER, size=40)
    headline(fr, t, T(25) - .1, 1e9, (('AND THE ', CREME), ('BABY IN THE BASKET', OCKER), ('?', CREME)), size=76, cy=170, sp=6)
    return fr


def s_prinzessin(t, lt, D):
    """Satz 26: Kapitel 3. Die Tochter des Pharao findet das Kind im Fluss, nennt es Mose: 'herausgezogen'."""
    L = _bg(L_nil_tag, 'nil_tag')
    cam = kamera(lt, D, 1.0, 1.07, (0, 0), (60, 10))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(.6, 880, 900); mensch(dy, x, y, 2.4 * z, 'zeig', 0, 1, (22, 18, 16), kleid='prinzessin', rim=KANTE)
    for k, u in enumerate((640, 740)):
        (x2, y2), z2 = cam.scr(.6, u, 905); mensch(dy, x2, y2, 2.2 * z2, 'steh', 0, 1, (26, 22, 18), kleid='mantel')
    (bx, by), bz = cam.scr(.6, 1160, 880 + math.sin(t * 1.3) * 3); korb(dy, bx, by, 1.4 * bz)
    schilf(dy, 1330, 980, 280, t, (30, 36, 24), seed=8, n=12, breite=220)
    dy.draw(fr)
    GLIMMER.draw(fr, t, .5)
    kapitelkarte(fr, t, T(26) - .9, T(26) + 1.3, 3, 'THE BASKET')
    headline(fr, t, T(26) + 1.4, 1e9, "PHARAOH'S DAUGHTER", size=90, cy=170, sp=8)
    unterzeile(fr, t, wort('Moses', 26) - .2, 1e9, 'MOSES: "DRAWN OUT" OF THE WATER, SAYS THE BIBLE', cy=255, col=OCKER)
    return fr


def s_sargon(t, lt, D):
    """Satz 27-31: Ähnliche Geschichte von Sargon (Mesopotamien, um 2300 v. Chr.): Korb, Teer, Fluss, großer König. Abgeschrieben?
    Nicht unbedingt: älteste Abschrift erst 7. Jh. v. Chr., solche Geschichten in vielen Ländern."""
    fr = _dunkel((28, 22, 16))
    a1 = fade(t, T(27) - .2, 1e9)
    for i, (titel, sub, te) in enumerate((('MOSES', 'NILE  ·  EGYPT', T(27) - .2), ('SARGON', 'EUPHRATES  ·  MESOPOTAMIA', T(27) + .6))):
        al = fade(t, te, 1e9)
        if al <= 0: continue
        cx = 560 if i == 0 else 1360; cy = 560
        dy = Dyn()
        dy.poly([(cx - 320, cy - 190), (cx + 320, cy - 190), (cx + 320, cy + 250), (cx - 320, cy + 250)], (28, 24, 22), int(230 * al))
        for xx in range(int(cx - 280), int(cx + 280), 46): dy.line([(xx, cy + 150), (xx + 30, cy + 150)], WASSER_H, 3, int(200 * al))
        korb(dy, cx, cy + 140 + math.sin(t * 1.3 + i) * 3, 1.6, int(255 * al))
        schilf(dy, cx - 220, cy + 170, 150, t, (50, 60, 40), int(255 * al), seed=10 + i, n=6, breite=80)
        schilf(dy, cx + 230, cy + 170, 140, t, (50, 60, 40), int(255 * al), seed=12 + i, n=6, breite=80)
        dy.draw(fr)
        label(fr, titel, cx, cy - 120, al, OCKER, 52)
        label(fr, sub, cx, cy - 60, al, CREME, 26)
    checks = [('BASKET OF REEDS', wort('basket', 28) - .2), ('SEALED WITH TAR', wort('tar', 28) - .2), ('A GREAT KING', wort('king', 28) - .2)]
    for i, (lab, te) in enumerate(checks):
        al = fade(t, te, E(29) + .3)
        if al > 0: label(fr, lab, 560 + i * 400, 860, al, CREME, 26)
    a30 = fade(t, T(30) - .1, 1e9)
    if a30 > 0:
        dunkel_ueber(fr, a30, 190)
        dy = Dyn(); tafel(dy, 960, 590, 300, 380, int(255 * a30)); dy.draw(fr)
    a31 = fade(t, T(31) - .1, 1e9)
    if a31 > 0:
        label(fr, 'OLDEST COPY: 7TH CENTURY BC', 960, 840, a31, OCKER, 36)
    headline(fr, t, T(27) - .1, E(28) + .3, (('A VERY SIMILAR ', CREME), ('STORY', OCKER)), size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('Sargon', 27) - .2, E(28) + .3, 'SARGON  ·  KING IN MESOPOTAMIA  ·  AROUND 2300 BC', cy=255, col=CREME)
    headline(fr, t, T(29) - .1, E(29) + .3, (('DID THE BIBLE ', CREME), ('COPY IT', OCKER), ('?', CREME)), size=88, cy=170, sp=8)
    headline(fr, t, T(30) - .1, E(30) + .3, 'NOT NECESSARILY', size=96, cy=170, sp=10)
    headline(fr, t, T(31) - .1, 1e9, (('TOLD IN ', CREME), ('MANY LANDS', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, wort('tales', 31) - .2, 1e9, 'STORIES OF BABIES SAVED FROM RIVERS', cy=255, col=CREME)
    return fr


def _kartusche(fr, cx, cy, teile, al, hl):
    """Name in einer Kartusche; teile: [(text, hervorgehoben)]."""
    if al <= 0: return
    tw = sum(len(x) for x, _ in teile) * 40 + 80
    dy = Dyn(); A = int(255 * al)
    dy.poly([(cx - tw / 2, cy - 60), (cx + tw / 2, cy - 60), (cx + tw / 2, cy + 60), (cx - tw / 2, cy + 60)], (36, 30, 26), A)
    dy.line([(cx - tw / 2, cy - 60), (cx + tw / 2, cy - 60), (cx + tw / 2, cy + 60), (cx - tw / 2, cy + 60), (cx - tw / 2, cy - 60)], GOLD, 4, A)
    dy.line([(cx + tw / 2 + 14, cy - 50), (cx + tw / 2 + 14, cy + 50)], GOLD, 5, A)
    dy.draw(fr)
    parts = tuple((x, OCKER if h and hl > .5 else CREME) for x, h in teile)
    put(fr, sprite(parts, K.SERIF, 58, 6), cy, al)


def s_name(t, lt, D):
    """Satz 32-34: Der Name Mose: ägyptisch 'mose' = geboren/Sohn, wie in Thutmosis und Ramses; viele Forscher: ägyptischer Name, manche nicht."""
    fr = _dunkel((30, 24, 18))
    hl = fade(t, wort('born', 33) - .2, 1e9)
    am = fade(t, T(34) - .1, 1e9)
    _kartusche(fr, 960, 470, (('THUT', False), ('MOSE', True)), fade(t, wort('Thutmose', 33) - .3, 1e9) * (1 - am), hl)
    _kartusche(fr, 960, 640, (('RA', False), ('MESSES', True)), fade(t, wort('Ramesses', 33) - .3, 1e9) * (1 - am), hl)
    if am > 0:
        _kartusche(fr, 960, 560, (('MOSES', True),), am, 1)
        label(fr, 'MANY SCHOLARS: AN EGYPTIAN NAME', 960, 720, fade(t, T(34) + .3, 1e9), CREME, 32)
        label(fr, 'SOME DISAGREE', 960, 775, fade(t, wort('disagree', 34) - .2, 1e9), OCKER, 32)
    headline(fr, t, T(32) - .1, E(32) + .3, (('THE NAME ', CREME), ('HOLDS A CLUE', OCKER)), size=88, cy=170, sp=8)
    headline(fr, t, T(33) - .1, E(33) + .3, (('MOSE', OCKER), (' = BORN, SON', CREME)), size=88, cy=170, sp=8)
    unterzeile(fr, t, T(33) + .4, E(33) + .3, 'IN THE LANGUAGE OF ANCIENT EGYPT', cy=255, col=CREME)
    headline(fr, t, T(34) - .1, 1e9, (('AN ', CREME), ('EGYPTIAN', OCKER), (' NAME?', CREME)), size=90, cy=170, sp=8)
    return fr


def s_pharao(t, lt, D):
    """Satz 35-36: Mose kehrt zurück: 'Let my people go'. Dann, sagt die Bibel, kam das Unheil."""
    L = _bg(L_palast, 'palast')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = bild(L, cam, False)
    dy = Dyn()
    (x, y), z = cam.scr(.6, 960, 760); mensch(dy, x, y, 2.6 * z, 'steh', 0, -1, (14, 12, 12), kleid='pharao', rim=KANTE)
    (x2, y2), z2 = cam.scr(.6, 560, 860); mensch(dy, x2, y2, 2.6 * z2, 'zeig', 0, 1, (12, 12, 12), kleid='stab', rim=KANTE)
    (x3, y3), z3 = cam.scr(.6, 440, 864); mensch(dy, x3, y3, 2.4 * z3, 'steh', 0, 1, (16, 14, 14), kleid='mantel')
    dy.draw(fr)
    glow(fr, 960, 500, 300, 200, (200, 140, 80), .12 * (1 - fade(t, T(36), 1e9)), 80)
    dunkel_ueber(fr, ease((t - T(36)) / 1.2), 140)
    headline(fr, t, T(35) - .1, E(35) + .3, (('"LET MY PEOPLE ', CREME), ('GO', OCKER), ('"', CREME)), size=96, cy=170, sp=8)
    headline(fr, t, T(36) - .1, 1e9, (('THEN ', CREME), ('DISASTER', OCKER), (' STRUCK', CREME)), size=96, cy=170, sp=8)
    unterzeile(fr, t, T(36) + .4, 1e9, 'ACCORDING TO THE BIBLE', cy=255, col=CREME)
    return fr


PLAGEN = ['BLOOD', 'FROGS', 'GNATS', 'FLIES', 'LIVESTOCK', 'BOILS', 'HAIL', 'LOCUSTS', 'DARKNESS', 'FIRSTBORN']


def s_plagen(t, lt, D):
    """Satz 37-38: Kapitel 4. Nil wird zu Blut, Frösche, Insekten, Hagel, Heuschrecken, Finsternis, 10 Plagen; die letzte: Tod der Erstgeborenen."""
    fr = _dunkel((26, 14, 12))
    zeiten = [wort('blood', 37), wort('frogs', 37), wort('insects', 37), wort('insects', 37) + .3, wort('insects', 37) + .6, wort('hail', 37) - .3,
              wort('hail', 37), wort('locusts', 37), wort('darkness', 37), T(38)]
    for i, nm in enumerate(PLAGEN):
        te = zeiten[i] - .2
        al = fade(t, te, 1e9, .35)
        if al <= 0: continue
        r_, c_ = divmod(i, 5)
        x = 960 + (c_ - 2) * 320; y = 470 + r_ * 220; up = (1 - ease((t - te) / .4)) * 12
        last = i == 9
        dy = Dyn(); col = ROT if i == 0 else ((60, 50, 46) if not last else (40, 34, 32))
        dy.poly([(x - 140, y - 80 + up), (x + 140, y - 80 + up), (x + 140, y + 80 + up), (x - 140, y + 80 + up)], col, int(230 * al))
        dy.line([(x - 140, y - 80 + up), (x + 140, y - 80 + up), (x + 140, y + 80 + up), (x - 140, y + 80 + up), (x - 140, y - 80 + up)], OCKER if last else (110, 96, 80), 3, int(255 * al))
        dy.draw(fr)
        label(fr, str(i + 1), x, y - 34 + up, al, OCKER, 40)
        label(fr, nm, x, y + 26 + up, al, CREME, 26)
    kapitelkarte(fr, t, T(37) - .9, T(37) + 1.0, 4, 'TEN PLAGUES')
    headline(fr, t, T(37) + 1.1, E(37) + .3, (('10', OCKER), (' PLAGUES', CREME)), size=96, cy=170, sp=10)
    headline(fr, t, T(38) - .1, 1e9, 'THEN PHARAOH LET THEM GO', size=80, cy=170, sp=6)
    unterzeile(fr, t, T(38) + .4, 1e9, 'SO THE BIBLE TELLS IT', cy=255, col=OCKER)
    return fr


def s_ipuwer(t, lt, D):
    """Satz 39-46: Ipuwer-Papyrus (Leiden): 'the river is blood', Diener gehorchen nicht. Augenzeugenbericht? Nein: Gedicht über Chaos, Jahrhunderte älter.
    Kein ägyptischer Text nennt die Plagen; Pharaonen meißelten Niederlagen nicht in Stein. Welcher Pharao?"""
    fr = _dunkel((30, 24, 16))
    a44 = fade(t, T(44) - .1, 1e9)
    if a44 < 1:
        dy = Dyn(); rolle(dy, 460, 400, 1000, 380, int(255 * (1 - a44)), zeilen=9, start=.14); dy.draw(fr)
    hl = fade(t, wort('blood', 40) - .3, E(41) + .3)
    if hl > 0:
        dy = Dyn(); y = 400 + 380 * .14 + 3 * (380 * .78) / 9
        dy.line([(500, y), (1400, y)], ROT, 14, int(160 * hl)); dy.draw(fr)
    stempel(fr, t, T(42) - .1, T(44) - .1, 'NOT A REPORT', cx=960, cy=600, size=90)
    if a44 > 0:
        dy = Dyn(); stele(dy, 960, 880, 340, 520, STEIN, int(255 * a44), zeilen=12); dy.draw(fr)
    etikett(fr, t, T(39) - .1, E(39) + .3, 'IPUWER PAPYRUS', 'MUSEUM IN LEIDEN, NETHERLANDS')
    headline(fr, t, wort('blood', 40) - .4, E(40) + .3, (('"THE RIVER IS ', CREME), ('BLOOD', OCKER), ('"', CREME)), size=90, cy=170, sp=8)
    unterzeile(fr, t, wort('servants', 40) - .2, E(40) + .3, 'SERVANTS NO LONGER OBEY THEIR MASTERS', cy=255, col=CREME)
    headline(fr, t, T(41) - .1, E(41) + .3, (('AN ', CREME), ('EYEWITNESS', OCKER), (' REPORT?', CREME)), size=88, cy=170, sp=8)
    headline(fr, t, T(43) - .1, E(43) + .3, (('A ', CREME), ('POEM', OCKER), (' ABOUT CHAOS', CREME)), size=90, cy=170, sp=8)
    unterzeile(fr, t, wort('centuries', 43) - .2, E(43) + .3, 'WRITTEN CENTURIES BEFORE ANY DATE FOR MOSES', cy=255, col=CREME)
    headline(fr, t, T(44) - .1, E(44) + .3, 'NO EGYPTIAN TEXT MENTIONS IT', size=70, cy=170, sp=6)
    unterzeile(fr, t, T(44) + .5, E(44) + .3, 'NO PLAGUES  ·  NO LARGE GROUP OF SLAVES LEAVING', cy=255, col=OCKER)
    headline(fr, t, T(45) - .1, E(45) + .3, (('NEVER HAPPENED', CREME), ('  OR  ', OCKER), ('NEVER WRITTEN', CREME)), size=58, cy=170, sp=5)
    unterzeile(fr, t, wort('defeats', 45) - .3, E(45) + .3, 'PHARAOHS RARELY CARVED THEIR DEFEATS IN STONE', cy=255, col=CREME)
    headline(fr, t, T(46) - .1, 1e9, (('WHICH ', CREME), ('PHARAOH', OCKER), ('?', CREME)), size=110, cy=170, sp=12)
    return fr


def s_welcher(t, lt, D):
    """Satz 47-50: Kapitel 5. Bibel nennt ihn nicht. 1 Könige: um 1446 v. Chr.; Stadt Rameses = Pi-Ramesse, Ramses II. ab 1279 v. Chr.; fast 200 Jahre Abstand."""
    fr = _dunkel((28, 22, 16))
    von, bis = 1500, 1150
    X = zeitleiste_bc(fr, t, fade(t, T(47) + .8, 1e9), [(1446, '1 KINGS 6:1', T(48) - .1, OCKER, True)], von=von, bis=bis, schritt=50,
                      k=ease((t - T(47) - .8) / 1.0))
    a49 = fade(t, wort('Ramesses', 49) - .3, 1e9)
    if a49 > 0 and X:
        dy = Dyn(); y = 600
        dy.line([(X(1279), y), (X(1213), y)], GOLD, 16, int(255 * a49)); dy.draw(fr)
        label(fr, '1279 BC', X(1279), y + 140, a49, GOLD, 40)
        label(fr, 'RAMESSES II', X(1246), y + 96, a49, CREME, 24)
        label(fr, 'CITY OF PI-RAMESSES', X(1246), y + 190, fade(t, wort('archaeologists', 49) - .2, 1e9), CREME, 22)
    a50 = fade(t, T(50) - .1, 1e9)
    if a50 > 0 and X:
        dy = Dyn(); y = 400
        dy.line([(X(1446), y + 30), (X(1446), y), (X(1279), y), (X(1279), y + 30)], OCKER, 3, int(255 * a50)); dy.draw(fr)
        label(fr, 'ALMOST 200 YEARS', (X(1446) + X(1279)) / 2, y - 40, a50, OCKER, 34)
    kapitelkarte(fr, t, T(47) - .9, T(47) + 1.0, 5, 'WHICH PHARAOH?')
    headline(fr, t, T(47) + 1.1, E(47) + .3, 'THE BIBLE NEVER NAMES HIM', size=80, cy=170, sp=6)
    headline(fr, t, T(48) - .1, E(48) + .3, (('CLUE 1: ', OCKER), ('AROUND 1446 BC', CREME)), size=84, cy=170, sp=8)
    headline(fr, t, T(49) - .1, E(49) + .3, (('CLUE 2: ', OCKER), ('A CITY CALLED RAMESES', CREME)), size=72, cy=170, sp=6)
    headline(fr, t, T(50) - .1, 1e9, (('2 CLUES  ·  ', CREME), ('2 DATES', OCKER)), size=90, cy=170, sp=8)
    return fr


def s_stele(t, lt, D):
    """Satz 51-56: Ein Stein hilft: 1896 fand Petrie in Theben die Merenptah-Stele (um 1208 v. Chr.): 'Israel is laid waste, his seed is not'.
    Älteste Erwähnung Israels außerhalb der Bibel, als Volk. 1208 lebte Israel schon in Kanaan. Wie viele verließen Ägypten?"""
    fr = _dunkel((26, 22, 20))
    glow(fr, 960, 300, 300, 160, (240, 200, 140), .18, 80)
    dy = Dyn()
    up = (1 - ease((t - T(51) + .3) / 1.4)) * 40
    stele(dy, 960, 900 + up, 420, 640, (84, 78, 72), int(255 * fade(t, T(51) - .4, 1e9)), zeilen=22)
    dy.draw(fr)
    hl = fade(t, T(53) - .2, 1e9)
    if hl > 0:
        dy = Dyn(); y = 820 + up
        dy.line([(780, y), (1140, y)], OCKER, 12, int(170 * hl)); dy.draw(fr)
        label(fr, '"ISRAEL"', 1260, y, hl, OCKER, 32)
    a55 = fade(t, T(55) - .1, E(55) + .3)
    if a55 > 0: dunkel_ueber(fr, a55, 120)
    headline(fr, t, T(51) - .1, E(51) + .3, 'ONE STONE HELPS', size=96, cy=170, sp=10)
    etikett(fr, t, T(52) - .1, E(52) + .4, 'MERNEPTAH STELE', 'FOUND 1896 IN THEBES  ·  AROUND 1208 BC')
    headline(fr, t, T(53) - .1, E(53) + .3, (('"ISRAEL', OCKER), (' IS LAID WASTE,', CREME)), size=80, cy=170, sp=6)
    unterzeile(fr, t, T(53) + .6, E(53) + .3, 'HIS SEED IS NOT."', cy=255, col=CREME, size=40)
    headline(fr, t, T(54) - .1, E(54) + .3, 'OLDEST MENTION OF ISRAEL', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(54) + .4, E(54) + .3, 'OUTSIDE THE BIBLE  ·  NAMED AS A PEOPLE', cy=255, col=OCKER)
    headline(fr, t, T(55) - .1, E(55) + .3, (('BY ', CREME), ('1208 BC', OCKER), (': ISRAEL IN CANAAN', CREME)), size=76, cy=170, sp=6)
    headline(fr, t, T(56) - .1, 1e9, (('HOW MANY ', CREME), ('LEFT EGYPT', OCKER), ('?', CREME)), size=90, cy=170, sp=8)
    return fr


def s_zahlen(t, lt, D):
    """Satz 57-58: Kapitel 6. 600.000 Männer plus Frauen und Kinder: 2 Millionen oder mehr; ganz Ägypten vielleicht 3 bis 5 Millionen."""
    fr = _dunkel((28, 22, 16))
    k1 = fade(t, wort('women', 57) - .2, 1e9)
    # Balken: Auszug vs. Ägypten
    a58 = fade(t, T(58) - .1, 1e9)
    if k1 > 0:
        x0, y = 360, 520; s = 220   # px pro Million
        dy = Dyn(); g = ease((t - wort('women', 57) + .2) / 1.0)
        dy.poly([(x0, y - 40), (x0 + 2 * s * g, y - 40), (x0 + 2 * s * g, y + 40), (x0, y + 40)], OCKER, int(255 * k1)); dy.draw(fr)
        put(fr, sprite((('EXODUS (BIBLE): 2 MILLION+', OCKER),), K.SANS, 30, 4), y, k1 * g, cx=x0 + 2 * s * g + 30, links=True)
        if a58 > 0:
            g2 = ease((t - wort('Egypt', 58) + .3) / 1.2) if t > wort('Egypt', 58) - .3 else 0
            dy = Dyn()
            dy.poly([(x0, y + 120), (x0 + 3 * s * g2, y + 120), (x0 + 3 * s * g2, y + 200), (x0, y + 200)], (120, 110, 100), int(255 * a58))
            dy.poly([(x0 + 3 * s * g2, y + 120), (x0 + 5 * s * g2, y + 120), (x0 + 5 * s * g2, y + 200), (x0 + 3 * s * g2, y + 200)], (80, 74, 68), int(255 * a58))
            dy.draw(fr)
            label(fr, 'ALL OF EGYPT: 3 TO 5 MILLION', x0 + 5 * s / 2, y + 260, a58 * g2, CREME, 30)
            label(fr, 'ESTIMATES', x0 + 5 * s + 90, y + 160, a58 * g2, (150, 140, 124), 22)
    kapitelkarte(fr, t, T(57) - .9, T(57) + 1.1, 6, 'THE SEA AND THE DESERT')
    zaehler(fr, t, T(57) + 1.1, E(57) + .3, 600000, 0, 1.2, '{:,.0f}', size=100, cy=170, suffix=' MEN', col=CREME)
    unterzeile(fr, t, wort('women', 57) - .2, E(57) + .3, 'PLUS WOMEN AND CHILDREN', cy=255, col=OCKER)
    headline(fr, t, T(58) - .1, 1e9, (('2 MILLION', OCKER), (' PEOPLE OR MORE', CREME)), size=84, cy=170, sp=8)
    return fr


def s_meer(t, lt, D):
    """Satz 59-64: Das Meer öffnet sich: Yam Suph = Schilfmeer, erst die griechische Übersetzung machte es zum Roten Meer; starker Ostwind.
    Computermodell 2010 (Lagune im Nildelta): ca. 100 km/h, 12 Stunden -> trockener Weg ca. 4 Stunden. Passt zur Natur, kein Beweis."""
    if t < T(62) - .2:
        L = _bg(L_meer, 'meer')
        cam = kamera(lt, T(62) - T(59) + .5, 1.0, 1.08, (0, 0), (60, 10))
        fr = bild(L, cam)
        dy = Dyn()
        schilf(dy, 260, 1000, 300, t * 2.5, (12, 14, 12), seed=21, n=14, breite=260)
        schilf(dy, 1700, 1000, 280, t * 2.5, (12, 14, 12), seed=22, n=12, breite=240)
        dy.draw(fr)
        GISCHT.draw(fr, t, .6 * fade(t, T(61) - .2, 1e9) + .2)
        headline(fr, t, T(59) - .1, E(59) + .3, 'THE SEA OPENED', size=96, cy=170, sp=10)
        unterzeile(fr, t, T(59) + .4, E(59) + .3, 'SO THE BIBLE TELLS IT', cy=255, col=OCKER)
        headline(fr, t, T(60) - .1, E(60) + .3, (('YAM SUPH', OCKER), (' = SEA OF REEDS', CREME)), size=80, cy=170, sp=6)
        unterzeile(fr, t, wort('Greek', 60) - .3, E(60) + .3, 'THE GREEK TRANSLATION MADE IT THE RED SEA', cy=255, col=CREME)
        headline(fr, t, T(61) - .1, 1e9, (('A STRONG ', CREME), ('EAST WIND', OCKER)), size=90, cy=170, sp=8)
        return fr
    # Schema: Querschnitt einer Lagune, Wind drückt Wasser weg
    fr = _dunkel((20, 24, 30))
    base = 760; x0, x1 = 300, 1620
    k = ease((t - wort('blowing', 63) + .2) / 3.0) if t > wort('blowing', 63) - .2 else 0     # Satz 63: Wind wirkt
    dy = Dyn()
    dy.poly([(x0, base), (x0 + 200, base - 40), (x1 - 200, base - 40), (x1, base), (x1, base + 120), (x0, base + 120)], (70, 58, 44))   # Boden
    lvl = 150
    for side in (0, 1):
        pass
    # Wasser: links abgesenkt (Wind von rechts nach links? Ostwind -> Wasser nach Westen gedrückt)
    left_h = lvl * (1 + .45 * k); right_h = lvl * (1 - k)
    mid = (x0 + x1) / 2
    dy.poly([(x0, base - left_h), (mid - 80, base - left_h), (mid - 80, base - 40), (x0 + 200, base - 40), (x0, base)], (48, 72, 98), 230)
    if right_h > 6:
        dy.poly([(mid - 80, base - max(right_h, 40) if k < .9 else base - 40), (x1, base - right_h), (x1, base), (x1 - 200, base - 40), (mid - 80, base - 40)], (48, 72, 98), 230)
    dy.draw(fr)
    aw = fade(t, T(63) - .2, 1e9)
    for i in range(3):
        y = 420 + i * 60; ph = (t * .8 + i * .3) % 1
        pfeil(fr, (1600 - ph * 200, y), (1300 - ph * 200, y), (200, 210, 220), aw * .8, 5, 20)
    label(fr, 'EAST', 1700, 360, aw, CREME, 24); label(fr, 'WEST', 220, 360, aw, CREME, 24)
    apath = fade(t, wort('dry', 63) - .2, 1e9) * (k > .6)
    if apath:
        label(fr, 'DRY PATH  ·  ABOUT 4 HOURS', 1260, base + 70, apath, OCKER, 30)
    label(fr, 'SIMPLIFIED  ·  NOT TO SCALE', 1580, 300, .7, (150, 140, 124), 20)
    etikett(fr, t, T(62) - .1, E(62) + .3, 'COMPUTER MODEL, 2010', 'A LAGOON IN THE NILE DELTA')
    headline(fr, t, T(63) - .1, E(63) + .3, (('100 KM/H', OCKER), (' FOR ', CREME), ('12 HOURS', OCKER)), size=84, cy=170, sp=8, cx=1060)
    headline(fr, t, T(64) - .1, 1e9, (('FITS NATURE  ·  ', CREME), ('NOT PROOF', OCKER)), size=84, cy=170, sp=8, cx=1060)
    return fr


def s_wueste(t, lt, D):
    """Satz 65-67: 40 Jahre in der Wüste, viele bei der Oase Kadesch-Barnea; dort keine Spur eines großen Lagers. Woher kam Israel?"""
    if t < T(66) + 1.6:
        L = _bg(L_wueste, 'wueste')
        cam = kamera(lt, T(66) + 1.6 - T(65) + .3, 1.0, 1.06, (0, 0), (40, 0))
        fr = bild(L, cam)
        dy = Dyn()
        for k in range(8):
            (x, y), z = cam.scr(.9, 380 + k * 90 + 14 * lt, 900); mensch(dy, x, y, 1.4 * z, 'geh', t * 3 + k, 1, SIL, kleid='mantel' if k % 2 else 'schleier')
        dy.draw(fr)
        SAND.draw(fr, t, .5)
        headline(fr, t, T(65) - .1, E(65) + .3, (('40 YEARS', OCKER), (' IN THE DESERT', CREME)), size=88, cy=170, sp=8)
        unterzeile(fr, t, wort('Kadesh', 65) - .3, E(65) + .3, 'MANY OF THEM NEAR AN OASIS: KADESH BARNEA', cy=255, col=CREME)
        return fr
    v = Ansicht(30.2, 33.4, 300)
    fr = karte(v, linien=[(SINAI_ROUTE, OCKER, 4, 1.0, .5, False)], punkte=[ort('KADESH BARNEA', 1, 'r', OCKER, t)],
               texte=[('SINAI', (29.4, 33.6), .8, CREME, 26), ('EGYPT', (29.8, 31.4), .8, CREME, 26)])
    kopfband(fr)
    x, y = v.xy(30.65, 34.42)
    stempel(fr, t, T(66) + 1.7, E(66) + .4, 'NO LARGE CAMP FOUND', cx=x, cy=y + 150, size=44)
    label(fr, 'BIBLE ROUTE: UNKNOWN, ONE IDEA SHOWN', 400, 900, .7, (150, 140, 124), 20)
    headline(fr, t, T(66) - .1, E(66) + .3, 'KADESH BARNEA', size=96, cy=170, sp=10)
    headline(fr, t, T(67) - .1, 1e9, (('WHERE DID ', CREME), ('ISRAEL', OCKER), (' COME FROM?', CREME)), size=72, cy=170, sp=6)
    return fr


def s_doerfer(t, lt, D):
    """Satz 68-74: Kapitel 7, Antwort. Um 1200 v. Chr. Hunderte neue Dörfer in den Bergen Kanaans; Häuser und Töpfe wie bei den Kanaanitern;
    die meisten frühen Israeliten aus Kanaan; aber eine kleinere Gruppe (einige Tausend) aus Ägypten; Levitennamen ägyptisch (Pinhas); Geschichte übernommen."""
    L = _bg(L_huegel, 'huegel')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (40, -10))
    fr = bild(L, cam)
    dy = Dyn()
    r = np.random.default_rng(31)
    for k in range(26):
        u = r.uniform(80, 1840); v = r.uniform(600, 840); te = T(69) + k * .09
        al = fade(t, te, 1e9, .3)
        if al <= 0: continue
        (x, y), z = cam.scr(.6, u, v); s = (.5 + (v - 600) / 400) * z
        for j in range(3):
            xx = x + (j - 1) * 30 * s; hh = 22 * s
            dy.poly([(xx - 13 * s, y), (xx - 13 * s, y - hh), (xx + 13 * s, y - hh), (xx + 13 * s, y)], (40, 34, 30), int(255 * al))
            dy.poly([(xx - 15 * s, y - hh), (xx + 15 * s, y - hh), (xx + 15 * s, y - hh - 4 * s), (xx - 15 * s, y - hh - 4 * s)], (30, 26, 24), int(255 * al))
    ag = fade(t, T(72) - .2, 1e9)
    if ag > 0:   # kleine Gruppe kommt von links (aus Richtung Ägypten)
        for k in range(5):
            (x, y), z = cam.scr(.9, -40 + (t - T(72)) * 60 + k * 50, 920); mensch(dy, x, y, 1.3 * z, 'geh', t * 3 + k, 1, SIL, int(255 * ag), kleid='mantel')
    dy.draw(fr)
    a69 = fade(t, T(70) - .1, E(71) + .3)
    if a69 > 0: kopfband(fr, 100)
    kapitelkarte(fr, t, T(68) - .9, T(68) + 1.1, 7, 'THE ANSWER')
    headline(fr, t, T(68) + 1.2, E(68) + .3, 'A SURPRISING ANSWER', size=90, cy=170, sp=8)
    headline(fr, t, T(69) - .1, E(69) + .3, (('AROUND 1200 BC: ', CREME), ('HUNDREDS OF VILLAGES', OCKER)), size=56, cy=170, sp=5)
    unterzeile(fr, t, T(69) + .5, E(69) + .3, 'IN THE HILLS OF CANAAN', cy=255, col=CREME)
    headline(fr, t, T(70) - .1, E(70) + .3, 'HOUSES AND POTS LIKE THE CANAANITES', size=58, cy=170, sp=5)
    headline(fr, t, T(71) - .1, E(71) + .3, (('MOST EARLY ISRAELITES: ', CREME), ('FROM CANAAN', OCKER)), size=56, cy=170, sp=5)
    headline(fr, t, T(72) - .1, E(72) + .3, (('A SMALLER GROUP ', CREME), ('FROM EGYPT', OCKER), ('?', CREME)), size=76, cy=170, sp=6)
    unterzeile(fr, t, wort('thousand', 72) - .3, E(72) + .3, 'PERHAPS A FEW THOUSAND PEOPLE', cy=255, col=CREME)
    headline(fr, t, T(73) - .1, E(73) + .3, (('LEVITE NAMES: ', CREME), ('PHINEHAS', OCKER)), size=80, cy=170, sp=6)
    unterzeile(fr, t, T(73) + .4, E(73) + .3, 'NAMES THAT SOUND EGYPTIAN', cy=255, col=CREME)
    headline(fr, t, T(74) - .1, 1e9, (('THEIR STORY BECAME ', CREME), ('EVERYONE\'S', OCKER)), size=66, cy=170, sp=6)
    return fr


def s_bilanz(t, lt, D):
    """Satz 75-78: Gab es den Exodus? Nicht bewiesen: Mose, Plagen, Meer. Echt: Fremde in Ägypten, Ziegelmacher, Stadt Rameses, Israel 1208. Historischer Kern."""
    fr = _dunkel((28, 22, 16))
    links = [('MOSES', wort('Moses', 76) - .2), ('THE PLAGUES', wort('plagues', 76) - .2), ('THE SEA CROSSING', wort('parting', 76) - .2)]
    rechts = [('FOREIGNERS IN EGYPT', wort('foreigners', 77) - .2), ('BRICKMAKERS', wort('brickmakers', 77) - .2),
              ('A CITY CALLED RAMESES', wort('city', 77) - .2), ('ISRAEL BY 1208 BC', wort('Israel', 77) - .2)]
    a77 = fade(t, T(78) - .1, 1e9)
    for col_, (titel, items, x, farbe) in enumerate((('NOT PROVEN', links, 560, (150, 140, 124)), ('REAL', rechts, 1360, OCKER))):
        ta = fade(t, (T(76) if col_ == 0 else T(77)) - .2, 1e9) * (1 - a77)
        label(fr, titel, x, 400, ta, farbe, 44)
        if ta > 0:
            dy = Dyn(); dy.line([(x - 260, 446), (x + 260, 446)], farbe, 3, int(255 * ta)); dy.draw(fr)
        for i, (lab, te) in enumerate(items):
            label(fr, lab, x, 510 + i * 70, fade(t, te, 1e9) * (1 - a77), CREME, 32)
    if a77 > 0:
        dunkel_ueber(fr, a77, 225)
        dy = Dyn(); r0 = 60 + 160 * ease((t - T(78) + .1) / 1.2)
        dy.circ((960, 600), r0 + 40, (60, 46, 30), int(120 * a77)); dy.circ((960, 600), 60, OCKER, int(255 * a77)); dy.draw(fr)
        label(fr, 'CORE', 960, 600, a77, (20, 16, 14), 30)
    headline(fr, t, T(75) - .1, E(75) + .3, (('SO, DID THE ', CREME), ('EXODUS', OCKER), (' HAPPEN?', CREME)), size=80, cy=170, sp=6)
    headline(fr, t, T(76) - .1, E(77) + .3, 'WHAT THE FINDS SHOW', size=84, cy=170, sp=8)
    headline(fr, t, T(78) - .1, 1e9, (('A ', CREME), ('HISTORICAL CORE', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, wort('grew', 78) - .3, 1e9, 'THAT GREW WITH EVERY TELLING', cy=255, col=CREME)
    return fr


def s_passah(t, lt, D):
    """Satz 79-80: Für Gläubige: Gott befreit sein Volk, jedes Frühjahr am Pessach erzählt; 3000 Jahre später: 'Go down, Moses'."""
    L = _bg(L_stube, 'stube')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (-30, 0))
    fr = bild(L, cam)
    dy = Dyn()
    for k, (u, kl, dirn) in enumerate(((560, 'mantel', 1), (720, 'schleier', 1), (1200, 'mantel', -1), (1360, 'schleier', -1))):
        (x, y), z = cam.scr(.6, u, 860); mensch(dy, x, y, 2.3 * z, 'steh', 0, dirn, (14, 12, 12), kleid=kl, rim=KANTE)
    (lx, ly), lz = cam.scr(.6, 960, 700)
    dy.poly([(lx - 40 * lz, ly), (lx + 40 * lz, ly), (lx + 26 * lz, ly - 18 * lz), (lx - 26 * lz, ly - 18 * lz)], (60, 46, 34))
    fl = 1 + .15 * math.sin(t * 9)
    dy.poly([(lx - 7 * lz, ly - 18 * lz), (lx, ly - (18 + 30 * fl) * lz), (lx + 7 * lz, ly - 18 * lz)], (250, 190, 90))
    for u in (820, 1100): (bx, by), _ = cam.scr(.6, u, 700); dy.poly([(bx - 50, by), (bx + 50, by), (bx + 40, by - 10), (bx - 40, by - 10)], (120, 110, 96))
    dy.draw(fr)
    glow(fr, lx, ly - 30, 320, 220, (240, 160, 70), .3, 60)
    headline(fr, t, T(79) - .1, E(79) + .3, 'PASSOVER', size=110, cy=170, sp=14)
    unterzeile(fr, t, T(79) + .5, E(79) + .3, 'FOR BELIEVERS: THE STORY OF GOD FREEING HIS PEOPLE', cy=255, col=OCKER)
    headline(fr, t, T(80) - .1, 1e9, (('"GO DOWN, ', CREME), ('MOSES', OCKER), ('"', CREME)), size=96, cy=170, sp=8)
    unterzeile(fr, t, T(80) + .5, 1e9, 'SUNG BY ENSLAVED PEOPLE IN AMERICA', cy=255, col=CREME)
    return fr


def s_ausblick(t, lt, D):
    """Satz 81-82: Nächstes Video: Sarajevo 1914; Abo-Hinweis."""
    L = _bg(L_stadt1914, 'stadt1914')
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (30, 0))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(.9, 300 + 60 * lt, 880); s = 1.6 * z   # offenes Auto
    dy.poly([(x - 120 * s, y - 20 * s), (x + 110 * s, y - 20 * s), (x + 130 * s, y - 50 * s), (x - 40 * s, y - 56 * s), (x - 70 * s, y - 80 * s), (x - 120 * s, y - 60 * s)], SIL)
    for u in (-80, 80): dy.circ((x + u * s, y - 14 * s), 22 * s, SIL)
    dy.line([(x - 10 * s, y - 56 * s), (x + 20 * s, y - 96 * s)], SIL, 4 * s)
    dy.draw(fr)
    headline(fr, t, T(81) - .2, E(81) + .3, (('NEXT  ', OCKER), ('SARAJEVO, 1914', CREME)), size=84, cy=170, sp=6)
    unterzeile(fr, t, T(81) + .8, E(81) + .3, 'ONE WRONG TURN AND A WORLD WAR', cy=255, col=CREME)
    al = fade(t, T(82) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(215 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
K.SZENEN = [
    (0, s_hook, None),
    (st(4, .5), s_korb, ('fade', .8)),
    (st(7, 1.0), s_ziegel, ('dunkel', 1.0)),
    (st(9), s_pyramide, ('wipe', .6)),
    (st(11), s_rekhmire, ('fade', .7)),
    (st(17, 1.0), s_kanaan, ('dunkel', 1.0)),
    (st(18), s_benihasan, ('wipe', .6)),
    (st(19), s_avaris, ('fade', .7)),
    (st(20), s_papyrus, ('fade', .7)),
    (st(26, 1.0), s_prinzessin, ('dunkel', 1.0)),
    (st(27), s_sargon, ('fade', .7)),
    (st(32), s_name, ('wipe', .6)),
    (st(35), s_pharao, ('iris', .8)),
    (st(37, 1.0), s_plagen, ('dunkel', 1.0)),
    (st(39), s_ipuwer, ('fade', .7)),
    (st(47, 1.0), s_welcher, ('dunkel', 1.0)),
    (st(51), s_stele, ('iris', .8)),
    (st(57, 1.0), s_zahlen, ('dunkel', 1.0)),
    (st(59), s_meer, ('fade', .7)),
    (st(65), s_wueste, ('wipe', .6)),
    (st(68, 1.0), s_doerfer, ('dunkel', 1.0)),
    (st(75), s_bilanz, ('fade', .7)),
    (st(79), s_passah, ('iris', .8)),
    (st(81, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    os.makedirs(os.path.join(HERE, 'ebenen'), exist_ok=True)
    for n, f in (('nil_nacht', L_nil_nacht), ('nil_tag', L_nil_tag), ('ziegelei', L_ziegelei), ('wueste', L_wueste), ('pyramide', L_pyramide),
                 ('wand', L_wand), ('palast', L_palast), ('meer', L_meer), ('huegel', L_huegel), ('stube', L_stube), ('stadt1914', L_stadt1914)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
