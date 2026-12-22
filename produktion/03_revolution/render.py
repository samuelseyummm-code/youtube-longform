"""Video 3: The Year France Lost Its King (Französische Revolution) - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/03_revolution/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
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

# ---------- Farben Frankreich 1789 (innerhalb der Marke) ----------
STEIN, STEIN_D = (64, 58, 56), (40, 36, 36)
DACH = (34, 32, 38)
PERGAMENT, TINTE = (196, 180, 148), (60, 46, 36)
BLAU = (92, 124, 168)       # Frankreich auf Karten
NACHT = [(0, (10, 11, 16)), (380, (22, 23, 32)), (620, (44, 40, 46)), (720, (70, 54, 46))]
FEUER = [(0, (14, 10, 12)), (380, (40, 22, 20)), (620, (120, 56, 30)), (720, (170, 80, 36))]
STURM = [(0, (16, 17, 20)), (380, (38, 38, 42)), (620, (60, 56, 56)), (720, (78, 70, 64))]


def st(i, vor=.35): return T(i) - vor


def dunkel_ueber(fr, k, a=150):
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(a * k))))


# ===================== Malwerkzeuge =====================
def palast(p, cx, base, w, h, col=(34, 30, 32), dach=DACH, fenster=.0, seed=0, kante=True):
    """Barockschloss (Front): Flügel, Mittelpavillon mit Kuppeldach, Mansarddach, Fensterreihen."""
    r = np.random.default_rng(seed)
    x0, x1 = cx - w / 2, cx + w / 2
    p.rect(x0, base - h, x1, base, col)
    p.poly([(x0 - 6, base - h), (x1 + 6, base - h), (x1 - 20, base - h - 50), (x0 + 20, base - h - 50)], dach)
    for px in (x0 + 40, x1 - 40):   # Eckpavillons
        p.rect(px - 60, base - h - 30, px + 60, base, mix(col, (0, 0, 0), .1))
        p.poly([(px - 66, base - h - 30), (px + 66, base - h - 30), (px + 40, base - h - 110), (px - 40, base - h - 110)], dach)
    p.rect(cx - 110, base - h - 40, cx + 110, base, mix(col, (0, 0, 0), .05))
    p.poly([(cx - 116, base - h - 40), (cx + 116, base - h - 40), (cx + 70, base - h - 150), (cx, base - h - 175), (cx - 70, base - h - 150)], dach)
    if kante:
        p.line([(x0 - 6, base - h), (x1 + 6, base - h)], mix(col, KANTE, .35), 2)
        p.line([(cx - 116, base - h - 40), (cx - 70, base - h - 150), (cx, base - h - 175), (cx + 70, base - h - 150), (cx + 116, base - h - 40)], mix(dach, KANTE, .4), 2)
    nx = int(w / 46)
    for row in range(2):
        for k in range(nx):
            x = x0 + 26 + k * (w - 52) / max(1, nx - 1); y = base - h + 30 + row * (h * .45)
            lit = r.random() < fenster
            p.rect(x - 9, y, x + 9, y + h * .28, FENSTER if lit else (20, 18, 20), 230 if lit else 255)


def haeuser(p, base, seed, col=SIL, hoehe=1.0, notre_dame=None, x0=-MX, x1=W + MX, fenster=0.):
    """Pariser Häuserzeile: Mansarddächer, Kamine; optional Notre-Dame bei x=notre_dame."""
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        w = r.uniform(60, 130); h_ = r.uniform(80, 170) * hoehe
        if notre_dame is not None and x < notre_dame < x + w + 260:
            nd = notre_dame
            p.rect(nd - 130, base - 300 * hoehe, nd - 50, base, col); p.rect(nd + 50, base - 300 * hoehe, nd + 130, base, col)
            p.rect(nd - 50, base - 230 * hoehe, nd + 50, base, col)
            p.rect(nd + 130, base - 190 * hoehe, nd + 420, base, col)
            p.poly([(nd + 130, base - 190 * hoehe), (nd + 420, base - 190 * hoehe), (nd + 400, base - 230 * hoehe), (nd + 150, base - 230 * hoehe)], col)
            p.poly([(nd + 270, base - 230 * hoehe), (nd + 280, base - 380 * hoehe), (nd + 290, base - 230 * hoehe)], col)
            p.ell(nd, base - 170 * hoehe, 26, 26, mix(col, FENSTER, .25) if fenster else mix(col, (60, 50, 50), .3))
            x = nd + 440; continue
        p.rect(x, base - h_, x + w, base, col)
        p.poly([(x - 3, base - h_), (x + w + 3, base - h_), (x + w - 12, base - h_ - 34), (x + 12, base - h_ - 34)], col)
        for c in range(r.integers(1, 3)):
            cxk = x + r.uniform(16, w - 16); p.rect(cxk - 5, base - h_ - 52, cxk + 5, base - h_ - 20, col)
        if fenster:
            for k in range(int(w // 34)):
                for row in range(int(h_ // 50)):
                    if r.random() < fenster:
                        fx = x + 14 + k * 34; fy = base - h_ + 16 + row * 50
                        p.rect(fx, fy, fx + 10, fy + 18, FENSTER, 200)
        x += w + r.uniform(-4, 6)


def bastille(p, cx, base, col=(30, 27, 28), kante=KANTE):
    """Festung Bastille: Mauer mit acht runden Türmen (fünf sichtbar), Zinnen."""
    p.rect(cx - 600, base - 300, cx + 600, base, col)
    for k, tx in enumerate((-560, -300, 0, 300, 560)):
        x = cx + tx; w = 70 if k in (0, 4) else 80
        p.rect(x - w, base - 370, x + w, base, mix(col, (0, 0, 0), .08))
        for j in range(6): p.rect(x - w + j * w / 3, base - 392, x - w + j * w / 3 + w / 6, base - 370, mix(col, (0, 0, 0), .08))
        p.line([(x + w - 2, base - 370), (x + w - 2, base)], mix(col, kante, .3), 2)
        for row in range(3): p.rect(x - 6, base - 320 + row * 90, x + 6, base - 296 + row * 90, (12, 10, 12))
    for j in range(40): p.rect(cx - 600 + j * 30, base - 316, cx - 600 + j * 30 + 15, base - 300, col)
    p.line([(cx - 600, base - 300), (cx + 600, base - 300)], mix(col, kante, .3), 2)
    p.rect(cx - 70, base - 130, cx + 70, base, (14, 12, 14))      # Tor


def mensch(dy, x, y, s, pose='steh', ph=0., dirn=1, art='mann', col=SIL, a=255, krone_an=False, schwur=False, waffe=None):
    """Figur des 18. Jh.: art = mann (Dreispitz, Rock) | frau (Kleid, Haube) | soldat (Dreispitz, Muskete) | koenig (Perücke, Rock)
    | diener (schlichter Rock, Hut). schwur: rechter Arm erhoben. waffe: 'pike' | 'muskete'."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, kilt=False, a=a)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    lean = .06 if pose == 'geh' else 0
    sx = 32 * math.sin(lean)
    if art == 'frau':
        dy.poly([F(sx - 8, -76), F(sx + 8, -76), F(12, -46), F(25, -2), F(-25, -2), F(-12, -46)], col, a)
        dy.circ(Hd(-2, -2), 10.5 * s, col, a); dy.poly([Hd(-12, -4), Hd(10, -10), Hd(13, -2), Hd(-12, 4)], col, a)
    else:
        dy.poly([F(sx - 9, -76), F(sx + 9, -76), F(14, -26), F(-13, -26)], col, a)
        if art in ('mann', 'soldat', 'diener'):
            dy.poly([Hd(-16, -5), Hd(16, -5), Hd(12, -14), Hd(0, -12), Hd(-12, -14)], col, a)
        if art == 'koenig':
            dy.circ(Hd(-5, 3), 9.5 * s, col, a); dy.circ(Hd(-7, 10), 6 * s, col, a)
    if schwur:
        sh = (hc[0] - dirn * 2 * s, hc[1] + 16 * s)
        dy.line([sh, (sh[0] + dirn * 10 * s, sh[1] - 20 * s), (sh[0] + dirn * 16 * s, sh[1] - 40 * s)], col, 6 * s, a)
    if art == 'soldat' or waffe == 'muskete':
        bx = x - dirn * 6 * s
        dy.line([(bx, y - 22 * s), (bx + dirn * 6 * s, y - 128 * s)], col, 2.8 * s, a)
    elif waffe == 'pike':
        bx = x + dirn * 10 * s
        dy.line([(bx, y - 10 * s), (bx + dirn * 4 * s, y - 150 * s)], col, 2.4 * s, a)
        dy.poly([(bx + dirn * 1 * s, y - 150 * s), (bx + dirn * 7 * s, y - 150 * s), (bx + dirn * 4 * s, y - 168 * s)], col, a)
    if krone_an: krone(dy, hc[0], hc[1] - 10 * s, 1.0 * s, OCKER, a)
    return hc


def krone(dy, cx, cy, s, col=OCKER, a=255):
    dy.poly([(cx - 14 * s, cy), (cx + 14 * s, cy), (cx + 16 * s, cy - 14 * s), (cx + 7 * s, cy - 6 * s), (cx, cy - 16 * s),
             (cx - 7 * s, cy - 6 * s), (cx - 16 * s, cy - 14 * s)], col, a)


def menge(dy, cam, d, x0, x1, base, n, t, s=1.0, seed=0, pose='steh', tempo=0., dirn=1, waffen=.0, frauen=.3, col=SIL, a=255, tiefe=3, t0=0.):
    """Menschenmenge in Reihen (hinten kleiner/dunkler)."""
    r = np.random.default_rng(seed)
    for row in range(tiefe - 1, -1, -1):
        k = 1 - row * .12; c = mix(col, (40, 34, 34), row * .18)
        for i in range(n):
            u = x0 + (x1 - x0) * (i + r.uniform(-.3, .3)) / max(1, n - 1)
            (x, y), z = cam.scr(d, u + dirn * tempo * 30 * (t - t0), base - row * 22)
            if x < -80 or x > W + 80: continue
            art = 'frau' if r.random() < frauen else 'mann'
            wf = 'pike' if r.random() < waffen else None
            mensch(dy, x, y, s * k * z * r.uniform(.92, 1.05), pose, t * 4 + i * 1.3 + row, dirn, art, c, a, waffe=wf)


def pferd(dy, x, y, s, ph=0., dirn=1, col=SIL, a=255):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    for lx, off in ((-36, 0), (-26, math.pi), (24, math.pi), (34, 0)):
        sw = math.sin(ph + off) * 9
        dy.line([F(lx, -48), F(lx + sw * .5, -24), F(lx + sw, 0)], col, 6 * s, a)
    dy.poly([F(-46, -52), F(-38, -72), F(30, -74), F(46, -62), F(42, -46), F(-40, -44)], col, a)
    dy.poly([F(30, -68), F(48, -100), F(58, -108), F(80, -94), F(76, -86), F(60, -90), F(50, -62)], col, a)
    dy.line([F(-46, -66), F(-58, -48), F(-60, -30)], col, 5 * s, a)


