"""Video 4: David and Goliath - What Really Happened? (Bibelgeschichte) - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/04_david/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import bild as K
from kit import mittelmeer as M
from kit.karte import Ansicht, ansicht_zw
from kit.bild import (W, H, MX, MY, P, _p, Dyn, place, grund, kamera, sky, glowlayer, stars, ridge_pts, ridge, figur,
                      Particles, headline, unterzeile, etikett, kapitelkarte, zaehler, stempel,
                      sprite, put, fade, ease, ease3, mix, SKY, GLUT, KANTE, FENSTER, SIL, VORN, CREME, OCKER, GOLD, ROT, MOND)

HERE = os.path.dirname(os.path.abspath(__file__))
K.init(HERE)
T = lambda i: K.satz(i)[0]
E = lambda i: K.satz(i)[1]
wort = K.wort

# ---------- Farben Levante um 1000 v. Chr. (innerhalb der Marke) ----------
STEIN, STEIN_D = (74, 64, 56), (46, 40, 36)
SAND = (150, 126, 92)
RELIEF, RELIEF_D = (150, 128, 96), (96, 80, 60)
PERGAMENT, TINTE = (196, 180, 148), (60, 46, 36)
TON, TON_D = (168, 112, 72), (110, 70, 44)     # Keramik, Scherbe
BRONZE = (176, 132, 76)
BLAU = (92, 124, 168)
DAEMMER = [(0, (12, 13, 18)), (360, (36, 32, 36)), (600, (110, 72, 44)), (720, (150, 96, 52))]
ABEND = [(0, (14, 12, 16)), (360, (52, 36, 32)), (600, (150, 86, 44)), (720, (190, 112, 54))]
FEUER = [(0, (14, 10, 12)), (380, (40, 22, 20)), (620, (120, 56, 30)), (720, (170, 80, 36))]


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


# ===================== Figuren =====================
def krieger(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, helm='rund', speer=True, schild=False):
    """Krieger um 1000 v. Chr.: helm = rund (Israel) | feder (Federkrone der Philister, Medinet Habu) | kamm | None."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, kilt=True, a=a)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    if helm == 'feder':
        dy.poly([Hd(-10, -3), Hd(10, -3), Hd(9, -9), Hd(-9, -9)], col, a)
        for k in range(7):
            an = -.55 + k * .18; dy.line([Hd(0, -7), Hd(math.sin(an) * 19, -7 - math.cos(an) * 19)], col, 2.6 * s, a)
    elif helm == 'rund':
        dy.poly([Hd(-9.5, -1), Hd(9.5, -1), Hd(7, -12), Hd(0, -14), Hd(-7, -12)], col, a)
    elif helm == 'kamm':
        dy.poly([Hd(-10, 0), Hd(10, 0), Hd(8, -12), Hd(0, -15), Hd(-8, -12)], col, a)
        dy.poly([Hd(-7, -11), Hd(-14, -20), Hd(-10, -27), Hd(2, -27), Hd(10, -20), Hd(6, -11)], col, a)
    if speer:
        bx = x + dirn * 14 * s
        dy.line([(bx, y - 6 * s), (bx + dirn * 3 * s, y - 150 * s)], col, 2.4 * s, a)
        dy.poly([(bx + dirn * .5 * s, y - 150 * s), (bx + dirn * 5.5 * s, y - 150 * s), (bx + dirn * 3 * s, y - 166 * s)], col, a)
    if schild: dy.circ((x + dirn * 14 * s, y - 56 * s), 15 * s, col, a)
    return hc


def goliat(dy, x, y, s, pose='steh', ph=0., dirn=-1, col=SIL, a=255, schuppen=1.0, traeger=True, speer=True):
    """Goliat: Kammhelm, Schuppenpanzer (Bronze-Schimmer), schwerer Speer; optional Schildträger vor ihm."""
    hc = krieger(dy, x, y, s, pose, ph, dirn, col, a, helm='kamm', speer=False)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    lean = .06 if pose == 'geh' else 0; sx = 32 * math.sin(lean)
    dy.poly([F(sx - 13, -80), F(sx + 13, -80), F(15, -40), F(-15, -40)], col, a)
    if schuppen > 0:
        for row in range(6):
            v = -76 + row * 6.5
            for k in range(4):
                u = -9 + k * 5.5 + (2.0 if row % 2 else 0) + sx * (1 - row / 6)
                dy.line([F(u - 2.4, v), F(u, v + 2.6), F(u + 2.4, v)], mix(col, BRONZE, .55), 1.1 * s, int(a * schuppen))
    bx = x + dirn * 16 * s
    if speer: dy.line([(bx, y - 4 * s), (bx + dirn * 4 * s, y - 130 * s)], col, 4.2 * s, a)
    if speer: dy.poly([(bx, y - 130 * s), (bx + dirn * 8 * s, y - 130 * s), (bx + dirn * 4 * s, y - 150 * s)], mix(col, (90, 90, 96), .4), a)
    if traeger:   # Schildträger geht vor ihm (1 Sam 17,7)
        tx = x + dirn * 55 * s; ts = s * .55
        krieger(dy, tx, y, ts, pose, ph + 1.3, dirn, col, a, helm='rund', speer=False)
        dy.poly([(tx + dirn * 4 * ts, y - 8 * ts), (tx + dirn * 20 * ts, y - 8 * ts), (tx + dirn * 20 * ts, y - 104 * ts), (tx + dirn * 4 * ts, y - 104 * ts)], col, a)
    return hc


