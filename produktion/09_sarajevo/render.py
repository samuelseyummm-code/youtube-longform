"""Video 9: One Wrong Turn - Sarajevo 1914 - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/09_sarajevo/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import bild as K
from kit import karte as KA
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

# ---------- Farben (innerhalb der Marke) ----------
MORGEN = [(0, (18, 20, 28)), (380, (56, 54, 62)), (620, (150, 110, 74)), (720, (190, 140, 84))]
SOMMER = [(0, (22, 24, 32)), (360, (70, 64, 66)), (620, (164, 124, 82)), (720, (196, 150, 92))]
ABEND = [(0, (12, 13, 17)), (420, (33, 31, 34)), (640, (92, 62, 40)), (720, (120, 80, 44))]
NACHT = [(0, (8, 9, 13)), (420, (20, 21, 28)), (640, (36, 34, 40)), (720, (48, 42, 44))]
PAPIER, TINTE = (196, 182, 152), (52, 42, 34)
HAUS1, HAUS2, HAUS3 = (44, 38, 38), (54, 46, 44), (36, 32, 34)
FLUSSC, FLUSS_H = (34, 44, 56), (70, 86, 100)
BLAU = (70, 96, 140)            # Entente
GRAU = (110, 104, 96)


def st(i, vor=.35): return T(i) - vor


def kap(fr, t, a, b, nr, titel):
    """Kapitelkarte mit kräftiger Abdunklung, damit keine Kartenbeschriftung durchscheint."""
    k = fade(t, a, b, .5, .6)
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(170 * k))))
    kapitelkarte(fr, t, a, b, nr, titel)


def dunkel_ueber(fr, k, a=150):
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(a * k))))


def _dunkel(warm=(30, 20, 12)):
    fr = Image.new('RGBA', (W, H), (18, 16, 18, 255))
    a = np.asarray(fr).astype(np.float32); a[..., :3] += KA._noise()[..., None] * 8
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([360, 160, 1560, 1000], fill=255); g = g.filter(ImageFilter.GaussianBlur(160))
    a[..., :3] += (np.asarray(g, np.float32)[..., None] / 255) * np.array(warm); return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def label(fr, text, x, y, al, col=CREME, size=30, font=None):
    put(fr, sprite(((text, col),), font or K.SANS, size, 4), y, al, cx=x)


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


def pfeil_linie(fr, pts, k, col=OCKER, a=1.0, w=7, gr=24):
    """Linie schrittweise gezeichnet (Bildschirmpunkte), mit Pfeilspitze am Ende."""
    if a <= 0 or k <= 0: return
    q = teil(pts, k)
    if len(q) < 2: return
    dy = Dyn(); dy.line(q, col, w, int(255 * a)); dy.draw(fr)
    (x0, y0), (x1, y1) = q[-2], q[-1]
    an = math.atan2(y1 - y0, x1 - x0)
    dy = Dyn(); dy.poly([(x1 + gr * math.cos(an), y1 + gr * math.sin(an)), (x1 + gr * .8 * math.cos(an + 2.3), y1 + gr * .8 * math.sin(an + 2.3)),
                         (x1 + gr * .8 * math.cos(an - 2.3), y1 + gr * .8 * math.sin(an - 2.3))], col, int(255 * a)); dy.draw(fr)


def tafel_bg(fr, x0, y0, x1, y1, a, col=(16, 15, 17), rand=GOLD):
    if a <= 0: return
    dy = Dyn(); dy.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, int(225 * a))
    for p0, p1 in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): dy.line([p0, p1], rand, 2, int(200 * a))
    dy.draw(fr)


# ===================== Figuren und Dinge =====================
def mann(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, hut=None, mantel=True, rim=None, hand=None):
    """Mann um 1914: Anzug/Mantel; hut: None | 'hut' (Bowler) | 'kappe' | 'helm' (Federhelm) | 'fes' | 'zylinder'."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, hand=hand, kilt=False, a=a, rim=rim)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    if mantel and pose in ('steh', 'zeig', 'geh'):
        dy.poly([F(-9, -78), F(9, -78), F(14, -30), F(-13, -30)], col, a)
    if hut == 'hut':
        dy.poly([Hd(-13, -5), Hd(13, -5), Hd(13, -8), Hd(-13, -8)], col, a); dy.circ(Hd(0, -10), 8 * s, col, a)
    elif hut == 'kappe':
        dy.poly([Hd(-9, -6), Hd(9, -8), Hd(16, -5), Hd(9, -3), Hd(-9, -3)], col, a); dy.circ(Hd(0, -7), 7.5 * s, col, a)
    elif hut == 'helm':     # Generalshut mit Federbusch
        dy.poly([Hd(-10, -6), Hd(10, -6), Hd(8, -17), Hd(-8, -17)], col, a)
        for k in range(5): dy.line([Hd(0, -17), Hd(-14 + k * 4 - dirn * 6, -30 + abs(k - 2) * 2)], col, 2.6 * s, a)
    elif hut == 'fes':
        dy.poly([Hd(-7, -6), Hd(7, -6), Hd(6, -19), Hd(-6, -19)], col, a)
    elif hut == 'zylinder':
        dy.poly([Hd(-13, -6), Hd(13, -6), Hd(13, -9), Hd(-13, -9)], col, a); dy.poly([Hd(-8, -9), Hd(8, -9), Hd(8, -26), Hd(-8, -26)], col, a)
    return hc


def frau(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, rim=None):
    """Dame um 1914: langes Kleid, großer Hut."""
    hc = figur(dy, x, y, s, 'steh' if pose == 'steh' else pose, ph, dirn, col, kilt=False, a=a, rim=rim)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    dy.poly([F(-9, -76), F(9, -76), F(22, 0), F(-21, 0)], col, a)
    dy.poly([Hd(-22, -4), Hd(22, -4), Hd(18, -9), Hd(-18, -9)], col, a); dy.circ(Hd(2, -11), 9 * s, col, a)
    return hc


def sitzend(dy, x, y, s, dirn=1, col=SIL, a=255, hut=None, dame=False):
    """Oberkörper im Auto (x, y = Sitzhöhe)."""
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    dy.poly([F(-10, 0), F(10, 0), F(8, -30), F(-8, -30)], col, a)
    hc = F(1, -40); dy.circ(hc, 8.6 * s, col, a)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    if dame:
        dy.poly([Hd(-22, -4), Hd(22, -4), Hd(18, -9), Hd(-18, -9)], col, a); dy.circ(Hd(2, -11), 9 * s, col, a)
    elif hut == 'helm':
        dy.poly([Hd(-10, -6), Hd(10, -6), Hd(8, -17), Hd(-8, -17)], col, a)
        for k in range(5): dy.line([Hd(0, -17), Hd(-14 + k * 4 - dirn * 6, -30 + abs(k - 2) * 2)], (40, 70, 50), 2.6 * s, a)
    elif hut == 'kappe':
        dy.poly([Hd(-9, -6), Hd(9, -8), Hd(16, -5), Hd(9, -3), Hd(-9, -3)], col, a); dy.circ(Hd(0, -7), 7.5 * s, col, a)
    return hc


def auto(dy, x, y, s, dirn=1, col=SIL, a=255, ph=0., insassen=True, sink=0.):
    """Offener Tourenwagen um 1911, Seitenansicht; x = Mitte, y = Boden; dirn = Fahrtrichtung. sink: Sophie sinkt (0..1)."""
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    lack = mix(col, (40, 40, 44), .5)
    dy.poly([F(-128, -30), F(128, -30), F(134, -50), F(78, -56), F(44, -60), F(-58, -60), F(-108, -72), F(-130, -56)], col, a)   # Wanne
    dy.poly([F(44, -60), F(128, -52), F(130, -46), F(44, -52)], lack, a)                                                   # Motorhaube
    dy.line([F(-120, -30), F(-120, -26), F(126, -26)], lack, 3 * s, a)                                                     # Trittbrett
    dy.line([F(42, -60), F(52, -96)], (120, 120, 126), 2 * s, int(a * .8))                                                 # Windschutzscheibe
    dy.poly([F(-136, -70), F(-104, -82), F(-98, -74), F(-130, -62)], col, a)                                               # gefaltetes Verdeck
    for wu in (-84, 90):
        c = F(wu, -24); dy.circ(c, 25 * s, col, a); dy.circ(c, 16 * s, (58, 54, 52), a); dy.circ(c, 5 * s, col, a)
        for k in range(6):
            an = ph + k * math.pi / 3; dy.line([c, (c[0] + 15 * s * math.cos(an), c[1] + 15 * s * math.sin(an))], col, 2 * s, a)
        dy.line([F(wu - 32, -40), F(wu - 18, -52), F(wu + 18, -52), F(wu + 32, -40)], col, 4 * s, a)                     # Kotflügel
    dy.circ(F(132, -56), 5 * s, (200, 180, 140), a)                                                                         # Lampe
    if insassen:
        sitzend(dy, *F(22, -58), s, dirn, col, a, hut='kappe')                                     # Fahrer
        sitzend(dy, *F(-44, -60), s * .95, -dirn, col, a)                                          # Potiorek (Klappsitz, gegenüber)
        sitzend(dy, *F(-86, -62), s, dirn, col, a, hut='helm')                                     # Erzherzog
        q = F(-110, -62 + 18 * sink); sitzend(dy, q[0] + dirn * 12 * sink * s, q[1], s * .95, dirn, col, a, dame=True)   # Sophie


def bombe(dy, x, y, s, col=(30, 30, 32), a=255):
    dy.circ((x, y), 11 * s, col, a); dy.poly([(x - 4 * s, y - 10 * s), (x + 4 * s, y - 10 * s), (x + 3 * s, y - 17 * s), (x - 3 * s, y - 17 * s)], col, a)


def pistole(dy, x, y, s, col=CREME, a=255):
    F = lambda u, v: (x + u * s, y + v * s)
    dy.poly([F(-30, -12), F(34, -12), F(34, 2), F(-6, 2), F(-10, 26), F(-26, 26), F(-22, 2), F(-30, 2)], col, a)


def laterne(dy, x, base, h, col=SIL, a=255):
    dy.line([(x, base), (x, base - h)], col, 5, a); dy.line([(x, base - h), (x + 26, base - h - 6)], col, 4, a)
    dy.poly([(x + 18, base - h - 4), (x + 34, base - h - 4), (x + 30, base - h + 14), (x + 22, base - h + 14)], col, a)


# ===================== Hintergründe =====================
def _haeuser(p, base, seed, col=HAUS1, fenster_a=70, hmin=200, hmax=330, x0=-MX, x1=W + MX, minarett=False):
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        w = r.uniform(150, 250); h = r.uniform(hmin, hmax); c = mix(col, (0, 0, 0), r.uniform(0, .25))
        p.rect(x, base - h, x + w, base, c)
        p.poly([(x - 6, base - h), (x + w + 6, base - h), (x + w - 20, base - h - 30), (x + 20, base - h - 30)], mix(c, (0, 0, 0), .2))   # Dach
        for yy in range(int(base - h + 30), int(base - 70), 62):
            for xx in range(int(x + 22), int(x + w - 30), 46):
                p.rect(xx, yy, xx + 20, yy + 34, FENSTER if r.random() < .25 else (24, 24, 30), fenster_a if r.random() < .25 else 160)
        x += w + r.uniform(0, 10)
    if minarett:
        for mx_ in (330, 1450):
            p.rect(mx_ - 12, base - 520, mx_ + 12, base, mix(col, (0, 0, 0), .3)); p.poly([(mx_ - 14, base - 520), (mx_ + 14, base - 520), (mx_, base - 600)], mix(col, (0, 0, 0), .3))
            p.rect(mx_ - 20, base - 440, mx_ + 20, base - 430, mix(col, (0, 0, 0), .3))