def kutsche(dy, x, y, s, t, dirn=1, col=SIL, a=255, pferde=2, tempo=1.0, licht=True):
    """Reisekutsche (Berline) mit Pferden; x = Mitte des Wagens, y = Boden."""
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    ang = t * 3 * tempo
    for u, r in ((-50, 30), (40, 24)):
        c = F(u, -r); pts = [(c[0] + r * s * math.cos(q), c[1] + r * s * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)]
        dy.line(pts, col, 4 * s, a)
        for k in range(6):
            q = ang + k * math.pi / 3; dy.line([c, (c[0] + r * s * math.cos(q), c[1] + r * s * math.sin(q))], col, 1.6 * s, a)
    dy.line([F(-80, -40), F(60, -36)], col, 4 * s, a)
    dy.poly([F(-76, -48), F(36, -48), F(46, -70), F(40, -112), F(-66, -116), F(-82, -86)], col, a)
    dy.poly([F(-60, -124), F(30, -122), F(24, -112), F(-56, -116)], col, a)
    if licht: dy.poly([F(-20, -104), F(14, -104), F(14, -76), F(-20, -76)], FENSTER, int(a * .55))
    dy.line([F(36, -60), F(120, -56)], col, 3 * s, a)
    for i in range(pferde):
        pferd(dy, *F(120 + i * 95, 0), s, t * 6 * tempo + i * 1.1, dirn, col, a)


def pergament(dy, x0, y0, x1, y1, a=255, zeilen=10, k=1.0, col=PERGAMENT, oben=40):
    dy.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, a)
    dy.line([(x0, y0), (x1, y0)], mix(col, (255, 255, 255), .3), 3, a)
    for i in range(int(zeilen * k)):
        y = y0 + oben + i * (y1 - y0 - oben - 30) / zeilen; xr = x1 - 30 - (60 if i % 3 == 2 else 0)
        dy.line([(x0 + 30, y), (xr, y)], mix(col, TINTE, .55), 3, a)


def brot(dy, cx, cy, s, col=(170, 120, 66), a=255):
    dy.poly([(cx - 60 * s, cy + 20 * s), (cx - 52 * s, cy - 8 * s), (cx - 24 * s, cy - 26 * s), (cx + 24 * s, cy - 26 * s), (cx + 52 * s, cy - 8 * s),
             (cx + 60 * s, cy + 20 * s)], col, a)
    for u in (-28, 0, 28): dy.line([(cx + (u - 8) * s, cy - 4 * s), (cx + (u + 8) * s, cy - 18 * s)], mix(col, (255, 230, 180), .4), 3 * s, a)


def balken(fr, t, a, b, x, y, w, h, anteil, col, label, sub=None, wachs=1.0):
    """Waagrechter Balken: Rahmen, gefüllter Anteil (wächst), Beschriftung darüber."""
    al = fade(t, a, b, .4, .45)
    if al <= 0: return
    k = ease((t - a) / wachs) * anteil
    dy = Dyn()
    dy.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (30, 28, 30), int(230 * al))
    if k > 0: dy.poly([(x, y), (x + w * k, y), (x + w * k, y + h), (x, y + h)], col, int(255 * al))
    dy.line([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], mix(CREME, (0, 0, 0), .4), 2, int(255 * al))
    dy.draw(fr)
    put(fr, sprite(((label, CREME),), K.SANS, 34, 4), y - 34, al, cx=x, links=True)
    if sub: put(fr, sprite(((sub, OCKER),), K.SANS, 34, 4), y + h / 2, al * ease((t - a - wachs * .7) / .5), cx=x + w + 30, links=True)


def _dunkel(warm=(30, 20, 12)):
    fr = Image.new('RGBA', (W, H), (18, 16, 18, 255))
    a = np.asarray(fr).astype(np.float32); a[..., :3] += M._noise()[..., None] * 8
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([360, 160, 1560, 1000], fill=255); g = g.filter(ImageFilter.GaussianBlur(160))
    a[..., :3] += (np.asarray(g, np.float32)[..., None] / 255) * np.array(warm); return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# ===================== Ebenen =====================
def L_tuilerien():
    def city(p): haeuser(p, 700, 3, (28, 26, 30), .8, fenster=.05)
    def pal(p):
        palast(p, 960, 800, 1500, 220, (30, 27, 30), fenster=.25, seed=4)
        p.rect(-MX, 800, W + MX, H + MY, (20, 19, 22)); p.line([(-MX, 800), (W + MX, 800)], mix((20, 19, 22), KANTE, .3), 2)
        for k in range(12): p.line([(k * 180 - 100, 800), (k * 180 - 500, H + MY)], (26, 24, 27), 2)
    def zaun(p):
        p.rect(-MX, 905, W + MX, 912, (12, 12, 14))
        for k in range(-6, 120): p.line([(k * 18, 912), (k * 18, 860)], (12, 12, 14), 3); p.poly([(k * 18 - 4, 862), (k * 18 + 4, 862), (k * 18, 850)], (12, 12, 14))
    return {'sky': sky(NACHT, [(1500, 300, 160, 160, (160, 160, 158), .25), (960, 700, 1000, 120, GLUT, .3)]),
            'mond': _p(lambda p: p.ell(1500, 300, 38, 38, MOND)), 'stars': stars(260, 11, 470),
            'city': _p(city), 'pal': _p(pal), 'zaun': _p(zaun),
            'licht': glowlayer([(960, 700, 700, 120, FENSTER, .18)])}


def L_versailles():
    def pal(p):
        palast(p, 960, 760, 1700, 260, (40, 34, 34), (36, 32, 38), fenster=.5, seed=8)
        p.rect(-MX, 760, W + MX, H + MY, (34, 32, 30)); p.line([(-MX, 760), (W + MX, 760)], mix((34, 32, 30), KANTE, .35), 2)
        for k in range(9): f = (k / 9) ** 1.6; p.line([(-MX, 760 + 340 * f), (W + MX, 760 + 340 * f)], (40, 38, 36), 1 + 2 * f)
    def fg(p):
        for x in (60, 360, 1560, 1860):   # beschnittene Bäume im Park
            p.rect(x - 6, 880, x + 6, 1000, (16, 15, 17)); p.poly([(x - 40, 900), (x, 700), (x + 40, 900)], (16, 15, 17))
        p.poly([(-MX, 1000), (W + MX, 990), (W + MX, H + MY), (-MX, H + MY)], (16, 15, 17))
    return {'sky': sky(SKY, [(960, 690, 1100, 160, GLUT, .6)]), 'stars': stars(200, 21, 420), 'pal': _p(pal), 'fg': _p(fg),
            'licht': glowlayer([(960, 640, 900, 140, FENSTER, .2)])}


def L_feld():
    def f(p):
        X, Y = ridge_pts(700, 18, 31, 6); ridge(p, X, Y, (40, 36, 36), mix((40, 36, 36), KANTE, .2), 1.2)
        for x in (300, 360, 1500): p.rect(x - 30, 680, x + 30, 712, (30, 28, 30)); p.poly([(x - 38, 684), (x, 650), (x + 38, 684)], (30, 28, 30))
        p.poly([(1180, 712), (1190, 610), (1200, 712)], (30, 28, 30))   # Kirchturm
        p.poly([(-MX, 730), (W + MX, 715), (W + MX, H + MY), (-MX, H + MY)], (46, 42, 32))
        for k in range(16):   # Ackerfurchen
            f_ = (k / 16) ** 1.7; y = 730 + (H + MY - 730) * f_
            p.line([(-MX, y), (W + MX, y - 12)], (56, 50, 36), 1 + 3 * f_)
    def fg(p): p.poly([(-MX, 990), (700, 975), (1300, 995), (W + MX, 980), (W + MX, H + MY), (-MX, H + MY)], (20, 19, 18))
    return {'sky': sky(STURM, [(1300, 700, 900, 120, GLUT, .25)]), 'feld': _p(f), 'fg': _p(fg)}


def L_paris():
    def s1(p): haeuser(p, 740, 41, (34, 30, 34), .9, notre_dame=1250)
    def s2(p):
        haeuser(p, 860, 42, (18, 16, 18), 1.2, fenster=.08); p.rect(-MX, 860, W + MX, H + MY, (16, 15, 17))
        p.line([(-MX, 860), (W + MX, 860)], mix((16, 15, 17), KANTE, .3), 2)
    return {'sky': sky(SKY, [(900, 690, 1100, 160, GLUT, .55)]), 'stars': stars(160, 43, 400), 's1': _p(s1), 's2': _p(s2)}


def L_paris_feuer():
    def s1(p): haeuser(p, 740, 51, (34, 26, 26), .9, notre_dame=420)
    def s2(p): haeuser(p, 860, 52, (18, 14, 14), 1.2, fenster=.1); p.rect(-MX, 860, W + MX, H + MY, (16, 13, 13))
    return {'sky': sky(FEUER, [(900, 700, 1100, 220, (230, 110, 50), .5)]), 'stars': stars(100, 53, 360), 's1': _p(s1), 's2': _p(s2)}


def L_bastille():
    def b(p):
        bastille(p, 960, 820)
        p.rect(-MX, 820, W + MX, H + MY, (26, 24, 24)); p.line([(-MX, 820), (W + MX, 820)], mix((26, 24, 24), KANTE, .3), 2)
    def s1(p): haeuser(p, 760, 61, (30, 26, 28), .8)
    return {'sky': sky(SKY, [(960, 690, 1100, 170, GLUT, .55)]), 'stars': stars(160, 62, 400), 's1': _p(s1), 'b': _p(b)}


def L_saal():
    def h(p):
        p.rect(-MX, -MY, W + MX, H + MY, (24, 20, 20))
        for x in range(60, 1960, 300):
            p.rect(x - 34, 60, x + 34, 860, (40, 34, 32)); p.line([(x + 32, 60), (x + 32, 860)], mix((40, 34, 32), KANTE, .25), 2)
            p.rect(x + 90, 160, x + 210, 520, (30, 26, 28)); p.rect(x + 100, 170, x + 200, 510, (46, 40, 44))   # hohe Fenster
        p.rect(-MX, 860, W + MX, H + MY, (34, 28, 26)); p.line([(-MX, 860), (W + MX, 860)], mix((34, 28, 26), KANTE, .35), 2)
        for k in range(14): p.line([(k * 160 - 100, 860), (k * 160 - 400, H + MY)], (40, 34, 30), 2)
    return {'halle': _p(h), 'licht': glowlayer([(960, 360, 700, 300, (230, 170, 90), .25)])}