def david(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, schleuder=None, tasche=True):
    """David: Hirtenjunge (klein), Tasche; schleuder = Winkel der kreisenden Schleuder oder None."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, kilt=True, a=a)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    if tasche: dy.poly([F(-14, -50), F(-4, -50), F(-4, -38), F(-14, -36)], col, a)
    if schleuder is not None:
        sh = (hc[0] - dirn * 1 * s, hc[1] + 14 * s)
        hand = (sh[0] + dirn * 6 * s, sh[1] - 32 * s)
        dy.line([sh, (sh[0] + dirn * 10 * s, sh[1] - 16 * s), hand], col, 5.5 * s, a)
        r = 30 * s; pc = (hand[0] + r * math.cos(schleuder), hand[1] - 6 * s + r * .45 * math.sin(schleuder))
        dy.line([hand, pc], mix(col, (120, 100, 70), .5), 1.4 * s, a); dy.circ(pc, 3.4 * s, col, a)
    return hc


def schaf(dy, x, y, s, dirn=1, col=(200, 190, 170), a=255, ph=0.):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    for u in (-12, -6, 8, 14): dy.line([F(u, -10), F(u + math.sin(ph) * 1.5, 0)], mix(col, (0, 0, 0), .6), 2.4 * s, a)
    dy.poly([F(-20, -24), F(-10, -32), F(10, -32), F(20, -24), F(18, -12), F(-18, -10)], col, a)
    dy.poly([F(18, -28), F(28, -30), F(30, -22), F(22, -18)], mix(col, (0, 0, 0), .6), a)


def zelt(p, x, base, w, h, col):
    p.poly([(x - w / 2, base), (x, base - h), (x + w / 2, base)], col)
    p.line([(x, base - h), (x, base - h - 14)], col, 3)


def heer(dy, cam, d, x0, x1, base, n, t, s, seed, dirn, helm, col=SIL, a=255, tiefe=2, pose='steh', tempo=0., t0=0.):
    r = np.random.default_rng(seed)
    for row in range(tiefe - 1, -1, -1):
        c = mix(col, (40, 34, 34), row * .25)
        for i in range(n):
            u = x0 + (x1 - x0) * (i + r.uniform(-.3, .3)) / max(1, n - 1) + dirn * tempo * 40 * max(0, t - t0)
            (x, yy), z = cam.scr(d, u, base - row * 18 + r.uniform(-4, 4))
            if x < -60 or x > W + 60: continue
            krieger(dy, x, yy, s * z * (1 - row * .1) * r.uniform(.94, 1.04), pose, t * 5 + i * 1.7, dirn, c, a, helm=helm, speer=r.random() < .7)


def stein(dy, cx, cy, r, col=(150, 144, 134), a=255, seed=0):
    rng = np.random.default_rng(seed)
    pts = [(cx + r * (1 + rng.uniform(-.12, .12)) * math.cos(q), cy + r * .78 * (1 + rng.uniform(-.12, .12)) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    dy.poly(pts, mix(col, (0, 0, 0), .35), a)
    dy.poly([(x - r * .08, y - r * .1) for x, y in pts], col, a)


def schriftrolle(dy, x0, y0, x1, y1, a=255, zeilen=8, k=1.0, col=PERGAMENT):
    dy.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, a)
    for xx in (x0, x1): dy.poly([(xx - 18, y0 - 14), (xx + 18, y0 - 14), (xx + 18, y1 + 14), (xx - 18, y1 + 14)], mix(col, (0, 0, 0), .35), a)
    for i in range(int(zeilen * k)):
        y = y0 + 34 + i * (y1 - y0 - 60) / zeilen; xr = x1 - 40 - (70 if i % 3 == 2 else 0)
        dy.line([(x0 + 40, y), (xr, y)], mix(col, TINTE, .55), 3, a)


def krug(dy, cx, base, s, col=TON, a=255, muster=0):
    F = lambda u, v: (cx + u * s, base + v * s)
    dy.poly([F(-18, -100), F(18, -100), F(16, -88), F(40, -66), F(44, -36), F(28, -6), F(0, 0), F(-28, -6), F(-44, -36), F(-40, -66), F(-16, -88)], col, a)
    dy.line([F(-41, -60), F(41, -60)], mix(col, TINTE, .7), 2.4 * s, a)
    dy.line([F(-41, -36), F(41, -36)], mix(col, TINTE, .7), 2.4 * s, a)
    if muster == 0:   # Spiralen
        for u in (-24, 0, 24):
            pts = [(F(u + 7 * math.cos(q) * q / 9, -48 + 7 * math.sin(q) * q / 9)) for q in np.linspace(0, 9, 24)]
            dy.line(pts, mix(col, TINTE, .75), 1.8 * s, a)
    else:             # Vogel (typisch philistäische Bemalung)
        dy.poly([F(-22, -46), F(-6, -54), F(10, -52), F(22, -56), F(16, -46), F(-4, -42)], mix(col, TINTE, .75), a)
        dy.line([F(10, -52), F(18, -42)], mix(col, TINTE, .75), 1.8 * s, a)


def schwein(dy, cx, cy, s, col=CREME, a=255):
    F = lambda u, v: (cx + u * s, cy + v * s)
    dy.poly([F(-34, -10), F(-24, -24), F(20, -24), F(32, -14), F(40, -14), F(40, -2), F(30, 2), F(24, 10), F(-28, 10), F(-36, 0)], col, a)
    for u in (-24, -12, 12, 22): dy.line([F(u, 8), F(u, 24)], col, 6 * s, a)
    dy.poly([F(22, -24), F(28, -34), F(30, -22)], col, a)


def welle(dy, x0, x1, y, amp, t, col, a, w=3):
    dy.line([(x, y + amp * math.sin(x / 40 + t * 2)) for x in np.linspace(x0, x1, 60)], col, w, a)


def schiff(dy, x, y, s, col=SIL, a=255, segel=True):
    """Schiff der Seevölker: Vogelkopf an Bug und Heck (nach Medinet Habu), Rahsegel."""
    F = lambda u, v: (x + u * s, y + v * s)
    dy.poly([F(-80, -10), F(80, -10), F(64, 10), F(-64, 10)], col, a)
    dy.line([F(80, -10), F(92, -38), F(104, -44)], col, 6 * s, a); dy.circ(F(104, -46), 5 * s, col, a)
    dy.line([F(-80, -10), F(-92, -38), F(-104, -44)], col, 6 * s, a); dy.circ(F(-104, -46), 5 * s, col, a)
    if segel:
        dy.line([F(0, -10), F(0, -110)], col, 4 * s, a)
        dy.poly([F(-46, -100), F(46, -100), F(42, -40), F(-42, -40)], col, int(a * .9))
        dy.line([F(-48, -102), F(48, -102)], col, 4 * s, a)
    for k in range(5): krieger(dy, x + (-48 + k * 24) * s, y - 10 * s, .32 * s, 'steh', 0, 1, col, a, helm='feder', speer=False)


def haken(dy, x, y, s, col, a):
    dy.line([(x - 14 * s, y), (x - 3 * s, y + 12 * s), (x + 18 * s, y - 16 * s)], col, 6 * s, a)


# ===================== Ebenen =====================
def _tal(p, seed=1, links=True, rechts=True, zelte=True):
    X, Y = ridge_pts(600, 26, seed + 10, 9); ridge(p, X, Y, (46, 38, 36), mix((46, 38, 36), KANTE, .2), 1.4)
    p.poly([(-MX, 830), (W + MX, 830), (W + MX, H + MY), (-MX, H + MY)], (58, 46, 38))
    if links:
        pts = [(-MX, 600), (80, 572), (260, 568), (460, 610), (680, 720), (860, 830), (-MX, 830)]
        p.poly(pts, (40, 33, 32)); p.line(pts[:6], mix((40, 33, 32), KANTE, .35), 2)
        if zelte:
            for k, x in enumerate((40, 150, 260, 360)): zelt(p, x, 590 + (k % 2) * 6, 70, 46, (30, 25, 25))
    if rechts:
        pts = [(W + MX, 590), (1840, 566), (1660, 568), (1460, 616), (1250, 720), (1060, 830), (W + MX, 830)]
        p.poly(pts, (42, 34, 32)); p.line(pts[:6], mix((42, 34, 32), KANTE, .35), 2)
        if zelte:
            for k, x in enumerate((1560, 1680, 1790, 1900)): zelt(p, x, 590 + (k % 2) * 6, 70, 46, (32, 26, 26))
    bach = [(960 + 60 * math.sin(v / 60), v) for v in np.linspace(790, H + MY, 30)]
    p.line(bach, (80, 74, 66), 14); p.line(bach, (104, 96, 84), 4)
    r = np.random.default_rng(seed)
    for _ in range(90):
        x = r.uniform(-MX, W + MX); y = r.uniform(840, H + MY); rr = r.uniform(2, 6)
        p.ell(x, y, rr * 1.6, rr, (70, 58, 48))


def L_tal():
    return {'sky': sky(DAEMMER, [(960, 640, 900, 160, GLUT, .55)]), 'stars': stars(160, 2, 380), 'land': _p(_tal),
            'fg': _p(lambda p: p.poly([(-MX, 1010), (600, 990), (1300, 1004), (W + MX, 985), (W + MX, H + MY), (-MX, H + MY)], (22, 19, 18)))}


def L_tal_abend():
    return {'sky': sky(ABEND, [(960, 660, 1000, 180, GLUT, .7)]), 'land': _p(lambda p: _tal(p, 3, zelte=False))}


def L_hirte():
    def f(p):
        X, Y = ridge_pts(640, 30, 21, 8); ridge(p, X, Y, (44, 38, 36), mix((44, 38, 36), KANTE, .2), 1.2)
        X, Y = ridge_pts(760, 22, 22, 7); ridge(p, X, Y, (56, 46, 38), mix((56, 46, 38), KANTE, .25), 1.5)
        for x in (300, 1500, 1620):   # Olivenbäume
            p.rect(x - 5, 720, x + 5, 770, (30, 26, 24)); p.ell(x, 700, 46, 30, (34, 34, 28))
        for x in range(1180, 1360, 40): p.rect(x, 735, x + 34, 760, (36, 30, 28))   # Steinmauer (Pferch)
    return {'sky': sky(DAEMMER, [(1300, 640, 900, 160, GLUT, .5)]), 'land': _p(f),
            'fg': _p(lambda p: p.poly([(-MX, 1000), (W + MX, 990), (W + MX, H + MY), (-MX, H + MY)], (24, 21, 19)))}


def L_tell():
    def f(p):
        X, Y = ridge_pts(690, 18, 31, 8); ridge(p, X, Y, (44, 38, 36), mix((44, 38, 36), KANTE, .2), 1.2)
        pts = [(-MX, 860), (240, 840), (520, 600), (700, 520), (1240, 516), (1420, 600), (1700, 840), (W + MX, 860)]
        p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], (70, 56, 44)); p.line(pts, mix((70, 56, 44), KANTE, .35), 2)
        for x0, w in ((760, 140), (980, 180)):   # Grabungsschnitte
            p.rect(x0, 516, x0 + w, 600, (40, 32, 28))
            for k in range(1, 4): p.line([(x0, 516 + k * 21), (x0 + w, 516 + k * 21)], (54, 44, 36), 1)
            p.line([(x0, 516), (x0, 600)], (90, 74, 56), 2)
        for x in (700, 940, 1180):   # Sonnendach
            p.line([(x, 516), (x, 450)], (30, 26, 24), 3); p.line([(x + 120, 516), (x + 120, 450)], (30, 26, 24), 3)
            p.poly([(x - 10, 450), (x + 130, 450), (x + 120, 440), (x, 440)], (120, 110, 96))
    return {'sky': sky(SKY, [(960, 640, 1100, 180, GLUT, .5)]), 'land': _p(f)}


def L_festung():
    def f(p):
        X, Y = ridge_pts(700, 20, 41, 8); ridge(p, X, Y, (40, 34, 34), mix((40, 34, 34), KANTE, .2), 1.2)
        pts = [(-MX, 900), (300, 860), (600, 620), (760, 560), (1200, 556), (1380, 640), (1700, 880), (W + MX, 900)]
        p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], (54, 44, 38)); p.line(pts, mix((54, 44, 38), KANTE, .3), 2)
        p.rect(700, 470, 1260, 562, (62, 54, 48))   # Kasemattenmauer
        for k in range(15): p.line([(700 + k * 40, 470), (700 + k * 40, 562)], (50, 44, 40), 1)
        for row in range(3): p.line([(700, 492 + row * 24), (1260, 492 + row * 24)], (52, 46, 42), 1)
        p.line([(700, 470), (1260, 470)], mix((62, 54, 48), KANTE, .45), 2)
        for gx in (840, 1120): p.rect(gx - 26, 506, gx + 26, 562, (22, 18, 18))   # zwei Tore
        p.poly([(-MX, 930), (W + MX, 910), (W + MX, H + MY), (-MX, H + MY)], (36, 30, 28))
    return {'sky': sky(DAEMMER, [(960, 620, 1000, 170, GLUT, .5)]), 'stars': stars(120, 42, 360), 'land': _p(f)}


def L_stadt_feuer():
    def f(p):
        pts = [(-MX, 880), (200, 860), (480, 660), (640, 600), (1280, 596), (1440, 660), (1720, 860), (W + MX, 880)]
        p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], (36, 28, 26))
        r = np.random.default_rng(5)
        x = 640
        while x < 1280:   # Häuser der Stadt Gat
            w = r.uniform(40, 80); h = r.uniform(40, 90); p.rect(x, 600 - h, x + w, 600, (24, 18, 18)); x += w + r.uniform(0, 8)
        p.rect(600, 560, 1320, 604, (30, 22, 22))
    return {'sky': sky(FEUER, [(960, 560, 700, 220, (230, 110, 50), .55)]), 'land': _p(f)}


def _bg(fn, name): return K.layers(name, fn)


STAUB = Particles(60, 5, 2.2, 14, 18, 30, 70, col=(200, 170, 130), blur=1)
FUNKEN = Particles(70, 6, 1.8, 30, 10, 24, 120, col=(255, 160, 80), rise=True, blur=1)
RAUCH = Particles(40, 10, 26, 18, 14, 30, 22, col=(120, 110, 104), blur=10, rise=True)


def tal_bild(t, cam, L=None):
    L = L or _bg(L_tal, 'tal')
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['land'], cam, .6)
    return fr, L


# ===================== Karten =====================
ORTE = {'GAZA': (31.50, 34.46), 'ASHKELON': (31.66, 34.55), 'ASHDOD': (31.80, 34.65), 'EKRON': (31.78, 34.85), 'GATH': (31.70, 34.85),
        'JERUSALEM': (31.78, 35.22), 'BETHLEHEM': (31.70, 35.20), 'ELAH': (31.69, 34.96), 'TEL DAN': (33.25, 35.65), 'LACHISH': (31.56, 34.85),
        'EGYPT': (30.9, 31.2), 'QEIYAFA': (31.70, 34.96)}
V_OST = Ansicht(34.2, 29.5, 70)          # östliches Mittelmeer
V_LEVANTE = Ansicht(31.8, 35.0, 420)
V_PHILISTAEA = Ansicht(31.66, 34.86, 1300)
PHILISTAEA = [[(31.30, 34.20), (31.95, 34.60), (31.92, 34.95), (31.60, 34.98), (31.30, 34.60)]]
SEEWEG = [(37.5, 24.5), (36.3, 26.5), (35.0, 28.5), (33.8, 31.0), (32.4, 33.3), (31.7, 34.4)]
ZUM_DELTA = [(35.2, 28.8), (33.6, 30.2), (32.2, 31.0), (31.6, 31.2)]


def ort(name, a, seite='r', col=OCKER, puls=None, lab=None):
    return (name if lab is None else lab, ORTE[name], a, seite, col, puls)


# ===================== Szenen =====================
def s_hook(t, lt, D):
    """Satz 0-3: Hirtenjunge mit 5 Steinen; 40 Tage fordert ein Riese das Heer heraus; Verlust."""
    cam = kamera(lt, D, 1.16, 1.02, (-60, 40), (20, 0))
    fr, L = tal_bild(t, cam)
    dy = Dyn()
    heer(dy, cam, .6, -60, 600, 600, 9, t, .55, 1, 1, 'rund')
    heer(dy, cam, .6, 1320, 1980, 600, 9, t, .55, 2, -1, 'feder')
    (gx, gy), z = cam.scr(.8, 1060, 850); goliat(dy, gx, gy, 2.3 * z, 'steh', 0, -1, traeger=False)
    dy.draw(fr)
    place(fr, L['fg'], cam, 1.0)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 520, 1000); david(dy, x, y, 3.0 * z, 'steh', 0, 1); dy.draw(fr)
    STAUB.draw(fr, t, .6, flick=False)
    unterzeile(fr, t, T(0) + .2, E(0) + .3, '5 STONES  ·  1 SLING', cy=170, col=CREME, size=44)
    headline(fr, t, wort('40', 1) - .3, E(2) + .3, '40 DAYS', size=110, cy=170, sp=14)
    unterzeile(fr, t, wort('dared', 1) - .2, E(2) + .3, 'A GIANT DARES THE WHOLE ARMY', cy=255, col=CREME)
    dunkel_ueber(fr, ease((t - T(3) + .2) / .8), 110)
    headline(fr, t, T(3) - .1, 1e9, (('IF YOUR SIDE LOSES', CREME),), size=80, cy=170, sp=8)
    unterzeile(fr, t, wort('servants', 3) - .4, 1e9, 'YOUR PEOPLE SERVE HIS PEOPLE  ·  1 SAMUEL 17:9', cy=255)
    return fr


def s_titel(t, lt, D):
    """Satz 4-7: Titel, 3.000 Jahre; alle kennen das Ende; Hauptfrage."""
    L = _bg(L_tal_abend, 'talabend')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['land'], cam, .6)
    dy = Dyn()
    (x, y), z = cam.scr(.6, 820, 860); david(dy, x, y, 1.6 * z, 'steh', 0, 1)
    (x, y), z = cam.scr(.6, 1120, 860); goliat(dy, x, y, 3.6 * z, 'steh', 0, -1, traeger=False, speer=False)
    dy.draw(fr)
    headline(fr, t, T(4) - .1, E(5) + .3, 'DAVID AND GOLIATH', size=104, cy=170, sp=14)
    unterzeile(fr, t, wort('3', 4) - .3, E(4) + .2, 'SET ABOUT 3,000 YEARS AGO', cy=255)
    unterzeile(fr, t, T(5) - .1, E(5) + .3, 'EVERYBODY KNOWS HOW IT ENDS', cy=255, col=CREME)
    dunkel_ueber(fr, ease((t - T(6) + .2) / .9), 190)
    headline(fr, t, T(6) - .1, 1e9, (('DID THIS FIGHT ', CREME), ('REALLY HAPPEN', OCKER), ('?', CREME)), size=76, cy=430, sp=6)
    headline(fr, t, wort('who', 6) - .2, 1e9, (('WHO WERE THE ', CREME), ("GIANT'S PEOPLE", OCKER), ('?', CREME)), size=76, cy=540, sp=6)
    unterzeile(fr, t, T(7) - .1, 1e9, 'START WITH THE VALLEY', cy=660, col=CREME, size=36)
    return fr


def s_karte_elah(t, lt, D):
    """Satz 8: Kapitel 1, Tal Ela westlich von Bethlehem."""
    k = ease3((t - T(8)) / 3.0)
    v = ansicht_zw(Ansicht(31.8, 35.0, 160), V_LEVANTE, k)
    pk = [ort('JERUSALEM', fade(t, T(8), 1e9), 'r', CREME), ort('BETHLEHEM', fade(t, wort('Bethlehem', 8) - .4, 1e9), 'r', CREME),
          ort('ELAH', fade(t, wort('Elah', 8) - .4, 1e9), 'l', OCKER, t, 'VALLEY OF ELAH')]
    fr = M.karte(v, (), (), pk)
    kapitelkarte(fr, t, T(8) - .9, T(8) + 1.3, 1, 'THE VALLEY')
    headline(fr, t, T(8) + 1.4, 1e9, '1 SAMUEL 17', size=84, cy=170, sp=10)
    return fr


def s_tal(t, lt, D):
    """Satz 9-11: Israel unter Saul auf dem einen Hügel, die Philister gegenüber, das Tal dazwischen."""
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -10))
    fr, L = tal_bild(t, cam)
    dy = Dyn()
    hl = fade(t, T(9) - .2, 1e9); hr = fade(t, T(10) - .2, 1e9)
    heer(dy, cam, .6, -60, 600, 600, 9, t, .55, 1, 1, 'rund', a=int(255 * (.35 + .65 * hl)))
    heer(dy, cam, .6, 1320, 1980, 600, 9, t, .55, 2, -1, 'feder', a=int(255 * (.35 + .65 * hr)))
    dy.draw(fr)
    place(fr, L['fg'], cam, 1.0)
    headline(fr, t, T(9) - .1, E(9) + .3, 'ISRAEL  ·  KING SAUL', size=80, cy=170, sp=8)
    label(fr, 'ISRAEL', 330, 470, fade(t, T(9), 1e9), OCKER)
    headline(fr, t, T(10) - .1, E(10) + .3, 'THE PHILISTINES', size=80, cy=170, sp=8)
    label(fr, 'PHILISTINES', 1610, 470, fade(t, T(10), 1e9), OCKER)
    a = fade(t, T(11) - .2, 1e9)
    if a > 0:
        dy = Dyn(); k = ease((t - T(11)) / 1.4)
        dy.line([(960 - 300 * k, 760), (960 + 300 * k, 760)], OCKER, 3, int(220 * a)); dy.draw(fr)
        label(fr, 'THE VALLEY', 960, 720, a * k, CREME)
    headline(fr, t, T(11) - .1, 1e9, 'BETWEEN THEM: THE VALLEY', size=76, cy=170, sp=8)
    return fr


def s_wort(t, lt, D):
    """Satz 12-14: Nur ein Stamm? Das Wort philistine. Neuankömmlinge über das Meer."""
    fr = _dunkel()
    headline(fr, t, T(12) - .1, E(12) + .3, (('JUST ANOTHER LOCAL TRIBE', CREME), ('?', OCKER)), size=80, cy=170, sp=8)
    a = fade(t, T(13) - .2, E(13) + .3)
    if a > 0:
        dy = Dyn(); dy.poly([(560, 380), (1360, 380), (1360, 700), (560, 700)], PERGAMENT, int(240 * a)); dy.draw(fr)
        put(fr, sprite((('philistine', TINTE),), K.SERIF, 64, 2, shadow=False), 460, a, cx=620, links=True)
        put(fr, sprite((('(ENGLISH WORD)', mix(TINTE, PERGAMENT, .3)),), K.SANS, 26, 4, shadow=False), 530, a, cx=620, links=True)
        put(fr, sprite((('a rude person who does', TINTE),), K.SERIF, 40, 1, shadow=False), 600, a, cx=620, links=True)
        put(fr, sprite((('not care about art', TINTE),), K.SERIF, 40, 1, shadow=False), 652, a, cx=620, links=True)
    b = fade(t, T(14) - .2, 1e9)
    if b > 0:
        dy = Dyn()
        for k in range(4): welle(dy, 200, 1720, 700 + k * 40, 8, t + k, (60, 70, 86), int(200 * b), 3)
        schiff(dy, 600 + 260 * ease((t - T(14)) / 4), 700, 2.2, SIL, int(255 * b))
        dy.draw(fr)
        headline(fr, t, T(14) - .1, 1e9, (('NEWCOMERS ', OCKER), ('FROM ACROSS THE SEA', CREME)), size=76, cy=170, sp=6)
    return fr


def s_seevoelker(t, lt, D):
    """Satz 15: Kapitel 2, um 1177 v. Chr. Seevölker greifen Ägypten an."""
    v = V_OST
    k = ease((t - wort('attacked', 15) + .2) / 2.4)
    lin = [(SEEWEG[:3] + ZUM_DELTA, OCKER, 5, k, 1, True)]
    pk = [ort('EGYPT', fade(t, wort('Egypt', 15) - .2, 1e9), 'u', CREME, None, 'EGYPT')]
    fr = M.karte(v, (), lin, pk, texte=[('SEA PEOPLES', (38.4, 21.8), fade(t, wort('Sea', 15) - .3, 1e9), OCKER, 30)])
    kapitelkarte(fr, t, T(15) - .9, T(15) + 1.3, 2, 'PEOPLE FROM THE SEA')
    headline(fr, t, T(15) + 1.4, 1e9, '≈ 1177 BC', size=96, cy=170, sp=12)
    return fr


def s_relief(t, lt, D):
    """Satz 16-18: Ramses III., Relief in Medinet Habu, die Peleset = Philister."""
    fr = _dunkel((40, 30, 18))
    cam = kamera(lt, D, 1.0, 1.12, (0, 0), (40, 0))
    dy = Dyn()
    z = cam.z; ox = -cam.px * .3
    X = lambda u: 960 + (u - 960) * z + ox
    Y = lambda v: 560 + (v - 560) * z
    dy.poly([(X(260), Y(330)), (X(1660), Y(330)), (X(1660), Y(850)), (X(260), Y(850))], RELIEF)
    for row in range(1, 4): dy.line([(X(260), Y(330 + row * 130)), (X(1660), Y(330 + row * 130))], RELIEF_D, 2)
    for k in range(3): schiff(dy, X(480 + k * 460), Y(680), 1.5 * z, RELIEF_D, 255, segel=k != 1)
    for k in range(10): krieger(dy, X(330 + k * 135), Y(830), 1.05 * z, 'geh', k, 1 if k < 5 else -1, RELIEF_D, 255, helm='feder' if k % 2 else 'rund', speer=True)
    dy.draw(fr)
    hi = fade(t, T(17) - .2, 1e9)
    if hi > 0:
        dy = Dyn(); cx, cy = X(1005), Y(718)
        dy.line([(cx + 60 * math.cos(q), cy + 70 * math.sin(q)) for q in np.linspace(0, 6.3, 40)], OCKER, 4, int(255 * hi)); dy.draw(fr)
    etikett(fr, t, T(16) - .1, E(16) + .3, 'MEDINET HABU, EGYPT', 'TEMPLE OF RAMESSES III  ·  ILLUSTRATION')
    headline(fr, t, T(17) - .1, 1e9, 'THE PELESET', size=96, cy=170, sp=12)
    unterzeile(fr, t, T(18) - .2, 1e9, 'MOST HISTORIANS: THE PHILISTINES', cy=255)
    return fr


def s_staedte(t, lt, D):
    """Satz 19: fünf Städte an der Küste Kanaans."""
    k = ease3((t - T(19) + .3) / 2.0)
    v = ansicht_zw(V_LEVANTE, V_PHILISTAEA, k * .55)
    namen = [('GAZA', 'Gaza', 'l'), ('ASHKELON', 'Ashkelon', 'l'), ('ASHDOD', 'Ashdod', 'l'), ('EKRON', 'Ekron', 'r'), ('GATH', 'Gath', 'r')]
    pk = [ort(n, fade(t, wort(tk, 19) - .3, 1e9), s, OCKER if n == 'GATH' else CREME) for n, tk, s in namen]
    geb = [(PHILISTAEA, ROT, fade(t, T(19), 1e9), None, .6)]
    fr = M.karte(v, geb, (), pk, texte=[('CANAAN', (31.95, 35.15), fade(t, wort('Canaan', 19) - .3, 1e9), CREME, 30)])
    headline(fr, t, T(19) - .1, 1e9, '5 PHILISTINE CITIES', size=84, cy=170, sp=10)
    return fr


def s_keramik(t, lt, D):
    """Satz 20: Keramik im griechisch-ägäischen Stil; Schweinefleisch."""
    fr = _dunkel((36, 24, 14))
    a = fade(t, T(20) - .2, 1e9)
    dy = Dyn()
    for j, (x, m) in enumerate(((620, 0), (860, 1))):
        aa = a * ease((t - T(20) - j * .3) / .5); krug(dy, x, 760, 2.2, TON, int(255 * aa), m)
    b = fade(t, wort('pork', 20) - .3, 1e9)
    if b > 0: schwein(dy, 1300, 680, 2.6, CREME, int(235 * b))
    dy.draw(fr)
    label(fr, 'PAINTED POTTERY', 740, 840, a, OCKER)
    label(fr, 'GREEK-WORLD STYLE', 740, 885, a, CREME, 26)
    label(fr, 'THEY ATE PORK', 1300, 840, b, OCKER)
    label(fr, 'NEIGHBOURS MOSTLY DID NOT', 1300, 885, b, CREME, 26)
    headline(fr, t, T(20) - .1, 1e9, 'DIFFERENT FROM THEIR NEIGHBOURS', size=72, cy=170, sp=6)
    return fr


def s_dna(t, lt, D):
    """Satz 21-23: DNA-Studie 2019, Aschkelon; Vorfahren aus Südeuropa; Signal verblasst in ca. 200 Jahren."""
    fr = _dunkel((20, 26, 34))
    a = fade(t, T(21) - .2, 1e9)
    dy = Dyn()
    for k in range(2):   # Doppelhelix
        ph = k * math.pi
        pts = [(460 + 260 * math.sin(v / 70 + t * .8 + ph), v) for v in np.linspace(330, 800, 60)]
        dy.line(pts, (120, 150, 180) if k else OCKER, 5, int(230 * a))
    for v in np.linspace(340, 790, 16):
        x1 = 460 + 260 * math.sin(v / 70 + t * .8); x2 = 460 + 260 * math.sin(v / 70 + t * .8 + math.pi)
        dy.line([(x1, v), (x2, v)], (90, 96, 104), 2, int(200 * a))
    dy.draw(fr)
    headline(fr, t, T(21) - .1, 1e9, '2019  ·  ASHKELON', size=84, cy=170, sp=10)
    b = fade(t, T(22) - .2, 1e9)
    if b > 0:
        eu = .12 * (1 - ease((t - wort('faded', 23) + .4) / 1.6)) if t > T(23) else .12
        k = ease((t - T(22)) / 1.0)
        dy = Dyn()
        dy.poly([(900, 520), (1500, 520), (1500, 580), (900, 580)], (30, 28, 30), int(230 * b))
        xe = 900 + 600 * (1 - eu) * k
        dy.poly([(900, 520), (xe, 520), (xe, 580), (900, 580)], (150, 120, 84), int(255 * b))
        if k >= 1 and eu > .003: dy.poly([(xe, 520), (1500, 520), (1500, 580), (xe, 580)], (120, 150, 180), int(255 * b))
        dy.line([(900, 520), (1500, 520), (1500, 580), (900, 580), (900, 520)], mix(CREME, (0, 0, 0), .4), 2, int(255 * b))
        dy.draw(fr)
        put(fr, sprite((('EARLY PHILISTINES  ·  ANCESTRY', CREME),), K.SANS, 30, 4), 485, b, cx=900, links=True)
        put(fr, sprite((('MOSTLY LOCAL', (190, 160, 120)),), K.SANS, 26, 4), 625, b, cx=900, links=True)
        put(fr, sprite((('SOME: SOUTHERN EUROPE', (140, 170, 200)),), K.SANS, 26, 4), 665, b * fade(t, T(22) + 1.0, 1e9), cx=900, links=True)
        put(fr, sprite((('ILLUSTRATION, NOT TO SCALE', (150, 140, 124)),), K.SANS, 20, 4, shadow=False), 705, b, cx=900, links=True)
    c = fade(t, T(23) - .2, 1e9)
    if c > 0:
        put(fr, sprite((('≈ 200 YEARS LATER: FADED', CREME),), K.SERIF, 46, 4), 790, c, cx=1200)
        put(fr, sprite((('THEY MARRIED LOCAL PEOPLE', OCKER),), K.SANS, 28, 4), 860, c * ease((t - wort('married', 23) + .3) / .5), cx=1200)
    return fr


def s_gath(t, lt, D):
    """Satz 24-25: Die Philister waren real und mächtig; Gat, die Heimat des Riesen."""
    k = ease3((t - wort('Gath', 25) + .3) / 2.2)
    v = ansicht_zw(ansicht_zw(V_LEVANTE, V_PHILISTAEA, .55), V_PHILISTAEA, k)
    namen = [('GAZA', 'l'), ('ASHKELON', 'l'), ('ASHDOD', 'l'), ('EKRON', 'r')]
    pk = [ort(n, 1 - .6 * k, s, CREME) for n, s in namen] + [ort('GATH', 1, 'r', OCKER, t if t > wort('Gath', 25) else None)]
    fr = M.karte(v, [(PHILISTAEA, ROT, 1, None, .6)], (), pk)
    headline(fr, t, T(24) - .1, E(24) + .3, (('REAL ', OCKER), ('AND POWERFUL', CREME)), size=84, cy=170, sp=10)
    headline(fr, t, wort('Gath', 25) - .3, 1e9, 'HOME TOWN OF THE GIANT', size=80, cy=170, sp=8)
    return fr


def s_goliat(t, lt, D):
    """Satz 26-28: Kapitel 3, Goliat aus Gat: Helm, Schuppenpanzer ca. 57 kg, Speerspitze ca. 7 kg, Schildträger."""
    fr = _dunkel((34, 24, 16))
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (0, -30))
    dy = Dyn()
    (x, y), z = cam.scr(1.0, 1100, 900)
    goliat(dy, x, y, 4.6 * z, 'steh', 0, -1, a=int(255 * fade(t, T(26) + 1.0, 1e9, .6)), schuppen=.5 + .5 * fade(t, T(27) - .2, E(27) + .5), traeger=t > T(28) + 1.2)
    dy.draw(fr)
    kapitelkarte(fr, t, T(26) - .9, T(26) + 1.3, 3, 'THE GIANT')
    headline(fr, t, T(26) + 1.4, E(26) + .3, 'GOLIATH OF GATH', size=90, cy=170, sp=10)
    a = fade(t, T(27) - .1, E(27) + .3)
    if a > 0:
        dy = Dyn(); dy.line([(x - 10, y - 4.6 * z * 62), (680, 560)], OCKER, 3, int(230 * a)); dy.draw(fr)
        label(fr, 'BRONZE SCALE ARMOUR', 480, 530, a, OCKER, 32)
        label(fr, '5,000 SHEKELS  ≈ 57 KG', 480, 580, a, CREME, 30)
    headline(fr, t, T(27) - .1, E(27) + .3, 'THE BIBLE DESCRIBES HIM', size=72, cy=170, sp=6)
    b = fade(t, T(28) - .1, E(28) + .5)
    if b > 0:
        sx = x - 16 * 4.6 * z; sy = y - 145 * 4.6 * z
        dy = Dyn(); dy.line([(sx + 10, max(330, sy)), (680, 470)], OCKER, 3, int(230 * b)); dy.draw(fr)
        label(fr, 'IRON SPEAR TIP  ≈ 7 KG', 480, 450, b, CREME, 30)
        label(fr, 'A SHIELD BEARER IN FRONT', 480, 520, b * ease((t - wort('shield', 28) + .3) / .5), OCKER, 30)
    return fr


MASS_Y0, MASS_PX = 900, 175   # Boden, Pixel pro Meter


def mensch_mass(dy, x, hoehe, col, a, gross=False):
    s = hoehe * MASS_PX / 104
    if gross: goliat(dy, x, MASS_Y0, s, 'steh', 0, -1, col, a, schuppen=.6, traeger=False, speer=False)
    else: krieger(dy, x, MASS_Y0, s, 'steh', 0, 1, col, a, helm=None, speer=False)


def massstab(fr, a):
    dy = Dyn(); x = 300
    dy.line([(x, MASS_Y0), (x, MASS_Y0 - 3.05 * MASS_PX)], mix(CREME, (0, 0, 0), .4), 3, int(255 * a))
    for m in range(4):
        y = MASS_Y0 - m * MASS_PX; dy.line([(x - 16, y), (x + 16, y)], mix(CREME, (0, 0, 0), .3), 3, int(255 * a))
    dy.line([(260, MASS_Y0), (1660, MASS_Y0)], mix(CREME, (0, 0, 0), .5), 2, int(255 * a)); dy.draw(fr)
    for m in range(4): put(fr, sprite(((f'{m} M', CREME),), K.SANS, 24, 3), MASS_Y0 - m * MASS_PX, a, cx=240, links=False)


def s_hoehe(t, lt, D):
    """Satz 29-32: Wie groß? 6 Ellen und eine Spanne = fast 3 m (Elle erklärt); unmöglich?"""
    fr = _dunkel()
    a = fade(t, T(29) - .2, 1e9)
    massstab(fr, a)
    g = ease((t - wort('6', 30) + .2) / 1.4)
    dy = Dyn()
    if g > 0: mensch_mass(dy, 1150, 1.0 + 1.95 * g, SIL, 255, True)
    dy.draw(fr)
    if g > 0:
        dy = Dyn(); yt = MASS_Y0 - 2.95 * g * MASS_PX; dy.line([(300, yt), (1400, yt)], OCKER, 2, int(200 * fade(t, wort('6', 30), 1e9))); dy.draw(fr)
    headline(fr, t, T(29) - .1, E(29) + .2, (('AND HIS HEIGHT', CREME), ('?', OCKER)), size=84, cy=170, sp=8)
    headline(fr, t, T(30) - .1, E(30) + .3, '6 CUBITS AND A SPAN', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(30) + .3, E(30) + .3, 'MOST BIBLES TODAY', cy=255)
    c = fade(t, T(31) - .2, E(31) + .3)
    if c > 0:   # Elle: Ellbogen bis Fingerspitze
        dy = Dyn(); x0, y0 = 520, 520
        dy.line([(x0, y0), (x0 + 220, y0 - 10)], CREME, 22, int(230 * c))
        for f_ in range(4): dy.line([(x0 + 220, y0 - 16 + f_ * 6), (x0 + 270, y0 - 20 + f_ * 7)], CREME, 5, int(230 * c))
        dy.line([(x0, y0 + 40), (x0 + 270, y0 + 32)], OCKER, 3, int(255 * c)); dy.draw(fr)
        label(fr, '1 CUBIT', x0 + 135, y0 + 76, c, OCKER, 28)
        label(fr, 'ELBOW TO FINGERTIP', x0 + 135, y0 + 116, c, CREME, 24)
        headline(fr, t, wort('almost', 31) - .3, E(31) + .3, '≈ 2.9 METRES', size=96, cy=170, sp=10)
    headline(fr, t, T(32) - .1, 1e9, (('IMPOSSIBLE', OCKER), ('?', CREME)), size=96, cy=170, sp=12)
    return fr


def s_schrift(t, lt, D):
    """Satz 33-35: Älteste Abschriften: Qumran-Rolle, griechische Bibel, Josephus: 4 Ellen und eine Spanne."""
    fr = _dunkel((34, 26, 14))
    headline(fr, t, T(33) - .1, E(33) + .3, 'THE OLDEST COPIES', size=90, cy=170, sp=10)
    a = fade(t, T(34) - .2, 1e9)
    if a > 0:
        dy = Dyn(); schriftrolle(dy, 380, 390, 860, 700, int(255 * a), 7, ease((t - T(34)) / 2)); dy.draw(fr)
        label(fr, 'DEAD SEA SCROLL', 620, 770, a, OCKER, 30)
        label(fr, 'MORE THAN 2,000 YEARS OLD', 620, 815, a, CREME, 24)
    headline(fr, t, T(34) - .1, 1e9, (('4', OCKER), (' CUBITS AND A SPAN', CREME)), size=84, cy=170, sp=8)
    for j, (tit, sub, tok) in enumerate((('GREEK BIBLE', 'OLD TRANSLATION', 'Greek'), ('JOSEPHUS', 'JEWISH HISTORIAN', 'Josephus'))):
        b = fade(t, wort(tok, 35) - .3, 1e9)
        if b > 0:
            dy = Dyn(); cx = 1180 + j * 360
            dy.poly([(cx - 90, 420), (cx + 90, 420), (cx + 90, 660), (cx - 90, 660)], mix(PERGAMENT, (0, 0, 0), .2), int(235 * b))
            for i in range(6): dy.line([(cx - 64, 460 + i * 34), (cx + 64 - (30 if i % 2 else 0), 460 + i * 34)], mix(PERGAMENT, TINTE, .5), 3, int(235 * b))
            dy.draw(fr)
            label(fr, tit, cx, 720, b, OCKER, 30); label(fr, sub, cx, 765, b, CREME, 22)
            label(fr, '4 CUBITS', cx, 815, b, CREME, 26)
    return fr


def s_hoehe2(t, lt, D):
    """Satz 36-37: ca. 2 m; Männer damals ca. 1,65 m; trotzdem ein Riese."""
    fr = _dunkel()
    massstab(fr, 1)
    k = ease((t - T(36) + .1) / 1.2)
    dy = Dyn(); mensch_mass(dy, 1150, 2.95 - .9 * k, SIL, 255, True)
    m = fade(t, T(37) - .2, 1e9)
    if m > 0: mensch_mass(dy, 760, 1.65, (92, 82, 72), int(255 * m))
    dy.draw(fr)
    dy = Dyn()
    for hh, al in ((2.05, fade(t, T(36), 1e9)), (1.65, m)):
        y = MASS_Y0 - hh * MASS_PX; dy.line([(300, y), (1400, y)], OCKER, 2, int(200 * al))
    dy.draw(fr)
    headline(fr, t, T(36) - .1, E(36) + .3, '≈ 2 METRES', size=100, cy=170, sp=12)
    label(fr, '≈ 1.65 M', 760, MASS_Y0 - 1.65 * MASS_PX - 40, m, CREME, 28)
    label(fr, '≈ 2 M', 1150, MASS_Y0 - 2.05 * MASS_PX - 40 - 30, fade(t, T(36) + .6, 1e9), OCKER, 28)
    headline(fr, t, wort('giant', 37) - .4, 1e9, 'STILL A GIANT TO THEM', size=84, cy=170, sp=8)
    return fr


def s_angst(t, lt, D):
    """Satz 38-39: Saul und seine Soldaten fürchten sich. Wer stellt sich ihm?"""
    cam = kamera(lt, D, 1.0, 1.14, (-200, 30), (-260, 40))
    fr, L = tal_bild(t, cam)
    dy = Dyn()
    heer(dy, cam, .6, -60, 600, 600, 9, t, .55, 1, 1, 'rund')
    (gx, gy), z = cam.scr(.8, 1000, 850); goliat(dy, gx, gy, 2.4 * z, 'steh', 0, -1, traeger=True)
    dy.draw(fr)
    place(fr, L['fg'], cam, 1.0)
    headline(fr, t, T(38) - .1, E(38) + .3, 'TERRIFIED', size=104, cy=170, sp=16)
    unterzeile(fr, t, T(38) + .3, E(38) + .3, 'SAUL AND HIS SOLDIERS  ·  1 SAMUEL 17:11', cy=255, col=CREME)
    headline(fr, t, T(39) - .1, 1e9, (('SO WHO WOULD FACE HIM', CREME), ('?', OCKER)), size=84, cy=170, sp=8)
    return fr


def s_hirte(t, lt, D):
    """Satz 40-44: Kapitel 4, David, jüngster Sohn Isais, Hirte; Proviant fürs Lager; hört die Herausforderung."""
    L = _bg(L_hirte, 'hirte')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (60, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['land'], cam, .6)
    dy = Dyn()
    geh = t > T(43) - .2
    for k in range(7):
        (x, y), z = cam.scr(.85, 980 + k * 90 + (k % 2) * 30, 900 + (k % 3) * 18); schaf(dy, x, y, 1.6 * z, -1 if k % 2 else 1, ph=t * 2 + k)
    xd = 640 + (380 * ease((t - T(43)) / 4) if geh else 0)
    (x, y), z = cam.scr(1.0, xd, 960)
    david(dy, x, y, 2.8 * z, 'geh' if geh else 'steh', t * 4, 1)
    if not geh: dy.line([(x + 18 * z, y - 2), (x + 26 * z, y - 2.8 * 118 * z)], SIL, 3 * z)   # Hirtenstab
    dy.draw(fr)
    place(fr, L['fg'], cam, 1.0)
    kapitelkarte(fr, t, T(40) - .9, T(40) + 1.0, 4, 'THE SHEPHERD')
    headline(fr, t, T(40) + 1.1, E(40) + .2, 'NOT A SOLDIER', size=90, cy=170, sp=12)
    etikett(fr, t, T(41) - .1, E(42) + .3, 'DAVID', 'YOUNGEST OF 8 SONS OF JESSE  ·  BETHLEHEM')
    a = fade(t, T(43) - .1, E(43) + .3)
    if a > 0:
        dy = Dyn(); K.icon(dy, 'brot', 860, 190, 1.0, CREME, int(235 * a)); dy.circ((1060, 190), 30, (220, 206, 170), int(235 * a)); dy.draw(fr)
        label(fr, 'BREAD', 860, 255, a, OCKER, 26); label(fr, 'CHEESE', 1060, 255, a, OCKER, 26)
    headline(fr, t, T(44) - .1, 1e9, 'HE HEARS THE CHALLENGE', size=80, cy=170, sp=8)
    return fr


def s_ruestung(t, lt, D):
    """Satz 45-46: Sauls Rüstung und Schwert, David kann kaum gehen, legt sie ab."""
    fr = _dunkel((30, 22, 14))
    dy = Dyn()
    x, y, s = 960, 900, 4.2
    ab = ease((t - wort('off', 46) + .3) / .9) if t > T(46) else 0
    hc = david(dy, x + 12 * math.sin(t * 5) * (1 - ab) * (t > T(46)), y, s, 'steh', 0, 1, tasche=False)
    col = mix(SIL, BRONZE, .35)
    if t > T(45) - .2:
        al = int(255 * fade(t, T(45) - .2, 1e9))
        drop = ab * 260
        dy.poly([(hc[0] - 14 * s, hc[1] + 12 * s + drop), (hc[0] + 14 * s, hc[1] + 12 * s + drop), (hc[0] + 17 * s, hc[1] + 52 * s + drop), (hc[0] - 17 * s, hc[1] + 52 * s + drop)], col, al)
        hy = drop * 1.2
        dy.poly([(hc[0] + u * s, hc[1] + v * s + hy) for u, v in ((-11, 1), (11, 1), (10, -7), (6, -12), (0, -14), (-6, -12), (-10, -7))], col, al)
        dy.line([(hc[0] + 22 * s, hc[1] + 40 * s + drop * .6), (hc[0] + 30 * s, hc[1] + 92 * s + drop * .6)], col, 4 * s, al)
    dy.draw(fr)
    headline(fr, t, T(45) - .1, E(45) + .3, "KING SAUL'S ARMOUR", size=84, cy=170, sp=8)
    headline(fr, t, T(46) - .1, 1e9, (('TOO HEAVY  ·  ', CREME), ('OFF AGAIN', OCKER)), size=84, cy=170, sp=8)
    return fr


def s_bach(t, lt, D):
    """Satz 47-50: Bach, 5 glatte Steine, Schleuder; Junge mit Spielzeug gegen Soldaten?"""
    fr = _dunkel((20, 26, 30))
    if t < T(49) - .2:
        dy = Dyn()
        for k in range(5): welle(dy, 160, 1760, 640 + k * 38, 6, t + k * .7, (70, 86, 104), 160, 3)
        for k in range(5):
            al = fade(t, T(47) + .5 + k * .35, 1e9, .3)
            if al > 0: stein(dy, 640 + k * 160, 760 - 40 * (1 - ease((t - T(47) - .5 - k * .35) / .4)), 46, (150, 144, 134), int(255 * al), seed=k)
        dy.draw(fr)
        headline(fr, t, T(47) + .4, E(47) + .3, (('5', OCKER), (' SMOOTH STONES', CREME)), size=96, cy=420, sp=10)
        headline(fr, t, T(47) - .1, E(47) + .3, 'FROM THE STREAM', size=80, cy=170, sp=8)
        a = fade(t, T(48) - .2, 1e9)
        if a > 0:
            dy = Dyn(); dy.line([(620, 420), (900, 500)], CREME, 4, int(255 * a)); dy.line([(1300, 420), (1020, 500)], CREME, 4, int(255 * a))
            dy.poly([(900, 500), (1020, 500), (990, 540), (930, 540)], (150, 120, 84), int(255 * a)); dy.draw(fr)
            headline(fr, t, T(48) - .1, 1e9, "A SHEPHERD'S SLING", size=80, cy=170, sp=8)
        return fr
    L = _bg(L_tal, 'tal')
    cam = kamera(t - T(49) + .2, 6, 1.0, 1.06)
    fr, L = tal_bild(t, cam)
    dy = Dyn()
    (x, y), z = cam.scr(1.0, 640, 960); david(dy, x, y, 2.4 * z, 'steh', 0, 1, schleuder=None)
    (x, y), z = cam.scr(1.0, 1240, 960); goliat(dy, x, y, 4.4 * z, 'steh', 0, -1, traeger=False)
    dy.draw(fr)
    headline(fr, t, T(49) - .1, E(49) + .3, (('A BOY WITH A TOY', CREME), ('?', OCKER)), size=84, cy=170, sp=8)
    headline(fr, t, T(50) - .1, 1e9, (('WAS A SLING REALLY A TOY', CREME), ('?', OCKER)), size=80, cy=170, sp=8)
    return fr


def s_schleuder(t, lt, D):
    """Satz 51-52: Kapitel 5, die Schleuder: Tasche an 2 Schnüren, schwingen, loslassen."""
    fr = _dunkel((26, 22, 18))
    hx, hy = 700, 600
    sa = fade(t, T(51) + 1.0, 1e9, .5, 0)
    if t < wort('let', 52) - .1:
        if t > T(52):
            sp = 1.5 + 8 * ease((t - T(52)) / 1.0); q = .25 + (t - T(52)) * sp
        else: q = .25
        r = 360; px, py = hx + r * math.cos(q), hy + r * .45 * math.sin(q)
        dy = Dyn()
        nx, ny = -math.sin(q) * 9, math.cos(q) * 9
        dy.line([(hx, hy - 4), (px + nx, py + ny - 4)], CREME, 4, int(255 * sa)); dy.line([(hx, hy + 4), (px - nx, py - ny + 4)], CREME, 4, int(255 * sa))
        dy.circ((px, py), 34, (150, 120, 84), int(255 * sa))
        stein(dy, px, py - 4, 18, (170, 164, 154), int(255 * sa)); dy.circ((hx, hy), 18, CREME, int(255 * sa)); dy.draw(fr)
        a2 = fade(t, T(51) + 1.0, T(52) + .2)
        if a2 > 0:
            label(fr, 'POUCH', px, py + 80, a2, OCKER, 30)
            label(fr, '2 CORDS', (hx + px) / 2, (hy + py) / 2 - 60, a2, OCKER, 30)
            label(fr, 'HAND', hx, hy + 60, a2, CREME, 24)
    else:
        k = (t - wort('let', 52) + .1) / .9
        dy = Dyn(); dy.line([(hx, hy), (hx + 160, hy + 260)], CREME, 4); dy.circ((hx, hy), 18, CREME)
        x = hx + 360 + 900 * k; y = hy - 60 * math.sin(min(1, k) * math.pi)
        for j in range(6): dy.circ((x - j * 40, y + j * 2), 14 - j * 2, OCKER, int(200 * (1 - j / 6)))
        if x < W + 40: stein(dy, x, y, 16, (170, 164, 154))
        dy.draw(fr)
    kapitelkarte(fr, t, T(51) - .9, T(51) + 1.1, 5, 'THE SLING')
    headline(fr, t, T(51) + 1.2, E(51) + .3, 'A POUCH ON 2 CORDS', size=84, cy=170, sp=8)
    headline(fr, t, T(52) - .1, 1e9, (('SWING  ·  ', CREME), ('LET GO', OCKER)), size=90, cy=170, sp=10)
    return fr


def s_schleuderer(t, lt, D):
    """Satz 53-56: Schleuderer in Heeren; 700 aus Benjamin (Richter 20,16); Lachisch-Relief; ca. 100 km/h."""
    if t < T(55) - .2:
        cam = kamera(lt, D, 1.0, 1.08)
        fr, L = tal_bild(t, cam)
        dunkel_ueber(fr, 1, 60)
        dy = Dyn()
        for row in range(3):
            for i in range(11):
                (x, y), z = cam.scr(1.0, 160 + i * 160 + row * 50, 960 - row * 60)
                david(dy, x, y, (2.3 - row * .35) * z, 'steh', 0, 1, mix(SIL, (40, 34, 34), row * .3), schleuder=t * 9 + i + row, tasche=True)
        dy.draw(fr)
        headline(fr, t, T(53) - .1, E(53) + .3, 'WHOLE UNITS OF SLINGERS', size=80, cy=170, sp=8)
        headline(fr, t, T(54) - .1, 1e9, '700 SLINGERS OF BENJAMIN', size=80, cy=170, sp=8)
        unterzeile(fr, t, wort('hair', 54) - .4, 1e9, '"COULD HIT A HAIR AND NOT MISS"  ·  JUDGES 20:16', cy=255, col=CREME)
        return fr
    fr = _dunkel((40, 30, 18))
    if t < T(56) - .2:
        dy = Dyn(); dy.poly([(260, 360), (1660, 360), (1660, 860), (260, 860)], RELIEF)
        for row in range(1, 3): dy.line([(260, 360 + row * 166), (1660, 360 + row * 166)], RELIEF_D, 2)
        for i in range(9): david(dy, 360 + i * 150, 840, 2.1, 'steh', 0, 1, RELIEF_D, schleuder=1.2 + i * .4, tasche=True)
        for i in range(7): krieger(dy, 420 + i * 180, 670, 1.3, 'geh', i, 1, RELIEF_D, helm='kamm')
        dy.draw(fr)
        etikett(fr, t, T(55) - .1, 1e9, 'SIEGE OF LACHISH  ·  701 BC', 'ASSYRIAN WALL CARVINGS  ·  ILLUSTRATION')
        return fr
    zaehler(fr, t, T(56) + .2, 1e9, 100, dauer=1.8, prefix='≈ ', suffix=' KM/H', size=150, cy=520)
    headline(fr, t, T(56) - .1, 1e9, 'EXPERIMENTS SUGGEST', size=80, cy=170, sp=8)
    a = fade(t, T(56) + .6, 1e9)
    if a > 0:
        dy = Dyn(); k = ((t - T(56)) * .9) % 1
        for j in range(7): dy.circ((300 + 1320 * k - j * 50, 700), 16 - j * 2, OCKER, int(220 * a * (1 - j / 7)))
        stein(dy, 300 + 1320 * k, 700, 18, (170, 164, 154), int(255 * a)); dy.draw(fr)
    return fr


def s_kampf(t, lt, D):
    """Satz 57-61: Der Kampf laut Bibel: Goliat höhnt, David läuft, Stein, Goliat fällt, die Philister fliehen."""
    cam = kamera(lt, D, 1.08, 1.0, (0, 20), (0, 0))
    fr, L = tal_bild(t, cam)
    dy = Dyn()
    flucht = t > T(61) - .1
    heer(dy, cam, .6, 1320, 1980, 600, 9, t, .55, 2, 1 if flucht else -1, 'feder', pose='geh' if flucht else 'steh', tempo=1.2 if flucht else 0, t0=T(61))
    heer(dy, cam, .6, -60, 600, 600, 9, t, .55, 1, 1, 'rund')
    fall = ease((t - wort('falls', 60) + .4) / .9) if t > T(60) else 0
    gx0 = 1300 - (60 * ease((t - T(58)) / 3) if t > T(58) else 0)
    (gx, gy), z = cam.scr(1.0, gx0, 880)
    if fall <= 0:
        goliat(dy, gx, gy, 3.8 * z, 'geh' if T(58) < t < T(59) + 1 else 'steh', t * 3, -1, traeger=False)
    else:   # fällt nach vorn aufs Gesicht (1 Sam 17,49), ohne Einzelheiten
        gi = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = Dyn(); goliat(gd, gx, gy, 3.8 * z, 'steh', 0, -1, traeger=False); gd.draw(gi)
        fr.alpha_composite(gi.rotate(84 * fall, center=(gx, gy), resample=Image.BICUBIC))
    lauf = T(59) - .2 < t < wort('go', 59) + .2
    xd0 = 640 + (80 * ease((t - T(59)) / 1.6) if t > T(59) else 0)
    (x, y), z = cam.scr(1.0, xd0, 880)
    q = t * 14 if t > wort('sling', 59) - .4 and t < wort('go', 59) else None
    david(dy, x, y, 2.4 * z, 'geh' if lauf else 'steh', t * 6, 1, schleuder=q)
    if wort('go', 59) < t < wort('forehead', 60) + .2:
        k = (t - wort('go', 59)) / (wort('forehead', 60) - wort('go', 59) + .2)
        sx = x + (gx - x) * k; sy = (y - 2.4 * z * 110) + ((gy - 3.8 * z * 112) - (y - 2.4 * z * 110)) * k - 40 * math.sin(k * math.pi)
        for j in range(5): dy.circ((sx - j * 24, sy + j * 2), 7 - j, OCKER, int(200 * (1 - j / 5)))
    dy.draw(fr)
    place(fr, L['fg'], cam, 1.0)
    STAUB.draw(fr, t, .4 + .6 * fall, flick=False)
    etikett(fr, t, T(57) - .1, E(58) + .3, 'THE BIBLE TELLS', '1 SAMUEL 17:41-52')
    headline(fr, t, wort('forehead', 60) - .2, E(60) + .3, 'ONE STONE', size=96, cy=170, sp=12)
    headline(fr, t, T(61) - .1, 1e9, 'THE PHILISTINES RUN', size=84, cy=170, sp=8)
    return fr


def s_bibel_vs(t, lt, D):
    """Satz 62-63: Was die Bibel erzählt - was haben Archäologen gefunden?"""
    fr = _dunkel()
    a = fade(t, T(62) - .2, 1e9)
    dy = Dyn()
    dy.poly([(470, 420), (690, 400), (690, 700), (470, 720)], (110, 60, 40), int(255 * a)); dy.poly([(690, 400), (910, 420), (910, 720), (690, 700)], (96, 52, 36), int(255 * a))
    dy.line([(690, 400), (690, 700)], (60, 34, 24), 4, int(255 * a))
    b = fade(t, T(63) - .2, 1e9)
    if b > 0:   # Kelle der Archäologen
        dy.poly([(1260, 640), (1460, 480), (1500, 520), (1300, 680)], (160, 160, 168), int(255 * b))
        dy.line([(1480, 500), (1600, 400)], (100, 70, 44), 16, int(255 * b))
    dy.draw(fr)
    label(fr, 'THE BIBLE TELLS', 690, 790, a, OCKER, 32)
    label(fr, 'ARCHAEOLOGISTS FIND', 1420, 790, b, OCKER, 32)
    headline(fr, t, T(62) - .1, 1e9, (('TWO DIFFERENT QUESTIONS', CREME),), size=76, cy=170, sp=8)
    return fr


def s_tell(t, lt, D):
    """Satz 64-66: Kapitel 6, Tell es-Safi seit 1996 (Aren Maeir) = Gat; im 10./9. Jh. eine der größten Städte."""
    L = _bg(L_tell, 'tell')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (0, -30))
    fr = grund(L['sky'], cam, .05); place(fr, L['land'], cam, .6)
    dy = Dyn()
    for k, (u, pose) in enumerate(((820, 'hau'), (880, 'steh'), (1040, 'hau'), (1110, 'trag'), (1200, 'zeig'))):
        (x, y), z = cam.scr(.6, u, 516); figur(dy, x, y, .9 * z, pose, t * 4 + k, -1 if k % 2 else 1, SIL, kilt=False)
    dy.draw(fr)
    kapitelkarte(fr, t, T(64) - .9, T(64) + 1.2, 6, 'THE EVIDENCE')
    etikett(fr, t, T(64) + 1.3, E(64) + .3, 'TELL ES-SAFI, ISRAEL', 'DIGGING SINCE 1996  ·  ARCHAEOLOGIST AREN MAEIR')
    headline(fr, t, T(65) - .1, E(65) + .3, (('= ANCIENT ', CREME), ('GATH', OCKER)), size=96, cy=170, sp=12)
    headline(fr, t, T(66) - .1, 1e9, '10TH AND 9TH CENTURIES BC', size=76, cy=170, sp=8)
    unterzeile(fr, t, wort('biggest', 66) - .3, 1e9, 'ONE OF THE BIGGEST CITIES IN THE REGION', cy=255)
    return fr


def s_scherbe(t, lt, D):
    """Satz 67-69: 2005, Scherbe mit den Namen ALWT und WLT; klingt wie Goliat; nicht der Riese selbst."""
    fr = _dunkel((36, 24, 14))
    a = fade(t, T(67) - .2, 1e9)
    dy = Dyn()
    pts = [(700, 380), (1000, 350), (1220, 420), (1260, 600), (1140, 760), (860, 780), (690, 640)]
    dy.poly([(x + 8, y + 10) for x, y in pts], TON_D, int(255 * a)); dy.poly(pts, TON, int(255 * a))
    k = ease((t - T(67) - .6) / 1.6)
    r = np.random.default_rng(4)
    for i in range(int(9 * k)):   # eingeritzte Zeichen (Darstellung, kein echter Schriftzug)
        x = 780 + i * 46; y = 520 + r.uniform(-14, 14)
        dy.line([(x, y - 24), (x + r.uniform(-10, 10), y + 24)], TINTE, 4, int(230 * a))
        dy.line([(x - 10, y + r.uniform(-10, 10)), (x + 12, y + r.uniform(-10, 10))], TINTE, 4, int(230 * a))
    dy.draw(fr)
    label(fr, 'ILLUSTRATION', 980, 820, a * .7, (150, 140, 124), 20)
    headline(fr, t, T(67) - .1, E(67) + .3, '2005  ·  A BROKEN PIECE OF POTTERY', size=66, cy=170, sp=6)
    b = fade(t, T(68) - .2, 1e9)
    if b > 0:
        put(fr, sprite((('ALWT', OCKER), ('   ·   ', CREME), ('WLT', OCKER)), K.SERIF, 72, 8), 640, b, cx=980)
    headline(fr, t, T(68) - .1, E(68) + .3, (('ALWAT  ·  WALAT  ', CREME), ('≈ GOLIATH', OCKER)), size=76, cy=170, sp=8)
    headline(fr, t, T(69) - .1, 1e9, 'NOT THE GIANT', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('names', 69) - .3, 1e9, 'BUT NAMES LIKE HIS WERE USED IN GATH', cy=255)
    return fr


def s_festung(t, lt, D):
    """Satz 70-72: Khirbet Qeiyafa über dem Tal Ela, um 1000 v. Chr.; wer sie baute, ist umstritten."""
    L = _bg(L_festung, 'festung')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (40, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['land'], cam, .6)
    etikett(fr, t, T(70) - .1, E(70) + .3, 'KHIRBET QEIYAFA', 'FORTRESS ABOVE THE VALLEY OF ELAH')
    headline(fr, t, T(71) - .1, E(71) + .3, '≈ 1000 BC', size=100, cy=170, sp=12)
    unterzeile(fr, t, wort('time', 71) - .4, E(71) + .3, 'ABOUT THE TIME THE BIBLE PLACES DAVID', cy=255)
    headline(fr, t, T(72) - .1, 1e9, (('WHO BUILT IT', CREME), ('?', OCKER)), size=90, cy=170, sp=10)
    unterzeile(fr, t, T(72) + .4, 1e9, 'EXPERTS STILL ARGUE', cy=255, col=CREME)
    return fr


def stele(dy, cx, cy, s, a, k=1.0, hl=0.):
    pts = [(cx - 170 * s, cy - 200 * s), (cx + 120 * s, cy - 230 * s), (cx + 190 * s, cy - 60 * s), (cx + 160 * s, cy + 200 * s), (cx - 180 * s, cy + 210 * s), (cx - 210 * s, cy)]
    dy.poly([(x + 10, y + 12) for x, y in pts], (30, 28, 28), a); dy.poly(pts, (92, 88, 82), a)
    r = np.random.default_rng(9)
    for row in range(int(9 * k)):
        y = cy - 160 * s + row * 38 * s
        for i in range(12):
            x = cx - 150 * s + i * 26 * s
            if (row == 4 and 2 <= i <= 8): continue
            if abs(x - cx) > 150 * s - abs(row - 4) * 6 * s: continue
            dy.line([(x, y - 8 * s), (x + r.uniform(-6, 6) * s, y + 8 * s)], (40, 38, 36), 2.6 * s, a)
    if hl > 0:
        y = cy - 160 * s + 4 * 38 * s
        dy.poly([(cx - 104 * s, y - 16 * s), (cx + 66 * s, y - 16 * s), (cx + 66 * s, y + 16 * s), (cx - 104 * s, y + 16 * s)], OCKER, int(a * hl * .85))


def s_stele(t, lt, D):
    """Satz 73-75: Tel-Dan-Stele 1993, 'House of David', 9. Jh. v. Chr., feindlicher König; Davids Königshaus war real."""
    fr = _dunkel((30, 26, 20))
    a = fade(t, T(73) - .2, 1e9)
    hl = ease((t - wort('House', 73) + .2) / .6) if t > T(73) else 0
    dy = Dyn(); stele(dy, 760, 610, 1.4, int(255 * a), ease((t - T(73)) / 1.5), hl); dy.draw(fr)
    if hl > 0:
        label(fr, '"HOUSE OF DAVID"', 1350, 520, hl, OCKER, 44)
        label(fr, 'ARAMAIC INSCRIPTION', 1350, 580, hl, CREME, 26)
    etikett(fr, t, T(73) - .1, E(73) + .3, 'TEL DAN, NORTHERN ISRAEL', 'FOUND 1993  ·  ILLUSTRATION')
    headline(fr, t, T(74) - .1, E(74) + .3, '9TH CENTURY BC', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('enemy', 74) - .3, E(74) + .3, 'CARVED BY AN ENEMY KING', cy=255)
    headline(fr, t, T(75) - .1, 1e9, (("DAVID'S FAMILY OF KINGS ", CREME), ('WAS REAL', OCKER)), size=72, cy=170, sp=6)
    return fr


def s_beweis(t, lt, D):
    """Satz 76-80: Beweist das den Kampf? Nein: 2 Sam 21,19 Elhanan; 1 Chr 20,5; Geschichte wuchs mit der Zeit."""
    fr = _dunkel()
    headline(fr, t, T(76) - .1, E(76) + .3, (('DOES THAT PROVE THE FIGHT', CREME), ('?', OCKER)), size=76, cy=170, sp=6)
    headline(fr, t, T(77) - .1, E(77) + .3, 'NO', size=130, cy=170, sp=16, col=OCKER)
    unterzeile(fr, t, wort('reason', 77) - .3, E(77) + .3, 'THE REASON IS IN THE BIBLE ITSELF', cy=270, col=CREME, size=38)
    for j, (n, ref, z1, z2, tt) in enumerate((('2 SAMUEL 21:19', 'SECOND BOOK OF SAMUEL', 'ELHANAN', 'KILLED GOLIATH OF GATH', 78),
                                              ('1 CHRONICLES 20:5', 'A LATER BOOK', 'ELHANAN', "KILLED GOLIATH'S BROTHER", 79))):
        al = fade(t, T(tt) - .2, T(80) - .1)
        if al <= 0: continue
        cx = 600 + j * 720
        dy = Dyn(); schriftrolle(dy, cx - 300, 400, cx + 300, 640, int(255 * al), 0); dy.draw(fr)
        put(fr, sprite(((n, TINTE),), K.SERIF, 38, 2, shadow=False), 470, al, cx=cx)
        put(fr, sprite(((z1, ROT),), K.SANS, 40, 4, shadow=False), 540, al, cx=cx)
        put(fr, sprite(((z2, TINTE),), K.SANS, 26, 3, shadow=False), 595, al, cx=cx)
        label(fr, ref, cx, 700, al, OCKER, 26)
    headline(fr, t, T(78) - .1, E(79) + .3, 'A LIST OF HEROES', size=80, cy=170, sp=8)
    a = fade(t, T(80) - .2, 1e9)
    if a > 0:
        dunkel_ueber(fr, a, 170)
        headline(fr, t, T(80) - .1, 1e9, 'TOLD IN DIFFERENT WAYS', size=84, cy=480, sp=8)
        headline(fr, t, wort('grew', 80) - .3, 1e9, (('AND IT ', CREME), ('GREW OVER TIME', OCKER)), size=84, cy=590, sp=8)
    return fr


def s_antwort(t, lt, D):
    """Satz 81-84: Kapitel 7, Antwort: Die Welt der Geschichte ist echt; der Zweikampf steht nur in der Bibel."""
    fr = _dunkel()
    kapitelkarte(fr, t, T(81) - .9, T(81) + 1.1, 7, 'THE ANSWER')
    headline(fr, t, T(82) - .1, E(82) + .3, (('THE WORLD OF THE STORY IS ', CREME), ('REAL', OCKER)), size=72, cy=170, sp=6)
    items = [('THE VALLEY', 'valley'), ('THE PHILISTINES', 'Philistines'), ('GATH', 'Gath'), ('SLINGS', 'slings'), ("KING DAVID'S FAMILY", 'family')]
    for j, (txt, tok) in enumerate(items):
        al = fade(t, wort(tok, 82) - .3, E(82) + .3)
        if al <= 0: continue
        y = 360 + j * 96
        dy = Dyn(); haken(dy, 700, y, 1.6, OCKER, int(255 * al)); dy.draw(fr)
        put(fr, sprite(((txt, CREME),), K.SANS, 44, 5), y, al, cx=780, links=True)
    a = fade(t, T(83) - .2, 1e9)
    if a > 0:
        headline(fr, t, T(83) - .1, 1e9, (('THE DUEL: ', CREME), ('ONLY IN THE BIBLE', OCKER)), size=76, cy=170, sp=6)
        dy = Dyn(); david(dy, 820, 860, 2.2, 'steh', 0, 1, mix(SIL, CREME, .3), int(255 * a)); goliat(dy, 1100, 860, 3.8, 'steh', 0, -1, mix(SIL, CREME, .3), int(255 * a), traeger=False, speer=False); dy.draw(fr)
    b = fade(t, T(84) - .2, 1e9)
    if b > 0:
        label(fr, 'NOT PROVEN', 440, 560, b, OCKER, 52)
        label(fr, 'NOT DISPROVEN', 1500, 560, b * ease((t - wort('disprove', 84) + .3) / .5), OCKER, 52)
    return fr


def s_glaube(t, lt, D):
    """Satz 85-86: Für Gläubige ging es nie um die Größe; 'the battle is the Lord's'."""
    L = _bg(L_tal_abend, 'talabend')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (0, -30))
    fr = grund(L['sky'], cam, .05); place(fr, L['land'], cam, .6)
    dy = Dyn()
    (x, y), z = cam.scr(.6, 840, 880); david(dy, x, y, 1.8 * z, 'steh', 0, 1)
    (x, y), z = cam.scr(.6, 1120, 880); goliat(dy, x, y, 3.8 * z, 'steh', 0, -1, traeger=False, speer=False)
    dy.draw(fr)
    headline(fr, t, T(85) - .1, E(85) + .3, 'FOR BELIEVERS', size=90, cy=170, sp=12)
    unterzeile(fr, t, wort('never', 85) - .2, E(85) + .3, "THE POINT WAS NEVER THE GIANT'S HEIGHT", cy=255, col=CREME)
    headline(fr, t, T(86) - .1, 1e9, '"THE BATTLE IS THE LORD\'S"', size=80, cy=170, sp=6, col=OCKER)
    unterzeile(fr, t, T(86) + .5, 1e9, '1 SAMUEL 17:47', cy=255, col=CREME)
    return fr