def L_ecke():
    """Straßenecke an der Lateinerbrücke: Laden (Schiller), Häuser, Pflaster."""
    def f(p):
        X, Y = ridge_pts(430, 30, 3, 8); ridge(p, X, Y, (62, 56, 58), mix((62, 56, 58), KANTE, .2), 1.2)   # Berge um Sarajevo
        _haeuser(p, 640, 4, HAUS3, 50, 140, 220, minarett=True)
        _haeuser(p, 780, 9, HAUS1, 90, 260, 380)
        p.rect(980, 470, 1500, 780, (60, 50, 44))                       # Ladenhaus
        p.rect(1000, 600, 1480, 780, (40, 32, 28))
        for xx in (1030, 1270): p.rect(xx, 630, xx + 190, 760, (150, 112, 64), 150)   # Schaufenster
        p.poly([(990, 590), (1490, 590), (1520, 640), (960, 640)], (110, 50, 40))       # Markise
        for k in range(10): p.rect(960 + k * 56, 630, 988 + k * 56, 640, (150, 120, 90))
        p.rect(-MX, 780, W + MX, H + MY, (56, 50, 46))
        for yy in range(800, H + MY, 34):
            for xx in range(-MX + (yy // 34 % 2) * 30, W + MX, 60): p.rect(xx, yy, xx + 54, yy + 28, (62, 56, 51))
        p.rect(-MX, 780, W + MX, 790, (80, 72, 64))
    return {'sky': sky(SOMMER, [(800, 560, 900, 200, (240, 190, 120), .5)]), 'land': _p(f)}


def L_quai():
    """Appel-Kai: Straße am Fluss, Ufermauer, Laternen, Häuserzeile, Berge."""
    def f(p):
        X, Y = ridge_pts(420, 36, 11, 8); ridge(p, X, Y, (64, 58, 60), mix((64, 58, 60), KANTE, .2), 1.2)
        _haeuser(p, 700, 12, HAUS2, 70, 200, 320, minarett=True)
        p.rect(-MX, 700, W + MX, 860, (62, 56, 50))                      # Fahrbahn
        p.rect(-MX, 700, W + MX, 708, (84, 76, 68))
        p.rect(-MX, 860, W + MX, 880, (88, 80, 70))                      # Ufermauer
        for xx in range(-MX, W + MX, 120): p.rect(xx, 852, xx + 12, 880, (70, 64, 58))
        p.rect(-MX, 880, W + MX, H + MY, FLUSSC)
        for k in range(30): p.rect(-MX + k * 80, 900 + (k % 3) * 18, -MX + k * 80 + 50, 903 + (k % 3) * 18, mix(FLUSSC, FLUSS_H, .5))
    return {'sky': sky(SOMMER, [(1300, 520, 800, 200, (240, 190, 120), .45)]), 'land': _p(f)}


def L_rathaus():
    """Rathaus (Vijećnica) im maurischen Stil: Streifen, Spitzbögen."""
    def f(p):
        X, Y = ridge_pts(440, 30, 21, 8); ridge(p, X, Y, (64, 58, 60), mix((64, 58, 60), KANTE, .2), 1.2)
        p.rect(460, 300, 1460, 790, (96, 72, 54))
        for yy in range(300, 790, 36): p.rect(460, yy, 1460, yy + 16, (120, 88, 60))       # Streifen
        p.rect(840, 200, 1080, 300, (96, 72, 54)); p.rect(860, 160, 1060, 200, (110, 80, 56))
        for xx in range(500, 1440, 120):
            for yy, hh in ((380, 130), (560, 150)):
                p.rect(xx, yy, xx + 70, yy + hh, (24, 20, 22))
                p.ell(xx + 35, yy, 35, 30, (24, 20, 22))
        p.rect(880, 640, 1040, 790, (20, 16, 18)); p.ell(960, 640, 80, 60, (20, 16, 18))
        for k in range(18): p.rect(480 + k * 54, 288, 500 + k * 54, 300, (110, 80, 56))
        p.rect(-MX, 790, W + MX, H + MY, (60, 54, 48)); p.rect(-MX, 790, W + MX, 798, (84, 76, 68))
    return {'sky': sky(SOMMER, [(960, 560, 900, 200, (240, 190, 120), .45)]), 'land': _p(f)}


def L_hof():
    """Saal am Wiener Hof: Säulen, Kronleuchter-Schein, Parkett."""
    def f(p):
        p.rect(-MX, -MY, W + MX, H + MY, (24, 20, 20))
        for x in (160, 560, 1360, 1760):
            p.rect(x - 46, 100, x + 46, 820, (44, 36, 32)); p.rect(x - 64, 80, x + 64, 110, (60, 48, 38))
            for k in range(4): p.line([(x - 30 + k * 20, 120), (x - 30 + k * 20, 810)], (36, 30, 26), 2)
        p.rect(-MX, 820, W + MX, H + MY, (40, 30, 24))
        for xx in range(-MX, W + MX, 90): p.line([(xx, 820), (xx - 160, H + MY)], (34, 26, 20), 3)
        p.glow(960, 420, 520, 260, (220, 160, 90), 110, 120)
        for k in range(9): p.ell(800 + k * 40, 400 + abs(k - 4) * 8, 6, 9, (250, 210, 140), 220)
    return {'sky': _p(lambda p: None), 'land': _p(f)}


def L_zimmer():
    def f(p):
        p.rect(-MX, -MY, W + MX, H + MY, (18, 15, 14))
        p.rect(-MX, 740, W + MX, H + MY, (28, 22, 18))
        p.rect(300, 640, 1620, 670, (52, 40, 30)); p.rect(340, 670, 370, 800, (40, 30, 24)); p.rect(1550, 670, 1580, 800, (40, 30, 24))
        p.glow(960, 520, 420, 260, (200, 140, 70), 90, 90)
    return {'sky': _p(lambda p: None), 'land': _p(f)}


def L_gefaengnis():
    def f(p):
        p.rect(-MX, -MY, W + MX, H + MY, (30, 28, 30))
        r = np.random.default_rng(5)
        for yy in range(-MY, H + MY, 60):
            for xx in range(-MX + (yy // 60 % 2) * 60, W + MX, 120): p.rect(xx + 2, yy + 2, xx + 116, yy + 56, mix((44, 40, 42), (0, 0, 0), r.uniform(0, .3)))
        p.rect(840, 200, 1080, 440, (12, 14, 20))
        p.glow(960, 320, 200, 160, (120, 130, 150), 90, 60)
        for xx in (880, 930, 990, 1040): p.rect(xx - 5, 200, xx + 5, 440, (20, 20, 22))
        p.rect(-MX, 860, W + MX, H + MY, (22, 20, 22))
    return {'sky': _p(lambda p: None), 'land': _p(f)}


def L_museum():
    def f(p):
        p.rect(-MX, -MY, W + MX, H + MY, (16, 15, 16))
        for x in (260, 1660): p.rect(x - 40, 120, x + 40, 800, (30, 27, 27))
        p.rect(-MX, 800, W + MX, H + MY, (30, 26, 24))
        p.rect(560, 760, 1360, 800, (48, 42, 38))
        p.soft(lambda d, to: d.polygon(to([(880, -MY), (1040, -MY), (1420, 800), (500, 800)]), fill=255), 40, (230, 200, 150), 46)
    return {'sky': _p(lambda p: None), 'land': _p(f)}


def L_vulkan():
    def f(p):
        p.poly([(-MX, 760), (420, 560), (760, 330), (900, 300), (1060, 340), (1500, 600), (W + MX, 700), (W + MX, H + MY), (-MX, H + MY)], (40, 32, 32))
        p.glow(930, 290, 140, 60, (240, 140, 60), 160, 40)
        p.rect(-MX, 820, W + MX, H + MY, (30, 26, 26))
        for k in range(14): p.rect(140 + k * 120, 760, 210 + k * 120, 820, (52, 44, 40)); p.rect(150 + k * 120, 720, 160 + k * 120, 760, (52, 44, 40))
    return {'sky': sky(ABEND, [(930, 200, 500, 300, (180, 90, 50), .4)]), 'land': _p(f)}


def _bg(fn, name): return K.layers(name, fn)


def bild(L, cam, stars_=True):
    fr = grund(L['sky'], cam, .05)
    if stars_ and 'stars' in L: place(fr, L['stars'], cam, .05)
    place(fr, L['land'], cam, .6)
    return fr


# ===================== Karte Europa 1914 (grobe Umrisse, mit Land verschnitten) =====================
OST_DE = [(55.3, 21.3), (55.1, 22.6), (54.4, 22.8), (53.9, 22.2), (53.3, 20.6), (52.9, 19.3), (52.4, 18.3), (51.6, 18.2), (51.0, 18.6), (50.3, 19.2)]
DE_AU = [(50.3, 19.2), (50.0, 18.2), (50.4, 16.8), (50.8, 15.0), (50.3, 12.2), (49.4, 12.6), (48.6, 13.8), (47.7, 13.0), (47.5, 10.2), (47.6, 9.6)]
DEUTSCHLAND = [[(57.0, 8.0), (55.5, 8.0), (55.5, 14.0), (55.6, 18.0)] + OST_DE + DE_AU[1:] +
               [(47.6, 7.6), (47.5, 7.0), (48.3, 7.1), (48.6, 6.7), (49.0, 5.95), (49.5, 6.1), (50.1, 6.1), (50.8, 6.0), (51.8, 6.0), (53.4, 6.6), (55.0, 6.0)]]
AUSTRIA = [[(50.3, 19.2)] + [(50.25, 20.5), (50.4, 22.5), (50.6, 24.0), (49.6, 25.9), (48.4, 26.5), (47.9, 25.6), (47.3, 24.9), (46.4, 26.4), (45.5, 26.0),
            (45.4, 25.0), (45.0, 23.0), (44.6, 22.2), (44.85, 20.6), (44.85, 19.35), (43.6, 19.5), (43.0, 18.9), (42.45, 18.5),
            (42.2, 18.2), (43.2, 16.0), (44.4, 14.6), (45.3, 13.4), (45.7, 13.6), (46.1, 13.5), (46.6, 12.4), (46.0, 11.2), (45.8, 11.0),
            (46.3, 10.4), (46.9, 10.5), (47.3, 9.5)] + DE_AU[::-1]]
BOSNIEN = [[(45.2, 15.8), (45.15, 17.0), (45.05, 18.5), (44.85, 19.35), (43.6, 19.5), (43.0, 18.9), (42.45, 18.5), (42.9, 17.7), (43.3, 17.1),
            (43.9, 16.3), (44.6, 15.8)]]
SERBIEN = [[(44.85, 19.35), (44.85, 20.6), (44.6, 22.2), (44.2, 22.7), (42.9, 22.6), (42.3, 22.4), (41.3, 22.8), (41.1, 22.0), (41.0, 20.8),
            (41.8, 20.5), (42.3, 20.6), (42.9, 20.5), (43.3, 19.9), (43.6, 19.5)]]
RUSSLAND = [[(60.0, 21.0), (75, 21.0), (75, 80), (40, 80), (41.5, 41.5), (44.0, 38.0), (45.3, 29.7), (45.5, 28.2), (48.3, 26.6), (48.4, 26.5), (49.6, 25.9),
             (50.6, 24.0), (50.4, 22.5), (50.25, 20.5), (50.3, 19.2)] + OST_DE[::-1] + [(56.5, 20.0)]]
FRANKREICH = [[(51.1, 2.55), (50.7, 3.2), (50.3, 4.2), (49.8, 4.8), (49.5, 5.8), (49.5, 6.1), (49.0, 5.95), (48.6, 6.7), (48.3, 7.1), (47.5, 7.0),
               (46.4, 6.1), (45.9, 6.9), (45.1, 7.0), (44.2, 7.7), (43.7, 7.5), (42.0, 6.0), (42.4, 3.2), (42.8, 1.5), (42.9, 0.0), (43.3, -1.8),
               (43.5, -6.0), (48.5, -6.5), (51.1, 1.5)]]
BELGIEN = [[(51.4, 2.5), (51.5, 4.3), (51.3, 5.0), (51.2, 5.8), (50.8, 6.0), (50.1, 6.1), (49.5, 5.8), (49.8, 4.8), (50.3, 4.2), (50.7, 3.2), (51.1, 2.55)]]
ITALIEN = [[(43.7, 7.5), (44.2, 7.7), (45.1, 7.0), (45.9, 6.9), (46.4, 8.4), (46.0, 9.0), (46.5, 10.1), (46.9, 10.5), (46.3, 10.4), (45.8, 11.0),
            (46.0, 11.2), (46.6, 12.4), (46.1, 13.5), (45.7, 13.6), (44.5, 13.0), (42.0, 15.5), (41.0, 17.5), (40.0, 18.8), (36.0, 18.8), (36.0, 7.5)]]
BRITANNIEN = [[(49.8, -6.5), (59.0, -6.5), (59.0, 2.2), (49.8, 2.2)]]
OSMANEN = [[(42.0, 26.3), (41.7, 26.4), (41.2, 26.3), (40.4, 26.0), (40.0, 26.0), (36.0, 26.5), (35.5, 36.5), (37.0, 42.0), (39.0, 44.5), (41.5, 41.5),
            (42.0, 35.0), (41.5, 28.9), (42.0, 28.0)]]

ORTE = {'SARAJEVO': (43.86, 18.41), 'VIENNA': (48.21, 16.37), 'BELGRADE': (44.79, 20.45), 'BERLIN': (52.52, 13.40), 'PARIS': (48.86, 2.35),
        'LONDON': (51.50, -0.12), 'ST PETERSBURG': (59.94, 30.31), 'BUDAPEST': (47.50, 19.04), 'BRUSSELS': (50.85, 4.35), 'ROME': (41.9, 12.5)}
V_EUROPA = Ansicht(49.0, 15.0, 34)
V_BALKAN = Ansicht(44.2, 19.5, 120)
V_MITTE = Ansicht(47.6, 18.5, 72)
V_WEST = Ansicht(49.5, 6.0, 90)


def ort(name, a, seite='r', col=OCKER, puls=None, lab=None):
    return (name if lab is None else lab, ORTE[name], a, seite, col, puls)


def europa(v, gebiete=(), linien=(), punkte=(), texte=()):
    return M.karte(v, gebiete, linien, punkte, hinweis=True, texte=texte)


# ===================== Stadtplan Sarajevo (schematisch, nicht maßstäblich) =====================
# Bildschirmkoordinaten: Fluss waagerecht, Norden oben, Westen links. Appel-Kai am Nordufer.
KAI_Y = 650
FLUSS_Y0, FLUSS_Y1 = 692, 800
LATEIN_X = 760
RATHAUS_X = 1660
SCHILLER = (LATEIN_X - 72, KAI_Y - 66)
ATTENTAETER = [(330, KAI_Y - 46, 'o'), (420, KAI_Y - 46, 'o'), (380, KAI_Y + 32, 'u'), (600, KAI_Y - 46, 'o'), (820, KAI_Y - 46, 'o'), (1060, KAI_Y - 46, 'o')]
PRINCIP_I = 4    # Reihenfolge von West nach Ost = Reihenfolge, in der der Wagen sie am Morgen passiert


def stadtplan(fr, a=1.0, alt=0., neu=0., beschr=1.0):
    """Zeichnet den Plan; alt/neu: Anteil der eingezeichneten Route (0..1)."""
    if a <= 0: return
    A = int(255 * a)
    dy = Dyn()
    dy.poly([(-20, 310), (W + 20, 310), (W + 20, 930), (-20, 930)], (40, 36, 34), A)
    for k in range(10):        # Häuserblöcke Nordufer
        x0 = 40 + k * 190
        if abs(x0 + 70 - LATEIN_X) < 90: continue
        dy.poly([(x0, 330), (x0 + 150, 330), (x0 + 150, KAI_Y - 40), (x0, KAI_Y - 40)], (54, 48, 44), A)
    for k in range(10):        # Südufer
        x0 = 60 + k * 190; dy.poly([(x0, FLUSS_Y1 + 26), (x0 + 150, FLUSS_Y1 + 26), (x0 + 150, 920), (x0, 920)], (50, 45, 42), A)
    dy.poly([(-20, FLUSS_Y0), (W + 20, FLUSS_Y0), (W + 20, FLUSS_Y1), (-20, FLUSS_Y1)], FLUSSC, A)
    dy.poly([(-20, KAI_Y - 26), (W + 20, KAI_Y - 26), (W + 20, KAI_Y + 26), (-20, KAI_Y + 26)], (92, 84, 76), A)          # Appel-Kai
    dy.poly([(LATEIN_X - 26, 330), (LATEIN_X + 26, 330), (LATEIN_X + 26, KAI_Y), (LATEIN_X - 26, KAI_Y)], (92, 84, 76), A)   # Franz-Joseph-Str.
    for bx in (LATEIN_X, 1360, 380):
        dy.poly([(bx - 20, FLUSS_Y0 - 4), (bx + 20, FLUSS_Y0 - 4), (bx + 20, FLUSS_Y1 + 4), (bx - 20, FLUSS_Y1 + 4)], (120, 108, 92), A)
    dy.poly([(RATHAUS_X - 60, KAI_Y - 130), (RATHAUS_X + 60, KAI_Y - 130), (RATHAUS_X + 60, KAI_Y - 36), (RATHAUS_X - 60, KAI_Y - 36)], (130, 96, 64), A)
    dy.poly([(SCHILLER[0] - 44, SCHILLER[1] - 26), (SCHILLER[0] + 34, SCHILLER[1] - 26), (SCHILLER[0] + 34, SCHILLER[1] + 22), (SCHILLER[0] - 44, SCHILLER[1] + 22)], (130, 56, 44), A)
    dy.draw(fr)
    b = a * beschr
    if b > 0:
        label(fr, 'APPEL QUAY', 1480, KAI_Y + 2, b * .9 * (0 if alt > 0 or neu > 0 else 1), (36, 30, 28), 26)
        label(fr, 'MILJACKA RIVER', 1560, (FLUSS_Y0 + FLUSS_Y1) / 2 + 4, b * .9, (150, 176, 200), 26)
        label(fr, 'LATIN BRIDGE', LATEIN_X, FLUSS_Y1 + 58, b, CREME, 28)
        label(fr, 'TOWN HALL', RATHAUS_X, KAI_Y - 162, b, CREME, 28)
        label(fr, 'FRANZ JOSEPH ST.', LATEIN_X + 200, 362, b, CREME, 26)
        label(fr, "SCHILLER'S SHOP", SCHILLER[0] - 130, SCHILLER[1] - 58, b, OCKER, 26)
        spr = sprite((('SIMPLIFIED PLAN', (150, 140, 124)),), K.SANS, 18, 4, shadow=False); put(fr, spr, 60, a * .8, cx=W - 110 - (spr.width - 80), links=True)
    if alt > 0:
        pts = [(RATHAUS_X - 70, KAI_Y - 8), (LATEIN_X + 6, KAI_Y - 8), (LATEIN_X + 6, 350)]
        pfeil_linie(fr, pts, alt, (210, 96, 76), a, 7, 24)
    if neu > 0:
        pts = [(RATHAUS_X - 70, KAI_Y + 10), (90, KAI_Y + 10)]
        pfeil_linie(fr, pts, neu, (120, 196, 120), a, 7, 24)


def punkt(dy, x, y, col, a=255, r=15):
    dy.circ((x, y), r + 4, (14, 12, 12), a); dy.circ((x, y), r, col, a)


def auto_klein(dy, x, y, s, an=0., col=CREME, a=255):
    """Wagen von oben (Plan)."""
    c, sn = math.cos(an), math.sin(an)
    s *= 1.3
    R = lambda u, v: (x + (u * c - v * sn) * s, y + (u * sn + v * c) * s)
    dy.poly([R(-18, -8), R(18, -8), R(22, -4), R(22, 4), R(18, 8), R(-18, 8)], col, a)


# ===================== Szenen =====================
STAUB = Particles(60, 4, 2.2, 8, 6, 8, 70, (240, 210, 160), 1)
RAUCH = Particles(40, 8, 26, -14, 10, 14, 50, (150, 140, 130), 10, rise=True)


def s_hook(t, lt, D):
    """Satz 0-2: Sarajevo, 28. Juni 1914, Sonntagmorgen; ein 19-Jähriger vor einem Laden; Gavrilo Princip, Plan gescheitert."""
    L = _bg(L_ecke, 'ecke')
    cam = kamera(lt, D, 1.12, 1.02, (60, 20), (-20, 0))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(.6, 1010, 800)
    mann(dy, x, y, 2.8 * z, 'steh', 0, 1, (10, 10, 12), hut=None, rim=KANTE)
    for u, d_ in ((260, 1), (1640, -1), (1760, -1)):
        (x, y), z = cam.scr(.6, u + 20 * math.sin(t * .3 + u), 790); mann(dy, x, y, 2.0 * z, 'steh', 0, d_, (24, 22, 24), hut='hut')
    dy.draw(fr)
    STAUB.draw(fr, t, .5, flick=False)
    headline(fr, t, T(0) - .1, E(0) + .3, 'SARAJEVO', size=110, cy=170, sp=16)
    unterzeile(fr, t, T(0) + .4, E(0) + .3, 'SUNDAY, JUNE 28, 1914', cy=255, col=OCKER)
    headline(fr, t, T(1) - .1, E(1) + .2, (('19', OCKER), (' YEARS OLD', CREME)), size=96, cy=170, sp=8)
    unterzeile(fr, t, wort('pistol', 1) - .2, E(1) + .2, 'A PISTOL UNDER HIS COAT', cy=255, col=CREME)
    headline(fr, t, T(2) - .1, 1e9, 'GAVRILO PRINCIP', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('failed', 2) - .3, 1e9, 'HIS PLAN HAS ALREADY FAILED', cy=255, col=OCKER)
    return fr


def s_einbiegen(t, lt, D):
    """Satz 3-4: Offener Wagen biegt aus Versehen ein und hält wenige Schritte vor ihm; darin der Thronfolger."""
    L = _bg(L_ecke, 'ecke')
    cam = kamera(lt, D, 1.04, 1.0, (0, 0), (30, 0))
    fr = bild(L, cam)
    dy = Dyn()
    k = ease3((t - T(3) - .3) / 3.2)
    xw = 2400 - 1550 * k
    (x, y), z = cam.scr(.6, 1010, 800); mann(dy, x, y, 2.8 * z, 'steh', 0, 1, (10, 10, 12), rim=KANTE)
    (x, y), z = cam.scr(.6, xw, 905); auto(dy, x, y, 1.9 * z, -1, (14, 14, 16), ph=-xw / 40)
    dy.draw(fr)
    headline(fr, t, T(3) - .1, E(3) + .2, (('A WRONG TURN', OCKER),), size=100, cy=170, sp=10)
    unterzeile(fr, t, wort('stops', 3) - .2, E(3) + .2, 'THE CAR STOPS A FEW STEPS AWAY', cy=255, col=CREME)
    headline(fr, t, T(4) - .1, 1e9, 'THE HEIR TO THE THRONE', size=86, cy=170, sp=8)
    unterzeile(fr, t, T(4) + .6, 1e9, 'OF AUSTRIA-HUNGARY', cy=255, col=OCKER)
    return fr


def s_krieg(t, lt, D):
    """Satz 5-7: In 6 Wochen Krieg, in 4 Jahren etwa 10 Mio. tote Soldaten; Hauptfrage; Re-Hook: Wer saß im Wagen?"""
    fr = _dunkel((30, 22, 16))
    dy = Dyn(); g = ease((t - wort('million', 5) + .2) / 2.4)
    if t < T(6) - .2:
        for r_ in range(4):
            for c in range(16):
                al = fade(t, T(5) + (r_ * 16 + c) * .03, 1e9) * (1 - .55 * g * ((r_ * 7 + c * 3) % 5 > 0))
                mann(dy, 330 + c * 85 + (r_ % 2) * 40, 520 + r_ * 100, 1.1 + r_ * .08, 'steh', 0, 1, mix((70, 64, 56), (150, 136, 112), r_ / 3), int(255 * al), hut='kappe', mantel=True)
        dy.draw(fr)
    headline(fr, t, T(5) - .1, wort('in', 5) - .1, (('WITHIN ', CREME), ('6 WEEKS', OCKER), (': WAR', CREME)), size=88, cy=170, sp=8)
    zaehler(fr, t, wort('in', 5) - .1, E(5) + .3, 10000000, 0, 1.6, '{:,.0f}', size=96, cy=170, prefix='ABOUT ')
    unterzeile(fr, t, wort('soldiers', 5) - .3, E(5) + .3, 'SOLDIERS DEAD IN 4 YEARS', cy=255, col=OCKER)
    if t > T(6) - .25:
        dunkel_ueber(fr, ease((t - T(6) + .25) / .5), 120)
        headline(fr, t, T(6) - .1, E(6) + .5, (('ONE WRONG TURN', OCKER),), size=100, cy=430, sp=10)
        headline(fr, t, T(6) + .4, E(6) + .5, (('A WORLD WAR', CREME), ('?', OCKER)), size=100, cy=560, sp=10)
    if t > E(6) + .3:
        dy = Dyn(); auto(dy, 960, 760, 2.4, 1, (150, 136, 112), int(255 * fade(t, E(6) + .3, 1e9))); dy.draw(fr)
        headline(fr, t, T(7) - .1, 1e9, (('WHO WAS IN THE CAR', CREME), ('?', OCKER)), size=84, cy=300, sp=8)
    return fr


SPRACHEN = [('GERMAN', 48.2, 14.5), ('HUNGARIAN', 47.0, 19.8), ('CZECH', 49.8, 15.3), ('POLISH', 50.0, 21.0), ('UKRAINIAN', 48.9, 24.8),
            ('ROMANIAN', 46.4, 23.6), ('CROATIAN', 45.4, 16.0), ('SLOVAK', 48.8, 19.2), ('SERBIAN', 44.4, 18.4), ('SLOVENE', 46.2, 14.2),
            ('ITALIAN', 45.55, 11.2)]


def s_reich(t, lt, D):
    """Satz 8-10: Kapitel 1. Franz Ferdinand, 50, künftiger Herrscher; Reich mit über 50 Mio. Menschen, über 10 Sprachen; Zusammenhalt als Problem."""
    v = ansicht_zw(V_EUROPA, V_MITTE, ease3((t - T(8) - 1.0) / 3.0))
    aa = fade(t, T(8) + .8, 1e9)
    tx = []
    if t > T(9) - .2:
        for i, (n, la, lo) in enumerate(SPRACHEN):
            te = wort('languages', 9) - .6 + i * .12
            if t > T(10) - .2:   # Zusammenhalt als Problem: Namen driften auseinander
                d = ease((t - T(10)) / 3.0) * .8; la += (la - 47.0) * d * .25; lo += (lo - 18.0) * d * .12
            tx.append((n, (la, lo), fade(t, te, 1e9), CREME, 22))
    fr = europa(v, [(AUSTRIA, OCKER, aa * .9, None, .6)], (), [ort('VIENNA', fade(t, T(8) + 1.2, 1e9), 'o', CREME)] if t < T(9) - .2 else [], tx)
    kopfband(fr)
    kap(fr, t, T(8) - 1.0, T(8) + .9, 1, 'THE HEIR')
    headline(fr, t, T(8) + 1.0, E(8) + .3, 'FRANZ FERDINAND, 50', size=88, cy=170, sp=8)
    unterzeile(fr, t, wort('rule', 8) - .3, E(8) + .3, 'FUTURE RULER OF AUSTRIA-HUNGARY', cy=255, col=OCKER)
    zaehler(fr, t, T(9) - .1, E(9) + .2, 50000000, 0, 1.4, '{:,.0f}', size=92, cy=170, suffix='+')
    unterzeile(fr, t, T(9) + .5, E(9) + .2, 'PEOPLE  ·  MORE THAN 10 LANGUAGES', cy=255, col=OCKER)
    headline(fr, t, T(10) - .1, 1e9, 'ONE EMPIRE, MANY PEOPLES', size=80, cy=170, sp=6)
    return fr


def s_sophie(t, lt, D):
    """Satz 11-13: Sophie; Liebesheirat, nicht königlich, am Hof zurückgesetzt; bei Anlässen nicht neben ihm."""
    L = _bg(L_hof, 'hof')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -10))
    fr = bild(L, cam)
    dy = Dyn()
    gap = ease((t - T(13) + .1) / 1.4) * 560
    (x, y), z = cam.scr(.6, 860 - gap * .3, 860); mann(dy, x, y, 2.7 * z, 'steh', 0, 1, (12, 12, 14), hut='helm', rim=KANTE)
    (x, y), z = cam.scr(.6, 1010 + gap * .7, 860); frau(dy, x, y, 2.6 * z, 'steh', 0, -1, (12, 12, 14), rim=KANTE)
    if gap > 100:
        for k in range(4):
            (x, y), z = cam.scr(.6, 760 + k * 120 + gap * .1, 870); mann(dy, x, y, 2.3 * z, 'steh', 0, 1 if k % 2 else -1, (30, 26, 26), hut=None, a=int(255 * min(1, gap / 300)))
    dy.draw(fr)
    headline(fr, t, T(11) - .1, E(11) + .2, 'SOPHIE', size=110, cy=170, sp=16)
    unterzeile(fr, t, T(11) + .4, E(11) + .2, 'DUCHESS OF HOHENBERG', cy=255, col=OCKER)
    headline(fr, t, T(12) - .1, E(12) + .3, (('MARRIED ', CREME), ('FOR LOVE', OCKER)), size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('royal', 12) - .3, E(12) + .3, 'BUT NOT OF ROYAL BIRTH', cy=255, col=CREME)
    headline(fr, t, T(13) - .1, 1e9, 'NOT AT HIS SIDE', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(13) + .5, 1e9, 'AT MANY OFFICIAL EVENTS IN VIENNA', cy=255, col=OCKER)
    return fr


def s_inspektor(t, lt, D):
    """Satz 14-15: Sarajevo war anders: Generalinspektor der Armee, Sophie darf neben ihm fahren."""
    L = _bg(L_quai, 'quai')
    cam = kamera(lt, D, 1.06, 1.0, (-40, 0), (40, 0))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(.6, 700 + 120 * ease(lt / D), 840); auto(dy, x, y, 2.3 * z, 1, (14, 14, 16), ph=lt * 3)
    for k in range(9):
        (x, y), z = cam.scr(.6, 120 + k * 210, 720); mann(dy, x, y, 1.6 * z, 'steh', 0, 1 if k % 3 else -1, (30, 28, 30), hut='hut' if k % 2 else 'fes')
    dy.draw(fr)
    headline(fr, t, T(14) - .1, E(14) + .2, (('SARAJEVO WAS ', CREME), ('DIFFERENT', OCKER)), size=92, cy=170, sp=8)
    headline(fr, t, T(15) - .1, 1e9, 'INSPECTOR GENERAL', size=92, cy=170, sp=10)
    unterzeile(fr, t, T(15) + .5, wort('Sophie', 15) - .3, 'OF THE ARMY', cy=255, col=OCKER)
    unterzeile(fr, t, wort('Sophie', 15) - .2, 1e9, 'HERE, SOPHIE COULD RIDE AT HIS SIDE', cy=255, col=OCKER)
    return fr


def s_tyrann(t, lt, D):
    """Satz 16-19: Grausamer Tyrann? Nein: Ideen für mehr Mitsprache; manche Historiker: deshalb gefährlicher; Wer waren die jungen Männer?"""
    fr = _dunkel((34, 26, 18))
    dy = Dyn(); mann(dy, 960, 820, 4.2, 'steh', 0, 1, (14, 14, 16), hut='helm', rim=KANTE); dy.draw(fr)
    headline(fr, t, T(16) - .1, E(16) + .2, (('A CRUEL TYRANT', CREME), ('?', OCKER)), size=96, cy=170, sp=8)
    if t > T(17) - .2:
        headline(fr, t, T(17) - .1, E(17) + .2, 'IDEAS FOR REFORM', size=92, cy=170, sp=10)
        unterzeile(fr, t, T(17) + .5, E(17) + .2, 'MORE SAY FOR SOME PEOPLES OF THE EMPIRE', cy=255, col=OCKER)
        for i, n in enumerate(('CZECHS', 'CROATS', 'SLOVAKS', 'ROMANIANS')):
            x = 300 + i * 440 if i < 2 else 300 + i * 440
            label(fr, n, (330, 640, 1280, 1590)[i], 560 + (i % 2) * 70, fade(t, T(17) + .3 + i * .2, E(17) + .2), CREME, 30)
    headline(fr, t, T(18) - .1, E(18) + .2, (('EVEN MORE ', CREME), ('DANGEROUS', OCKER)), size=92, cy=170, sp=8)
    unterzeile(fr, t, wort('historians', 18) - .3, E(18) + .2, 'SOME HISTORIANS THINK', cy=255, col=CREME)
    if t > T(19) - .3:
        dunkel_ueber(fr, ease((t - T(19) + .3) / .5), 240)
        dy = Dyn()
        for k in range(6): mann(dy, 560 + k * 160, 820, 2.6, 'steh', 0, 1, (60, 54, 48), int(255 * fade(t, T(19) - .2 + k * .08, 1e9)), hut='kappe' if k % 2 else None)
        dy.draw(fr)
        headline(fr, t, T(19) - .1, 1e9, (('WHO WERE THEY', CREME), ('?', OCKER)), size=96, cy=300, sp=10)
    return fr


def s_bosnien(t, lt, D):
    """Satz 20-22: Kapitel 2. Bosnien lange osmanisch; 1878 besetzt, 1908 annektiert; Serbien nebenan, viele Serben wollen sich anschließen."""
    v = ansicht_zw(Ansicht(45.0, 19.0, 70), V_BALKAN, ease3((t - T(20)) / 3.0))
    ao = fade(t, T(20) + .2, wort('1878', 21) - .1, .5, .5)
    ab = fade(t, wort('1878', 21) - .1, 1e9)
    asr = fade(t, T(22) - .1, 1e9)
    geb = [(BOSNIEN + OSMANEN, (120, 70, 50), ao, None, .5), (BOSNIEN, OCKER, ab, None, .7), (SERBIEN, (150, 60, 50), asr, None, .6)]
    tx = [('BOSNIA', (44.2, 17.6), max(ao, ab), CREME, 30), ('SERBIA', (43.4, 21.2), asr, CREME, 30)]
    pk = [ort('SARAJEVO', fade(t, T(20) + .6, 1e9), 'u', OCKER, t), ort('BELGRADE', asr, 'r', CREME)]
    fr = europa(v, geb, (), pk, tx)
    if t > T(22) + 1.0:
        p0 = v.xy(43.9, 18.9); p1 = v.xy(43.9, 20.6); pfeil(fr, p0, p1, OCKER, fade(t, wort('join', 22) - .3, 1e9), 7, 24)
    kopfband(fr)
    kap(fr, t, T(20) - 1.0, T(20) + .9, 2, 'THE CONSPIRATORS')
    headline(fr, t, T(20) + 1.0, wort('1878', 21) - .2, 'OTTOMAN FOR CENTURIES', size=84, cy=170, sp=8)
    headline(fr, t, wort('1878', 21) - .1, wort('1908', 21) - .2, (('1878', OCKER), ('  AUSTRIAN CONTROL', CREME)), size=80, cy=170, sp=6)
    headline(fr, t, wort('1908', 21) - .1, E(21) + .2, (('1908', OCKER), ('  ANNEXED', CREME)), size=88, cy=170, sp=8)
    headline(fr, t, T(22) - .1, 1e9, 'KINGDOM OF SERBIA', size=88, cy=170, sp=8)
    unterzeile(fr, t, wort('join', 22) - .3, 1e9, 'MANY BOSNIAN SERBS WANTED TO JOIN IT', cy=255, col=OCKER)
    return fr


def s_princip(t, lt, D):
    """Satz 23-24: Junges Bosnien; Sohn armer Bauern, von einer Kampfgruppe abgelehnt: zu klein."""
    L = _bg(L_zimmer, 'zimmer')
    cam = kamera(lt, D, 1.0, 1.05)
    fr = bild(L, cam)
    dy = Dyn()
    zeige_gross = t > T(24) + .8
    for k, u in enumerate((560, 760, 1160, 1360)):
        (x, y), z = cam.scr(.6, u, 880); mann(dy, x, y, (2.6 if not zeige_gross else 3.1) * z, 'steh', 0, 1 if k < 2 else -1, (24, 22, 24), hut='kappe' if k % 2 else None)
    (x, y), z = cam.scr(.6, 960, 880); mann(dy, x, y, 2.5 * z, 'steh', 0, 1, (10, 10, 12), rim=KANTE)
    dy.draw(fr)
    headline(fr, t, T(23) - .1, E(23) + .2, 'YOUNG BOSNIA', size=104, cy=170, sp=12)
    unterzeile(fr, t, T(23) + .5, E(23) + .2, 'A GROUP OF STUDENTS', cy=255, col=OCKER)
    headline(fr, t, T(24) - .1, wort('turned', 24) - .2, 'SON OF POOR FARMERS', size=88, cy=170, sp=8)
    headline(fr, t, wort('turned', 24) - .1, 1e9, (('TURNED AWAY', CREME),), size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('small', 24) - .3, 1e9, '"TOO SMALL"', cy=255, col=OCKER, size=40)
    return fr


def hand_symbol(dy, cx, cy, s, col, a):
    F = lambda u, v: (cx + u * s, cy + v * s)
    dy.poly([F(-34, 40), F(34, 40), F(38, -6), F(-38, -6)], col, a)
    for k, (u, h) in enumerate(((-30, 50), (-12, 70), (8, 74), (26, 62))):
        dy.poly([F(u - 8, -4), F(u + 8, -4), F(u + 7, -h), F(u - 7, -h)], col, a); dy.circ(F(u, -h), 7.5 * s, col, a)
    dy.poly([F(-38, 20), F(-36, -4), F(-64, -30), F(-74, -22), F(-50, 14)], col, a)


def s_schwarzehand(t, lt, D):
    """Satz 25-26: Schwarze Hand, Oberst 'Apis'; 6 Bomben, 4 Pistolen, über geheime Wege nach Bosnien geschmuggelt."""
    if t < wort('smuggled', 26) - .2:
        fr = _dunkel((26, 18, 12))
        dy = Dyn(); a = fade(t, T(25) + .2, 1e9)
        dy.poly([(760, 330), (1160, 330), (1160, 820), (760, 820)], PAPIER, int(235 * a))
        hand_symbol(dy, 960, 600, 2.4, (16, 14, 14), int(255 * a)); dy.draw(fr)
        headline(fr, t, T(25) - .1, E(25) + .2, 'THE BLACK HAND', size=100, cy=170, sp=12)
        unterzeile(fr, t, wort('colonel', 25) - .3, E(25) + .2, 'SECRET SOCIETY  ·  LED BY COLONEL "APIS"', cy=255, col=OCKER)
        if t > T(26) - .2:
            dunkel_ueber(fr, ease((t - T(26) + .2) / .4), 200)
            dy = Dyn()
            for k in range(6): bombe(dy, 600 + k * 70, 560, 2.0, (150, 136, 112), int(255 * fade(t, wort('6', 26) - .1 + k * .07, 1e9)))
            for k in range(4): pistole(dy, 1130 + k * 0, 470 + k * 52, 1.4, (150, 136, 112), int(255 * fade(t, wort('4', 26) - .1 + k * .07, 1e9)))
            dy.draw(fr)
            label(fr, '6 BOMBS', 775, 680, fade(t, wort('6', 26), 1e9), OCKER, 34); label(fr, '4 PISTOLS', 1150, 720, fade(t, wort('4', 26), 1e9), OCKER, 34)
        return fr
    v = ansicht_zw(V_BALKAN, Ansicht(44.2, 19.6, 150), ease3((t - wort('smuggled', 26) + .2) / 3))
    k = ease((t - wort('smuggled', 26)) / 2.0)
    fr = europa(v, [(BOSNIEN, OCKER, 1, None, .7), (SERBIEN, (150, 60, 50), 1, None, .6)],
                [([(44.79, 20.45), (44.5, 19.9), (44.3, 19.2), (44.0, 18.8), (43.86, 18.41)], OCKER, 5, k, 1, True)],
                [ort('SARAJEVO', 1, 'u', OCKER, t), ort('BELGRADE', 1, 'r', CREME)],
                [('BOSNIA', (44.6, 17.4), 1, CREME, 30), ('SERBIA', (43.4, 21.2), 1, CREME, 30)])
    kopfband(fr)
    headline(fr, t, wort('smuggled', 26) - .2, 1e9, 'SMUGGLED ACROSS THE BORDER', size=76, cy=170, sp=6)
    return fr


def s_amateure(t, lt, D):
    """Satz 27-30: Klingt professionell - war es nicht; meist Teenager; 6 von ihnen am Fluss verteilt."""
    if t < T(30) - .2:
        fr = _dunkel((30, 22, 16))
        dy = Dyn()
        for k in range(7):
            mann(dy, 480 + k * 160, 800, 2.4, 'steh', 0, 1 if k % 2 else -1, (60, 54, 48) if t < T(29) - .1 else (150, 136, 112), hut='kappe' if k % 3 == 0 else None)
        dy.draw(fr)
        headline(fr, t, T(27) - .1, 1e9 if t < T(29) - .2 else E(28) + .2, (('PROFESSIONALS', CREME), ('?', OCKER)), size=100, cy=170, sp=10)
        stempel(fr, t, T(28) - .05, E(28) + .3, 'NO', cx=960, cy=470, size=150)
        headline(fr, t, T(29) - .1, 1e9, 'MOSTLY TEENAGERS', size=100, cy=170, sp=10)
        unterzeile(fr, t, wort('never', 29) - .3, 1e9, 'WITH NO EXPERIENCE AT ALL', cy=255, col=OCKER)
        return fr
    fr = _dunkel((20, 16, 12))
    stadtplan(fr, fade(t, T(30) - .2, 1e9, .6), beschr=1.0)
    dy = Dyn()
    for i, (x, y, s_) in enumerate(ATTENTAETER):
        al = fade(t, wort('6', 30) + i * .15, 1e9)
        punkt(dy, x, y, OCKER, int(255 * al))
    dy.draw(fr)
    headline(fr, t, T(30) - .1, 1e9, (('6', OCKER), (' YOUNG MEN ALONG THE RIVER', CREME)), size=70, cy=170, sp=6)
    return fr


def _kolonne_x(t, t0, dauer, x0, x1):
    return x0 + (x1 - x0) * ease((t - t0) / dauer) if t > t0 else x0


def s_kai_plan(t, lt, D):
    """Satz 31-34: Kapitel 3. Fahrt am Appel-Kai; Verdeck offen; der erste tut nichts, der zweite auch nicht."""
    fr = _dunkel((20, 16, 12))
    stadtplan(fr, 1.0)
    # Wagenkolonne von West nach Ost (6 Wagen, der dritte ist der des Erzherzogs)
    t0, dauer = T(31) + .8, (E(34) - T(31) - .5)
    xh = _kolonne_x(t, t0, dauer, -40, 470)
    dy = Dyn()
    for k in range(6):
        x = xh - k * 64
        if -30 < x < W + 30: auto_klein(dy, x, KAI_Y, 1.0, 0, OCKER if k == 2 else CREME, 255)
    for i, (x, y, s_) in enumerate(ATTENTAETER):
        punkt(dy, x, y, OCKER if i > 1 or t < T(33) - .2 + i * (T(34) - T(33)) else (110, 104, 96))
    dy.draw(fr)
    label(fr, '1', ATTENTAETER[0][0], ATTENTAETER[0][1] - 44, fade(t, T(33) - .2, 1e9), CREME, 26)
    label(fr, '2', ATTENTAETER[1][0], ATTENTAETER[1][1] - 44, fade(t, T(34) - .2, 1e9), CREME, 26)
    kap(fr, t, T(31) - 1.0, T(31) + .9, 3, 'THE BOMB')
    headline(fr, t, T(31) + 1.0, E(31) + .2, 'THE APPEL QUAY', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(31) + 1.4, E(31) + .2, 'A WIDE STREET BESIDE THE RIVER', cy=255, col=OCKER)
    headline(fr, t, T(32) - .1, E(32) + .2, 'THE ROOF WAS FOLDED DOWN', size=80, cy=170, sp=6)
    headline(fr, t, T(33) - .1, E(33) + .2, (('NO. 1: ', OCKER), ('NOTHING', CREME)), size=96, cy=170, sp=10)
    headline(fr, t, T(34) - .1, 1e9, (('NO. 2: ', OCKER), ('NOTHING', CREME)), size=96, cy=170, sp=10)
    return fr


def s_bombe(t, lt, D):
    """Satz 35-38: Der dritte schlägt die Bombe an einer Laterne an und wirft; 10:10 Uhr; prallt vom Verdeck ab, explodiert unter dem nächsten Wagen; ca. 20 Verletzte."""
    L = _bg(L_quai, 'quai')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (-30, -10))
    fr = bild(L, cam)
    dy = Dyn()
    # Wagen fährt von links nach rechts; Wurf bei 'threw'
    tw = wort('threw', 35)
    (lx, ly), lz = cam.scr(.6, 1250, 790); laterne(dy, lx, ly, 330 * lz, SIL)
    (wx, wy), wz = cam.scr(.6, 1320, 790); mann(dy, wx, wy, 2.0 * wz, 'zeig' if t > tw - .4 else 'steh', 0, -1, (10, 10, 12), rim=KANTE)
    for k in range(6):
        (mx_, my_), mz = cam.scr(.6, 1460 + k * 110, 790); mann(dy, mx_, my_, 1.9 * mz, 'steh', 0, -1, (26, 24, 26), hut='hut' if k % 2 else 'fes')
    dy.draw(fr); dy = Dyn()
    xw = 300 + 140 * (t - T(35)) if t < tw else 300 + 140 * (tw - T(35)) + 260 * ease((t - tw) / 2.2) + 60 * max(0, t - tw - 2.2)
    xn = xw - 640   # nächster Wagen
    (x, y), z = cam.scr(.6, xw, 870); auto(dy, x, y, 1.7 * z, 1, (14, 14, 16), ph=xw / 30)
    (x2, y2), z2 = cam.scr(.6, xn, 870); auto(dy, x2, y2, 1.7 * z2, 1, (20, 20, 22), ph=xn / 30)
    # Flugbahn der Bombe
    expl = wort('exploded', 37)
    if tw - .2 < t < expl:
        u = (t - tw + .2) / (wort('bounced', 37) - tw + .2)
        if u < 1: bx, by = wx + (x - 80 * z - wx) * u, wy - 200 * wz - 160 * math.sin(math.pi * u) * wz + (y - 120 * z - (wy - 200 * wz)) * u
        else:
            u2 = min(1, (t - wort('bounced', 37)) / max(.3, expl - wort('bounced', 37)))
            sx, sy = x - 80 * z, y - 120 * z; bx, by = sx + (x2 + 60 * z2 - sx) * u2, sy - 80 * math.sin(math.pi * u2) + (y2 - 10 - sy) * u2
        bombe(dy, bx, by, 1.2)
    dy.draw(fr)
    if t > expl - .05:
        k = (t - expl + .05)
        glow(fr, x2, y2 - 40, 260, 160, (250, 200, 120), max(0, 1 - k / .5) * .9, 40)
        RAUCH.draw(fr, t, min(1, k / .8), flick=False)
        dunkel_ueber(fr, min(1, k / 1.0) * .3, 255)
    headline(fr, t, T(35) - .1, E(35) + .2, (('NO. 3: ', OCKER), ('A BOMB', CREME)), size=96, cy=170, sp=10)
    headline(fr, t, T(36) - .1, E(36) + .2, '10:10 AM', size=110, cy=170, sp=12)
    unterzeile(fr, t, T(36) + .2, E(36) + .2, 'ABOUT', cy=255, col=OCKER)
    headline(fr, t, T(37) - .1, E(37) + .2, 'UNDER THE NEXT CAR', size=88, cy=170, sp=8)
    headline(fr, t, T(38) - .1, 1e9, (('AROUND ', CREME), ('20', OCKER), (' HURT', CREME)), size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('unhurt', 38) - .3, 1e9, 'THE ARCHDUKE: UNHURT  ·  SOPHIE: A SMALL SCRATCH', cy=255, col=CREME)
    return fr


def s_fluss(t, lt, D):
    """Satz 39-41: Gift zu schwach, Fluss knöcheltief; Wagen rasen an den anderen vorbei; Princip hat seine Chance verpasst."""
    if t < T(40) - .2:
        L = _bg(L_quai, 'quai')
        cam = kamera(lt, D, 1.08, 1.12, (0, 140), (0, 160))
        fr = bild(L, cam)
        dy = Dyn()
        kj = ease((t - wort('jumped', 39) + .1) / 1.0)
        (x, y), z = cam.scr(.6, 1000 + 80 * kj, 860 + 70 * kj); mann(dy, x, y, 2.2 * z, 'geh' if 0 < kj < 1 else 'steh', t * 6, 1, (10, 10, 12), rim=KANTE)
        dy.draw(fr)
        headline(fr, t, T(39) - .1, wort('poison', 39, 1) - .2, 'POISON AND THE RIVER', size=88, cy=170, sp=8)
        headline(fr, t, wort('poison', 39, 1) - .1, wort('river', 39, 1) - .2, (('THE POISON: ', CREME), ('TOO WEAK', OCKER)), size=84, cy=170, sp=6)
        headline(fr, t, wort('river', 39, 1) - .1, 1e9, (('THE RIVER: ', CREME), ('ANKLE-DEEP', OCKER)), size=84, cy=170, sp=6)
        return fr
    fr = _dunkel((20, 16, 12))
    stadtplan(fr, 1.0)
    xh = _kolonne_x(t, T(40) - .2, 2.6, 380, 1500)
    dy = Dyn()
    for k in (0, 1, 2, 4, 5):
        x = xh - k * 70 * (1 + .5 * ease((t - T(40)) / 2))
        if -30 < x < W + 30: auto_klein(dy, x, KAI_Y, 1.0, 0, OCKER if k == 2 else CREME)
    for i, (x, y, s_) in enumerate(ATTENTAETER):
        col = OCKER if i == PRINCIP_I else (110, 104, 96)
        punkt(dy, x, y, col)
    dy.draw(fr)
    headline(fr, t, T(40) - .1, E(40) + .2, 'MUCH TOO FAST', size=100, cy=170, sp=10)
    headline(fr, t, T(41) - .1, 1e9, (('PRINCIP ', OCKER), ('MISSED HIS CHANCE', CREME)), size=80, cy=170, sp=6)
    label(fr, 'PRINCIP', ATTENTAETER[PRINCIP_I][0], ATTENTAETER[PRINCIP_I][1] - 46, fade(t, T(41) - .2, 1e9), OCKER, 28)
    return fr


def s_rathaus(t, lt, D):
    """Satz 42-45: Warum nicht abreisen? Rathaus, Rede des Bürgermeisters; 'Ich komme als Gast ...'; Besuch im Krankenhaus."""
    L = _bg(L_rathaus, 'rathaus')
    cam = kamera(lt, D, 1.0, 1.08, (0, 20), (0, -10))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(.6, 820, 900); mann(dy, x, y, 2.6 * z, 'zeig' if T(44) < t < E(44) else 'steh', 0, 1, (12, 12, 14), hut='helm', rim=KANTE)
    (x, y), z = cam.scr(.6, 700, 900); frau(dy, x, y, 2.5 * z, 'steh', 0, 1, (12, 12, 14), rim=KANTE)
    (x, y), z = cam.scr(.6, 1130, 900); mann(dy, x, y, 2.6 * z, 'steh', 0, -1, (12, 12, 14), hut='fes', rim=KANTE)
    dy.poly([(x - 60 * z, y - 150 * z), (x - 20 * z, y - 150 * z), (x - 20 * z, y - 120 * z), (x - 60 * z, y - 120 * z)], PAPIER, 220 if t < T(44) else 0)
    dy.draw(fr)
    headline(fr, t, T(42) - .1, E(42) + .2, (('WHY NOT LEAVE', CREME), ('?', OCKER)), size=100, cy=170, sp=10)
    kap(fr, t, T(43) - 1.0, T(43) + .9, 4, 'THE TOWN HALL')
    headline(fr, t, T(43) + 1.0, E(43) + .2, 'THE WELCOME SPEECH', size=88, cy=170, sp=8)
    if t > T(44) - .2:
        al = fade(t, T(44) - .1, E(44) + .2)
        tafel_bg(fr, 320, 110, 1600, 300, al)
        put(fr, sprite((('"I COME HERE AS A GUEST,', CREME),), K.SERIF, 56, 4), 170, al)
        put(fr, sprite((('AND PEOPLE THROW BOMBS AT ME!"', OCKER),), K.SERIF, 56, 4), 245, al)
    headline(fr, t, T(45) - .1, 1e9, 'TO THE HOSPITAL', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(45) + .5, 1e9, 'TO VISIT AN OFFICER HURT BY THE BOMB', cy=255, col=OCKER)
    return fr


def s_neuer_plan(t, lt, D):
    """Satz 46-50: Potiorek: neuer Weg geradeaus am Kai; ein Problem: niemand sagt es den Fahrern; 10:45 wieder ins Auto."""
    fr = _dunkel((20, 16, 12))
    alt = ease((t - T(47) - .2) / 1.6) if t > T(47) else 0
    neu = ease((t - wort('stay', 47) - .1) / 1.6) if t > T(47) else 0
    stadtplan(fr, 1.0, alt, neu)
    if t > T(47) + .2:
        dy = Dyn(); x = LATEIN_X + 6; ax = int(255 * fade(t, wort('stay', 47), 1e9))
        dy.line([(x - 20, 450), (x + 20, 490)], (210, 96, 76), 6, ax); dy.line([(x + 20, 450), (x - 20, 490)], (210, 96, 76), 6, ax); dy.draw(fr)
        label(fr, 'OLD ROUTE', LATEIN_X + 150, 462, fade(t, T(47) + .4, 1e9), (230, 130, 110), 28)
        label(fr, 'NEW: STRAIGHT ON', 1080, KAI_Y + 76, fade(t, wort('stay', 47), 1e9), (160, 220, 160), 28)
    headline(fr, t, T(46) - .1, E(46) + .2, 'GOVERNOR OSKAR POTIOREK', size=76, cy=170, sp=6)
    unterzeile(fr, t, T(46) + .6, E(46) + .2, 'A PLAN THAT SOUNDED SAFE', cy=255, col=OCKER)
    headline(fr, t, T(47) - .1, E(47) + .2, 'STAY ON THE RIVER ROAD', size=84, cy=170, sp=8)
    headline(fr, t, T(48) - .1, E(48) + .2, (('ONE PROBLEM', OCKER),), size=100, cy=170, sp=10)
    if t > T(49) - .1:
        stempel(fr, t, T(49) - .05, E(49) + .4, 'NO ONE TOLD THE DRIVERS', cx=960, cy=170, size=64, winkel=-3)
    headline(fr, t, T(50) - .1, 1e9, '10:45 AM', size=110, cy=170, sp=12)
    unterzeile(fr, t, T(50) + .4, 1e9, 'ABOUT  ·  BACK INTO THE OPEN CAR', cy=255, col=OCKER)
    return fr


def s_kurve(t, lt, D):
    """Satz 51-54: Kapitel 5. Lateinerbrücke; alter Plan: rechts in die Franz-Joseph-Straße; erste 2 Wagen biegen ab, Lojka folgt; Potiorek ruft: falsch."""
    fr = _dunkel((20, 16, 12))
    stadtplan(fr, 1.0, 0, 0)
    dy = Dyn()
    # Fahrt von Ost nach West (links), Abbiegen nach Norden (oben) an der Lateinerbrücke
    tb0 = wort('turned', 53) + .1; tb1 = tb0 + .8; tb2 = wort('followed', 53) + .3
    def pos(t_, tb, cap, k, v=170):
        if t_ < tb: return (min(LATEIN_X + 6 + v * (tb - t_), RATHAUS_X - 240 + k * 75), KAI_Y), math.pi
        return (LATEIN_X + 6, KAI_Y - min(v * (t_ - tb), cap)), -math.pi / 2
    for k, (tb, cap) in enumerate(((tb0, 320), (tb1, 240), (tb2, 80))):
        p, an = pos(t, tb, cap, k)
        auto_klein(dy, p[0], p[1], 1.0, an, OCKER if k == 2 else CREME)
    dy.draw(fr)
    kap(fr, t, T(51) - 1.0, T(51) + .9, 5, 'THE WRONG TURN')
    headline(fr, t, T(51) + 1.0, E(51) + .2, 'THE LATIN BRIDGE', size=96, cy=170, sp=10)
    headline(fr, t, T(52) - .1, E(52) + .2, (('OLD PLAN: ', CREME), ('TURN RIGHT', OCKER)), size=88, cy=170, sp=8)
    headline(fr, t, T(53) - .1, E(53) + .2, (('DRIVER ', CREME), ('LEOPOLD LOJKA', OCKER)), size=80, cy=170, sp=6)
    unterzeile(fr, t, wort('followed', 53) - .3, E(53) + .2, 'FOLLOWS THE FIRST 2 CARS', cy=255, col=CREME)
    headline(fr, t, T(54) - .1, 1e9, (('"WRONG WAY!"', OCKER),), size=104, cy=170, sp=10)
    unterzeile(fr, t, T(54) + .3, 1e9, 'POTIOREK SHOUTS', cy=255, col=CREME)
    return fr


def s_halt(t, lt, D):
    """Satz 55: Der Wagen hält genau vor dem Laden, an dem Princip steht."""
    L = _bg(L_ecke, 'ecke')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (20, 0))
    fr = bild(L, cam)
    dy = Dyn()
    k = ease3((t - T(55) + .2) / 2.0)
    (x, y), z = cam.scr(.6, 1010, 800); mann(dy, x, y, 2.8 * z, 'steh', 0, 1, (10, 10, 12), rim=KANTE)
    (x, y), z = cam.scr(.6, 1900 - 1050 * k, 905); auto(dy, x, y, 1.9 * z, -1, (14, 14, 16), ph=-k * 20)
    dy.draw(fr)
    headline(fr, t, T(55) - .1, 1e9, 'THE CAR STOPS', size=104, cy=170, sp=12)
    unterzeile(fr, t, wort('Princip', 55) - .3, 1e9, "RIGHT IN FRONT OF SCHILLER'S SHOP", cy=255, col=OCKER)
    return fr