def L_strasse():
    def s(p):
        X, Y = ridge_pts(680, 22, 71, 6); ridge(p, X, Y, (30, 30, 34), mix((30, 30, 34), KANTE, .15), 1.2)
        p.poly([(-MX, 720), (W + MX, 706), (W + MX, H + MY), (-MX, H + MY)], (26, 26, 26))
        p.poly([(-MX, 850), (W + MX, 830), (W + MX, 900), (-MX, 920)], (44, 40, 38))
        p.line([(-MX, 850), (W + MX, 830)], (70, 64, 58), 2)
        for k in range(10): x = -60 + k * 230; p.rect(x - 5, 700, x + 5, 760, (16, 16, 18)); p.ell(x, 680, 46, 60, (16, 16, 18))
    return {'sky': sky(NACHT, [(1600, 260, 150, 150, (160, 160, 158), .3), (600, 690, 800, 100, GLUT, .2)]),
            'mond': _p(lambda p: p.ell(1600, 260, 36, 36, MOND)), 'stars': stars(260, 72, 470), 'land': _p(s)}


def L_stadt():
    def s(p):
        haeuser(p, 860, 81, (24, 22, 26), 1.25, fenster=.15); p.rect(-MX, 860, W + MX, H + MY, (22, 21, 22))
        p.line([(-MX, 860), (W + MX, 860)], mix((22, 21, 22), KANTE, .3), 2)
    return {'sky': sky(NACHT, [(400, 240, 140, 140, (160, 160, 158), .3)]), 'mond': _p(lambda p: p.ell(400, 240, 34, 34, MOND)),
            'stars': stars(220, 82, 450), 's': _p(s), 'licht': glowlayer([(1300, 820, 260, 160, FENSTER, .35)])}


def _bg(fn, name): return K.layers(name, fn)


FUNKEN = Particles(70, 5, 1.8, 30, 10, 24, 120, col=(255, 160, 80), rise=True, blur=1)
HAGEL = Particles(160, 6, 2.0, 520, -60, 6, 150, col=(220, 224, 232), blur=0)
SCHNEE = Particles(120, 8, 1.6, 40, -30, 20, 90, col=(230, 230, 236), blur=1)
REGEN = Particles(150, 9, 1.4, 600, -90, 4, 90, col=(170, 180, 196), blur=0)
RAUCH = Particles(40, 10, 26, 18, 14, 30, 22, col=(120, 110, 104), blur=10, rise=True)


# ===================== Karten =====================
FRANKREICH = [[(51.3, 2.2), (51.08, 2.55), (50.78, 2.65), (50.72, 3.2), (50.4, 3.7), (50.3, 4.2), (50.0, 4.2), (49.9, 4.8), (49.6, 5.5),
               (49.5, 6.4), (49.2, 6.8), (49.1, 7.6), (49.0, 8.2), (48.5, 7.8), (47.6, 7.6), (47.4, 7.0), (46.9, 6.5), (46.4, 6.1),
               (46.2, 5.95), (45.7, 5.8), (45.4, 6.2), (45.1, 6.8), (44.6, 7.0), (44.2, 6.9), (43.9, 7.2), (43.6, 7.1), (42.5, 7.5),
               (42.3, 3.2), (42.5, 1.7), (42.7, 0.6), (42.9, -0.5), (43.3, -1.8), (43.5, -3.5), (48.8, -6.0), (49.9, -2.0), (51.3, 1.5)],
              [(43.1, 9.7), (41.3, 9.7), (41.3, 8.4), (43.1, 8.4)]]
ORTE = {'PARIS': (48.86, 2.35), 'VERSAILLES': (48.80, 2.13), 'SAINTE-MENEHOULD': (49.09, 4.90), 'VARENNES': (49.23, 5.03),
        'MONTMÉDY': (49.52, 5.37), 'VIENNA': (48.21, 16.37), 'CHÂLONS': (48.96, 4.36)}
FLUCHT = [(48.86, 2.35), (48.93, 2.9), (48.95, 3.4), (49.04, 3.95), (48.96, 4.36), (49.09, 4.90), (49.11, 5.07), (49.23, 5.03)]
GEPLANT = [(49.23, 5.03), (49.38, 5.15), (49.52, 5.37)]
DROUET = [(49.09, 4.90), (49.16, 4.98), (49.23, 5.03)]
V_FRANKREICH = Ansicht(46.6, 2.6, 92)
V_FLUCHT = Ansicht(49.15, 3.9, 300)


def ort(name, a, seite='r', col=OCKER, puls=None, label=None):
    return (name if label is None else label, ORTE[name], a, seite, col, puls)


# ===================== Szenen =====================
def _tuilerien_bild(t, cam, licht=1.0):
    L = _bg(L_tuilerien, 'tuilerien')
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08)
    place(fr, L['city'], cam, .35); place(fr, L['pal'], cam, .7); place(fr, L['licht'], cam, .7, licht)
    return fr, L


def s_flucht(t, lt, D):
    """Satz 0-3: Nacht, der König schleicht als Diener aus dem Palast, Kutsche wartet."""
    cam = kamera(lt, D, 1.18, 1.04, (-120, 30), (40, 0))
    fr, L = _tuilerien_bild(t, cam, .7)
    dy = Dyn()
    k = ease((t - T(0) - .5) / (E(3) - T(0)))
    (x, y), z = cam.scr(1.0, 600 + 520 * k, 960)
    mensch(dy, x, y, 2.6 * z, 'geh', t * 3.4, 1, 'diener', SIL)
    if t > T(2) - .3:
        (kx, ky), z2 = cam.scr(1.0, 1500, 960); kutsche(dy, kx, ky, 1.4 * z2, 0, -1, (14, 13, 15), int(255 * fade(t, T(2) - .3, 1e9, .8)), tempo=0)
    dy.draw(fr); place(fr, L['zaun'], cam, 1.0)
    headline(fr, t, wort('twentieth', 1) - .3, E(2) + .2, '20 JUNE 1791', size=96, cy=170, sp=12)
    unterzeile(fr, t, wort('twentieth', 1) + .3, E(2) + .2, 'TUILERIES PALACE, PARIS  ·  BEFORE DAWN', cy=255)
    dunkel_ueber(fr, ease((t - T(3)) / .8), 90)
    unterzeile(fr, t, T(3) - .1, 1e9, 'IF ANYONE RECOGNISES HIM, IT IS OVER', cy=170, col=CREME, size=42)
    return fr


def s_louis(t, lt, D):
    """Satz 4-8: Ludwig XVI., mächtig 1789, kein König 1792, Hauptfrage, die Rechnung."""
    L = _bg(L_versailles, 'versailles')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (0, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['pal'], cam, .6); place(fr, L['licht'], cam, .6)
    place(fr, L['fg'], cam, 1.0)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 960, 990)
    weg = ease((t - T(6) - .4) / 1.4)
    mensch(dy, x, y, 4.6 * z, 'steh', 0, 1, 'koenig', SIL, krone_an=False)
    if weg < 1: krone(dy, x + 2 * z, y - 4.6 * z * 104 + 120 * weg, 2.6 * z, OCKER, int(255 * (1 - weg)))
    dy.draw(fr)
    headline(fr, t, T(4) - .1, E(4) + .2, 'LOUIS XVI', size=110, cy=170, sp=16)
    unterzeile(fr, t, T(4) + .4, E(4) + .2, 'KING OF FRANCE', cy=255)
    headline(fr, t, T(5) - .1, E(5) + .2, '1789', size=110, cy=170, sp=14)
    unterzeile(fr, t, T(5) + .3, E(5) + .2, 'ONE OF THE MOST POWERFUL KINGS IN EUROPE', cy=255)
    headline(fr, t, T(6) - .1, E(6) + .2, '1792', size=110, cy=170, sp=14)
    unterzeile(fr, t, wort('no', 6) - .1, E(6) + .2, 'NO KING AT ALL', cy=255, col=OCKER, size=40)
    dunkel_ueber(fr, ease((t - T(7) + .2) / 1.0), 170)
    headline(fr, t, T(7) - .1, E(7) + .4, 'HOW COULD A WHOLE PEOPLE', size=80, cy=440, sp=8)
    headline(fr, t, wort('king', 7) - .5, E(7) + .4, (('BRING DOWN THEIR KING', OCKER), ('?', CREME)), size=80, cy=550, sp=8)
    a8 = fade(t, T(8) - .1, 1e9, .5)
    if a8 > 0:
        dy = Dyn(); pergament(dy, 760, 380 + 40 * (1 - a8), 1160, 760 + 40 * (1 - a8), int(255 * a8), 8, ease((t - T(8)) / 1.6)); dy.draw(fr)
        stempel(fr, t, wort('nobody', 8) - .05, 1e9, 'UNPAID', cx=960, cy=580, size=90)
    return fr


def s_pleite(t, lt, D):
    """Satz 9-12: Kapitel 1, Frankreich pleite, Krieg in Amerika, Schulden, Zinsen."""
    fr = _dunkel()
    kapitelkarte(fr, t, T(9) - .4, T(9) + 2.0, 1, 'THE BILL')
    headline(fr, t, T(9) + 2.1, E(9) + .3, (('1788  ·  FRANCE IS ', CREME), ('BROKE', OCKER)), size=84, cy=170, sp=8)
    a10 = fade(t, T(10) - .1, E(10) + .3)
    if a10 > 0:
        dy = Dyn()
        for i in range(5):   # Kriegsschiffe über den Atlantik
            k = ease((t - T(10) - i * .25) / 2.2)
            x = 300 + 1100 * k - i * 200; y = 640 + (i % 2) * 90; q = 2.0
            dy.poly([(x - 70 * q, y), (x + 70 * q, y), (x + 50 * q, y + 26 * q), (x - 50 * q, y + 26 * q)], (70, 58, 50), int(255 * a10))
            dy.line([(x, y), (x, y - 110 * q)], (70, 58, 50), 4 * q, int(255 * a10))
            for j, w_ in enumerate((50, 60, 44)): dy.poly([(x - w_ / 2 * q, y + (-100 + j * 34) * q), (x + w_ / 2 * q, y + (-100 + j * 34) * q), (x + (w_ / 2 + 4) * q, y + (-72 + j * 34) * q), (x - (w_ / 2 + 4) * q, y + (-72 + j * 34) * q)], (150, 136, 112), int(230 * a10))
        dy.draw(fr)
        unterzeile(fr, t, T(10) - .1, E(10) + .3, 'WAR AFTER WAR', cy=170, col=CREME, size=44)
        unterzeile(fr, t, wort('Americans', 10) - .3, E(10) + .3, 'HELPING THE AMERICANS AGAINST BRITAIN', cy=255)
    zaehler(fr, t, T(11) - .1, E(11) + .3, 1_000_000_000, dauer=2.2, prefix='> ', suffix=' LIVRES', size=96, cy=400)
    unterzeile(fr, t, wort('borrowed', 11) - .4, E(11) + .3, 'ALMOST ALL OF IT BORROWED', cy=520, col=OCKER, size=44)
    balken(fr, t, T(12) - .1, 1e9, 420, 480, 800, 90, .5, ROT, 'WHAT THE STATE SPENT', '≈ 1/2 ON INTEREST', wachs=1.6)
    headline(fr, t, T(12) - .1, 1e9, 'INTEREST ON DEBTS', size=84, cy=170, sp=8)
    return fr