def s_twist(t, lt, D):
    """Satz 87-90: Twist: Gat um 830 v. Chr. von Hasaël (Aram) zerstört, Belagerungsgraben; Hasaël und der Tel-Dan-Stein."""
    if t < T(90) - .2:
        L = _bg(L_stadt_feuer, 'stadtfeuer')
        cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
        fr = grund(L['sky'], cam, .05); place(fr, L['land'], cam, .6)
        f = fade(t, T(88) - .2, 1e9)
        RAUCH.draw(fr, t, .8 * f, flick=False); FUNKEN.draw(fr, t, f)
        g = fade(t, T(89) - .2, 1e9)
        if g > 0:   # Belagerungsgraben um die Stadt
            k = ease((t - T(89)) / 2.0)
            q = [(960 + 820 * math.cos(u), 780 + 90 * math.sin(u)) for u in np.linspace(math.pi, math.pi + 2 * math.pi * k, 60)]
            dy = Dyn()
            if len(q) > 1: dy.line(q, OCKER, 6, int(230 * g))
            dy.draw(fr)
            label(fr, 'SIEGE TRENCH', 960, 900, g * k, OCKER, 30)
        headline(fr, t, T(87) - .1, E(87) + .3, 'ONE MORE TWIST', size=96, cy=170, sp=12, col=OCKER)
        etikett(fr, t, T(88) - .1, 1e9, 'GATH  ·  ≈ 830 BC', 'DESTROYED BY HAZAEL, KING OF ARAM')
        return fr
    fr = _dunkel((30, 26, 20))
    dy = Dyn(); stele(dy, 760, 580, 1.2, 255, 1, 1); dy.draw(fr)
    headline(fr, t, T(90) - .1, 1e9, 'THE SAME ENEMY KING?', size=84, cy=170, sp=8)
    label(fr, 'HAZAEL OF ARAM', 1350, 520, fade(t, T(90) + .2, 1e9), OCKER, 44)
    label(fr, 'MANY HISTORIANS THINK SO', 1350, 580, fade(t, T(90) + .6, 1e9), CREME, 26)
    return fr