def s_sandwich(t, lt, D):
    """Satz 56-57: Sandwich-Geschichte: beliebt, aber keine Quelle von 1914, vermutlich aus einem Roman."""
    fr = _dunkel((30, 22, 16))
    dy = Dyn(); a = int(255 * fade(t, T(56) + .1, 1e9))
    dy.poly([(760, 600), (1160, 600), (1140, 640), (780, 640)], (190, 150, 96), a)
    dy.poly([(770, 590), (1150, 590), (1160, 600), (760, 600)], (120, 150, 80), a)
    dy.poly([(770, 570), (1150, 570), (1150, 590), (770, 590)], (160, 80, 70), a)
    dy.poly([(760, 570), (1160, 570), (1140, 520), (960, 500), (780, 520)], (200, 160, 104), a)
    dy.draw(fr)
    headline(fr, t, T(56) - .1, E(56) + .2, (('JUST BUYING A SANDWICH', CREME), ('?', OCKER)), size=80, cy=170, sp=6)
    stempel(fr, t, T(57) + .1, 1e9, 'MYTH', cx=960, cy=560, size=150)
    headline(fr, t, T(57) - .1, 1e9, 'NO SOURCE FROM 1914', size=88, cy=170, sp=8)
    unterzeile(fr, t, wort('novel', 57) - .3, 1e9, 'PROBABLY FROM A NOVEL', cy=255, col=OCKER)
    return fr