def s_koenigin(t, lt, D):
    """Satz 13-15: Marie Antoinette, 'Madame Deficit', Hof nur 6 %."""
    L = _bg(L_versailles, 'versailles')
    cam = kamera(lt, D, 1.06, 1.0, (40, -10), (-20, 0))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['pal'], cam, .6); place(fr, L['licht'], cam, .6)
    place(fr, L['fg'], cam, 1.0)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 960, 990)
    mensch(dy, x, y, 4.4 * z, 'steh', 0, -1, 'frau', SIL)
    dy.draw(fr)
    etikett(fr, t, T(13) - .1, wort('Madame', 13) - .2, 'MARIE ANTOINETTE', 'QUEEN OF FRANCE')
    headline(fr, t, wort('Madame', 13) - .2, E(13) + .3, '"MADAME DEFICIT"', size=90, cy=170, sp=8, col=OCKER)
    dk = fade(t, T(14) - .2, 1e9, .5)
    dunkel_ueber(fr, dk, 150)
    balken(fr, t, T(14) - .1, E(14) + .3, 460, 520, 800, 80, .06, OCKER, 'ROYAL COURT', '≈ 6 %', wachs=1.0)
    headline(fr, t, T(14) - .1, E(14) + .3, 'BUT', size=90, cy=170, sp=12)
    headline(fr, t, T(15) - .1, 1e9, (('WHO PAID THE ', CREME), ('TAXES', OCKER), ('?', CREME)), size=84, cy=500, sp=8)
    return fr


def s_staende(t, lt, D):
    """Satz 16-20: drei Stände, wer zahlt, Generalstände; der Himmel verdunkelt sich."""
    fr = _dunkel()
    dy = Dyn()
    # Pyramide: oben Klerus und Adel (klein), unten der Dritte Stand (breit, trägt)
    base = 860
    blocks = [('THIRD ESTATE', 'EVERYONE ELSE  ·  ≈ 97 %', 360, 1560, base - 170, base, ROT, wort('everyone', 16)),
              ('NOBLES', None, 760, 1160, base - 300, base - 180, GOLD, wort('nobles', 16)),
              ('CLERGY', None, 840, 1080, base - 420, base - 310, mix(CREME, (0, 0, 0), .35), wort('clergy', 16))]
    for name, sub, x0, x1, y0, y1, col, te in blocks:
        al = fade(t, te - .2, 1e9, .4)
        if al > 0:
            up = (1 - ease((t - te + .2) / .5)) * 20
            dy.poly([(x0, y0 - up), (x1, y0 - up), (x1, y1 - up), (x0, y1 - up)], col, int(235 * al))
    dy.draw(fr)
    for name, sub, x0, x1, y0, y1, col, te in blocks:
        al = fade(t, te - .2, 1e9, .4)
        put(fr, sprite(((name, (16, 14, 14)),), K.SANS, 36, 6, shadow=False), (y0 + y1) / 2 - (14 if sub else 0), al, cx=(x0 + x1) / 2)
        if sub: put(fr, sprite(((sub, (24, 18, 16)),), K.SANS, 28, 4, shadow=False), (y0 + y1) / 2 + 26, al * ease((t - T(17)) / .6), cx=(x0 + x1) / 2)
    headline(fr, t, T(16) - .1, E(16) + .2, '3 ESTATES', size=96, cy=170, sp=12)
    unterzeile(fr, t, T(17) - .1, E(17) + .3, 'CLERGY AND NOBLES  ·  ≈ 3 %  ·  HARDLY ANY MAIN TAXES', cy=170, col=CREME, size=38)
    a18 = fade(t, T(18) - .1, E(18) + .3)
    if a18 > 0:   # Last drückt auf den Dritten Stand
        dy = Dyn()
        for k, x in enumerate((450, 590, 1330, 1470)):
            yy = 520 + 14 * math.sin(t * 3 + k)
            dy.line([(x, yy), (x, yy + 120)], OCKER, 8, int(255 * a18)); dy.poly([(x - 18, yy + 110), (x + 18, yy + 110), (x, yy + 140)], OCKER, int(255 * a18))
        dy.draw(fr)
        unterzeile(fr, t, T(18) - .1, E(18) + .3, 'THE THIRD ESTATE CARRIED THE LOAD', cy=170, col=OCKER, size=42)
    headline(fr, t, T(19) - .1, E(19) + .3, 'THE ESTATES-GENERAL', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('1614', 19) - .3, E(19) + .3, 'LAST MEETING: 1614', cy=255, size=40)
    dunkel_ueber(fr, ease((t - T(20) + .1) / .9), 252)
    headline(fr, t, wort('sky', 20) - .3, 1e9, 'THE SKY TURNED AGAINST HIM', size=76, cy=540, sp=8)
    return fr


def s_hagel(t, lt, D):
    """Satz 21-22: Kapitel 2, Hagelsturm 13. Juli 1788, Winter, Brotpreis."""
    L = _bg(L_feld, 'feld')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (30, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['feld'], cam, .6); place(fr, L['fg'], cam, 1.0)
    winter = ease((t - T(22) + .2) / 1.4)
    if winter > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (150, 160, 176, int(55 * winter))))
        SCHNEE.draw(fr, t, winter, flick=False)
    HAGEL.draw(fr, t, 1 - winter, flick=False)
    kapitelkarte(fr, t, T(21) - .4, T(21) + 1.9, 2, 'BREAD')
    headline(fr, t, T(21) + 2.0, E(21) + .3, '13 JULY 1788', size=96, cy=170, sp=12)
    unterzeile(fr, t, T(21) + 2.4, E(21) + .3, 'A HUGE HAILSTORM SMASHES THE CROPS', cy=255)
    unterzeile(fr, t, T(22) - .1, wort('price', 22) - .2, 'A FREEZING WINTER', cy=170, col=CREME, size=48)
    a = fade(t, wort('price', 22) - .3, 1e9)
    if a > 0:
        dy = Dyn(); brot(dy, 960, 500, 2.2, a=int(255 * a)); dy.draw(fr)
        k = ease((t - wort('price', 22)) / 2.4)
        dy = Dyn()
        if k > .05:
            dy.line([(1230, 560), (1230, 540 - 200 * k)], OCKER, 16, int(255 * a))
            dy.poly([(1190, 548 - 200 * k), (1270, 548 - 200 * k), (1230, 490 - 200 * k)], OCKER, int(255 * a))
        dy.draw(fr)
        unterzeile(fr, t, wort('price', 22) - .2, 1e9, 'THE PRICE OF BREAD CLIMBS', cy=170, col=CREME, size=48)
    return fr


def s_brot(t, lt, D):
    """Satz 23-24: über die Hälfte des Lohns für Brot; warum zahlen?"""
    fr = _dunkel()
    a = fade(t, T(23) - .2, E(23) + .3)
    if a > 0:
        dy = Dyn()
        for k in range(10):   # Münzen des Tageslohns, mehr als die Hälfte wird zu Brot
            x = 520 + k * 98; col = (170, 120, 66) if k < 6 else GOLD
            al = a * ease((t - T(23) - k * .12) / .4)
            dy.circ((x, 560), 40, mix(col, (0, 0, 0), .4), int(255 * al)); dy.circ((x, 560), 34, col, int(255 * al))
        dy.draw(fr)
        bk = ease((t - wort('half', 23) + .3) / .8)
        if bk > 0:
            dy = Dyn(); dy.line([(470, 640), (470 + 590 * bk, 640)], OCKER, 6, int(255 * a)); dy.draw(fr)
        put(fr, sprite((('A WORKER\'S DAILY WAGE', CREME),), K.SANS, 34, 4), 460, a)
        put(fr, sprite((('MORE THAN 1/2 FOR BREAD', OCKER),), K.SANS, 34, 4), 690, a * bk, cx=760)
        headline(fr, t, T(23) - .1, E(23) + .3, 'SPRING 1789', size=90, cy=170, sp=12)
    L = _bg(L_paris, 'paris')
    b = fade(t, T(24) - .4, 1e9, .6, 0)
    if b > 0:
        cam = kamera(t - T(24) + .4, 6, 1.0, 1.06, (0, 0), (0, -10))
        bg = grund(L['sky'], cam, .05); place(bg, L['stars'], cam, .05); place(bg, L['s1'], cam, .45); place(bg, L['s2'], cam, .8)
        dy = Dyn(); menge(dy, cam, 1.0, 120, 1800, 1000, 16, t, 2.0, seed=3); dy.draw(bg)
        fr = Image.blend(fr, bg, b)
        headline(fr, t, T(24) - .1, 1e9, (('WHY SHOULD WE PAY', OCKER), ('?', CREME)), size=84, cy=170, sp=8)
        unterzeile(fr, t, wort('nobles', 24) - .2, 1e9, 'WHEN THE NOBLES AND THE CHURCH DID NOT', cy=255, col=CREME)
    return fr


def s_ideen(t, lt, D):
    """Satz 25: Aufklärung - Buch, Kerze, Leitsatz."""
    fr = _dunkel((40, 26, 12))
    dy = Dyn()
    # aufgeschlagenes Buch
    dy.poly([(620, 700), (960, 740), (960, 520), (640, 480)], PERGAMENT); dy.poly([(1300, 700), (960, 740), (960, 520), (1280, 480)], mix(PERGAMENT, (0, 0, 0), .12))
    for i in range(7):
        dy.line([(680, 530 + i * 26), (920, 562 + i * 26)], mix(PERGAMENT, TINTE, .5), 3); dy.line([(1000, 562 + i * 26), (1240, 530 + i * 26)], mix(PERGAMENT, TINTE, .5), 3)
    # Kerze
    fl = math.sin(t * 9) * 3
    dy.poly([(1440, 740), (1480, 740), (1480, 560), (1440, 560)], (210, 200, 180)); dy.poly([(1446, 556), (1474, 556), (1460 + fl, 510)], (250, 200, 110))
    dy.draw(fr)
    headline(fr, t, T(25) - .1, 1e9, 'THE ENLIGHTENMENT', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('power', 25) - .2, 1e9, '"POWER SHOULD COME FROM THE PEOPLE"', cy=270, col=OCKER, size=44)
    return fr