def s_name(t, lt, D):
    """Satz 91-94: Babylonier zerstören die letzten Philisterstädte; der Name bleibt: Herodot, Palaistine, Palestine."""
    v = ansicht_zw(V_LEVANTE, Ansicht(31.8, 35.0, 300), ease3(lt / D))
    weg = ease((t - T(91) - .8) / 1.6)
    namen = [('GAZA', 'l'), ('ASHKELON', 'l'), ('ASHDOD', 'l'), ('EKRON', 'r'), ('GATH', 'r')]
    pk = [ort(n, 1 - weg, s, CREME) for n, s in namen]
    geb = [(PHILISTAEA, ROT, 1 - weg, None, .6)]
    tx = []
    a = fade(t, wort('Palaistine', 93) - .3, wort('Palestine', 94) - .35, .45, .3)
    if a > 0: tx.append(('PALAISTINE', (32.2, 34.9), a, OCKER, 40))
    b = fade(t, wort('Palestine', 94) - .05, 1e9, .4, .45)
    if b > 0: tx.append(('PALESTINE', (32.2, 34.9), b, OCKER, 40))
    fr = M.karte(v, geb, (), pk, texte=tx)
    headline(fr, t, T(91) - .1, E(91) + .3, 'THE BABYLONIANS', size=84, cy=170, sp=10)
    unterzeile(fr, t, T(91) + .4, E(91) + .3, 'DESTROY THE LAST PHILISTINE CITIES  ·  ≈ 604 BC', cy=255, col=CREME)
    headline(fr, t, T(92) - .1, E(92) + .3, (('BUT THEIR ', CREME), ('NAME', OCKER), (' DID NOT', CREME)), size=84, cy=170, sp=8)
    headline(fr, t, T(93) - .1, E(93) + .3, 'HERODOTUS', size=84, cy=170, sp=10)
    unterzeile(fr, t, T(93) + .3, E(93) + .3, 'GREEK WRITER  ·  ≈ 450 BC', cy=255, col=CREME)
    headline(fr, t, T(94) - .1, 1e9, 'NAMED AFTER THE PHILISTINES', size=76, cy=170, sp=6)
    return fr