def s_schuesse(t, lt, D):
    """Satz 58-61: Zwei Schüsse; beide sitzen noch aufrecht; Sophie sinkt; 'Sophie, stirb nicht ...'; beide tot vor 11:30, Princip verhaftet."""
    L = _bg(L_ecke, 'ecke')
    cam = kamera(lt, D, 1.06, 1.14, (-20, 10), (0, 20))
    fr = bild(L, cam)
    dy = Dyn()
    sink = ease((t - T(60) + .1) / 1.2)
    (px, py), pz = cam.scr(.6, 1040 if t > T(58) + .3 else 1010, 800); mann(dy, px, py, 2.8 * pz, 'zeig' if T(58) + .3 < t < T(59) else 'steh', 0, 1, (10, 10, 12), rim=KANTE)
    (x, y), z = cam.scr(.6, 850, 905); auto(dy, x, y, 1.9 * z, -1, (14, 14, 16), sink=sink)
    dy.draw(fr)
    for nth in (0, 1):   # zwei kurze Lichtblitze statt Gewaltdarstellung
        try: ts = wort('2', 58) + .5 + nth * .35
        except KeyError: ts = T(58) + 1.2 + nth * .35
        if ts < t < ts + .15: dunkel_ueber(fr, 1, 120)
    dunkel_ueber(fr, fade(t, T(59) - .2, 1e9, .8), 90)
    headline(fr, t, T(58) - .1, E(58) + .2, (('2', OCKER), (' SHOTS', CREME)), size=110, cy=170, sp=12)
    headline(fr, t, T(59) - .1, E(59) + .2, 'BOTH STILL SAT UPRIGHT', size=84, cy=170, sp=8)
    if t > T(60) - .2:
        al = fade(t, wort('Sophie', 60, 1) - .2, E(60) + .3)
        tafel_bg(fr, 340, 110, 1580, 300, al)
        put(fr, sprite((('"SOPHIE, DON\'T DIE!', CREME),), K.SERIF, 56, 4), 170, al)
        put(fr, sprite((('STAY ALIVE FOR OUR CHILDREN!"', OCKER),), K.SERIF, 56, 4), 245, al)
    headline(fr, t, T(61) - .1, 1e9, 'BOTH DIED BEFORE 11:30', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('arrested', 61) - .3, 1e9, 'PRINCIP IS ARRESTED ON THE SPOT', cy=255, col=OCKER)
    return fr