def s_generalstaende(t, lt, D):
    """Satz 26-27: 5. Mai 1789 Versailles; je eine Stimme pro Stand, 2 gegen 1."""
    L = _bg(L_saal, 'saal')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -10))
    fr = grund(L['halle'], cam, .7); place(fr, L['licht'], cam, .7)
    dy = Dyn()
    gruppen = [(420, 'CLERGY', 6, mix(SIL, (60, 40, 40), .3)), (960, 'NOBLES', 6, SIL), (1500, 'THIRD ESTATE', 10, SIL)]
    for gx, name, n, col in gruppen:
        for i in range(n):
            for row in range(2):
                (x, y), z = cam.scr(1.0, gx - 220 + i * 440 / max(1, n - 1), 1000 - row * 40)
                mensch(dy, x, y, (2.3 - row * .25) * z, 'steh', 0, 1 if i % 2 else -1, 'mann' if gx > 1000 else 'koenig', mix(col, (40, 34, 34), row * .3))
    dy.draw(fr)
    etikett(fr, t, T(26) - .1, E(26) + .3, 'VERSAILLES  ·  5 MAY 1789', 'THE ESTATES-GENERAL OPENS')
    v = fade(t, T(27) - .1, 1e9)
    if v > 0:
        dunkel_ueber(fr, v, 110)
        for j, (gx, name, n, col) in enumerate(gruppen):
            put(fr, sprite(((name, CREME),), K.SANS, 34, 5), 520, v, cx=gx)
            put(fr, sprite((('1 VOTE', OCKER),), K.SERIF, 70, 6), 610, v * ease((t - T(27) - j * .3) / .4), cx=gx)
        headline(fr, t, wort('win', 27) - .2, 1e9, (('2 : 1', OCKER),), size=110, cy=170, sp=14)
        unterzeile(fr, t, wort('win', 27) + .1, 1e9, 'CLERGY + NOBLES ALWAYS WIN', cy=270, col=CREME)
    return fr


def s_assembly(t, lt, D):
    """Satz 28-31: Kapitel 3; Nationalversammlung, Saal verschlossen, Ballhausschwur."""
    L = _bg(L_saal, 'saal')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (0, -30))
    fr = grund(L['halle'], cam, .7); place(fr, L['licht'], cam, .7)
    dy = Dyn()
    schwur = t > T(31) - .2
    r = np.random.default_rng(5)
    for row in range(3, -1, -1):
        for i in range(14):
            (x, y), z = cam.scr(1.0, 140 + i * 128 + r.uniform(-20, 20) + row * 30, 1010 - row * 46)
            sch = schwur and r.random() < .8
            mensch(dy, x, y, (2.3 - row * .18) * z, 'steh', 0, 1 if x < 960 else -1, 'mann', mix(SIL, (40, 34, 34), row * .22), schwur=sch)
    dy.draw(fr)
    kapitelkarte(fr, t, T(28) - .4, E(28) + 1.0, 3, 'THE BASTILLE')
    headline(fr, t, E(28) + .9, E(29) + .3, 'THE NATIONAL ASSEMBLY', size=84, cy=170, sp=8)
    unterzeile(fr, t, max(E(28) + 1.2, wort('seventeenth', 29) - .2), E(29) + .3, '17 JUNE 1789  ·  "THE VOICE OF THE NATION"', cy=255)
    a30 = fade(t, T(30) - .1, E(30) + .2)
    if a30 > 0:   # verschlossene Tür
        dunkel_ueber(fr, a30, 120)
        dy = Dyn(); dy.poly([(840, 360), (1080, 360), (1080, 760), (840, 760)], (60, 44, 32), int(255 * a30))
        dy.line([(960, 360), (960, 760)], (30, 22, 18), 4, int(255 * a30))
        dy.circ((1000, 580), 26, OCKER, int(255 * a30)); dy.poly([(988, 590), (1012, 590), (1006, 640), (994, 640)], OCKER, int(255 * a30)); dy.draw(fr)
        unterzeile(fr, t, T(30) - .1, wort('tennis', 30) - .3, '3 DAYS LATER: THE HALL IS LOCKED', cy=170, col=CREME, size=44)
        unterzeile(fr, t, wort('tennis', 30) - .3, E(30) + .2, 'SO THEY MOVE INTO A TENNIS COURT', cy=170, col=CREME, size=44)
    headline(fr, t, T(31) - .1, 1e9, 'THE TENNIS COURT OATH', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('constitution', 31) - .2, 1e9, 'NOT UNTIL FRANCE HAS A CONSTITUTION', cy=255)
    return fr


def s_truppen(t, lt, D):
    """Satz 32-34: Alles hängt am König; Truppen um Paris."""
    L = _bg(L_paris, 'paris')
    cam = kamera(lt, D, 1.0, 1.08, (60, 0), (-40, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    dy = Dyn()
    if t > T(33) - .4:
        for row in range(2):
            for i in range(14):
                (x, y), z = cam.scr(1.0, 200 + (t - T(33) + .4) * 70 + i * 70 - row * 30, 1000 - row * 26)
                mensch(dy, x, y, (2.2 - row * .15) * z, 'geh', t * 4 + i * 1.3, 1, 'soldat', mix(SIL, (40, 34, 34), row * .25))
    dy.draw(fr)
    headline(fr, t, T(32) - .1, E(32) + .3, 'EVERYTHING DEPENDED ON THE KING', size=64, cy=170, sp=6)
    headline(fr, t, T(33) - .1, E(33) + .3, 'EARLY JULY 1789', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('thousands', 33) - .2, E(33) + .3, 'THOUSANDS OF SOLDIERS NEAR PARIS', cy=255)
    headline(fr, t, T(34) - .1, 1e9, (('WILL THE ASSEMBLY BE CRUSHED', CREME), ('?', OCKER)), size=72, cy=170, sp=6)
    return fr


def s_pulver(t, lt, D):
    """Satz 35-36: Paris wartet nicht; Waffen und Schießpulver."""
    L = _bg(L_paris, 'paris')
    cam = kamera(lt, D, 1.08, 1.0, (-40, -10), (20, 0))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    dy = Dyn(); menge(dy, cam, 1.0, -300, 1900, 1010, 18, t, 2.1, seed=7, pose='geh', tempo=1.2, waffen=.35, t0=st(35)); dy.draw(fr)
    headline(fr, t, T(35) - .1, E(35) + .3, 'PARIS DID NOT WAIT', size=90, cy=170, sp=10)
    headline(fr, t, T(36) - .1, 1e9, 'WEAPONS', size=90, cy=170, sp=12)
    unterzeile(fr, t, wort('gunpowder', 36) - .3, 1e9, 'AND ABOVE ALL: GUNPOWDER', cy=255, size=42)
    return fr


def s_bastille(t, lt, D):
    """Satz 37-41: 14. Juli 1789, Bastille, Pulver, Kapitulation, 7 Gefangene, Symbol."""
    L = _bg(L_bastille, 'bastille')
    cam = kamera(lt, D, 1.0, 1.12, (0, 10), (0, -30))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .4); place(fr, L['b'], cam, .75)
    rauch = fade(t, T(39) - .5, E(39) + 1.5, 1.0, 1.5)
    RAUCH.draw(fr, t, rauch, flick=False)
    dy = Dyn()
    if t > T(39) + 2:   # weiße Fahne auf dem Mittelturm
        (fx, fy), z = cam.scr(.75, 960, 430)
        dy.line([(fx, fy), (fx, fy - 120 * z)], (20, 18, 18), 4 * z)
        wv = math.sin(t * 4) * 6 * z
        dy.poly([(fx, fy - 120 * z), (fx + 70 * z, fy - 112 * z + wv), (fx + 70 * z, fy - 70 * z + wv), (fx, fy - 76 * z)], (220, 216, 206))
    menge(dy, cam, 1.0, -100, 2000, 1020, 20, t, 2.0, seed=11, waffen=.4, tiefe=3)
    dy.draw(fr)
    headline(fr, t, T(37) - .1, E(37) + .3, '14 JULY 1789', size=100, cy=170, sp=12)
    unterzeile(fr, t, wort('Bastille', 37) - .2, E(37) + .3, 'THE BASTILLE  ·  AN OLD FORTRESS AND PRISON', cy=255)
    zaehler(fr, t, wort('hundred', 38) - .5, E(38) + .3, 250, dauer=1.6, suffix=' BARRELS OF GUNPOWDER', size=80, cy=170)
    unterzeile(fr, t, T(38) - .1, E(38) + .3, 'MOVED INSIDE 2 DAYS BEFORE', cy=255)
    headline(fr, t, wort('surrendered', 39) - .4, E(39) + .3, 'THE FORTRESS SURRENDERS', size=84, cy=170, sp=8)
    headline(fr, t, wort('7', 40) - .3, E(40) + .3, '7 PRISONERS', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(40) - .1, E(40) + .3, 'INSIDE, THE CROWD FOUND ONLY', cy=255, col=CREME)
    headline(fr, t, T(41) - .1, 1e9, 'A SYMBOL OF THE KING\'S POWER', size=72, cy=170, sp=6)
    unterzeile(fr, t, wort('fallen', 41) - .3, 1e9, 'HAS FALLEN', cy=260, col=OCKER, size=48)
    return fr


def s_thron(t, lt, D):
    """Satz 42-44: König zieht Truppen ab, bleibt auf dem Thron; Ende der Monarchie? Nein."""
    L = _bg(L_versailles, 'versailles')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['pal'], cam, .6); place(fr, L['licht'], cam, .6)
    place(fr, L['fg'], cam, 1.0)
    dy = Dyn()
    k = ease((t - T(42)) / 4)
    for row in range(2):
        for i in range(10):
            (x, y), z = cam.scr(1.0, 600 + i * 70 + 1200 * k - row * 30, 1000 - row * 24)
            mensch(dy, x, y, (1.6 - row * .12) * z, 'geh' if k < 1 else 'steh', t * 4 + i, 1, 'soldat', mix(SIL, (40, 34, 34), row * .25))
    (x, y), z = cam.scr(1.0, 420, 990); mensch(dy, x, y, 3.6 * z, 'steh', 0, 1, 'koenig', SIL, krone_an=True)
    dy.draw(fr)
    unterzeile(fr, t, T(42) - .1, wort('still', 42) - .2, 'THE KING PULLS HIS SOLDIERS BACK', cy=170, col=CREME, size=44)
    unterzeile(fr, t, wort('still', 42) - .2, E(42) + .3, '… BUT HE IS STILL ON HIS THRONE', cy=170, col=OCKER, size=44)
    dunkel_ueber(fr, fade(t, T(43) - .2, 1e9, .5), 140)
    headline(fr, t, T(43) - .1, 1e9, (('THE END OF THE MONARCHY', CREME), ('?', OCKER)), size=80, cy=400, sp=8)
    stempel(fr, t, T(44) - .05, 1e9, 'NOT EVEN CLOSE', cy=640, size=80)
    return fr