def s_ausblick(t, lt, D):
    """Satz 95-96: nächstes Video (Napoleons Rückzug), Abo-Hinweis."""
    fr = _dunkel((26, 28, 36))
    SCHNEE = Particles(120, 8, 1.6, 40, -30, 20, 90, col=(230, 230, 236), blur=1)
    SCHNEE.draw(fr, t, 1, flick=False)
    dy = Dyn()
    for k in range(9): krieger(dy, 360 + k * 150, 860 + (k % 2) * 10, 1.6, 'geh', t * 3 + k, -1, SIL, helm=None, speer=k % 3 == 0)
    dy.draw(fr)
    headline(fr, t, T(95) - .2, E(95) + .3, (('NEXT  ', OCKER), ("NAPOLEON'S RETREAT", CREME)), size=80, cy=170, sp=8)
    unterzeile(fr, t, wort('winter', 95) - .4, E(95) + .3, 'WHY IT WAS NOT THE WINTER', cy=255, col=CREME)
    al = fade(t, T(96) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(215 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
K.SZENEN = [
    (0, s_hook, None),
    (st(4, .5), s_titel, ('dunkel', .9)),
    (st(8, 1.0), s_karte_elah, ('dunkel', 1.0)),
    (st(9), s_tal, ('fade', .7)),
    (st(12), s_wort, ('wipe', .6)),
    (st(15, 1.0), s_seevoelker, ('dunkel', 1.0)),
    (st(16), s_relief, ('fade', .7)),
    (st(19), s_staedte, ('wipe', .6)),
    (st(20), s_keramik, ('fade', .6)),
    (st(21), s_dna, ('wipe', .6)),
    (st(24), s_gath, ('fade', .7)),
    (st(26, 1.0), s_goliat, ('dunkel', 1.0)),
    (st(29), s_hoehe, ('fade', .6)),
    (st(33), s_schrift, ('wipe', .6)),
    (st(36), s_hoehe2, ('fade', .6)),
    (st(38), s_angst, ('iris', .8)),
    (st(40, 1.0), s_hirte, ('dunkel', 1.0)),
    (st(45), s_ruestung, ('wipe', .6)),
    (st(47), s_bach, ('fade', .7)),
    (st(51, 1.0), s_schleuder, ('dunkel', 1.0)),
    (st(53), s_schleuderer, ('wipe', .6)),
    (st(57), s_kampf, ('iris', .8)),
    (st(62), s_bibel_vs, ('fade', .7)),
    (st(64, 1.0), s_tell, ('dunkel', 1.0)),
    (st(67), s_scherbe, ('wipe', .6)),
    (st(70), s_festung, ('fade', .7)),
    (st(73), s_stele, ('wipe', .6)),
    (st(76), s_beweis, ('fade', .7)),
    (st(81, 1.0), s_antwort, ('dunkel', 1.0)),
    (st(85), s_glaube, ('fade', .8)),
    (st(87), s_twist, ('iris', .8)),
    (st(91), s_name, ('fade', .8)),
    (st(95, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('tal', L_tal), ('talabend', L_tal_abend), ('hirte', L_hirte), ('tell', L_tell), ('festung', L_festung), ('stadtfeuer', L_stadt_feuer)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