def kalender(fr, cx, cy, tag, monat, a, s=1.0, rot=False):
    if a <= 0: return
    dy = Dyn(); A = int(255 * a)
    dy.poly([(cx - 110 * s, cy - 130 * s), (cx + 110 * s, cy - 130 * s), (cx + 110 * s, cy + 120 * s), (cx - 110 * s, cy + 120 * s)], PAPIER, A)
    dy.poly([(cx - 110 * s, cy - 130 * s), (cx + 110 * s, cy - 130 * s), (cx + 110 * s, cy - 70 * s), (cx - 110 * s, cy - 70 * s)], ROT if rot else (90, 70, 50), A)
    dy.draw(fr)
    put(fr, sprite(((monat, CREME),), K.SANS, int(34 * s), 4, shadow=False), cy - 100 * s, a, cx=cx)
    put(fr, sprite(((str(tag), TINTE),), K.SERIF, int(120 * s), 2, shadow=False), cy + 30 * s, a, cx=cx)


def s_37tage(t, lt, D):
    """Satz 62-63: Die Schüsse waren noch kein Weltkrieg; das dauerte noch 37 Tage."""
    fr = _dunkel((30, 22, 16))
    kalender(fr, 560, 560, 28, 'JUNE 1914', fade(t, T(62) - .1, 1e9))
    k = ease((t - T(63) + .1) / 2.4)
    if k > 0:
        dy = Dyn(); dy.line([(700, 560), (700 + 520 * k, 560)], OCKER, 5); dy.draw(fr)
        n = int(37 * k); label(fr, f'{n} DAYS', 960, 520, fade(t, T(63) - .1, 1e9), OCKER, 44, K.SERIF)
    kalender(fr, 1360, 560, 4, 'AUGUST 1914', fade(t, T(63) + 1.6, 1e9), rot=True)
    headline(fr, t, T(62) - .1, E(62) + .2, (('NOT YET ', CREME), ('A WORLD WAR', OCKER)), size=96, cy=170, sp=10)
    headline(fr, t, T(63) - .1, 1e9, (('37', OCKER), (' DAYS', CREME)), size=120, cy=170, sp=12)
    return fr