def s_rechte(t, lt, D):
    """Satz 45-48: Kapitel 4; König unter dem Gesetz; Privilegien weg; Erklärung der Menschenrechte."""
    fr = _dunkel()
    kapitelkarte(fr, t, T(45) - .4, T(45) + 2.0, 4, 'RIGHTS AND BREAD')
    a = fade(t, T(45) + 1.9, E(45) + .3)
    if a > 0:
        dy = Dyn(); krone(dy, 960, 600, 7, OCKER, int(255 * a))
        pergament(dy, 780, 640, 1140, 760, int(255 * a), 3); dy.draw(fr)
        headline(fr, t, T(45) + 2.0, E(45) + .3, 'A KING WHO FOLLOWS THE LAW', size=76, cy=170, sp=8)
    a46 = fade(t, T(46) - .1, E(46) + .3)
    if a46 > 0:
        headline(fr, t, T(46) - .1, E(46) + .3, 'AUGUST 1789', size=90, cy=170, sp=12)
        unterzeile(fr, t, T(46) + .3, E(46) + .3, 'PRIVILEGES OF NOBLES AND CHURCH: ABOLISHED', cy=255)
        stempel(fr, t, wort('privileges', 46) + .2, E(46) + .3, 'ABOLISHED', cy=560, size=100)
    b = fade(t, T(47) - .2, 1e9, .5)
    if b > 0:
        k = ease((t - T(47)) / 1.2)
        c = fade(t, T(48) - .2, 1e9)
        dy = Dyn(); pergament(dy, 620, 330 + 60 * (1 - k), 1300, 900, int(255 * b * (1 - c)), 12, ease((t - T(47)) / 3), oben=160); dy.draw(fr)
        put(fr, sprite((('DECLARATION OF THE', TINTE),), K.SERIF, 34, 4, shadow=False), 390 + 60 * (1 - k), b * (1 - c))
        put(fr, sprite((('RIGHTS OF MAN', TINTE),), K.SERIF, 52, 6, shadow=False), 445 + 60 * (1 - k), b * (1 - c))
        unterzeile(fr, t, T(47) - .1, E(47) + .3, '26 AUGUST 1789', cy=170, col=CREME, size=44)
        if c > 0:
            dk = Image.new('RGBA', (W, H), (8, 8, 10, int(130 * c))); fr.alpha_composite(dk)
            headline(fr, t, T(48) - .1, 1e9, 'ARTICLE 1', size=60, cy=170, sp=10, col=OCKER)
            put(fr, sprite((('MEN ARE BORN AND REMAIN', CREME),), K.SERIF, 64, 6), 500, c)
            put(fr, sprite((('FREE AND EQUAL IN RIGHTS', OCKER),), K.SERIF, 64, 6), 600, c * ease((t - wort('free', 48) + .2) / .5))
    return fr


def s_marsch(t, lt, D):
    """Satz 49-52: Worte machen nicht satt; Marsch der Marktfrauen nach Versailles im Regen; Rückkehr."""
    L = _bg(L_feld, 'feld')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (-30, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['feld'], cam, .6); place(fr, L['fg'], cam, 1.0)
    REGEN.draw(fr, t, fade(t, T(50) - .5, 1e9, 1.0, 0), flick=False)
    dy = Dyn()
    if t < T(51) + .6:
        menge(dy, cam, 1.0, -200, 1500, 1010, 18, t, 2.0, seed=13, pose='geh', tempo=1.3, frauen=.85, waffen=.15, t0=st(49))
    else:   # zurück nach Paris mit der Kutsche
        kk = t - T(51)
        (kx, ky), z = cam.scr(1.0, 1500 - kk * 60, 1000); kutsche(dy, kx, ky, 1.5 * z, t, -1, SIL, tempo=.6)
        menge(dy, cam, 1.0, 400 - kk * 60, 1300 - kk * 60, 1010, 10, t, 2.0, seed=14, pose='geh', dirn=-1, frauen=.85, waffen=.2)
        menge(dy, cam, 1.0, 1900 - kk * 60, 2600 - kk * 60, 1010, 8, t, 2.0, seed=15, pose='geh', dirn=-1, frauen=.85)
    dy.draw(fr)
    headline(fr, t, T(49) - .1, E(49) + .3, 'WORDS DID NOT FILL EMPTY STOMACHS', size=60, cy=170, sp=5)
    headline(fr, t, T(50) - .1, E(50) + .3, '5 OCTOBER 1789', size=90, cy=170, sp=12)
    unterzeile(fr, t, wort('market', 50) - .2, E(50) + .3, 'MARKET WOMEN MARCH ≈ 20 KM IN THE RAIN  ·  PARIS → VERSAILLES', cy=255, size=32)
    unterzeile(fr, t, T(51) - .1, E(51) + .3, 'THEY DEMAND BREAD', cy=170, col=OCKER, size=48)
    unterzeile(fr, t, wort('next', 51) - .1, E(51) + .3, 'NEXT DAY: THE ROYAL FAMILY MUST GO TO PARIS', cy=255, col=CREME)
    a = fade(t, T(52) - .1, 1e9)
    if a > 0:
        put(fr, sprite((('"THE BAKER, THE BAKER\'S WIFE', CREME),), K.SERIF, 52, 5), 150, a)
        put(fr, sprite((('AND THE BAKER\'S BOY"', OCKER),), K.SERIF, 52, 5), 225, a * ease((t - wort('boy', 52) + .6) / .5))
    return fr


def s_tuilerien(t, lt, D):
    """Satz 53-55: König in den Tuilerien, bewacht; fühlt sich als Gefangener; denkt an Flucht."""
    cam = kamera(lt, D, 1.0, 1.12, (0, 0), (0, -20))
    fr, L = _tuilerien_bild(t, cam, .8)
    dy = Dyn()
    menge(dy, cam, 1.0, -100, 2000, 1030, 16, t, 1.9, seed=21, tiefe=2, waffen=.3)
    dy.draw(fr); place(fr, L['zaun'], cam, 1.0)
    etikett(fr, t, T(53) - .1, E(53) + .3, 'TUILERIES PALACE, PARIS', 'WATCHED BY THE PEOPLE')
    b = fade(t, T(54) - .2, 1e9, .6)
    if b > 0:   # Gitterstäbe
        dy = Dyn()
        for k in range(9): x = 200 + k * 190; dy.line([(x, -10), (x, H + 10)], (10, 10, 12), 18, int(235 * b)); dy.line([(x - 7, -10), (x - 7, H + 10)], mix((10, 10, 12), KANTE, .3), 2, int(200 * b))
        dy.draw(fr)
        headline(fr, t, T(54) - .1, E(54) + .3, 'STILL KING, BUT LIKE A PRISONER', size=72, cy=170, sp=6)
        headline(fr, t, T(55) - .1, 1e9, (('AND A PRISONER THINKS OF ', CREME), ('ESCAPE', OCKER)), size=72, cy=170, sp=6)
    return fr


def s_route(t, lt, D):
    """Satz 56-58: Kapitel 5; zurück zum Juni 1791; Ziel Montmédy; Kutsche zu langsam."""
    k = ease3((t - T(57) + .2) / 2.6)
    v = ansicht_zw(V_FRANKREICH, V_FLUCHT, k)
    geb = [(FRANKREICH, BLAU, .7, None, .6)]
    plan = ease((t - wort('fortress', 57) + .2) / 1.6)
    lin = [(FLUCHT + GEPLANT[1:], CREME, 3, plan, .5 * fade(t, T(57), 1e9), False),
           (FLUCHT, OCKER, 5, ease((t - T(58)) / (E(58) - T(58) + .8)) * .8, 1, True)]
    pk = [ort('PARIS', 1, 'l', OCKER, None), ort('MONTMÉDY', fade(t, wort('fortress', 57) - .2, 1e9), 'r', CREME, t if plan >= 1 else None, 'MONTMÉDY  ·  LOYAL TROOPS')]
    fr = M.karte(v, geb, lin, pk)
    kapitelkarte(fr, t, T(56) - .4, T(56) + 2.0, 5, 'THE ESCAPE')
    headline(fr, t, T(56) + 2.0, E(56) + .3, 'NIGHT OF 20 JUNE 1791', size=84, cy=170, sp=10)
    unterzeile(fr, t, T(57) - .1, E(57) + .3, 'THE PLAN: A FORTRESS NEAR THE EASTERN BORDER', cy=170, col=CREME, size=40)
    unterzeile(fr, t, T(58) - .1, 1e9, 'A HEAVY CARRIAGE  ·  HOURS BEHIND SCHEDULE', cy=170, col=CREME, size=40)
    return fr


def s_drouet(t, lt, D):
    """Satz 59-60: Sainte-Menehould, Postmeister Drouet schaut genau hin; Gesicht wie auf dem Geldschein."""
    if t < T(60) - .2:
        L = _bg(L_stadt, 'stadt')
        cam = kamera(t - st(59), E(59) - st(59) + .5, 1.0, 1.12, (0, 0), (60, -20))
        fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['mond'], cam, .08); place(fr, L['s'], cam, .8)
        place(fr, L['licht'], cam, .8, .8 + .2 * math.sin(t * 6))
        dy = Dyn()
        (kx, ky), z = cam.scr(1.0, 760, 1000); kutsche(dy, kx, ky, 1.6 * z, 0, 1, SIL, tempo=0, pferde=2)
        (x, y), z = cam.scr(1.0, 1320, 1000); mensch(dy, x, y, 2.6 * z, 'steh', 0, -1, 'mann', SIL)
        dy.draw(fr)
        etikett(fr, t, T(59) - .1, wort('postmaster', 59) - .1, 'SAINTE-MENEHOULD', '21 JUNE 1791, EVENING')
        unterzeile(fr, t, wort('postmaster', 59) - .1, 1e9, 'POSTMASTER JEAN-BAPTISTE DROUET', cy=170, col=CREME, size=42)
        return fr
    fr = _dunkel((30, 26, 16))
    a = fade(t, T(60) - .2, 1e9, .5)
    dy = Dyn()
    x0, y0, x1, y1 = 560, 330, 1360, 810
    dy.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (180, 166, 136), int(255 * a))
    dy.line([(x0 + 20, y0 + 20), (x1 - 20, y0 + 20), (x1 - 20, y1 - 20), (x0 + 20, y1 - 20), (x0 + 20, y0 + 20)], TINTE, 4, int(255 * a))
    cx, cy, r = 960, 600, 130
    dy.circ((cx, cy), r + 10, TINTE, int(255 * a)); dy.circ((cx, cy), r, (196, 182, 150), int(255 * a))
    F = lambda u, v: (cx + u * r, cy + v * r)
    dy.poly([F(-.25, -.62), F(.12, -.66), F(.34, -.38), F(.36, -.1), F(.5, .04), F(.34, .14), F(.36, .42), F(.1, .5), F(.0, .8), F(-.5, .8), F(-.42, .2), F(-.5, -.2)], (110, 96, 76), int(255 * a))
    dy.circ(F(-.38, -.15), .3 * r, (110, 96, 76), int(255 * a))   # Perücke
    dy.draw(fr)
    put(fr, sprite((('ASSIGNAT', TINTE),), K.SERIF, 44, 6, shadow=False), y0 + 62, a)
    put(fr, sprite((('PAPER MONEY WITH THE KING\'S PORTRAIT', CREME),), K.SANS, 34, 4), 170, a)
    unterzeile(fr, t, wort('later', 60) - .2, 1e9, 'ACCORDING TO DROUET HIMSELF', cy=255, col=OCKER, size=32)
    return fr


def s_varennes(t, lt, D):
    """Satz 61-62: Drouet reitet voraus nach Varennes; Festnahme am 21. Juni."""
    v = ansicht_zw(V_FLUCHT, Ansicht(49.32, 5.0, 700), ease3((t - T(61)) / 3))
    geb = [(FRANKREICH, BLAU, .7, None, .6)]
    lin = [(FLUCHT[:6], OCKER, 5, 1, 1, False), (DROUET, CREME, 4, ease((t - T(61) - .3) / 2.4), 1, True),
           (GEPLANT, CREME, 3, 1, .35, False)]
    stop = t > T(62)
    pk = [ort('SAINTE-MENEHOULD', 1, 'l', OCKER, None), ort('VARENNES', fade(t, wort('Varennes', 61) - .3, 1e9), 'r', ROT if stop else CREME, t if stop else None),
          ort('MONTMÉDY', 1, 'r', CREME, None)]
    fr = M.karte(v, geb, lin, pk)
    if stop:
        x, y = v.xy(*ORTE['VARENNES']); dy = Dyn(); a = int(255 * ease((t - T(62)) / .4))
        dy.line([(x - 34, y - 34), (x + 34, y + 34)], (200, 60, 46), 10, a); dy.line([(x - 34, y + 34), (x + 34, y - 34)], (200, 60, 46), 10, a); dy.draw(fr)
    unterzeile(fr, t, T(61) - .1, E(61) + .3, 'DROUET RIDES AHEAD THROUGH THE NIGHT', cy=170, col=CREME, size=42)
    headline(fr, t, T(62) - .1, 1e9, 'VARENNES', size=100, cy=170, sp=14)
    unterzeile(fr, t, T(62) + .3, 1e9, 'LATE ON 21 JUNE 1791  ·  THE ROYAL FAMILY IS STOPPED', cy=255)
    return fr


def s_rueckkehr(t, lt, D):
    """Satz 63-67: Rückkehr nach Paris in Stille; der Brief; Vertrauen weg; was stürzt ihn?"""
    L = _bg(L_paris, 'paris')
    cam = kamera(lt, D, 1.0, 1.08, (-40, 0), (30, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    dy = Dyn()
    (kx, ky), z = cam.scr(1.0, 1700 - (t - T(63)) * 50, 990); kutsche(dy, kx, ky, 1.4 * z, t, -1, SIL, tempo=.4)
    menge(dy, cam, 1.0, -100, 900, 1030, 12, t, 1.9, seed=31, tiefe=2)
    dy.draw(fr)
    unterzeile(fr, t, T(63) - .1, E(63) + .3, 'BACK TO PARIS  ·  HUGE CROWDS WATCH IN SILENCE', cy=170, col=CREME, size=40)
    a = fade(t, T(64) - .2, E(65) + .3)
    if a > 0:
        dunkel_ueber(fr, a, 150)
        dy = Dyn(); pergament(dy, 700, 330, 1220, 860, int(255 * a), 12, ease((t - T(64)) / 2)); dy.draw(fr)
        unterzeile(fr, t, T(64) - .1, E(64) + .3, 'A LETTER HE LEFT BEHIND: AGAINST THE REVOLUTION', cy=170, col=CREME, size=40)
        stempel(fr, t, T(65) - .05, E(65) + .3, 'NEVER ACCEPTED IT', cy=600, size=76)
    headline(fr, t, T(66) - .1, E(66) + .3, (('TRUST: ', CREME), ('GONE', OCKER)), size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('still', 66) - .2, E(66) + .3, 'BUT FRANCE STILL HAD A KING', cy=255, col=CREME)
    dunkel_ueber(fr, fade(t, T(67) - .2, 1e9, .5), 150)
    headline(fr, t, T(67) - .1, 1e9, (('SO WHAT FINALLY BROUGHT HIM DOWN', CREME), ('?', OCKER)), size=60, cy=520, sp=5)
    return fr


def s_krieg(t, lt, D):
    """Satz 68-70: Kapitel 6; Antwort von außen; Krieg mit Österreich April 1792; Verdacht."""
    v = ansicht_zw(V_FRANKREICH, Ansicht(48.0, 9.0, 62), ease3((t - T(69) + .2) / 2.4))
    geb = [(FRANKREICH, BLAU, .7, None, .6),
           ([[(51.4, 2.6), (51.4, 6.0), (49.5, 6.4), (49.6, 5.5), (49.9, 4.8), (50.0, 4.2), (50.3, 4.2), (50.4, 3.7), (50.72, 3.2), (50.78, 2.65)],
             [(50.5, 12.3), (50.9, 15.0), (49.8, 18.8), (48.6, 17.0), (47.8, 17.2), (46.4, 16.4), (45.5, 14.5), (45.6, 13.6), (46.6, 12.0), (47.5, 12.0), (48.6, 13.6)]],
            ROT, fade(t, wort('Austria', 69) - .3, 1e9, .8), None, .6)]
    pfeil = ease((t - wort('war', 69) + .1) / 1.4)
    lin = [([(48.86, 2.35), (49.6, 6.5), (48.9, 11.5), (48.21, 16.37)], OCKER, 5, pfeil, fade(t, T(69) - .1, 1e9), True)]
    pk = [ort('PARIS', 1, 'l', OCKER, None), ort('VIENNA', fade(t, wort('Austria', 69) - .3, 1e9), 'r', ROT, None)]
    fr = M.karte(v, geb, lin, pk)
    kapitelkarte(fr, t, T(68) - .4, E(68) + .9, 6, 'THE FALL')
    headline(fr, t, T(69) - .1, E(69) + .3, 'APRIL 1792', size=96, cy=170, sp=12)
    unterzeile(fr, t, wort('Austria', 69) - .2, E(69) + .3, 'WAR WITH AUSTRIA  ·  MARIE ANTOINETTE\'S HOME COUNTRY', cy=255)
    headline(fr, t, T(70) - .1, 1e9, 'THE WAR GOES BADLY', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('suspected', 70) - .3, 1e9, 'ARE THE KING AND QUEEN HELPING THE ENEMY?', cy=255, col=CREME)
    return fr


def s_brunswick(t, lt, D):
    """Satz 71-72: Manifest des Herzogs von Braunschweig; Drohung bewirkt das Gegenteil."""
    fr = _dunkel()
    a = fade(t, T(71) - .2, 1e9, .5)
    dy = Dyn(); pergament(dy, 660, 330, 1260, 880, int(255 * a), 11, ease((t - T(71)) / 2.5), oben=120); dy.draw(fr)
    put(fr, sprite((('MANIFESTO', TINTE),), K.SERIF, 52, 8, shadow=False), 400, a)
    headline(fr, t, T(71) - .1, E(71) + .3, 'JULY 1792', size=90, cy=170, sp=12)
    unterzeile(fr, t, wort('Duke', 71) - .2, E(71) + .3, 'THE DUKE OF BRUNSWICK, ENEMY COMMANDER', cy=255, col=CREME)
    stempel(fr, t, wort('destroy', 71) - .1, E(71) + .3, 'PARIS WILL BE DESTROYED', cy=640, size=60)
    dunkel_ueber(fr, fade(t, T(72) - .1, 1e9, .4), 110)
    unterzeile(fr, t, T(72) - .1, wort('threat', 72) - .2, 'HE WANTED TO PROTECT THE KING', cy=170, col=CREME, size=44)
    headline(fr, t, wort('threat', 72) - .2, 1e9, (('IT DID THE ', CREME), ('OPPOSITE', OCKER)), size=90, cy=170, sp=10)
    return fr


def s_sturm(t, lt, D):
    """Satz 73-74: 10. August 1792 Tuileriensturm; Festnahme; Republik im September."""
    L = _bg(L_paris_feuer, 'parisfeuer')
    cam = kamera(lt, D, 1.0, 1.1, (30, 0), (-30, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    FUNKEN.draw(fr, t, .9)
    dy = Dyn(); menge(dy, cam, 1.0, -300, 2000, 1020, 22, t, 2.0, seed=41, pose='geh', tempo=.8, waffen=.6, frauen=.15, t0=st(73)); dy.draw(fr)
    headline(fr, t, T(73) - .1, E(73) + .3, '10 AUGUST 1792', size=96, cy=170, sp=12)
    unterzeile(fr, t, wort('armed', 73) - .2, E(73) + .3, 'ARMED CROWDS STORM THE TUILERIES PALACE', cy=255)
    unterzeile(fr, t, T(74) - .1, wort('September', 74) - .2, 'THE KING IS ARRESTED', cy=170, col=CREME, size=48)
    a = fade(t, wort('September', 74) - .3, 1e9)
    if a > 0:
        dunkel_ueber(fr, a, 130)
        headline(fr, t, wort('September', 74) - .3, 1e9, 'SEPTEMBER 1792', size=84, cy=170, sp=10)
        stempel(fr, t, wort('republic', 74) - .1, 1e9, 'REPUBLIC', cy=520, size=120, col=(176, 52, 40))
        unterzeile(fr, t, wort('without', 74) - .3, 1e9, 'A STATE WITHOUT A KING', cy=700, col=CREME, size=44)
    return fr


def s_ende(t, lt, D):
    """Satz 75-77: Prozess wegen Hochverrats; Hinrichtung 21. Januar 1793 (ohne Bild der Hinrichtung); Marie Antoinette."""
    L = _bg(L_saal, 'saal')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = grund(L['halle'], cam, .7); place(fr, L['licht'], cam, .7, .6)
    dy = Dyn()
    for i in range(12):
        for row in range(2):
            (x, y), z = cam.scr(1.0, 160 + i * 145, 940 - row * 40)
            if 760 < x < 1160 and row == 0: continue
            mensch(dy, x, y, (1.5 - row * .15) * z, 'steh', 0, 1 if x < 960 else -1, 'mann', mix(SIL, (40, 34, 34), row * .3))
    (x, y), z = cam.scr(1.0, 960, 1000); mensch(dy, x, y, 2.6 * z, 'steh', 0, 1, 'koenig', SIL)
    dy.draw(fr)
    headline(fr, t, T(75) - .1, E(75) + .3, 'ON TRIAL FOR TREASON', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(75) + .4, E(75) + .3, 'TREASON: BETRAYING YOUR OWN COUNTRY', cy=255, col=CREME, size=34)
    a = fade(t, T(76) - .3, 1e9, .6)
    if a > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(225 * a))))
        dy = Dyn(); k = ease((t - T(76)) / 2.4); krone(dy, 960, 420 + 260 * k, 5, OCKER, int(255 * a * (1 - .6 * k))); dy.draw(fr)
        headline(fr, t, T(76) - .1, E(76) + .3, '21 JANUARY 1793', size=96, cy=170, sp=12)
        unterzeile(fr, t, wort('executed', 76) - .2, E(76) + .3, 'LOUIS XVI IS EXECUTED IN PARIS', cy=255, col=CREME)
        headline(fr, t, T(77) - .1, 1e9, '16 OCTOBER 1793', size=96, cy=170, sp=12)
        unterzeile(fr, t, T(77) + .2, 1e9, 'MARIE ANTOINETTE  ·  9 MONTHS LATER', cy=255, col=CREME)
    return fr


def s_terror(t, lt, D):
    """Satz 78-79: Terrorherrschaft, ca. 17.000 Todesurteile; Robespierre gestürzt Juli 1794."""
    fr = _dunkel((40, 14, 10))
    headline(fr, t, wort('Reign', 78) - .3, E(78) + .3, 'THE REIGN OF TERROR', size=90, cy=170, sp=10, col=(200, 80, 60))
    zaehler(fr, t, wort('seventeen', 78) - .4, E(78) + .3, 17000, dauer=2.0, prefix='≈ ', size=130, cy=520)
    unterzeile(fr, t, wort('seventeen', 78) + .4, E(78) + .3, 'OFFICIAL DEATH SENTENCES', cy=630, col=CREME, size=40)
    a = fade(t, T(79) - .2, 1e9)
    if a > 0:
        headline(fr, t, T(79) - .1, 1e9, 'JULY 1794', size=90, cy=170, sp=12)
        put(fr, sprite((('MAXIMILIEN ROBESPIERRE', CREME),), K.SERIF, 70, 6), 500, a)
        put(fr, sprite((('OVERTHROWN  ·  THE TERROR ENDS', OCKER),), K.SANS, 40, 6), 600, a * ease((t - wort('overthrown', 79) + .2) / .5))
    return fr


def s_antwort(t, lt, D):
    """Satz 80-86: Kapitel 7, Antwort: Schulden, Hunger, Ideen, Flucht und Krieg; 4 Jahre."""
    fr = _dunkel()
    kapitelkarte(fr, t, T(80) - .4, T(80) + 2.0, 7, 'THE ANSWER')
    headline(fr, t, T(80) + 2.0, E(80) + .3, (('HOW COULD THEY BRING DOWN THEIR KING SO FAST', CREME), ('?', OCKER)), size=56, cy=170, sp=5)
    headline(fr, t, T(81) - .1, E(81) + .2, 'NOT ONE SINGLE DAY', size=84, cy=170, sp=8)
    teile = [('DEBT', 'ESTATES-GENERAL', 82, 'Debt'), ('HUNGER', 'PEOPLE ON THE STREETS', 83, 'Hunger'),
             ('IDEAS', 'WORDS FOR THEIR ANGER', 84, 'New'), ('ESCAPE + WAR', 'THE LAST TRUST GONE', 85, 'escape')]
    c = fade(t, T(86) - .2, 1e9)
    b = fade(t, T(82) - .2, 1e9, .4) * (1 - c)
    if b > 0:
        dy = Dyn()
        for j, (titel, sub, si, tok) in enumerate(teile):
            al = b * ease((t - T(si) + .2) / .5); x = 300 + j * 440
            dy.circ((x, 520), 118, (14, 12, 12), int(255 * al)); dy.circ((x, 520), 112, mix(ROT, OCKER, j / 3), int(220 * al))
            if j: dy.line([(x - 322, 520), (x - 118, 520)], OCKER, 4, int(255 * al))
        dy.draw(fr)
        for j, (titel, sub, si, tok) in enumerate(teile):
            al = b * ease((t - T(si) + .2) / .5); x = 300 + j * 440
            put(fr, sprite(((titel, CREME),), K.SERIF, 38 if j < 3 else 26, 3), 520, al, cx=x)
            put(fr, sprite(((sub, OCKER),), K.SANS, 22, 3), 680, al, cx=x)
        headline(fr, t, T(82) - .1, T(86) - .1, 'FOUR CAUSES, ONE AFTER ANOTHER', size=64, cy=170, sp=6)
    if c > 0:
        zaehler(fr, t, T(86) - .1, 1e9, 1793, von=1789, dauer=1.6, fmt='{:.0f}', prefix='1789  →  ', size=100, cy=470)
        unterzeile(fr, t, wort('4', 86) - .3, 1e9, 'JUST 4 YEARS', cy=590, col=OCKER, size=56)
    return fr


def s_napoleon(t, lt, D):
    """Satz 87-89: Twist - Napoleon krönt sich 1804 selbst."""
    L = _bg(L_saal, 'saal')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (0, -30))
    fr = grund(L['halle'], cam, .7); place(fr, L['licht'], cam, .7)
    dy = Dyn()
    (x, y), z = cam.scr(1.0, 960, 1000)
    hc = mensch(dy, x, y, 4.2 * z, 'steh', 0, 1, 'koenig', SIL)
    k = ease((t - wort('crown', 88) + .4) / 1.6)
    if t > T(88) - .2:
        s_ = 4.2 * z; ky = hc[1] - 12 * s_ - 26 * s_ * (1 - k)
        for sd in (-1, 1): dy.line([(hc[0] + sd * 8 * s_, hc[1] + 18 * s_), (hc[0] + sd * 22 * s_, hc[1] + 2 * s_ - 18 * s_ * (1 - k)), (hc[0] + sd * 15 * s_, ky + 2 * s_)], SIL, 6 * s_)
        krone(dy, hc[0], ky, 1.0 * s_, OCKER)
    dy.draw(fr)
    headline(fr, t, T(87) - .1, E(87) + .3, 'THE TWIST', size=100, cy=170, sp=14, col=OCKER)
    unterzeile(fr, t, T(88) - .1, E(88) + .3, 'NOT EVEN 12 YEARS LATER  ·  A CROWN AGAIN', cy=170, col=CREME, size=42)
    headline(fr, t, T(89) - .1, 1e9, 'NAPOLEON BONAPARTE', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('1804', 89) - .3, 1e9, '1804  ·  EMPEROR OF THE FRENCH', cy=255)
    return fr