def s_wien(t, lt, D):
    """Satz 64-68: Kapitel 6. Wien gibt Serbien die Schuld; Russland als Freund Serbiens; Bitte an Deutschland; 5. Juli: volle Unterstützung; Blankoscheck."""
    v = ansicht_zw(V_EUROPA, Ansicht(48.5, 20.0, 40), ease3((t - T(64)) / 4))
    aa, ar, ad = fade(t, T(64) + .4, 1e9), fade(t, wort('Russia', 65) - .3, 1e9), fade(t, wort('Germany', 66) - .3, 1e9)
    geb = [(AUSTRIA, OCKER, aa, None, .6), (SERBIEN, (150, 60, 50), aa, None, .6), (RUSSLAND, BLAU, ar, None, .5), (DEUTSCHLAND, (150, 130, 90), ad, None, .6)]
    pk = [ort('VIENNA', aa, 'l', CREME), ort('BELGRADE', aa, 'u', CREME), ort('ST PETERSBURG', ar, 'r', CREME), ort('BERLIN', ad, 'o', CREME)]
    fr = europa(v, geb, (), pk, [('RUSSIA', (55.0, 38.0), ar, CREME, 30)])
    if t < T(68) - .2:
        pfeil(fr, v.xy(48.0, 17.5), v.xy(45.2, 20.3), (200, 90, 70), fade(t, wort('blamed', 64), T(65)), 7, 24)
        pfeil(fr, v.xy(57.0, 30.0), v.xy(45.6, 21.2), BLAU, fade(t, wort('friend', 65) - .2, T(66)), 7, 24)
        pfeil(fr, v.xy(48.6, 16.0), v.xy(52.0, 13.8), OCKER, fade(t, wort('asked', 66) - .2, 1e9), 7, 24)
    kopfband(fr)
    kap(fr, t, T(64) - 1.0, T(64) + .9, 6, '37 DAYS')
    headline(fr, t, T(64) + 1.0, E(64) + .2, (('VIENNA BLAMES ', CREME), ('SERBIA', OCKER)), size=88, cy=170, sp=8)
    headline(fr, t, T(65) - .1, E(65) + .2, (("SERBIA'S FRIEND: ", CREME), ('RUSSIA', OCKER)), size=84, cy=170, sp=8)
    headline(fr, t, T(66) - .1, E(66) + .2, (('ALLY: ', CREME), ('GERMANY', OCKER)), size=96, cy=170, sp=10)
    if t > T(67) - .2:
        dunkel_ueber(fr, ease((t - T(67) + .2) / .5), 200)
        al = fade(t, T(67) - .1, 1e9)
        dy = Dyn(); dy.poly([(560, 420), (1360, 420), (1360, 760), (560, 760)], PAPIER, int(240 * al))
        dy.line([(620, 690), (1000, 690)], TINTE, 2, int(255 * al)); dy.line([(1080, 540), (1300, 540)], TINTE, 2, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('CHEQUE', TINTE),), K.SERIF, 40, 6, shadow=False), 470, al, cx=680, links=True)
        put(fr, sprite((('AMOUNT:', TINTE),), K.SANS, 24, 3, shadow=False), 540, al, cx=920, links=True)
        put(fr, sprite((('SIGNED: GERMANY', TINTE),), K.SANS, 24, 3, shadow=False), 720, al, cx=660, links=True)
        headline(fr, t, T(67) - .1, E(67) + .2, (('JULY 5', OCKER), (': FULL SUPPORT', CREME)), size=84, cy=170, sp=8)
        unterzeile(fr, t, wort('Wilhelm', 67) - .3, E(67) + .2, 'EMPEROR WILHELM II, WHATEVER HAPPENS', cy=255, col=CREME)
        headline(fr, t, T(68) - .1, 1e9, (('THE ', CREME), ('BLANK CHEQUE', OCKER)), size=100, cy=170, sp=10)
    return fr


PUNKTE_ULT = ['STOP ANTI-AUSTRIAN PAPERS', 'BAN NATIONALIST GROUPS', 'REMOVE ANTI-AUSTRIAN TEACHING', 'DISMISS NAMED OFFICERS',
              'AUSTRIAN OFFICIALS TAKE PART', 'IN THE INVESTIGATION IN SERBIA', 'ARREST NAMED SUSPECTS', 'STOP ARMS SMUGGLING']


def s_ultimatum(t, lt, D):
    """Satz 69-74: 23. Juli: Ultimatum, 48 Stunden; Forderung: österreichische Beamte bei Ermittlungen in Serbien; Antwort nimmt fast alles an;
    Wilhelm II.: jeder Kriegsgrund entfallen; nicht jeder Punkt - Wien genügt das nicht; 28. Juli Kriegserklärung."""
    fr = _dunkel((30, 22, 16))
    al = fade(t, T(69) - .1, 1e9)
    dy = Dyn(); dy.poly([(560, 330), (1360, 330), (1360, 900), (560, 900)], PAPIER, int(240 * al)); dy.draw(fr)
    put(fr, sprite((('ULTIMATUM', TINTE),), K.SERIF, 46, 8, shadow=False), 380, al)
    for i, p_ in enumerate(PUNKTE_ULT):
        y = 450 + i * 54; hl = i in (4, 5) and t > T(70) - .2
        col = ROT if hl else TINTE
        put(fr, sprite(((p_, col),), K.SANS, 26, 2, shadow=False), y, al * fade(t, T(69) + .4 + i * .1, 1e9), cx=640, links=True)
        if t > wort('almost', 71) - .2:
            ok = i not in (4, 5)
            dy = Dyn(); x = 1290; a2 = int(255 * fade(t, wort('almost', 71) - .2 + i * .1, 1e9))
            if ok: dy.line([(x - 14, y), (x - 4, y + 12), (x + 16, y - 14)], (60, 130, 70), 5, a2)
            elif t > T(73) - .1:
                a3 = int(255 * fade(t, T(73) - .1, 1e9)); dy.line([(x - 12, y - 12), (x + 12, y + 12)], ROT, 5, a3); dy.line([(x + 12, y - 12), (x - 12, y + 12)], ROT, 5, a3)
            dy.draw(fr)
    headline(fr, t, T(69) - .1, wort('list', 69) - .2, (('JULY 23', OCKER), (': AN ULTIMATUM', CREME)), size=84, cy=170, sp=8)
    headline(fr, t, wort('list', 69) - .1, E(69) + .2, (('DEADLINE: ', CREME), ('48 HOURS', OCKER)), size=92, cy=170, sp=8)
    headline(fr, t, T(70) - .1, E(70) + .2, 'AUSTRIAN OFFICIALS IN SERBIA', size=76, cy=170, sp=6)
    headline(fr, t, T(71) - .1, E(71) + .2, (('ACCEPTED ', CREME), ('ALMOST EVERYTHING', OCKER)), size=72, cy=170, sp=6)
    if t > T(72) - .2:
        a4 = fade(t, T(72) - .1, E(72) + .2)
        tafel_bg(fr, 300, 100, 1620, 300, a4)
        put(fr, sprite((('"EVERY REASON FOR WAR IS GONE"', CREME),), K.SERIF, 54, 4), 170, a4)
        put(fr, sprite((('WILHELM II AFTER READING THE REPLY (PARAPHRASED)', OCKER),), K.SANS, 26, 4), 248, a4)
    headline(fr, t, T(73) - .1, E(73) + .2, (('VIENNA: ', CREME), ('NOT ENOUGH', OCKER)), size=96, cy=170, sp=10)
    if t > T(74) - .2:
        dunkel_ueber(fr, ease((t - T(74) + .2) / .4), 160)
        stempel(fr, t, wort('declared', 74) - .1, 1e9, 'WAR', cx=960, cy=600, size=170)
        headline(fr, t, T(74) - .1, 1e9, (('JULY 28', OCKER), (': WAR ON SERBIA', CREME)), size=88, cy=170, sp=8)
        unterzeile(fr, t, wort('month', 74) - .3, 1e9, 'EXACTLY ONE MONTH AFTER THE SHOTS', cy=255, col=CREME)
    return fr


def kette(fr, pts, k, a, col=GOLD):
    """Kettenglieder entlang einer Linie (Bildschirmpunkte)."""
    if a <= 0 or k <= 0: return
    q = teil(pts, k); L = sum(math.dist(q[i], q[i + 1]) for i in range(len(q) - 1))
    dy = Dyn(); n = int(L / 30)
    for j in range(n):
        d = j * 30; i = 0
        while i < len(q) - 2 and d > math.dist(q[i], q[i + 1]): d -= math.dist(q[i], q[i + 1]); i += 1
        (x0, y0), (x1, y1) = q[i], q[i + 1]; seg = math.dist(q[i], q[i + 1]) or 1; f = min(1, d / seg)
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f; an = math.atan2(y1 - y0, x1 - x0)
        c, s_ = math.cos(an), math.sin(an); w, h = 16, 8 if j % 2 == 0 else 4
        dy.line([(x - c * w + s_ * h, y - s_ * w - c * h), (x + c * w + s_ * h, y + s_ * w - c * h)], col, 3, int(255 * a))
        dy.line([(x - c * w - s_ * h, y - s_ * w + c * h), (x + c * w - s_ * h, y + s_ * w + c * h)], col, 3, int(255 * a))
    dy.draw(fr)


def s_kette(t, lt, D):
    """Satz 75-78: Kapitel 7. Hätte ein kleiner Balkankrieg bleiben können; Europa wie eine Kette; Bündnisse: Deutschland, Österreich-Ungarn, Italien / Russland, Frankreich, Großbritannien."""
    v = ansicht_zw(Ansicht(45.0, 20.0, 80), V_EUROPA, ease3((t - T(76) + .3) / 2.4))
    ab = fade(t, T(75), 1e9)
    ac = fade(t, T(77) - .2, 1e9); ae = fade(t, T(78) - .2, 1e9)
    ai = fade(t, wort('Italy', 77) - .3, 1e9)
    geb = [(AUSTRIA, OCKER, max(ab, ac), None, .6), (SERBIEN, (150, 60, 50), ab, None, .6), (DEUTSCHLAND, OCKER, ac, None, .6), (ITALIEN, OCKER, ai * .6, None, .4),
           (RUSSLAND, BLAU, ae, None, .5), (FRANKREICH, BLAU, ae, None, .5), (BRITANNIEN, BLAU, ae * .8, None, .3)]
    pk = [ort('VIENNA', ab, 'l', CREME), ort('BELGRADE', ab, 'u', CREME)]
    tx = [('CENTRAL POWERS', (51.5, 12.5), ac, CREME, 26), ('ENTENTE', (55.5, 36.0), ae, CREME, 30)]
    fr = europa(v, geb, (), pk, tx)
    if t > T(76) - .2:
        ka = fade(t, T(76) - .2, 1e9); k = ease((t - T(76) + .1) / 2.2)
        ka *= 1 - fade(t, T(77) - 1.2, 1e9, .5)
        kette(fr, [v.xy(44.6, 20.6), v.xy(48.2, 16.4), v.xy(52.5, 13.4), v.xy(48.9, 2.4), v.xy(51.5, -0.1)], k, ka)
        kette(fr, [v.xy(44.6, 20.6), v.xy(55.0, 33.0)], k, ka)
    kopfband(fr)
    kap(fr, t, T(77) - 1.0, T(77) + .9, 7, 'THE CHAIN')
    headline(fr, t, T(75) - .1, E(75) + .2, 'A SMALL BALKAN WAR?', size=88, cy=170, sp=8)
    headline(fr, t, T(76) - .1, T(77) - 1.0, 'EUROPE WAS TIED TOGETHER', size=80, cy=170, sp=6)
    headline(fr, t, T(77) + 1.0, E(77) + .2, 'GERMANY + AUSTRIA-HUNGARY', size=76, cy=170, sp=6)
    unterzeile(fr, t, max(T(77) + 1.2, wort('Italy', 77) - .3), E(77) + .2, 'AND ITALY HAD SIGNED WITH THEM', cy=255, col=OCKER)
    headline(fr, t, T(78) - .1, 1e9, 'RUSSIA + FRANCE + BRITAIN', size=80, cy=170, sp=6)
    return fr


def s_mobil(t, lt, D):
    """Satz 79-87: 30. Juli Mobilmachung Russlands; Alarm für Deutschland; Plan: erst Frankreich, dann Russland; Weg durch Belgien;
    1. 8. Krieg gegen Russland, 3. 8. gegen Frankreich, 4. 8. Einmarsch in Belgien; Großbritannien erklärt den Krieg; Italien bleibt draußen; 5 Großmächte im Krieg."""
    if t < T(81) - .2: v = V_EUROPA
    elif t < T(87) - .2: v = ansicht_zw(V_EUROPA, Ansicht(50.0, 9.0, 60), ease3((t - T(81) + .2) / 2.0))
    else: v = ansicht_zw(Ansicht(50.0, 9.0, 60), V_EUROPA, ease3((t - T(87) + .2) / 1.6))
    ab = fade(t, T(82) - .1, 1e9)
    ai = 1 - .7 * fade(t, T(86) - .2, 1e9)
    geb = [(DEUTSCHLAND, OCKER, 1, None, .6), (AUSTRIA, OCKER, 1, None, .6), (ITALIEN, mix(OCKER, GRAU, 1 - ai) if True else OCKER, .6 * ai + .4 * (1 - ai), None, .4),
           (SERBIEN, (150, 60, 50), 1, None, .6), (RUSSLAND, BLAU, 1, None, .5), (FRANKREICH, BLAU, 1, None, .5), (BRITANNIEN, BLAU, fade(t, T(85) - .2, 1e9) * .6 + .4, None, .3),
           (BELGIEN, (190, 190, 190), ab, None, .8)]
    tx = [('BELGIUM', (51.75, 3.2), ab * (1 if t < T(87) - .2 else 0), CREME, 24)]
    pk = []
    if t > T(86) - .2 and t < T(87) - .2: tx.append(('ITALY: NEUTRAL', (45.3, 10.2), fade(t, T(86) - .2, T(87) - .2), CREME, 24))
    fr = europa(v, geb, (), pk, tx)
    pulse = (t * 2) % 1
    if T(79) - .1 < t < T(81) - .2:
        x, y = v.xy(55.5, 36.0); glow(fr, x, y, 260 + 60 * pulse, 160 + 40 * pulse, (120, 150, 220), .35 * (1 - pulse), 40)
    # deutsche Planpfeile
    if t > T(81) - .1:
        k1 = ease((t - wort('France', 81) + .2) / 1.4); k2 = ease((t - wort('Russia', 81) + .2) / 1.4)
        pfeil_linie(fr, [v.xy(51.0, 7.0), v.xy(50.6, 4.8), v.xy(49.5, 3.0), v.xy(48.9, 2.4)] if t > T(82) - .2 else [v.xy(49.4, 7.5), v.xy(48.9, 4.0)], k1, OCKER, 1, 8, 26)
        pfeil_linie(fr, [v.xy(53.0, 14.0), v.xy(53.5, 21.0)], k2 * fade(t, wort('Russia', 81) - .2, 1e9), OCKER, 1, 8, 26)
    if T(85) - .1 < t:
        pfeil(fr, v.xy(51.6, 0.5), v.xy(51.0, 3.6), BLAU, fade(t, wort('declared', 85) - .3, T(87) - .2), 7, 24)
    kopfband(fr)
    headline(fr, t, T(79) - .1, E(79) + .2, (('JULY 30', OCKER), (': RUSSIA MOBILISES', CREME)), size=80, cy=170, sp=6)
    headline(fr, t, T(80) - .1, E(80) + .2, (('THE ALARM', OCKER),), size=100, cy=170, sp=12)
    headline(fr, t, T(81) - .1, E(81) + .2, 'A PLAN FOR A WAR ON 2 SIDES', size=76, cy=170, sp=6)
    unterzeile(fr, t, wort('France', 81) - .3, E(81) + .2, 'FRANCE FIRST, THEN RUSSIA', cy=255, col=OCKER)
    headline(fr, t, T(82) - .1, E(82) + .2, (('THROUGH ', CREME), ('NEUTRAL BELGIUM', OCKER)), size=80, cy=170, sp=6)
    headline(fr, t, T(83) - .1, wort('August', 83, 1) - .2, (('AUG 1', OCKER), (': WAR ON RUSSIA', CREME)), size=84, cy=170, sp=6)
    headline(fr, t, wort('August', 83, 1) - .1, E(83) + .2, (('AUG 3', OCKER), (': WAR ON FRANCE', CREME)), size=84, cy=170, sp=6)
    headline(fr, t, T(84) - .1, E(84) + .2, (('AUG 4', OCKER), (': INTO BELGIUM', CREME)), size=84, cy=170, sp=6)
    headline(fr, t, T(85) - .1, E(85) + .2, (('BRITAIN ', CREME), ('DECLARES WAR', OCKER)), size=84, cy=170, sp=6)
    unterzeile(fr, t, wort('1839', 85) - .3, E(85) + .2, 'IT HAD PROMISED IN 1839 TO PROTECT BELGIUM', cy=255, col=CREME)
    headline(fr, t, T(86) - .1, E(86) + .2, (('ITALY ', CREME), ('STAYED OUT', OCKER)), size=92, cy=170, sp=8)
    headline(fr, t, T(87) - .1, 1e9, (('5', OCKER), (' GREAT POWERS AT WAR', CREME)), size=84, cy=170, sp=6)
    unterzeile(fr, t, T(87) + .5, 1e9, 'IN JUST ONE WEEK', cy=255, col=OCKER)
    return fr