def s_erbe(t, lt, D):
    """Satz 90-91: Die Ideen überleben: Gleichheit vor dem Gesetz, Macht vom Volk, Meter und Kilogramm."""
    L = _bg(L_paris, 'paris')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = grund(L['sky'], cam, .05); place(fr, L['stars'], cam, .05); place(fr, L['s1'], cam, .45); place(fr, L['s2'], cam, .8)
    dunkel_ueber(fr, 1, 90)
    headline(fr, t, T(90) - .1, E(90) + .3, 'BUT THE IDEAS OUTLIVED HIM', size=84, cy=170, sp=8)
    for j, (titel, sub, tok) in enumerate((('EQUAL RIGHTS', 'BEFORE THE LAW', 'Equal'), ('POWER', 'FROM THE PEOPLE', 'power'), ('METRE · KILOGRAM', 'MEASURED THE SAME FOR ALL', 'metre'))):
        al = fade(t, wort(tok, 91) - .3, 1e9)
        put(fr, sprite(((titel, OCKER),), K.SERIF, 56 if j < 2 else 46, 6), 450, al, cx=380 + j * 580)
        put(fr, sprite(((sub, CREME),), K.SANS, 28, 4), 530, al * ease((t - wort(tok, 91)) / .6), cx=380 + j * 580)
    headline(fr, t, wort('revolutionary', 91) - .3, 1e9, 'BEGAN IN REVOLUTIONARY FRANCE', size=64, cy=170, sp=6)
    return fr


def s_ausblick(t, lt, D):
    """Satz 92-93: nächstes Video (David und Goliat), Abo-Hinweis."""
    fr = _dunkel((34, 26, 14))
    dy = Dyn()
    (x, y) = (760, 860); figur(dy, x, y, 2.2, 'steh', 0, 1, SIL, kilt=True)
    gx, gy = 1240, 860; figur(dy, gx, gy, 5.0, 'steh', 0, -1, SIL, kilt=True)
    dy.draw(fr)
    headline(fr, t, T(92) - .2, E(92) + .3, (('NEXT  ', OCKER), ('DAVID AND GOLIATH', CREME)), size=80, cy=170, sp=8)
    unterzeile(fr, t, wort('shepherd', 92) - .2, E(92) + .3, 'A SHEPHERD BOY, A GIANT, AND WHAT REALLY HAPPENED', cy=255, col=CREME)
    al = fade(t, T(93) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(215 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
K.SZENEN = [
    (0, s_flucht, None),
    (st(4, .5), s_louis, ('dunkel', .9)),
    (st(9, .6), s_pleite, ('dunkel', 1.0)),
    (st(13), s_koenigin, ('wipe', .6)),
    (st(16), s_staende, ('fade', .7)),
    (st(21, .6), s_hagel, ('dunkel', 1.0)),
    (st(23), s_brot, ('wipe', .6)),
    (st(25), s_ideen, ('fade', .7)),
    (st(26), s_generalstaende, ('iris', .8)),
    (st(28, .6), s_assembly, ('dunkel', 1.0)),
    (st(32), s_truppen, ('wipe', .6)),
    (st(35), s_pulver, ('whip', .5)),
    (st(37), s_bastille, ('fade', .7)),
    (st(42), s_thron, ('wipe', .6)),
    (st(45, .6), s_rechte, ('dunkel', 1.0)),
    (st(49), s_marsch, ('fade', .7)),
    (st(53), s_tuilerien, ('wipe', .6)),
    (st(56, .6), s_route, ('dunkel', 1.0)),
    (st(59), s_drouet, ('iris', .8)),
    (st(61), s_varennes, ('iris', .8)),
    (st(63), s_rueckkehr, ('fade', .7)),
    (st(68, .6), s_krieg, ('dunkel', 1.0)),
    (st(71), s_brunswick, ('wipe', .6)),
    (st(73), s_sturm, ('whip', .5)),
    (st(75), s_ende, ('dunkel', .8)),
    (st(78), s_terror, ('fade', .7)),
    (st(80, .6), s_antwort, ('dunkel', 1.0)),
    (st(87), s_napoleon, ('iris', .8)),
    (st(90), s_erbe, ('fade', .8)),
    (st(92, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('tuilerien', L_tuilerien), ('versailles', L_versailles), ('feld', L_feld), ('paris', L_paris), ('parisfeuer', L_paris_feuer),
                 ('bastille', L_bastille), ('saal', L_saal), ('strasse', L_strasse), ('stadt', L_stadt)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