def fass(dy, cx, base, s, col=(80, 60, 40), a=255):
    F = lambda u, v: (cx + u * s, base + v * s)
    dy.poly([F(-40, 0), F(40, 0), F(46, -50), F(40, -100), F(-40, -100), F(-46, -50)], col, a)
    for v_ in (-18, -82): dy.line([F(-43, v_), F(43, v_)], mix(col, (0, 0, 0), .4), 4 * s, a)


def s_antwort(t, lt, D):
    """Satz 88-93: Kapitel 8. War es die falsche Abbiegung? Sie gab Princip nur die Chance; Europa voller Brennstoff (Wettrüsten, Bündnisse, Pläne, Stolz);
    37 Tage Entscheidungen; Schuldfrage umstritten: manche vor allem Deutschland, andere 'Schlafwandler'."""
    fr = _dunkel((34, 26, 18))
    if t < T(90) - .2:
        dy = Dyn(); auto(dy, 960, 760, 2.6, 1, (150, 136, 112), int(255 * fade(t, T(88), 1e9) * (1 - fade(t, T(89) - 1.2, T(89) + .9, .4, .5)))); dy.draw(fr)
        kap(fr, t, T(89) - 1.0, T(89) + .9, 8, 'THE ANSWER')
        headline(fr, t, T(88) - .1, E(88) + .2, (('JUST THE WRONG TURN', CREME), ('?', OCKER)), size=88, cy=170, sp=8)
        headline(fr, t, T(89) + 1.0, 1e9, (('A CHANCE, ', OCKER), ('NOTHING MORE', CREME)), size=84, cy=170, sp=10)
        return fr
    if t < T(92) - .2:
        dy = Dyn(); items = [('race', 'ARMS RACE'), ('alliances', 'ALLIANCES'), ('timetables', 'WAR PLANS'), ('weak', 'PRIDE')]
        labs = []
        for i, (tok, lab) in enumerate(items):
            te = wort(tok, 90) - .3; al = fade(t, te, 1e9); x = 480 + i * 320
            fass(dy, x, 760 - (1 - ease((t - te) / .5)) * 20, 1.5, (90, 66, 42), int(255 * al)); labs.append((lab, x, al))
        dy.draw(fr)
        for lab, x, al in labs: label(fr, lab, x, 820, al, OCKER, 30)
        headline(fr, t, T(90) - .1, E(90) + .2, (('EUROPE WAS ', CREME), ('FULL OF FUEL', OCKER)), size=92, cy=170, sp=8)
        headline(fr, t, T(91) - .1, 1e9, 'CHOICE AFTER CHOICE', size=96, cy=170, sp=10)
        unterzeile(fr, t, T(91) + .5, 1e9, 'EMPERORS  ·  MINISTERS  ·  GENERALS', cy=255, col=OCKER)
        if t > T(91) - .1:
            k = ease((t - T(91)) / 3.0); n = int(1 + 36 * k)
            label(fr, f'DAY {n} OF 37', 960, 420, fade(t, T(91), 1e9), CREME, 40, K.SERIF)
        return fr
    headline(fr, t, T(92) - .1, 1e9, 'WHO WAS MOST TO BLAME?', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(92) + .5, 1e9, 'STILL ARGUED ABOUT TODAY', cy=255, col=OCKER)
    a1 = fade(t, T(93) - .1, 1e9); a2 = fade(t, wort('others', 93) - .2, 1e9)
    for (cx, al, tit, sub) in ((580, a1, 'MAINLY GERMANY', 'E.G. FRITZ FISCHER, 1961'), (1340, a2, 'ALL THE POWERS', '"THE SLEEPWALKERS", C. CLARK, 2012')):
        if al <= 0: continue
        tafel_bg(fr, cx - 345, 420, cx + 345, 720, al)
        put(fr, sprite(((tit, CREME),), K.SERIF, 46, 4), 530, al, cx=cx)
        put(fr, sprite(((sub, OCKER),), K.SANS, 22, 2), 620, al, cx=cx)
    return fr


def s_lunte(t, lt, D):
    """Satz 94-95: Hauptfrage erneut; Antwort: Die Abbiegung zündete eine Lunte, die Großmächte löschten sie nicht."""
    fr = _dunkel((30, 22, 16))
    dy = Dyn()
    for i in range(4): fass(dy, 1180 + i * 130, 820, 1.3, (90, 66, 42))
    k = ease((t - T(95) + .1) / (E(95) - T(95) + .5))
    pts = [(300, 820), (520, 800), (760, 840), (980, 810), (1150, 800)]
    dy.line(pts, (90, 80, 70), 4); dy.draw(fr)
    q = teil(pts, k)
    if len(q) > 1 and t > T(95) - .1:
        dy = Dyn(); dy.line(q, (40, 30, 26), 5); dy.draw(fr)
        glow(fr, q[-1][0], q[-1][1], 60, 50, (250, 180, 90), .9, 20)
        STAUB.draw(fr, t, .4)
    headline(fr, t, T(94) - .1, E(94) + .2, (('HOW COULD ONE WRONG TURN', CREME),), size=72, cy=170, sp=6)
    unterzeile(fr, t, T(94) + .4, E(94) + .2, 'START A WORLD WAR?', cy=255, col=OCKER, size=44)
    headline(fr, t, T(95) - .1, 1e9, (('THE TURN ', CREME), ('LIT A FUSE', OCKER)), size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('chose', 95) - .3, 1e9, 'THE GREAT POWERS CHOSE NOT TO PUT IT OUT', cy=255, col=CREME)
    return fr


def s_gefaengnis(t, lt, D):
    """Satz 96-98: Letztes Detail: Princip zu jung für die Todesstrafe, 20 Jahre Haft; starb im April 1918 an Tuberkulose, Monate vor Kriegsende."""
    L = _bg(L_gefaengnis, 'gefaengnis')
    cam = kamera(lt, D, 1.0, 1.08)
    fr = bild(L, cam)
    dy = Dyn(); (x, y), z = cam.scr(.6, 960, 860); mann(dy, x, y, 2.6 * z, 'steh', 0, 1, (12, 12, 14), mantel=False); dy.draw(fr)
    headline(fr, t, T(96) - .1, E(96) + .2, 'ONE LAST DETAIL', size=96, cy=170, sp=10)
    headline(fr, t, T(97) - .1, E(97) + .2, (('20 YEARS', OCKER), (' IN PRISON', CREME)), size=96, cy=170, sp=10)
    unterzeile(fr, t, T(97) + .3, E(97) + .2, 'TOO YOUNG FOR THE DEATH PENALTY', cy=255, col=CREME)
    headline(fr, t, T(98) - .1, 1e9, (('DIED ', CREME), ('APRIL 1918', OCKER)), size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('tuberculosis', 98) - .3, 1e9, 'OF TUBERCULOSIS, MONTHS BEFORE THE WAR ENDED', cy=255, col=CREME)
    return fr


def s_museum(t, lt, D):
    """Satz 99: Der Wagen existiert noch, im Heeresgeschichtlichen Museum in Wien."""
    L = _bg(L_museum, 'museum')
    cam = kamera(lt, D, 1.0, 1.07, (0, 0), (0, 10))
    fr = bild(L, cam)
    dy = Dyn(); (x, y), z = cam.scr(.6, 960, 765); auto(dy, x, y, 2.4 * z, -1, (24, 24, 26), insassen=False); dy.draw(fr)
    glow(fr, 960, 640, 420, 120, (240, 210, 160), .12, 40)
    headline(fr, t, T(99) - .1, 1e9, 'THE CAR STILL EXISTS', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('museum', 99) - .3, 1e9, 'MILITARY HISTORY MUSEUM, VIENNA', cy=255, col=OCKER)
    return fr


def s_ausblick(t, lt, D):
    """Satz 100-101: Nächstes Video: Pompeji; Abo-Hinweis."""
    L = _bg(L_vulkan, 'vulkan')
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (20, 0))
    fr = bild(L, cam)
    RAUCH.draw(fr, t, .6, flick=False)
    headline(fr, t, T(100) - .2, E(100) + .3, (('NEXT  ', OCKER), ('POMPEII, 79 AD', CREME)), size=84, cy=170, sp=6)
    unterzeile(fr, t, T(100) + .8, E(100) + .3, 'THE CITY FROZEN IN TIME', cy=255, col=CREME)
    al = fade(t, T(101) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(215 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
K.SZENEN = [
    (0, s_hook, None),
    (st(3, .4), s_einbiegen, ('fade', .7)),
    (st(5, .5), s_krieg, ('dunkel', 1.0)),
    (st(8, 1.0), s_reich, ('dunkel', 1.0)),
    (st(11), s_sophie, ('iris', .8)),
    (st(14), s_inspektor, ('wipe', .6)),
    (st(16), s_tyrann, ('fade', .7)),
    (st(20, 1.0), s_bosnien, ('dunkel', 1.0)),
    (st(23), s_princip, ('fade', .7)),
    (st(25), s_schwarzehand, ('wipe', .6)),
    (st(27), s_amateure, ('fade', .7)),
    (st(31, 1.0), s_kai_plan, ('dunkel', 1.0)),
    (st(35), s_bombe, ('wipe', .6)),
    (st(39), s_fluss, ('fade', .7)),
    (st(42), s_rathaus, ('iris', .8)),
    (st(46), s_neuer_plan, ('fade', .7)),
    (st(51, 1.0), s_kurve, ('dunkel', 1.0)),
    (st(55), s_halt, ('wipe', .6)),
    (st(56), s_sandwich, ('fade', .7)),
    (st(58), s_schuesse, ('fade', .7)),
    (st(62), s_37tage, ('dunkel', 1.0)),
    (st(64, 1.0), s_wien, ('dunkel', 1.0)),
    (st(69), s_ultimatum, ('wipe', .6)),
    (st(75), s_kette, ('fade', .7)),
    (st(79), s_mobil, ('fade', .7)),
    (st(88), s_antwort, ('fade', .7)),
    (st(94), s_lunte, ('fade', .7)),
    (st(96), s_gefaengnis, ('iris', .8)),
    (st(99), s_museum, ('fade', .7)),
    (st(100, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    os.makedirs(os.path.join(HERE, 'ebenen'), exist_ok=True)
    for n, f in (('ecke', L_ecke), ('quai', L_quai), ('rathaus', L_rathaus), ('hof', L_hof), ('zimmer', L_zimmer), ('gefaengnis', L_gefaengnis),
                 ('museum', L_museum), ('vulkan', L_vulkan)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
