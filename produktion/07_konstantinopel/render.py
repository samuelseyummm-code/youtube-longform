"""Video 7: The Day Constantinople Fell (1453) - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/07_konstantinopel/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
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

# ---------- Farben 1453 (innerhalb der Marke) ----------
ABEND = [(0, (12, 13, 17)), (420, (33, 31, 34)), (640, (92, 62, 40)), (720, (120, 80, 44))]
NACHT = [(0, (8, 9, 13)), (420, (20, 21, 28)), (640, (36, 34, 40)), (720, (48, 42, 44))]
MORGEN = [(0, (18, 20, 28)), (380, (56, 54, 62)), (620, (150, 110, 74)), (720, (190, 140, 84))]
RAUCHIG = [(0, (14, 12, 12)), (380, (40, 30, 26)), (620, (100, 64, 40)), (720, (130, 84, 46))]
HEUTE = [(0, (20, 26, 40)), (380, (60, 70, 92)), (620, (170, 130, 96)), (720, (210, 160, 104))]
WUESTE = [(0, (20, 16, 18)), (360, (70, 50, 40)), (600, (170, 112, 60)), (720, (200, 140, 76))]
PAPIER, TINTE = (196, 182, 152), (52, 42, 34)
MEERC, MEER_HELL = (30, 38, 50), (64, 78, 94)
STEIN = (54, 48, 46)
OSMANEN = (150, 60, 48)     # Osmanisches Reich auf Karten (gedecktes Rot)
BYZ = (196, 150, 70)        # Byzanz auf Karten (Gold/Ocker)
LANDP, WASSERP, KUESTEP = (58, 52, 48), (30, 40, 54), (110, 96, 80)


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


def glow(fr, x, y, rx, ry, col, a, blur=60):
    if a <= 0: return
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - rx, y - ry, x + rx, y + ry], fill=col + (int(255 * min(1, a)),))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))


def kopfband(fr, a=110):
    """Dunkles Band oben, damit Überschriften auf Karten und Plänen lesbar bleiben."""
    g = np.zeros((H, W), np.float32); y = np.arange(H)[:, None]
    g[:] = np.clip(1 - (y - 210) / 140, 0, 1) * a
    lay = Image.new('RGBA', (W, H), (8, 8, 10, 0)); lay.putalpha(Image.fromarray(g.astype(np.uint8))); fr.alpha_composite(lay)


# ===================== Figuren und Dinge =====================
def mensch(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, kleid='kittel', rim=None, hand=None):
    """Figur 1453: kittel (Bürger), mantel (lang), krone (Kaiser mit Krone und Mantel), turban (Osmane), helm (Soldat)."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, hand=hand, kilt=False, a=a, rim=rim)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    if kleid == 'kittel': dy.poly([F(-9, -78), F(9, -78), F(14, -30), F(-13, -30)], col, a)
    elif kleid in ('mantel', 'krone', 'turban'): dy.poly([F(-10, -80), F(10, -80), F(18, -4), F(-17, -4)], col, a)
    if kleid == 'krone':
        dy.poly([Hd(-9, -6), Hd(-9, -16), Hd(-5, -11), Hd(0, -19), Hd(5, -11), Hd(9, -16), Hd(9, -6)], col, a)
    elif kleid == 'turban':
        dy.circ(Hd(0, -7), 12 * s, col, a); dy.poly([Hd(-4, -16), Hd(0, -26), Hd(4, -16)], col, a)
    elif kleid == 'helm':
        dy.poly([Hd(-10, -2), Hd(-9, -10), Hd(0, -15), Hd(9, -10), Hd(10, -2)], col, a); dy.line([Hd(0, -15), Hd(0, -22)], col, 2.2 * s, a)
    return hc


def speer(dy, x, y, s, col=SIL, a=255, dirn=1):
    dy.line([(x + dirn * 6 * s, y - 2 * s), (x + dirn * 10 * s, y - 150 * s)], col, 2.4 * s, a)
    dy.poly([(x + dirn * 8 * s, y - 150 * s), (x + dirn * 11 * s, y - 166 * s), (x + dirn * 13 * s, y - 150 * s)], col, a)


def fahne(dy, x, y, s, t, col=OSMANEN, mast=SIL, a=255, hoehe=110):
    dy.line([(x, y), (x, y - hoehe * s)], mast, 3 * s, a)
    pts = []
    for k in range(9):
        u = k / 8; pts.append((x + u * 70 * s, y - hoehe * s + 4 * s * math.sin(t * 4 + u * 5) * u))
    low = [(px, py + 44 * s) for px, py in reversed(pts)]
    dy.poly(pts + low, col, a)
    # Halbmond als Aussparung angedeutet (heller Kreis + Fahnenkreis)
    cx, cy = x + 32 * s, y - hoehe * s + 22 * s + 2 * s * math.sin(t * 4 + 2)
    dy.circ((cx, cy), 11 * s, mix(col, CREME, .7), a); dy.circ((cx + 4 * s, cy - 1 * s), 9 * s, col, a)


def galeere(dy, x, y, s, t=0., dirn=1, col=SIL, a=255, segel=(70, 60, 52), ruder=True):
    """Galeere: langer flacher Rumpf, ein Mast mit Lateinersegel, Ruder. x = Mitte, y = Wasserlinie."""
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
    """Hohes Segelschiff (Handelsschiff): runder Rumpf, Rahsegel, Kastelle."""
    bob = math.sin(t * 1.1 + x * .013) * 3 * s
    F = lambda u, v: (x + dirn * u * s, y + v * s + bob)
    dy.poly([F(-90, -40), F(90, -40), F(80, -4), F(-70, -2)], col, a)
    dy.poly([F(-96, -40), F(-60, -40), F(-60, -62), F(-92, -62)], col, a)
    dy.poly([F(56, -40), F(92, -40), F(96, -58), F(60, -58)], col, a)
    dy.line([F(0, -40), F(0, -190)], col, 4 * s, a)
    dy.poly([F(-54, -176), F(54, -176), F(60, -80), F(-60, -80)], segel, a)
    dy.line([F(-58, -178), F(58, -178)], col, 3 * s, a)


def ochse(dy, x, y, s, ph=0., dirn=1, col=SIL, a=255):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    for lx, off in ((-34, 0), (-24, math.pi), (26, math.pi), (36, 0)):
        sw = math.sin(ph + off) * 6
        dy.line([F(lx, -40), F(lx + sw * .4, -20), F(lx + sw, 0)], col, 6 * s, a)
    dy.poly([F(-46, -38), F(-44, -66), F(-20, -74), F(30, -72), F(46, -62), F(48, -38), F(-40, -32)], col, a)
    dy.poly([F(44, -66), F(68, -62), F(74, -44), F(62, -40), F(48, -46)], col, a)
    dy.line([F(56, -66), F(52, -80), F(60, -86)], col, 3 * s, a)
    dy.line([F(-46, -60), F(-56, -44)], col, 3 * s, a)


def kanone(dy, x, y, s, col=(58, 50, 42), a=255, rohr=GOLD, winkel=-.08, laenge=320):
    """Große Bronzekanone auf Holzbett; x = Mündung links? nein: x = Mitte Bett, y = Boden. Mündung zeigt nach rechts."""
    c, sn = math.cos(winkel), math.sin(winkel)
    R = lambda u, v: (x + (u * c - v * sn) * s, y - 40 * s + (u * sn + v * c) * s)
    dy.poly([(x - 200 * s, y), (x + 190 * s, y), (x + 170 * s, y - 34 * s), (x - 190 * s, y - 34 * s)], col, a)   # Holzbett
    L = laenge
    dy.poly([R(-L / 2, -34), R(-L / 2 + 70, -40), R(L / 2, -32), R(L / 2, 30), R(-L / 2 + 70, 38), R(-L / 2, 30)], mix(rohr, (0, 0, 0), .2), a)
    dy.poly([R(-L / 2, -34), R(L / 2, -32), R(L / 2, -22), R(-L / 2, -22)], mix(rohr, (255, 230, 170), .25), a)   # Glanzkante
    for u in (-L / 2 + 70, -L / 2 + 160, L / 2 - 20):
        dy.line([R(u, -42), R(u, 40)], mix(rohr, (0, 0, 0), .4), 6 * s, a)
    dy.circ(R(L / 2 + 2, 0), 26 * s, (20, 16, 14), a)
    return R(L / 2, 0)


def kugel(dy, x, y, r, a=255):
    dy.circ((x, y), r, (150, 140, 128), a); dy.circ((x - r * .25, y - r * .25), r * .55, (176, 166, 152), a)


def zelt(dy, x, y, s, col=(30, 24, 22), a=255):
    dy.poly([(x - 60 * s, y), (x, y - 70 * s), (x + 60 * s, y)], col, a)
    dy.line([(x, y - 70 * s), (x, y - 86 * s)], col, 2 * s, a)


def feuerstelle(fr, dy, x, y, s, t, seed=0, a=1.0):
    fl = 1 + .2 * math.sin(t * 8 + seed * 2.3)
    glow(fr, x, y - 10 * s, 60 * s, 30 * s, (240, 140, 60), .35 * a, blur=int(20 * s) + 4)
    dy.poly([(x - 10 * s, y), (x, y - 28 * s * fl), (x + 10 * s, y)], (250, 170, 80), int(255 * a))


def mauer(dy, x0, x1, base, h, col=(20, 18, 20), a=255, zinne=26, tuerme=(), turm_h=80, turm_w=90):
    """Mauer in Seitenansicht mit Zinnen; tuerme = x-Positionen."""
    dy.poly([(x0, base), (x0, base - h), (x1, base - h), (x1, base)], col, a)
    x = x0
    while x < x1 - zinne * .6:
        dy.poly([(x, base - h), (x, base - h - zinne * .9), (x + zinne * .6, base - h - zinne * .9), (x + zinne * .6, base - h)], col, a); x += zinne * 1.3
    for tx in tuerme:
        y0 = base - h - turm_h
        dy.poly([(tx - turm_w / 2, base), (tx - turm_w / 2, y0), (tx + turm_w / 2, y0), (tx + turm_w / 2, base)], col, a)
        for k in range(3):
            u = tx - turm_w / 2 + k * turm_w / 2.5
            dy.poly([(u, y0), (u, y0 - zinne), (u + turm_w / 5, y0 - zinne), (u + turm_w / 5, y0)], col, a)


def fackel(fr, dy, x, y, t, s=1.0, seed=0, a=1.0):
    fl = 1 + .18 * math.sin(t * 9 + seed * 1.7)
    glow(fr, x, y - 18 * s, 70 * s, 70 * s, (240, 140, 60), .28 * a, blur=30)
    dy.line([(x, y), (x, y - 22 * s)], (40, 30, 24), 4 * s, int(255 * a))
    dy.poly([(x - 7 * s, y - 22 * s), (x, y - (22 + 24 * fl) * s), (x + 7 * s, y - 22 * s)], (250, 180, 80), int(255 * a))


def muenze(dy, cx, cy, r, a=255):
    dy.circ((cx, cy), r, GOLD, a); dy.circ((cx, cy), r * .78, mix(GOLD, (255, 230, 160), .25), a)


def hagia_sophia(dy, x, base, s, col=(22, 20, 22), a=255, minarette=0.):
    F = lambda u, v: (x + u * s, base + v * s)
    dy.poly([F(-300, 0), F(-300, -150), F(300, -150), F(300, 0)], col, a)
    dy.poly([F(-200, -150), F(-200, -230), F(200, -230), F(200, -150)], col, a)
    dy.poly([F(-130, -230)] + [F(130 * math.cos(q), -230 - 110 * math.sin(q)) for q in np.linspace(math.pi, 0, 24)] + [F(130, -230)], col, a)
    for u in (-250, 250):
        dy.poly([F(u - 70, -150)] + [F(u + 70 * math.cos(q), -150 - 50 * math.sin(q)) for q in np.linspace(math.pi, 0, 14)] + [F(u + 70, -150)], col, a)
    if minarette > 0:
        for u in (-380, 380):
            hgt = 420 * minarette
            dy.poly([F(u - 13, 0), F(u - 13, -hgt), F(u + 13, -hgt), F(u + 13, 0)], col, a)
            if minarette > .9: dy.poly([F(u - 16, -hgt), F(u, -hgt - 70), F(u + 16, -hgt)], col, a)


def pergament(dy, x0, y0, w, h, a=255, zeilen=9, start=0.32):
    dy.poly([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], PAPIER, a)
    for i in range(zeilen):
        y = y0 + h * start + i * 26
        if y > y0 + h - 30: break
        dy.line([(x0 + 40, y), (x0 + (w - 40 if i % 3 else w - 140), y)], mix(PAPIER, TINTE, .45), 3, a)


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


def _stadt(p, x0, x1, base, col, seed, fenster=.8, kuppeln=()):
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        w = r.uniform(50, 110); h = r.uniform(30, 90)
        p.rect(x, base - h, x + w, base, col)
        if r.random() < .5: p.poly([(x - 4, base - h), (x + w / 2, base - h - w * .3), (x + w + 4, base - h)], col)
        if fenster and r.random() < .6: p.rect(x + w * .35, base - h * .6, x + w * .55, base - h * .6 + 12, FENSTER, int(160 * fenster))
        x += w + r.uniform(0, 8)
    for cx, h, rr in kuppeln:
        p.rect(cx - rr * 1.3, base - h, cx + rr * 1.3, base, col); p.ell(cx, base - h, rr, rr * .9, col)


def _landmauer(p, base=800, col=(24, 22, 24), h=150):
    """Theodosianische Landmauer in Seitenansicht: Vormauer, Hauptmauer mit Türmen."""
    p.rect(-MX, base - h, W + MX, base, col)
    x = -MX
    while x < W + MX:
        p.rect(x, base - h - 22, x + 18, base - h, col); x += 34
    for tx in range(-MX + 80, W + MX, 330):
        p.rect(tx - 50, base - h - 110, tx + 50, base, col)
        for k in range(3): p.rect(tx - 50 + k * 40, base - h - 132, tx - 50 + k * 40 + 20, base - h - 110, col)
    p.rect(-MX, base - 50, W + MX, base + 10, mix(col, (40, 36, 36), .4))   # Vormauer
    x = -MX
    while x < W + MX:
        p.rect(x, base - 66, x + 14, base - 50, mix(col, (40, 36, 36), .4)); x += 28


def L_mauer_nacht():
    def f(p):
        X, Y = ridge_pts(640, 24, 7, 9); ridge(p, X, Y, (30, 28, 34), mix((30, 28, 34), (140, 140, 160), .25), 1.5)
        _stadt(p, -MX, W + MX, 660, (18, 16, 20), 3, .7, kuppeln=((1400, 120, 70),))
        _landmauer(p, 820, (22, 20, 24), 170)
        p.poly([(-MX, 820), (W + MX, 820), (W + MX, H + MY), (-MX, H + MY)], (24, 22, 24))
    return {'sky': sky(NACHT, [(1500, 260, 140, 140, MOND, .32)]), 'land': _p(f), 'stars': stars(260, 9, 560)}


def L_lager():
    """Blick von der Mauer nach Westen: Ebene mit Lager, Feuer am Horizont (Feuer dynamisch)."""
    def f(p):
        X, Y = ridge_pts(700, 14, 17, 9); ridge(p, X, Y, (28, 26, 30), mix((28, 26, 30), KANTE, .2), 1.2)
        p.poly([(-MX, 716), (W + MX, 710), (W + MX, H + MY), (-MX, H + MY)], (34, 30, 30))
        r = np.random.default_rng(4)
        for _ in range(70):
            x = r.uniform(-MX, W + MX); y = r.uniform(724, 820); s = (y - 690) / 120
            p.poly([(x - 30 * s, y), (x, y - 34 * s), (x + 30 * s, y)], (22, 18, 18))
        # Mauerkrone im Vordergrund
        p.rect(-MX, 900, W + MX, H + MY, (18, 16, 18))
        x = -MX
        while x < W + MX:
            p.rect(x, 860, x + 60, 900, (18, 16, 18)); x += 100
    return {'sky': sky(NACHT, []), 'land': _p(f), 'stars': stars(200, 21, 520)}


def L_bosporus():
    def f(p):
        for k, (base, amp, col) in enumerate(((600, 50, (44, 40, 42)), (680, 30, (34, 30, 32)))):
            X, Y = ridge_pts(base, amp, 30 + k, 9); ridge(p, X, Y, col, mix(col, KANTE, .25 if k == 0 else .1), 1.5)
        _meer(p, 760)
        p.poly([(-MX, 760), (-MX, 640), (300, 650), (560, 700), (720, 760)], (30, 26, 28))   # Ufer links
    return {'sky': sky(ABEND, [(1400, 640, 900, 180, GLUT, .55)]), 'land': _p(f), 'stars': stars(70, 6, 360)}


def L_giesserei():
    def f(p):
        p.rect(-MX, -MY, W + MX, H + MY, (16, 14, 14))
        p.poly([(-MX, 860), (W + MX, 860), (W + MX, H + MY), (-MX, H + MY)], (30, 26, 24))
        for x in (200, 1720): p.rect(x - 30, 200, x + 30, 860, (24, 20, 20))   # Pfeiler
        p.rect(-MX, 160, W + MX, 220, (24, 20, 20))
    return {'sky': sky(RAUCHIG, []), 'land': _p(f)}


def L_ebene():
    def f(p):
        X, Y = ridge_pts(680, 30, 41, 9); ridge(p, X, Y, (44, 40, 40), mix((44, 40, 40), KANTE, .25), 1.2)
        p.poly([(-MX, 780), (700, 770), (1300, 786), (W + MX, 776)] + [(W + MX, H + MY), (-MX, H + MY)], (58, 48, 40))
        for y in range(800, 1000, 22): p.line([(-MX, y), (W + MX, y - 10)], (74, 60, 44), 2)
    return {'sky': sky(MORGEN, [(960, 700, 900, 180, (240, 180, 110), .55)]), 'land': _p(f)}


def L_mauer_tag():
    def f(p):
        X, Y = ridge_pts(700, 16, 51, 9); ridge(p, X, Y, (40, 36, 38), mix((40, 36, 38), KANTE, .2), 1.2)
        _landmauer(p, 800, (30, 26, 28), 190)
        p.poly([(-MX, 800), (W + MX, 800), (W + MX, H + MY), (-MX, H + MY)], (44, 38, 34))
        for y in range(820, 1000, 26): p.line([(-MX, y), (W + MX, y + 6)], (54, 46, 40), 2)
    return {'sky': sky(RAUCHIG, [(1300, 640, 900, 200, GLUT, .5)]), 'land': _p(f)}


def L_hafen():
    def f(p):
        X, Y = ridge_pts(600, 30, 61, 9); ridge(p, X, Y, (40, 34, 34), mix((40, 34, 34), KANTE, .2), 1.2)
        _stadt(p, 900, 2100, 730, (24, 20, 22), 6, 1.0, kuppeln=((1300, 120, 60),))
        p.rect(880, 690, W + MX, 760, (22, 20, 22))     # Seemauer
        x = 880
        while x < W + MX:
            p.rect(x, 676, x + 16, 690, (22, 20, 22)); x += 30
        _meer(p, 760)
    return {'sky': sky(ABEND, [(500, 640, 900, 200, GLUT, .55)]), 'land': _p(f), 'stars': stars(90, 4, 380)}


def L_huegel():
    def f(p):
        X, Y = ridge_pts(560, 40, 71, 9); ridge(p, X, Y, (40, 36, 40), mix((40, 36, 40), KANTE, .2), 1.2)
        pts = [(-MX, 916), (100, 916), (1900, 628), (W + MX, 620)]
        p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], (58, 50, 44))
        p.line([(-MX, 916), (100, 916), (1900, 628), (W + MX, 620)], mix((58, 50, 44), KANTE, .35), 3)
    return {'sky': sky(ABEND, [(1500, 640, 900, 200, GLUT, .5)]), 'land': _p(f), 'stars': stars(120, 15, 400)}


def L_nacht():
    def f(p):
        X, Y = ridge_pts(800, 20, 99, 9); ridge(p, X, Y, (22, 20, 24), mix((22, 20, 24), (120, 120, 140), .3), 1.5)
        _stadt(p, 200, 1700, 830, (16, 14, 16), 61, .6, kuppeln=((960, 160, 80),))
        p.poly([(-MX, 830), (W + MX, 830), (W + MX, H + MY), (-MX, H + MY)], (18, 16, 18))
    return {'sky': sky(NACHT, []), 'land': _p(f), 'stars': stars(320, 17, 700)}


def L_morgen():
    def f(p):
        _landmauer(p, 820, (22, 20, 22), 200)
        p.poly([(-MX, 820), (W + MX, 820), (W + MX, H + MY), (-MX, H + MY)], (30, 26, 26))
    return {'sky': sky(MORGEN, [(1400, 700, 900, 180, (240, 170, 100), .6)]), 'land': _p(f)}


def L_stadt():
    def f(p):
        X, Y = ridge_pts(700, 20, 83, 9); ridge(p, X, Y, (44, 40, 42), mix((44, 40, 42), KANTE, .25), 1.2)
        _stadt(p, -MX, 500, 860, (30, 26, 28), 13, .6); _stadt(p, 1420, W + MX, 860, (30, 26, 28), 14, .6)
        p.poly([(-MX, 860), (W + MX, 860), (W + MX, H + MY), (-MX, H + MY)], (34, 30, 30))
    return {'sky': sky(MORGEN, [(960, 700, 900, 200, (240, 170, 100), .65)]), 'land': _p(f)}


def L_heute():
    def f(p):
        X, Y = ridge_pts(640, 20, 81, 9); ridge(p, X, Y, (40, 40, 50), mix((40, 40, 50), (180, 180, 200), .2), 1.2)
        r = np.random.default_rng(9); x = -MX
        while x < W + MX:   # moderne Stadt: hohe Blöcke mit vielen Fenstern
            w = r.uniform(40, 90); h = r.uniform(60, 220)
            p.rect(x, 700 - h, x + w, 700, (30, 30, 38))
            for yy in range(int(700 - h + 12), 690, 22):
                for xx in range(int(x + 8), int(x + w - 8), 16):
                    if r.random() < .35: p.rect(xx, yy, xx + 6, yy + 8, FENSTER, 150)
            x += w + r.uniform(2, 10)
        _landmauer(p, 860, (60, 52, 48), 160)
        p.poly([(-MX, 860), (W + MX, 860), (W + MX, H + MY), (-MX, H + MY)], (60, 64, 50))
    return {'sky': sky(HEUTE, [(1300, 650, 900, 200, (250, 190, 120), .5)]), 'land': _p(f)}


def L_wueste():
    def f(p):
        for k, (base, amp, col) in enumerate(((700, 30, (96, 70, 50)), (770, 20, (120, 86, 58)))):
            X, Y = ridge_pts(base, amp, 60 + k, 7); ridge(p, X, Y, col, mix(col, KANTE, .3), 2)
        p.poly([(-MX, 900), (W + MX, 880), (W + MX, H + MY), (-MX, H + MY)], (80, 58, 42))
    return {'sky': sky(WUESTE, [(1500, 650, 300, 120, (255, 200, 130), .7)]), 'land': _p(f)}


def _bg(fn, name): return K.layers(name, fn)


def bild(L, cam, stars_=True):
    fr = grund(L['sky'], cam, .05)
    if stars_ and 'stars' in L: place(fr, L['stars'], cam, .05)
    place(fr, L['land'], cam, .6)
    return fr


# ===================== Stadtplan (schematisch) =====================
# Bildschirmkoordinaten; der Plan liegt zwischen y = 300 und 940.
MARMARA_P = [(-10, 905), (420, 898), (590, 884), (900, 820), (1150, 706), (1318, 606), (1430, 640), (1700, 700), (1930, 720), (1930, 1090), (-10, 1090)]
BOSPORUS_P = [(1318, 606), (1372, 470), (1440, 300), (1500, 160), (1600, 160), (1540, 330), (1470, 520), (1430, 640)]
HORN_P = [(1318, 596), (1150, 500), (900, 422), (720, 392), (580, 372), (540, 360), (560, 344), (720, 356), (900, 380), (1160, 446), (1372, 474)]
STADT_P = [(572, 376), (720, 398), (900, 428), (1150, 506), (1312, 600), (1150, 700), (900, 814), (600, 878)]
LANDMAUER = [(572, 376), (560, 520), (578, 700), (600, 878)]
SEEMAUER_N = [(572, 376), (720, 398), (900, 428), (1150, 506), (1312, 600)]
SEEMAUER_S = [(1312, 600), (1150, 700), (900, 814), (600, 878)]
KETTE = [(1316, 598), (1368, 476)]
UEBERLAND = [(1452, 330), (1360, 300), (1240, 296), (1120, 330), (1040, 386), (1010, 412)]
GALATA_XY = (1250, 420)


def plan(fr_or_none=None, t=0., meer_hl=0., kette=0., route=0., stadt_hl=0., horn_hl=0., mauer_k=1.0, seemauer=0., labels=1.0, verteidiger=0., schiffe_horn=0., fahrt=0., a_labels_land=1.0):
    """Schematischer Plan Konstantinopels 1453 (vereinfacht)."""
    fr = Image.new('RGBA', (W, H), LANDP + (255,))
    arr = np.asarray(fr).astype(np.float32); arr[..., :3] += M._noise()[..., None] * 9; fr = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    dy = Dyn()
    for poly in (MARMARA_P, BOSPORUS_P, HORN_P): dy.poly(poly, WASSERP)
    hl = max(0, min(1, stadt_hl))
    dy.poly(STADT_P, mix(LANDP, BYZ, .25 + .25 * hl))
    if horn_hl > 0: dy.poly(HORN_P, mix(WASSERP, (90, 120, 150), .6 * horn_hl))
    if meer_hl > 0:
        for poly in (MARMARA_P, BOSPORUS_P): dy.poly(poly, mix(WASSERP, (90, 120, 150), .45 * meer_hl))
    dy.draw(fr)
    # Küstenlinien
    dy = Dyn()
    for poly in (MARMARA_P[1:9], BOSPORUS_P[:4], BOSPORUS_P[4:], HORN_P): dy.line(poly, KUESTEP, 2)
    dy.draw(fr)
    # Wellen
    dy = Dyn(); r = np.random.default_rng(3)
    for _ in range(40):
        x = r.uniform(0, W); y = r.uniform(910, 1080); dy.line([(x, y), (x + r.uniform(20, 60), y)], (50, 62, 78), 2, 120)
    dy.draw(fr)
    # Landmauer (dick, ocker) und Seemauern (dünn)
    dy = Dyn()
    q = teil(LANDMAUER, mauer_k)
    if len(q) > 1:
        dy.line(q, (20, 16, 14), 16); dy.line(q, OCKER, 8)
        for k in range(0, 9):   # Türme
            pp = teil(LANDMAUER, min(mauer_k, k / 8))
            if len(pp) > 1 and k / 8 <= mauer_k: dy.circ(pp[-1], 9, OCKER)
    if seemauer > 0:
        for sm in (SEEMAUER_N, SEEMAUER_S): dy.line(sm, mix(LANDP, OCKER, .7), 4, int(255 * seemauer))
    dy.draw(fr)
    if verteidiger > 0:   # wenige Verteidiger, auf alle Mauern verteilt
        dy = Dyn()
        for k in range(10):
            pp = teil(LANDMAUER, (k + .5) / 10); dy.circ(pp[-1], 7, CREME, int(255 * verteidiger))
        for sm, n in ((SEEMAUER_N, 6), (SEEMAUER_S, 6)):
            for k in range(n):
                pp = teil(sm, (k + .5) / n); dy.circ(pp[-1], 7, CREME, int(255 * verteidiger * ease((verteidiger - .3) / .7) if verteidiger < 1 else 255))
        dy.draw(fr)
    if kette > 0:
        q = teil(KETTE, kette)
        if len(q) > 1:
            dy = Dyn(); n = int(14 * kette) + 1
            for k in range(n):
                pp = teil(KETTE, k / 14)[-1]; dy.circ(pp, 5, (190, 190, 196))
            dy.line(q, (150, 150, 160), 2); dy.draw(fr)
    if route > 0:
        q = teil(UEBERLAND, route)
        if len(q) > 1:
            dy = Dyn()
            # gestrichelt
            for k in range(0, 40, 2):
                a0, a1 = k / 40, (k + 1) / 40
                if a0 > route: break
                seg = teil(UEBERLAND, min(a1, route))
                s0 = teil(UEBERLAND, a0)[-1]
                dy.line([s0, seg[-1]], OCKER, 6)
            dy.draw(fr)
    # Schiffe als kleine Bootszeichen
    def boot(dy, x, y, s, a):
        dy.poly([(x - 16 * s, y), (x + 16 * s, y), (x + 10 * s, y + 7 * s), (x - 10 * s, y + 7 * s)], (16, 14, 16), a)
        dy.poly([(x, y - 2 * s), (x, y - 22 * s), (x + 12 * s, y - 4 * s)], (16, 14, 16), a)
    if fahrt > 0:
        dy = Dyn()
        for k in range(5):
            u = min(1, max(0, fahrt * 1.4 - k * .1))
            if u <= 0: continue
            x, y = teil(UEBERLAND, u)[-1]; boot(dy, x, y - 4, 1.0, 255)
        dy.draw(fr)
    if schiffe_horn > 0:
        dy = Dyn()
        for k, (x, y) in enumerate(((1000, 418), (950, 408), (1060, 432), (900, 402), (1110, 446), (850, 396))):
            boot(dy, x, y, .9, int(255 * fade(schiffe_horn, k * .1, 9, .2)))
        dy.draw(fr)
    if labels > 0:
        label(fr, 'CONSTANTINOPLE', 900, 640, labels, CREME, 34)
        label(fr, 'SEA OF MARMARA', 1180, 870, labels, (150, 170, 190), 26)
        label(fr, 'BOSPORUS', 1680, 520, labels, (150, 170, 190), 26)
        label(fr, 'GALATA', GALATA_XY[0], GALATA_XY[1] - 60, labels, CREME, 26)
        label(fr, 'GOLDEN HORN', 820, 336, labels * (.6 + .4 * horn_hl), OCKER if horn_hl > .3 else (150, 170, 190), 26)
        label(fr, 'ASIA', 1760, 830, labels * .8, (170, 160, 150), 24)
        if a_labels_land > 0: put(fr, sprite((('LAND WALLS', OCKER),), K.SANS, 26, 4), 640, labels * a_labels_land * mauer_k, cx=540 - 230, links=True)
    spr = sprite((('SIMPLIFIED PLAN', (150, 140, 124)),), K.SANS, 18, 4, shadow=False)
    put(fr, spr, 60, .8, cx=W - 110 - (spr.width - 80), links=True)
    return fr


def pfeil(fr, p0, p1, col=OCKER, a=1.0, w=8, gr=26):
    if a <= 0: return
    an = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    dy = Dyn(); dy.line([p0, (p1[0] - gr * .6 * math.cos(an), p1[1] - gr * .6 * math.sin(an))], col, w, int(255 * a))
    dy.poly([(p1[0] + gr * .2 * math.cos(an), p1[1] + gr * .2 * math.sin(an)), (p1[0] - gr * math.cos(an - .5), p1[1] - gr * math.sin(an - .5)),
             (p1[0] - gr * math.cos(an + .5), p1[1] - gr * math.sin(an + .5))], col, int(255 * a)); dy.draw(fr)


# ===================== Karten =====================
ORTE = {'CONSTANTINOPLE': (41.01, 28.98), 'ROME': (41.9, 12.5), 'EDIRNE': (41.68, 26.56), 'GENOA': (44.41, 8.93), 'HUNGARY': (47.2, 19.4)}
WEST_REICH = [[(36.0, -9.5), (43.5, -9.5), (43.6, -1.5), (48.5, -4.8), (51.0, 2.0), (51.5, 6.0), (48.0, 8.0), (47.5, 13.0), (46.5, 16.0), (45.0, 19.0),
               (40.0, 19.0), (37.0, 16.0), (35.0, 11.0), (35.0, 19.0), (30.0, 19.0), (29.5, -9.5)]]
OST_REICH = [[(45.0, 19.0), (44.8, 22.5), (44.2, 28.8), (42.5, 28.5), (41.3, 29.6), (41.6, 33.0), (41.2, 37.0), (41.0, 41.5), (39.0, 43.0), (37.0, 41.0),
              (36.0, 37.5), (33.0, 36.5), (31.0, 35.0), (30.0, 33.0), (25.0, 33.5), (24.0, 32.0), (30.5, 25.0), (32.0, 23.0), (30.0, 19.0), (35.0, 19.0),
              (40.0, 19.0)]]
OSMANEN_1451 = [[(44.2, 20.0), (44.6, 23.5), (43.6, 28.6), (41.9, 28.0), (41.4, 29.2), (41.6, 33.0), (41.2, 36.5), (40.6, 39.5), (39.2, 40.0),
                 (37.2, 38.5), (36.6, 35.6), (36.2, 32.0), (36.4, 29.0), (37.5, 27.0), (39.5, 26.2), (40.4, 25.0), (40.9, 23.0), (40.3, 21.4), (42.0, 19.6)]]
BYZ_1451 = [[(41.25, 28.55), (41.3, 29.1), (40.95, 29.1), (40.95, 28.5)]]
MOREA = [[(38.2, 21.6), (38.1, 23.2), (36.4, 23.1), (36.6, 21.6)]]
V_MEER = Ansicht(40.0, 18.0, 30)
V_OST = Ansicht(40.2, 28.0, 85)


def ort(name, a, seite='r', col=OCKER, puls=None, lab=None):
    return (name if lab is None else lab, ORTE[name], a, seite, col, puls)


def zeitleiste(fr, t, a, marken, x0=260, x1=1660, y=600, k=1.0, von=300, bis=1500):
    """marken: [(jahr, text, t_ein, farbe, oben)]."""
    if a <= 0: return
    X = lambda j: x0 + (j - von) / (bis - von) * (x1 - x0)
    dy = Dyn(); dy.line([(x0, y), (x0 + (x1 - x0) * k, y)], (120, 110, 96), 4, int(255 * a))
    for j in range(von - von % 50 + 50, bis + 1, 50):
        if X(j) <= x0 + (x1 - x0) * k: dy.line([(X(j), y - 8), (X(j), y + 8)], (120, 110, 96), 2, int(200 * a))
    dy.draw(fr)
    for jahr, text, te, col, oben in marken:
        al = a * fade(t, te, 1e9, .4)
        if al <= 0: continue
        dy = Dyn(); dy.circ((X(jahr), y), 12, col, int(255 * al)); dy.line([(X(jahr), y), (X(jahr), y + (-60 if oben else 60))], col, 3, int(255 * al)); dy.draw(fr)
        label(fr, str(jahr), X(jahr), y + (-140 if oben else 140), al, col, 40)
        label(fr, text, X(jahr), y + (-96 if oben else 96), al, CREME, 24)


# ===================== Szenen =====================
def s_hook(t, lt, D):
    """Satz 0-3: Nacht zum 29. Mai 1453; Konstantin XI. auf der Mauer; unter 8.000 Verteidiger; draußen über 50.000."""
    if t < T(3) - .25:
        L = _bg(L_mauer_nacht, 'mauer_nacht')
        cam = kamera(lt, T(3) - T(0) + .4, 1.12, 1.02, (40, 30), (-10, 0))
        fr = bild(L, cam)
        dy = Dyn()
        for k, u in enumerate((300, 640, 1180, 1520)):
            (x, y), z = cam.scr(.6, u, 640); fackel(fr, dy, x, y, t, 1.2 * z, k)
        (x, y), z = cam.scr(.6, 900, 650); mensch(dy, x, y, 2.4 * z, 'steh', 0, 1, (10, 10, 12), kleid='krone', rim=KANTE)
        for k, u in enumerate((760, 1060)):
            (x2, y2), z2 = cam.scr(.6, u, 652); mensch(dy, x2, y2, 2.0 * z2, 'steh', 0, -1 if k else 1, (12, 12, 14), kleid='helm'); speer(dy, x2, y2, 2.0 * z2, (12, 12, 14))
        dy.draw(fr)
        NEBEL.draw(fr, t, .5, flick=False)
        etikett(fr, t, T(0) - .1, E(0) + .4, 'CONSTANTINOPLE', 'NIGHT OF 28 MAY 1453')
        headline(fr, t, T(1) + .3, E(1) + .2, 'CONSTANTINE XI', size=92, cy=170, sp=10)
        unterzeile(fr, t, T(1) + .7, E(1) + .2, 'THE LAST ROMAN EMPEROR', cy=255, col=OCKER)
        headline(fr, t, T(2) - .1, 1e9, (('FEWER THAN ', CREME), ('8,000', OCKER)), size=92, cy=170, sp=8)
        unterzeile(fr, t, T(2) + .3, 1e9, 'DEFENDERS', cy=255, col=CREME)
        return fr
    L = _bg(L_lager, 'lager')
    cam = kamera(t - T(3) + .25, E(3) - T(3) + 1, 1.0, 1.06, (0, 0), (30, -10))
    fr = bild(L, cam)
    dy = Dyn(); r = np.random.default_rng(7)
    for k in range(40):
        u = r.uniform(-60, W + 60); v = r.uniform(730, 830)
        (x, y), z = cam.scr(.6, u, v); feuerstelle(fr, dy, x, y, .5 + (v - 700) / 200, t, k, fade(t, T(3) + k * .03, 1e9))
    dy.draw(fr)
    zaehler(fr, t, T(3) - .1, 1e9, 50000, 0, 1.6, '{:,.0f}', size=100, cy=170, prefix='MORE THAN ', col=CREME)
    unterzeile(fr, t, T(3) + .5, 1e9, 'SOLDIERS OUTSIDE THE WALLS', cy=255, col=OCKER)
    return fr


def s_frage(t, lt, D):
    """Satz 4-7: 1000 Jahre kein Durchbruch; am Morgen ist alles verloren; Hauptfrage: wie in 53 Tagen? Warum waren die Mauern so stark?"""
    L = _bg(L_mauer_nacht, 'mauer_nacht')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = bild(L, cam)
    dy = Dyn()
    for k, u in enumerate((300, 640, 1180, 1520)):
        (x, y), z = cam.scr(.6, u, 640); fackel(fr, dy, x, y, t, 1.2 * z, k, a=1 - .7 * fade(t, T(5) + .8, 1e9))
    dy.draw(fr)
    headline(fr, t, T(4) - .1, E(4) + .3, (('1,000 YEARS', OCKER),), size=100, cy=170, sp=10)
    unterzeile(fr, t, T(4) + .4, E(4) + .3, 'NO ARMY BROKE THROUGH THESE WALLS', cy=255, col=CREME)
    headline(fr, t, T(5) - .1, E(5) + .2, (('BY MORNING: ', CREME), ('GONE', OCKER)), size=96, cy=170, sp=10)
    unterzeile(fr, t, T(5) + .6, E(5) + .2, 'THE EMPEROR  ·  THE EMPIRE', cy=255, col=CREME)
    dunkel_ueber(fr, ease((t - T(6) + .2) / .8), 175)
    headline(fr, t, T(6) - .1, 1e9 if t < T(7) - .2 else E(6) + .3, (('HOW DID IT FALL IN ', CREME), ('53 DAYS', OCKER), ('?', CREME)), size=76, cy=470, sp=6)
    headline(fr, t, T(7) - .1, 1e9, (('WHY WERE THESE WALLS ', CREME), ('SO HARD TO BEAT', OCKER), ('?', CREME)), size=64, cy=470, sp=5)
    return fr


def s_gruendung(t, lt, D):
    """Satz 8-10: Kapitel 1. Gründung 330 durch Konstantin den Großen; Westreich fällt, Ostreich lebt weiter; 'Byzanz', aber sie nannten sich Römer."""
    v = ansicht_zw(V_MEER, Ansicht(40.5, 24.0, 40), ease3((t - T(9)) / 3))
    a9 = fade(t, T(9) - .2, 1e9)
    west = (WEST_REICH, (120, 110, 104), a9 * .8, None, .3)
    ost = (OST_REICH, BYZ, a9, None, .4)
    pk = [ort('CONSTANTINOPLE', fade(t, T(8) + .3, 1e9), 'r', OCKER, t), ort('ROME', a9, 'l', CREME, None)]
    tx = [('WEST: FELL IN 476', (46.5, 2.0), a9, CREME, 24), ('EAST: LIVED ON', (39.0, 33.0), a9, OCKER, 24)]
    fr = M.karte(v, [west, ost] if a9 > 0 else [], (), pk, texte=tx)
    kopfband(fr)
    kapitelkarte(fr, t, T(8) - .9, T(8) + 1.3, 1, 'THE WALLS')
    headline(fr, t, T(8) + 1.4, E(8) + .3, 'FOUNDED IN 330', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(8) + 1.7, E(8) + .3, 'BY THE ROMAN EMPEROR CONSTANTINE THE GREAT', cy=255, col=CREME)
    headline(fr, t, T(9) - .1, E(9) + .3, 'THE EASTERN ROMAN EMPIRE', size=80, cy=170, sp=8)
    headline(fr, t, T(10) - .1, 1e9, (('"BYZANTINE"', OCKER),), size=96, cy=170, sp=10)
    unterzeile(fr, t, T(10) + .6, 1e9, 'BUT ITS PEOPLE CALLED THEMSELVES ROMANS', cy=255, col=CREME)
    return fr


def s_lage(t, lt, D):
    """Satz 11-12: Dreieck mit Wasser an 2 Seiten; auf der Landseite die Theodosianische Mauer, um 413."""
    hl = fade(t, T(11) + .2, 1e9)
    mk = ease((t - T(12) - .4) / 2.2) if t > T(12) else 0
    wh = fade(t, T(11) + .6, T(12) - .1)
    fr = plan(t=t, stadt_hl=hl, mauer_k=mk, horn_hl=wh, meer_hl=wh, labels=fade(t, T(11) - .3, 1e9), a_labels_land=1.0)
    kopfband(fr)
    headline(fr, t, T(11) - .1, E(11) + .3, (('WATER ON ', CREME), ('2 SIDES', OCKER)), size=92, cy=170, sp=10)
    headline(fr, t, T(12) - .1, 1e9, 'THE THEODOSIAN WALLS', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(12) + .5, 1e9, 'ON THE LAND SIDE  ·  FINISHED AROUND 413', cy=255, col=CREME)
    return fr


def s_querschnitt(t, lt, D):
    """Satz 13: Graben, Vormauer, Hauptmauer ca. 12 m mit fast 100 Türmen (Querschnitt, vereinfacht)."""
    fr = _dunkel((26, 22, 18))
    dy = Dyn()
    base = 820
    dy.poly([(160, base), (1760, base), (1760, 900), (160, 900)], (40, 36, 34))   # Boden
    k1, k2, k3 = [fade(t, T(13) + d, 1e9, .5) for d in (.0, .9, 1.9)]
    if t >= T(13) + 1.9: k3 = 1
    # Angreiferseite links, Stadt rechts
    dy.poly([(360, base), (400, base + 60), (620, base + 60), (660, base)], (24, 30, 40), int(255 * k1))   # Graben mit Wasser
    dy.poly([(660, base), (660, base - 40), (700, base - 40), (700, base)], STEIN, int(255 * k1))          # Brustwehr
    dy.poly([(820, base), (820, base - 170), (900, base - 170), (900, base)], STEIN, int(255 * k2))        # Vormauer
    for x in range(820, 900, 26): dy.poly([(x, base - 170), (x, base - 192), (x + 14, base - 192), (x + 14, base - 170)], STEIN, int(255 * k2))
    dy.poly([(1100, base), (1100, base - 360), (1230, base - 360), (1230, base)], mix(STEIN, (90, 80, 70), .3), int(255 * k3))   # Hauptmauer
    for x in range(1100, 1230, 34): dy.poly([(x, base - 360), (x, base - 388), (x + 18, base - 388), (x + 18, base - 360)], mix(STEIN, (90, 80, 70), .3), int(255 * k3))
    dy.poly([(1300, base), (1300, base - 430), (1430, base - 430), (1430, base)], mix(STEIN, (90, 80, 70), .15), int(200 * k3))     # Turm dahinter
    mensch(dy, 1160, base - 388, 1.0, 'steh', 0, -1, CREME, int(220 * k3), kleid='helm')   # Maßstab
    if k3 > 0:
        dy.line([(1270, base), (1270, base - 360)], OCKER, 3, int(255 * k3))
        for yy in (base, base - 360): dy.line([(1258, yy), (1282, yy)], OCKER, 3, int(255 * k3))
    dy.draw(fr)
    label(fr, 'DITCH', 510, base + 110, k1, OCKER, 30)
    label(fr, 'OUTER WALL', 860, base + 110, k2, OCKER, 30)
    label(fr, 'INNER WALL', 1165, base + 110, k3, OCKER, 30)
    label(fr, '~12 M', 1350, base - 180, k3, CREME, 34)
    label(fr, 'SIMPLIFIED  ·  NOT TO SCALE', 1500, 330, .8, (150, 140, 124), 20)
    headline(fr, t, T(13) - .1, E(13) + .3 if E(13) - T(13) > 4 else 1e9, (('3 LINES OF DEFENCE', CREME),), size=84, cy=170, sp=8)
    unterzeile(fr, t, T(13) + 1.9, 1e9, 'ALMOST 100 TOWERS ON THE INNER WALL', cy=255, col=OCKER)
    return fr


def s_feinde(t, lt, D):
    """Satz 14: Perser, Awaren, Araber, Bulgaren versuchen es, alle scheitern (Zeitleiste)."""
    fr = _dunkel((24, 20, 18))
    mk = [(626, 'PERSIANS, AVARS', T(14) + .1, CREME, True), (674, 'ARABS', wort('Arabs', 14) - .2, CREME, False),
          (717, 'ARABS', wort('Arabs', 14) + .2, CREME, True), (813, 'BULGARIANS', wort('Bulgarians', 14) - .2, CREME, False)]
    zeitleiste(fr, t, 1, mk, k=ease((t - T(14) + .3) / 1.2), von=580, bis=860, x0=300, x1=1620, y=620)
    stempel(fr, t, wort('failed', 14) - .1, 1e9, 'ALL FAILED', cx=960, cy=880, size=56)
    headline(fr, t, T(14) - .1, 1e9, 'SIEGE AFTER SIEGE', size=96, cy=170, sp=10)
    label(fr, 'SELECTED SIEGES', 1640, 330, .8, (150, 140, 124), 22)
    return fr


def s_1204(t, lt, D):
    """Satz 15-19: Ein vergessenes Detail: 1204 fiel die Stadt doch, an Kreuzritter; nicht über Land, sondern vom Wasser am Goldenen Horn. Merken!"""
    if t < T(17) - .2:
        L = _bg(L_hafen, 'hafen')
        cam = kamera(lt, T(17) - T(15) + .3, 1.0, 1.06, (0, 0), (40, 0))
        fr = bild(L, cam)
        a = fade(t, T(16) - .2, 1e9)
        dy = Dyn()
        for k in range(4):
            (x, y), z = cam.scr(.8, 300 + k * 260 + 30 * (t - T(15)), 820 + (k % 2) * 16)
            kogge(dy, x, y, .9 * z, t + k, 1, (14, 12, 14), int(255 * a), segel=(80, 60, 50))
        dy.draw(fr)
        headline(fr, t, T(15) - .1, E(15) + .3, (('A DETAIL MOST PEOPLE ', CREME), ('FORGET', OCKER)), size=76, cy=170, sp=6)
        headline(fr, t, T(16) - .1, 1e9, '1204', size=110, cy=170, sp=14, col=OCKER)
        unterzeile(fr, t, T(16) + .3, 1e9, 'THE CITY FALLS TO KNIGHTS OF THE FOURTH CRUSADE', cy=255, col=CREME)
        return fr
    hh = fade(t, T(18) - .2, 1e9)
    fr = plan(t=t, horn_hl=hh, labels=1, seemauer=hh)
    kopfband(fr)
    a17 = fade(t, T(17) - .2, E(17) + .2)
    if a17 > 0:
        stempel(fr, t, T(17) + .2, E(17) + .2, 'NOT HERE', cx=330, cy=470, size=52)
    pfeil(fr, (1000, 300), (900, 400), OCKER, hh * ease((t - T(18)) / .6))
    headline(fr, t, T(17) - .1, E(17) + .3, 'NOT OVER THE LAND WALLS', size=80, cy=170, sp=8)
    headline(fr, t, T(18) - .1, E(18) + .3, 'FROM THE WATER', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(18) + .5, E(18) + .3, 'AT THE HARBOUR: THE GOLDEN HORN', cy=255, col=OCKER)
    headline(fr, t, T(19) - .1, 1e9, (('REMEMBER ', CREME), ('THIS HARBOUR', OCKER)), size=90, cy=170, sp=8)
    return fr


def s_osmanen(t, lt, D):
    """Satz 20-21: 1453 ist das Reich kaum mehr als die Stadt; ringsum wächst das Osmanische Reich."""
    v = ansicht_zw(Ansicht(40.5, 24.0, 40), V_OST, ease3((t - T(20)) / 3))
    a20 = fade(t, T(20) - .2, 1e9); a21 = fade(t, T(21) - .1, 1e9)
    g = [(BYZ_1451, BYZ, a20, None, .6), (MOREA, BYZ, a20 * .7, None, .3)]
    if a21 > 0: g = [(OSMANEN_1451, OSMANEN, a21 * ease((t - T(21)) / 1.6), None, .5)] + g
    pk = [ort('CONSTANTINOPLE', 1, 'u', OCKER, t), ort('EDIRNE', a21, 'o', CREME, None, 'EDIRNE')]
    tx = [('OTTOMAN EMPIRE', (39.0, 33.0), a21, (240, 180, 160), 30)]
    fr = M.karte(v, g, (), pk, texte=tx)
    kopfband(fr)
    headline(fr, t, T(20) - .1, E(20) + .3, 'BY 1453', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(20) + .4, E(20) + .3, 'THE EMPIRE: LITTLE MORE THAN THE CITY', cy=255, col=CREME)
    headline(fr, t, T(21) - .1, 1e9, 'A NEW POWER', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(21) + .5, 1e9, 'THE OTTOMAN EMPIRE', cy=255, col=OCKER)
    label(fr, 'BORDERS AROUND 1451, ROUGHLY', 1640, 900, a21 * .8, (150, 140, 124), 20)
    return fr


def s_mehmed(t, lt, D):
    """Satz 22-25: Kapitel 2. 1451 neuer Sultan: Mehmed II., nicht einmal 20. Viele hielten ihn für zu jung. Sie irrten."""
    fr = _dunkel((36, 22, 16))
    glow(fr, 960, 620, 360, 300, (240, 150, 70), .35, blur=90)
    dy = Dyn()
    mensch(dy, 960, 900, 5.0, 'steh', 0, 1, SIL, kleid='turban', rim=KANTE)
    dy.draw(fr)
    kapitelkarte(fr, t, T(22) - .9, T(22) + 1.3, 2, 'THE SULTAN')
    headline(fr, t, T(22) + 1.4, E(22) + .3, '1451', size=110, cy=170, sp=14)
    unterzeile(fr, t, T(22) + 1.6, E(22) + .3, 'A NEW SULTAN', cy=255, col=CREME)
    headline(fr, t, T(23) - .1, E(23) + .3, 'MEHMED II', size=110, cy=170, sp=14, col=OCKER)
    unterzeile(fr, t, wort('20', 23) - .4, E(23) + .3, 'NOT EVEN 20 YEARS OLD', cy=255, col=CREME)
    headline(fr, t, T(24) - .1, E(24) + .2, (('TOO YOUNG', CREME), ('?', OCKER)), size=110, cy=170, sp=12)
    stempel(fr, t, T(25) - .05, 1e9, 'WRONG', cx=960, cy=210, size=90)
    return fr


def s_festung(t, lt, D):
    """Satz 26-29: 1452 Festung am Bosporus in weniger als 5 Monaten; Kanonen stoppen Getreideschiffe; aber eine Festung bricht keine Mauer."""
    L = _bg(L_bosporus, 'bosporus')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-40, 0))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(.75, 300, 700)
    F = lambda u, v: (x + u * z, y + v * z)
    col = (16, 14, 16)
    dy.poly([F(-260, 60), F(-260, -40), F(260, -40), F(260, 60)], col)
    for u, h, w in ((-200, 200, 90), (40, 260, 110), (220, 180, 80)):
        dy.poly([F(u - w / 2, -40), F(u - w / 2, -h), F(u + w / 2, -h), F(u + w / 2, -40)], col)
        dy.poly([F(u - w / 2 - 6, -h), F(u, -h - w * .9), F(u + w / 2 + 6, -h)], col)
    a27 = fade(t, T(27) - .2, 1e9)
    if a27 > 0:
        k = ease((t - T(27)) / 2.0)
        (sx, sy), sz = cam.scr(.8, 1500 - 200 * k, 800); kogge(dy, sx, sy, 1.3 * sz, t, -1, SIL, int(255 * a27))
    dy.draw(fr)
    if a27 > 0 and t > T(27) + .6:
        kk = ((t - T(27) - .6) % 2.2) / 2.2
        glow(fr, x + 260 * z, y - 60 * z, 40, 40, (255, 190, 110), (1 - kk) * .9 * a27, blur=10)
        RAUCH.draw(fr, t, .4 * a27)
    headline(fr, t, T(26) - .1, E(26) + .3, '1452: A FORTRESS', size=92, cy=170, sp=10)
    unterzeile(fr, t, wort('Bosporus', 26) - .3, E(26) + .3, 'ON THE BOSPORUS  ·  BUILT IN LESS THAN 5 MONTHS', cy=255, col=CREME)
    headline(fr, t, T(27) - .1, E(27) + .3, 'NO MORE GRAIN SHIPS', size=92, cy=170, sp=10)
    unterzeile(fr, t, T(27) + .5, E(27) + .3, 'FROM THE BLACK SEA', cy=255, col=CREME)
    dunkel_ueber(fr, fade(t, T(28) - .2, 1e9), 140)
    headline(fr, t, T(28) - .1, E(28) + .3, (('BUT IT CANNOT ', CREME), ('BREAK A WALL', OCKER)), size=84, cy=170, sp=8)
    headline(fr, t, T(29) - .1, 1e9, (('SOMETHING ', CREME), ('NEW', OCKER)), size=110, cy=170, sp=12)
    label(fr, 'RUMELI HISARI', x + 40 * z, y + 110 * z, fade(t, T(26) + .6, E(27)), OCKER, 28)
    return fr


def s_orban(t, lt, D):
    """Satz 30-32: Orban, Kanonengießer, wohl aus Ungarn; bot sich zuerst dem Kaiser an, der nicht genug zahlen konnte; ging zum Sultan."""
    L = _bg(L_giesserei, 'giesserei')
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (20, -10))
    fr = bild(L, cam)
    glow(fr, 1240, 760, 320, 160, (250, 140, 50), .75, blur=60)
    dy = Dyn()
    dy.poly([(1100, 860), (1380, 860), (1340, 760), (1140, 760)], (30, 22, 18))   # Ofen
    dy.poly([(1170, 770), (1310, 770), (1290, 740), (1190, 740)], (250, 150, 60))
    dy.draw(fr)
    glow(fr, 900, 700, 160, 220, (240, 150, 70), .35, blur=50)
    dy = Dyn(); mensch(dy, 900, 880, 3.6, 'steh', 0, 1, SIL, int(255 * (1 - fade(t, T(31) - .4, 1e9, .3))), kleid='kittel', rim=KANTE); dy.draw(fr)
    FUNKEN.draw(fr, t, .8)
    if t >= T(31) - .2:
        dunkel_ueber(fr, fade(t, T(31) - .2, 1e9), 235)
        dy = Dyn()
        a = fade(t, T(31) - .1, 1e9)
        mensch(dy, 620, 820, 3.0, 'steh', 0, 1, mix(CREME, (0, 0, 0), .2), int(255 * a), kleid='krone')
        for i in range(2): muenze(dy, 760, 800 - i * 22, 30, int(255 * a))
        if t >= T(32) - .2:
            b = fade(t, T(32) - .2, 1e9)
            mensch(dy, 1300, 820, 3.0, 'steh', 0, -1, mix(CREME, (0, 0, 0), .2), int(255 * b), kleid='turban')
            for i in range(7): muenze(dy, 1140 + (i % 2) * 40, 800 - (i // 2) * 22, 30, int(255 * b))
            pfeil(fr, (840, 520), (1080, 520), OCKER, b * ease((t - T(32)) / .6))
        dy.draw(fr)
        label(fr, 'THE EMPEROR', 640, 870, a, CREME, 28)
        label(fr, 'NOT ENOUGH', 640, 910, a, OCKER, 24) if t < T(32) - .2 else None
        if t >= T(32) - .2: label(fr, 'THE SULTAN', 1280, 870, fade(t, T(32) - .2, 1e9), CREME, 28)
    headline(fr, t, T(30) - .1, E(30) + .3, 'ORBAN', size=110, cy=170, sp=14, col=OCKER)
    unterzeile(fr, t, T(30) + .5, E(30) + .3, 'A CANNON MAKER  ·  PROBABLY FROM HUNGARY', cy=255, col=CREME)
    headline(fr, t, T(31) - .1, E(31) + .3, 'FIRST OFFERED TO THE EMPEROR', size=76, cy=170, sp=6)
    headline(fr, t, T(32) - .1, 1e9, 'SO HE WENT TO THE SULTAN', size=80, cy=170, sp=8)
    return fr


def s_kanone(t, lt, D):
    """Satz 33-35: Riesige Bronzekanone ca. 8 m; Steinkugeln von mehreren hundert Kilo; ca. 60 Ochsen ziehen sie."""
    L = _bg(L_ebene, 'ebene')
    if t < T(35) - .2:
        cam = kamera(lt, T(35) - T(33), 1.0, 1.05, (0, 0), (-20, 0))
        fr = bild(L, cam)
        dy = Dyn()
        kanone(dy, 900, 880, 1.6, laenge=560)
        a34 = fade(t, T(34) - .1, 1e9)
        if a34 > 0: kugel(dy, 1560, 840, 52, int(255 * a34))
        a = fade(t, T(33) + .6, 1e9)
        dy.line([(900 - 448, 640), (900 + 448, 640)], OCKER, 3, int(255 * a))
        for xx in (900 - 448, 900 + 448): dy.line([(xx, 626), (xx, 654)], OCKER, 3, int(255 * a))
        if a34 > 0: mensch(dy, 1690, 900, 1.6, 'steh', 0, -1, SIL, int(255 * a34), kleid='kittel')
        dy.draw(fr)
        label(fr, 'ABOUT 8 M', 900, 596, a, CREME, 34)
        if a34 > 0: label(fr, 'STONE BALL', 1560, 760, a34, CREME, 26)
        headline(fr, t, T(33) - .1, E(33) + .3, 'A GIANT BRONZE CANNON', size=84, cy=170, sp=8)
        headline(fr, t, T(34) - .1, 1e9, 'SEVERAL HUNDRED KILOGRAMS', size=76, cy=170, sp=6)
        unterzeile(fr, t, T(34) + .5, 1e9, 'EACH STONE BALL  ·  ESTIMATES VARY', cy=255, col=CREME)
        return fr
    cam = kamera(t - T(35) + .2, E(35) - T(35) + 1.5, 1.0, 1.05, (0, 0), (40, 0))
    fr = bild(L, cam)
    dy = Dyn()
    off = 40 * (t - T(35))
    for k in range(6):
        for j in range(2):
            (x, y), z = cam.scr(.9, 1000 + k * 150 + off + j * 40, 870 + j * 24)
            ochse(dy, x, y, 1.25 * z, t * 3 + k + j, 1, SIL if j else (20, 18, 20))
    (x, y), z = cam.scr(.9, 520 + off, 900); kanone(dy, x, y, .95 * z, laenge=560)
    dy.line([cam.scr(.9, 790 + off, 830)[0], cam.scr(.9, 960 + off, 800)[0]], (90, 70, 50), 3)
    dy.draw(fr)
    STAUB.draw(fr, t, .7, flick=False)
    zaehler(fr, t, T(35) - .1, 1e9, 60, 0, 1.2, '{:,.0f}', size=100, cy=170, prefix='ABOUT ', suffix=' OXEN')
    unterzeile(fr, t, T(35) + .5, 1e9, 'TO PULL IT TOWARDS THE CITY', cy=255, col=CREME)
    return fr


def s_belagerung(t, lt, D):
    """Satz 36-38: Kapitel 3. 6. April 1453, die Belagerung beginnt. Können alte Mauern gegen neue Kanonen bestehen?"""
    L = _bg(L_mauer_tag, 'mauer_tag')
    cam = kamera(lt, D, 1.08, 1.0, (0, 20), (0, 0))
    fr = bild(L, cam)
    dy = Dyn(); r = np.random.default_rng(2)
    for k in range(18):
        (x, y), z = cam.scr(1.0, 100 + k * 105 + r.uniform(-20, 20), 880 + r.uniform(0, 30)); zelt(dy, x, y, .8 * z, (24, 20, 20))
    for k, u in enumerate((420, 960, 1500)):
        (x, y), z = cam.scr(1.0, u, 915); fahne(dy, x, y, 1.2 * z, t + k, OSMANEN, (16, 14, 16))
    dy.draw(fr)
    kapitelkarte(fr, t, T(36) - .9, T(36) + .8, 3, 'THE CANNONS')
    headline(fr, t, T(36) + .9, E(36) + .4, '6 APRIL 1453', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(36) + 1.1, E(36) + .4, 'THE SIEGE BEGINS', cy=255, col=OCKER)
    headline(fr, t, T(37) - .1, 1e9, (('OLD WALLS  ', CREME), ('VS  ', OCKER), ('NEW CANNONS', CREME)), size=84, cy=170, sp=8)
    unterzeile(fr, t, T(38) - .1, 1e9, 'WHO WINS?', cy=255, col=OCKER, size=40)
    return fr


def s_beschuss(t, lt, D):
    """Satz 39-41: Tag für Tag Beschuss, Stein bricht, Türme fallen. Es sieht aus, als entschieden die Kanonen alles."""
    L = _bg(L_mauer_tag, 'mauer_tag')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (30, 0))
    fr = bild(L, cam)
    per = 1.8; ph = (t % per) / per
    # Einschlag an der Mauer
    hx, hy = cam.scr(.6, 1000, 700)[0]
    glow(fr, hx, hy, 120, 90, (255, 200, 120), max(0, 1 - ph * 3) * .9, blur=30)
    dy = Dyn()
    k40 = ease((t - T(40)) / 2.0) if t > T(40) else 0
    if k40 > 0:   # Lücke in der Mauer und fallender Turm
        (x, y), z = cam.scr(.6, 1000, 800)
        dy.poly([(x - 220 * z, y + 10 * z), (x - 120 * z, y - 60 * z * k40), (x, y - 100 * z * k40), (x + 130 * z, y - 50 * z * k40), (x + 230 * z, y + 10 * z)], (70, 60, 54), int(255 * k40))
        rr = np.random.default_rng(8)
        for i in range(16):
            rx = x + rr.uniform(-190, 190) * z; ry = y - rr.uniform(0, 80) * k40 * z; sz = rr.uniform(10, 24) * z
            dy.poly([(rx - sz, ry), (rx - sz * .4, ry - sz), (rx + sz, ry - sz * .6), (rx + sz * .8, ry + sz * .3)], mix((90, 80, 72), KANTE, rr.uniform(0, .25)), int(255 * k40))
    dy.draw(fr)
    RAUCH.draw(fr, t, .9)
    STAUB.draw(fr, t, .8, flick=False)
    headline(fr, t, T(39) - .1, E(39) + .3, 'DAY AFTER DAY', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(39) + .4, E(39) + .3, 'THE GUNS FIRE AT THE LAND WALLS', cy=255, col=CREME)
    headline(fr, t, T(40) - .1, E(40) + .3, (('STONE CRACKS  ·  ', CREME), ('TOWERS FALL', OCKER)), size=80, cy=170, sp=8)
    headline(fr, t, T(41) - .1, 1e9, (('THE CANNONS WILL DECIDE', CREME), ('?', OCKER)), size=80, cy=170, sp=8)
    return fr


def s_reparatur(t, lt, D):
    """Satz 42-45: Die Riesenkanone braucht ca. 3 Stunden zum Nachladen; nachts flicken die Verteidiger mit Erde, Holz, Fässern; Giustiniani aus Genua mit 700 Mann; Angriffe abgewehrt."""
    if t < T(43) - .2:
        fr = _dunkel((26, 22, 18))
        dy = Dyn()
        cx, cy, r = 960, 600, 200
        k = ease((t - T(42) - .2) / 2.4)
        dy.circ((cx, cy), r + 10, (60, 52, 44)); dy.circ((cx, cy), r, (34, 30, 30))
        for i in range(12):
            an = i / 12 * 2 * math.pi - math.pi / 2
            dy.line([(cx + (r - 30) * math.cos(an), cy + (r - 30) * math.sin(an)), (cx + (r - 10) * math.cos(an), cy + (r - 10) * math.sin(an))], CREME, 5)
        pts = [(cx, cy)] + [(cx + (r - 6) * math.cos(-math.pi / 2 + q), cy + (r - 6) * math.sin(-math.pi / 2 + q)) for q in np.linspace(0, k * math.pi / 2, 20)]
        if k > .02: dy.poly(pts, mix((34, 30, 30), OCKER, .55))
        an = -math.pi / 2 + k * math.pi / 2
        dy.line([(cx, cy), (cx + (r - 40) * math.cos(an), cy + (r - 40) * math.sin(an))], OCKER, 8)
        dy.circ((cx, cy), 12, OCKER)
        dy.draw(fr)
        headline(fr, t, T(42) - .1, 1e9, (('ABOUT ', CREME), ('3 HOURS', OCKER)), size=100, cy=170, sp=12)
        unterzeile(fr, t, T(42) + .4, 1e9, 'TO RELOAD THE GIANT CANNON', cy=255, col=CREME)
        return fr
    L = _bg(L_mauer_nacht, 'mauer_nacht')
    cam = kamera(t - T(43) + .2, E(45) - T(43) + 1, 1.0, 1.07, (-60, 0), (40, -10))
    fr = bild(L, cam)
    dy = Dyn()
    for k, u in enumerate((420, 860, 1300)):
        (x, y), z = cam.scr(.6, u, 640); fackel(fr, dy, x, y, t, 1.2 * z, k)
    # Lücke wird geschlossen: Erdwall wächst
    kk = ease((t - T(43)) / 3)
    (x, y), z = cam.scr(.9, 960, 900)
    dy.poly([(x - 260 * z, y), (x - 200 * z, y - 120 * z * (.4 + .6 * kk)), (x + 200 * z, y - 120 * z * (.4 + .6 * kk)), (x + 260 * z, y)], (60, 46, 34))
    for i in range(5):
        bx = x - 160 * z + i * 80 * z
        dy.poly([(bx - 22 * z, y - 120 * z * (.4 + .6 * kk)), (bx - 22 * z, y - 120 * z * (.4 + .6 * kk) - 46 * z), (bx + 22 * z, y - 120 * z * (.4 + .6 * kk) - 46 * z), (bx + 22 * z, y - 120 * z * (.4 + .6 * kk))], (70, 50, 34))
    for i in range(4):
        u = (500 + i * 280 + 60 * (t - T(43))) % 1600 + 160
        (fx, fy), fz = cam.scr(.9, u, 920); mensch(dy, fx, fy, 1.6 * fz, 'trag', t * 4 + i, 1 if i % 2 else -1, SIL)
    dy.draw(fr)
    if t >= T(44) - .2:
        glow(fr, 1500, 760, 200, 200, (240, 150, 70), .3 * fade(t, T(44) - .2, 1e9), blur=60)
        dy = Dyn(); mensch(dy, 1500, 910, 2.8, 'steh', 0, -1, SIL, int(255 * fade(t, T(44) - .2, 1e9)), kleid='helm', rim=KANTE); dy.draw(fr)
    headline(fr, t, T(43) - .1, E(43) + .3, 'EVERY NIGHT', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(43) + .4, E(43) + .3, 'THE GAPS ARE FILLED: EARTH  ·  WOOD  ·  BARRELS', cy=255, col=CREME)
    headline(fr, t, T(44) - .1, E(44) + .3, 'GIOVANNI GIUSTINIANI', size=84, cy=170, sp=8, col=OCKER)
    unterzeile(fr, t, T(44) + .5, E(44) + .3, 'A SOLDIER FROM GENOA  ·  700 MEN', cy=255, col=CREME)
    headline(fr, t, T(45) - .1, 1e9, 'PUSHED BACK', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(45) + .4, 1e9, 'AGAIN AND AGAIN', cy=255, col=OCKER)
    return fr


def s_zwischen(t, lt, D):
    """Satz 46: Die Kanonen beschädigen die Mauern, aber öffnen sie nicht."""
    fr = _dunkel((28, 22, 18))
    dy = Dyn()
    mauer(dy, 300, 1620, 860, 260, (40, 36, 36), tuerme=(520, 960, 1400), turm_h=120)
    dy.line([(940, 600), (960, 680), (930, 760), (950, 860)], (14, 12, 14), 5)
    dy.line([(1380, 620), (1400, 700), (1370, 780)], (14, 12, 14), 4)
    dy.draw(fr)
    headline(fr, t, T(46) - .1, 1e9, (('HURT', CREME), ('  ·  ', OCKER), ('BUT NOT OPEN', CREME)), size=96, cy=170, sp=10)
    return fr


def s_horn(t, lt, D):
    """Satz 47-50: Mehmed schaut aufs Wasser. Kapitel 4: das Goldene Horn, eine eiserne Kette sperrt die Einfahrt, kein Schiff kommt vorbei."""
    hh = fade(t, T(48) - .3, 1e9)
    kk = ease((t - T(49) - .3) / 2.0) if t > T(49) else 0
    fr = plan(t=t, horn_hl=hh, kette=kk, labels=1 - fade(t, T(48) - 1.0, T(49) + .2, .4, .4), seemauer=.6)
    kopfband(fr)
    if t < T(48):
        dunkel_ueber(fr, 1, 90)
    a50 = fade(t, T(50) - .2, 1e9)
    if a50 > 0:
        stempel(fr, t, T(50) + .2, 1e9, 'BLOCKED', cx=1500, cy=760, size=48)
    headline(fr, t, T(47) - .1, E(47) + .3, 'ANOTHER WAY IN?', size=96, cy=170, sp=10)
    kapitelkarte(fr, t, T(48) - .9, T(49) - .1, 4, 'THE HARBOUR')
    headline(fr, t, T(49) - .1, E(49) + .3, 'A HUGE IRON CHAIN', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(49) + .5, E(49) + .3, 'ACROSS THE ENTRANCE OF THE HARBOUR', cy=255, col=CREME)
    headline(fr, t, T(50) - .1, 1e9, 'NO OTTOMAN SHIP COULD PASS', size=80, cy=170, sp=8)
    return fr


def s_seeschlacht(t, lt, D):
    """Satz 51-52: 20. April: 4 christliche Schiffe kämpfen sich durch die osmanische Flotte. Peinliche Niederlage für den Sultan."""
    L = _bg(L_hafen, 'hafen')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (40, 0))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(4):
        (x, y), z = cam.scr(.9, 400 + k * 200 + 70 * lt, 830 + (k % 2) * 30)
        kogge(dy, x, y, 1.3 * z, t + k, 1, SIL, segel=(90, 80, 66))
    r = np.random.default_rng(5)
    for k in range(6):
        (x, y), z = cam.scr(.8, 150 + k * 300 + r.uniform(-40, 40), r.uniform(890, 920))
        galeere(dy, x, y, .75 * z, t + k, -1 if k % 2 else 1, (20, 18, 20), segel=(40, 34, 32))
    dy.draw(fr)
    RAUCH.draw(fr, t, .5)
    headline(fr, t, T(51) - .1, E(51) + .3, '20 APRIL 1453', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(51) + .5, E(51) + .3, '4 CHRISTIAN SHIPS BREAK THROUGH THE OTTOMAN FLEET', cy=255, col=CREME)
    headline(fr, t, T(52) - .1, 1e9, 'A PAINFUL DEFEAT', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(52) + .5, 1e9, 'IN FRONT OF BOTH ARMIES', cy=255, col=OCKER)
    return fr


def s_ueberland(t, lt, D):
    """Satz 53-55: Zwei Tage später: geschmierte Baumstämme über den Hügel hinter Galata; Männer und Ochsen ziehen ca. 70 Schiffe über Land, über 1,5 km."""
    if t < T(55) - .2:
        fr = plan(t=t, route=ease((t - T(54) + .2) / 2.4) if t > T(54) - .2 else 0, horn_hl=.5, kette=1, labels=1)
        kopfband(fr)
        label(fr, 'HILL', 1240, 260 + 60, fade(t, T(54), 1e9), OCKER, 24) if False else None
        headline(fr, t, T(53) - .1, E(53) + .3, (('SOMETHING NOBODY ', CREME), ('EXPECTED', OCKER)), size=84, cy=170, sp=8)
        headline(fr, t, T(54) - .1, 1e9, 'OVER THE HILL', size=100, cy=170, sp=12)
        unterzeile(fr, t, T(54) + .5, 1e9, 'GREASED LOGS BEHIND GALATA', cy=255, col=CREME)
        return fr
    L = _bg(L_huegel, 'huegel')
    cam = kamera(t - T(55) + .2, E(55) - T(55) + 1, 1.0, 1.05, (0, 0), (-30, 0))
    fr = bild(L, cam)
    hang = lambda u: 900 - (u - 100) * .16      # sanfter Hang nach rechts oben
    dy = Dyn()
    for i in range(22):   # Baumstämme
        u = 100 + i * 80; (x, y), z = cam.scr(.9, u, hang(u) + 6); dy.circ((x, y), 9 * z, (110, 86, 60))
    u0 = 520 + (t - T(55)) * 26
    (x, y), z = cam.scr(.9, u0, hang(u0) - 4)
    galeere(dy, x, y, 1.5 * z, 0, 1, SIL, segel=(70, 58, 48), ruder=False)
    (rx, ry), _ = cam.scr(.9, u0 + 210, hang(u0 + 210) - 40)
    lead = u0 + 280 + 4 * 130
    (lx, ly), _ = cam.scr(.9, lead, hang(lead) - 50)
    dy.line([(rx, ry), (lx, ly)], (120, 98, 70), 3)
    for j in range(4):
        uu = u0 + 300 + j * 130; (ox, oy), oz = cam.scr(.9, uu, hang(uu)); ochse(dy, ox, oy, 1.2 * oz, t * 3 + j, 1, (16, 14, 16))
    for j in range(3):
        uu = u0 - 260 - j * 70; (mx_, my_), mz = cam.scr(.9, uu, hang(uu)); mensch(dy, mx_, my_, 1.8 * mz, 'zieh', t * 4 + j, 1, SIL, hand=(mx_ + 60 * mz, my_ - 70 * mz))
    dy.draw(fr)
    zaehler(fr, t, T(55) - .1, 1e9, 70, 0, 1.2, '{:,.0f}', size=100, cy=170, prefix='ABOUT ', suffix=' SHIPS')
    unterzeile(fr, t, T(55) + .5, 1e9, 'OVER LAND  ·  MORE THAN 1.5 KM', cy=255, col=OCKER)
    return fr


def s_imhafen(t, lt, D):
    """Satz 56-59: Morgen des 22. April: osmanische Schiffe im eigenen Hafen. Die Kette nicht gebrochen, nur umgangen. Die Verteidiger müssen auch die Seemauern bewachen."""
    sh = ease((t - T(56)) / 1.6)
    vt = ease((t - T(59) + .2) / 1.4) if t > T(59) - .2 else 0
    fr = plan(t=t, route=1, horn_hl=.6, kette=1, labels=1, schiffe_horn=sh, seemauer=.4 + .6 * vt, verteidiger=vt)
    kopfband(fr)
    headline(fr, t, T(56) - .1, E(56) + .3, 'MORNING, 22 APRIL', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(56) + .5, E(56) + .3, 'OTTOMAN SHIPS INSIDE THE HARBOUR', cy=255, col=OCKER)
    headline(fr, t, T(57) - .1, E(58) + .3, (('THE CHAIN: ', CREME), ('NOT BROKEN', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, T(58) - .1, E(58) + .3, 'SIMPLY AVOIDED', cy=255, col=CREME, size=40)
    headline(fr, t, T(59) - .1, 1e9, 'SPREAD EVEN THINNER', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(59) + .5, 1e9, 'NOW THE SEA WALLS NEED DEFENDERS TOO', cy=255, col=CREME)
    return fr


def s_tunnel(t, lt, D):
    """Satz 60-63: Kapitel 5. Mehmed gräbt unter die Mauern (Mai); Johannes Grant horcht, gräbt Gegentunnel und zerstört sie."""
    fr = _dunkel((22, 18, 16))
    dy = Dyn()
    sy = 470
    dy.poly([(0, sy), (W, sy), (W, 940), (0, 940)], (78, 62, 46))
    dy.line([(0, sy), (W, sy)], (110, 90, 64), 3)
    for i in range(50):
        r = np.random.default_rng(i); x = r.uniform(0, W); y = r.uniform(sy + 20, 930); dy.circ((x, y), r.uniform(3, 7), (92, 74, 54))
    mauer(dy, 1100, 1500, sy, 160, (44, 40, 42), tuerme=(1180, 1420), turm_h=70, turm_w=70)
    dy.poly([(1100, sy), (1500, sy), (1500, sy + 90), (1100, sy + 90)], (30, 26, 26))   # Fundament
    k = ease((t - T(61)) / 4) if t > T(61) else 0
    tx1 = 200 + 900 * k
    dy.line([(200, sy + 10), (300, sy + 160), (tx1 if k > 0 else 300, sy + 180)], (20, 14, 12), 34)
    mensch(dy, 170, sy, 2.4, 'steh', 0, 1, SIL, kleid='turban')
    if t > T(62) - .2:
        k2 = ease((t - T(63) + .4) / 2.4) if t > T(63) - .4 else 0
        dy.line([(1650, sy + 10), (1600, sy + 140), (1600 - 420 * k2 if k2 > 0 else 1600, sy + 170)], (16, 12, 12), 30)
        mensch(dy, 1700, sy, 2.6, 'steh', 0, -1, SIL, kleid='helm', rim=KANTE)
        # Schallwellen
        for j in range(3):
            q = ((t * .8 + j / 3) % 1)
            dy.line([(1660 - 40 - 90 * q + 30 * math.cos(a), sy + 90 + 60 * math.sin(a)) for a in np.linspace(-.9, .9, 10)], OCKER, 4, int(255 * (1 - q)))
    dy.draw(fr)
    if t > T(63) + 1.2:
        stempel(fr, t, T(63) + 1.2, 1e9, 'DESTROYED', cx=1180, cy=sy + 330, size=50)
    kapitelkarte(fr, t, T(60) - .9, T(60) + .9, 5, 'UNDERGROUND')
    headline(fr, t, T(60) + 1.0, E(60) + .3, 'UNDER THE WALLS', size=100, cy=170, sp=12)
    headline(fr, t, T(61) - .1, E(61) + .3, 'MAY 1453: TUNNELS', size=96, cy=170, sp=10)
    headline(fr, t, T(62) - .1, E(62) + .3, 'JOHANNES GRANT', size=96, cy=170, sp=10, col=OCKER)
    unterzeile(fr, t, T(62) + .5, E(62) + .3, 'AN ENGINEER  ·  LISTENING FOR DIGGING', cy=255, col=CREME)
    headline(fr, t, T(63) - .1, 1e9, 'COUNTER-TUNNELS', size=96, cy=170, sp=10)
    unterzeile(fr, t, T(63) + .5, 1e9, 'ONE AFTER ANOTHER', cy=255, col=OCKER)
    label(fr, 'SIMPLIFIED  ·  NOT TO SCALE', 1620, 900, .8, (150, 140, 124), 20)
    return fr


def s_erschoepft(t, lt, D):
    """Satz 64-65: Nach 7 Wochen sind beide Seiten erschöpft; Berater raten Mehmed zum Frieden."""
    L = _bg(L_ebene, 'ebene')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (-30, 0))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(9):
        (x, y), z = cam.scr(.9, 160 + k * 200, 880); zelt(dy, x, y, 1.1 * z, (26, 22, 22))
    if t > T(65) - .2:
        a = fade(t, T(65) - .2, 1e9)
        glow(fr, 960, 800, 300, 120, (240, 150, 70), .3 * a, blur=60)
        mensch(dy, 760, 940, 2.8, 'steh', 0, 1, SIL, int(255 * a), kleid='turban', rim=KANTE)
        for i in range(3): mensch(dy, 1050 + i * 110, 940, 2.5, 'steh', 0, -1, (18, 16, 18), int(255 * a), kleid='turban')
    dy.draw(fr)
    zaehler(fr, t, T(64) - .1, E(64) + .3, 7, 0, 1.0, '{:,.0f}', size=100, cy=170, suffix=' WEEKS')
    unterzeile(fr, t, T(64) + .5, E(64) + .3, 'BOTH SIDES EXHAUSTED', cy=255, col=OCKER)
    headline(fr, t, T(65) - .1, 1e9, (('"MAKE PEACE AND GO HOME"', CREME),), size=80, cy=170, sp=6)
    unterzeile(fr, t, T(65) + .5, 1e9, "ADVICE FROM SOME OF MEHMED'S ADVISERS", cy=255, col=CREME)
    return fr


def s_mond(t, lt, D):
    """Satz 66-68: Altes Wort: die Stadt fällt nicht, solange der Mond zunimmt. 22. Mai: Mondfinsternis."""
    L = _bg(L_nacht, 'nacht')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -30))
    fr = bild(L, cam)
    mx_, my_, r = 1380, 400, 90
    ek = ease((t - T(68) - .2) / 2.2) if t > T(68) else 0
    glow(fr, mx_, my_, 180, 180, (200, 196, 180), .25 * (1 - ek), blur=40)
    dy = Dyn()
    dy.circ((mx_, my_), r, mix(MOND, (110, 50, 36), ek))
    if ek < .5 and t < T(68):   # zunehmende Sichel
        dy.circ((mx_ - 40, my_), r * .92, (19, 20, 27))
    dy.draw(fr)
    headline(fr, t, T(66) - .1, E(66) + .3, 'AN OLD SAYING', size=96, cy=170, sp=10)
    headline(fr, t, T(67) - .1, E(67) + .3, (('"NOT WHILE THE MOON IS ', CREME), ('GROWING', OCKER), ('"', CREME)), size=70, cy=170, sp=6)
    headline(fr, t, T(68) - .1, 1e9, '22 MAY 1453', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(68) + .5, 1e9, 'AN ECLIPSE: THE MOON GOES DARK', cy=255, col=OCKER)
    return fr


def s_angriff(t, lt, D):
    """Satz 69-72: Kapitel 6. Letzter Angriff nach Mitternacht am 29. Mai; erste Wellen, Verteidiger halten; vor Sonnenaufgang die Janitscharen."""
    L = _bg(L_mauer_nacht, 'mauer_nacht')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, 10))
    fr = bild(L, cam)
    dy = Dyn()
    for k, u in enumerate((300, 640, 1180, 1520)):
        (x, y), z = cam.scr(.6, u, 640); fackel(fr, dy, x, y, t, 1.2 * z, k)
    welle = fade(t, T(70) + .3, 1e9)
    if welle > 0:
        n = 14
        jan = t > T(72) - .2
        for i in range(n):
            u = (i * 140 + 20 * math.sin(t + i)) % 1900
            adv = (t * 30 + i * 40) % 120
            (x, y), z = cam.scr(.9, u, 915 - adv * .25)
            col = (14, 12, 14)
            mensch(dy, x, y, 2.0 * z, 'geh', t * 5 + i, 1 if i % 2 else -1, col, int(255 * welle), kleid='turban' if jan else 'helm')
            if i % 3 == 0: speer(dy, x, y, 2.0 * z, col, int(255 * welle))
    dy.draw(fr)
    if t > T(71): RAUCH.draw(fr, t, .5)
    kapitelkarte(fr, t, T(69) - .9, T(69) + 1.2, 6, 'THE LAST NIGHT')
    headline(fr, t, T(69) + 1.3, E(69) + .3, 'ONE LAST ATTACK', size=96, cy=170, sp=10)
    headline(fr, t, T(70) - .1, E(70) + .3, '29 MAY  ·  AFTER MIDNIGHT', size=84, cy=170, sp=8)
    headline(fr, t, T(71) - .1, E(71) + .3, (('THE DEFENDERS ', CREME), ('HOLD', OCKER)), size=96, cy=170, sp=10)
    unterzeile(fr, t, T(71) + .5, E(71) + .3, 'FOR HOURS', cy=255, col=CREME)
    headline(fr, t, T(72) - .1, 1e9, 'THE JANISSARIES', size=96, cy=170, sp=10, col=OCKER)
    unterzeile(fr, t, T(72) + .5, 1e9, "THE SULTAN'S BEST SOLDIERS  ·  JUST BEFORE SUNRISE", cy=255, col=CREME)
    return fr


def s_wunde(t, lt, D):
    """Satz 73-75: Giustiniani schwer verwundet, durch ein Tor zurückgetragen; viele glauben, er fliehe; Panik (keine Verletzung gezeigt)."""
    fr = _dunkel((30, 20, 14))
    dy = Dyn()
    mauer(dy, 200, 1720, 860, 300, (30, 26, 28), tuerme=(500, 1420), turm_h=120)
    dy.poly([(880, 860), (880, 680)] + [(960 + 80 * math.cos(q), 680 - 80 * math.sin(q)) for q in np.linspace(math.pi, 0, 14)] + [(1040, 680), (1040, 860)], (60, 40, 26))   # Tor (Licht)
    dy.draw(fr)
    glow(fr, 960, 760, 120, 140, (240, 160, 80), .5, blur=40)
    dy = Dyn()
    k = ease((t - T(74)) / 3) if t > T(74) else 0
    x = 1300 - 340 * k
    mensch(dy, x - 60, 900, 2.2, 'geh', t * 4, -1, SIL, kleid='helm')
    mensch(dy, x + 60, 900, 2.2, 'geh', t * 4 + 1, -1, SIL, kleid='helm')
    dy.poly([(x - 90, 800), (x + 90, 800), (x + 90, 814), (x - 90, 814)], SIL)   # Trage
    dy.poly([(x - 70, 800), (x + 70, 800), (x + 66, 784), (x - 60, 786)], SIL)    # liegende Figur, verdeckt
    if t > T(75) - .2:
        a = fade(t, T(75) - .2, 1e9)
        for i in range(6):
            u = 300 + i * 260 + 40 * math.sin(t * 2 + i)
            mensch(dy, u, 548, 1.2, 'geh', t * 6 + i, 1 if i % 2 else -1, (16, 14, 16), int(255 * a), kleid='helm')
    dy.draw(fr)
    headline(fr, t, T(73) - .1, E(73) + .3, 'GIUSTINIANI IS WOUNDED', size=84, cy=170, sp=8)
    headline(fr, t, T(74) - .1, E(74) + .3, 'CARRIED BACK INTO THE CITY', size=84, cy=170, sp=8)
    headline(fr, t, T(75) - .1, 1e9, 'PANIC', size=120, cy=170, sp=16, col=OCKER)
    unterzeile(fr, t, T(75) + .5, 1e9, 'MANY THOUGHT HE WAS RUNNING AWAY', cy=255, col=CREME)
    return fr


def s_kerkoporta(t, lt, D):
    """Satz 76-77: Doukas erzählt: eine kleine Pforte, die Kerkoporta, stand offen. Historiker sind unsicher."""
    fr = _dunkel((24, 20, 18))
    dy = Dyn()
    mauer(dy, 300, 1620, 880, 420, (34, 30, 32), tuerme=(520, 1400), turm_h=100)
    k = ease((t - T(76) - 1.0) / 1.5)
    dy.poly([(910, 880), (910, 760)] + [(960 + 50 * math.cos(q), 760 - 50 * math.sin(q)) for q in np.linspace(math.pi, 0, 12)] + [(1010, 760), (1010, 880)], (70, 50, 30))
    dy.poly([(910, 880), (910 + 100 * (1 - k) + 10 * k, 880), (910 + 100 * (1 - k) + 10 * k, 720), (910, 720)], (22, 18, 16))   # Tür schwingt auf
    dy.draw(fr)
    glow(fr, 960, 820, 60, 80, (250, 170, 90), .6 * k, blur=20)
    if t > T(77) - .2:
        stempel(fr, t, T(77) - .1, 1e9, 'TRUE?', cx=1380, cy=420, size=80)
    headline(fr, t, T(76) - .1, 1e9 if t < T(77) - .2 else E(76) + .3, 'THE KERKOPORTA', size=96, cy=170, sp=10, col=OCKER)
    unterzeile(fr, t, T(76) + .5, E(76) + .3, 'A SMALL GATE, LEFT OPEN?  ·  TOLD BY DOUKAS', cy=255, col=CREME)
    headline(fr, t, T(77) - .1, 1e9, 'HISTORIANS ARE NOT SURE', size=84, cy=170, sp=8)
    return fr


def s_fall(t, lt, D):
    """Satz 78-81: Osmanische Fahnen auf den Türmen; Konstantin XI. zuletzt kämpfend gesehen, Leiche nie sicher gefunden; am Morgen des 29. Mai ist die Stadt gefallen."""
    L = _bg(L_morgen, 'morgen')
    cam = kamera(lt, D, 1.0, 1.07, (0, 0), (20, -10))
    fr = bild(L, cam)
    dy = Dyn()
    for k, u in enumerate((80, 410, 740, 1070, 1400, 1730)):
        a = fade(t, T(78) + k * .25, 1e9)
        (x, y), z = cam.scr(.6, u, 820 - 200 - 132)
        if a > 0: fahne(dy, x, y, 1.0 * z, t + k, OSMANEN, (16, 14, 16), int(255 * a))
    dy.draw(fr)
    if T(79) - .2 <= t < T(81) - .2:
        dunkel_ueber(fr, fade(t, T(79) - .2, T(81) - .2), 170)
        dy = Dyn(); a = fade(t, T(79) - .1, 1e9)
        mensch(dy, 960, 860, 4.0, 'steh', 0, 1, mix(CREME, (0, 0, 0), .2), int(255 * a * (1 - .7 * fade(t, T(80), 1e9, .8))), kleid='krone'); dy.draw(fr)
    headline(fr, t, T(78) - .1, E(78) + .3, 'OTTOMAN FLAGS ON THE TOWERS', size=76, cy=170, sp=6)
    headline(fr, t, T(79) - .1, E(80) + .3, 'CONSTANTINE XI', size=96, cy=170, sp=10, col=OCKER)
    unterzeile(fr, t, T(79) + .5, E(79) + .3, 'LAST SEEN FIGHTING NEAR THE WALLS', cy=255, col=CREME)
    unterzeile(fr, t, T(80) - .1, E(80) + .3, 'HIS BODY WAS NEVER CLEARLY FOUND', cy=255, col=CREME)
    headline(fr, t, T(81) - .1, 1e9, '29 MAY 1453', size=110, cy=170, sp=14)
    unterzeile(fr, t, T(81) + .5, 1e9, 'CONSTANTINOPLE HAS FALLEN', cy=255, col=OCKER, size=40)
    return fr


def s_antwort(t, lt, D):
    """Satz 82-87: Kapitel 7, Antwort: nicht eine Waffe, sondern viele Schläge: Kanonen, Schiffe, Übermacht, Wunde und Panik."""
    fr = _dunkel((30, 22, 16))
    items = [('kanone', 'CANNONS', 'WALLS BROKE FASTER', T(84) - .2), ('schiff', 'SHIPS', 'MORE WALLS TO GUARD', T(85) - .2),
             ('leute', 'NUMBERS', '50,000+ VS UNDER 8,000', T(86) - .2), ('blitz', 'PANIC', 'ONE WOUND', T(87) - .2)]
    for i, (ic, lab, sub, te) in enumerate(items):
        al = fade(t, te, 1e9)
        if al <= 0: continue
        x = 960 + (i - 1.5) * 420; y = 560; up = (1 - ease((t - te) / .5)) * 14
        dy = Dyn(); A = int(255 * al)
        dy.circ((x, y + up), 110, (40, 34, 30), A)
        if ic == 'kanone':
            dy.poly([(x - 70, y + 20 + up), (x + 60, y - 10 + up), (x + 64, y + 18 + up), (x - 66, y + 44 + up)], GOLD, A); dy.circ((x - 40, y + 50 + up), 18, (90, 70, 50), A)
        elif ic == 'schiff':
            dy.poly([(x - 70, y + 20 + up), (x + 70, y + 20 + up), (x + 50, y + 46 + up), (x - 50, y + 46 + up)], CREME, A)
            dy.line([(x, y + 20 + up), (x, y - 60 + up)], CREME, 5, A); dy.poly([(x + 4, y - 56 + up), (x + 52, y + 6 + up), (x + 4, y + 10 + up)], CREME, A)
        elif ic == 'leute':
            for u, kk in ((-36, .8), (36, .8), (0, 1)):
                dy.circ((x + u, y - 30 * kk + up), 16 * kk, CREME, A); dy.poly([(x + u - 22 * kk, y + 50 + up), (x + u - 18 * kk, y + up), (x + u + 18 * kk, y + up), (x + u + 22 * kk, y + 50 + up)], CREME, A)
        else:
            dy.poly([(x + 10, y - 70 + up), (x - 34, y + 6 + up), (x - 2, y + 6 + up), (x - 14, y + 70 + up), (x + 36, y - 10 + up), (x + 4, y - 10 + up)], OCKER, A)
        dy.draw(fr)
        label(fr, lab, x, y + 160 + up, al, OCKER, 34)
        label(fr, sub, x, y + 204 + up, al, CREME, 22)
    kapitelkarte(fr, t, T(82) - .9, T(82) + 1.2, 7, 'THE ANSWER')
    headline(fr, t, T(82) + 1.3, E(82) + .3, (('WHY IT FELL IN ', CREME), ('53 DAYS', OCKER)), size=90, cy=170, sp=8)
    headline(fr, t, T(83) - .1, 1e9, (('NOT ONE WEAPON  ·  ', CREME), ('MANY BLOWS', OCKER)), size=66, cy=170, sp=6)
    return fr


def s_hagia(t, lt, D):
    """Satz 88-89: Plünderung, Mehmed reitet zur Hagia Sophia und macht sie zur Moschee; neue osmanische Hauptstadt, später Istanbul."""
    L = _bg(L_stadt, 'stadt')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -20))
    fr = bild(L, cam)
    dy = Dyn()
    mk = ease((t - T(88) - 2.2) / 2.0) if t > T(88) + 2.2 else 0
    (x, y), z = cam.scr(.8, 960, 860)
    hagia_sophia(dy, x, y, 1.25 * z, (14, 12, 14), minarette=mk)
    dy.draw(fr)
    headline(fr, t, T(88) - .1, E(88) + .3, 'HAGIA SOPHIA', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(88) + .8, E(88) + .3, 'THE GREAT CHURCH BECOMES A MOSQUE', cy=255, col=OCKER)
    headline(fr, t, T(89) - .1, 1e9, 'NEW OTTOMAN CAPITAL', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('Istanbul', 89) - .4, 1e9, 'IN TIME, THE WORLD KNEW IT AS ISTANBUL', cy=255, col=OCKER)
    return fr


def s_ende(t, lt, D):
    """Satz 90-91: Das Oströmische Reich endet; viele nutzen 1453 als Ende des Mittelalters (Zeitleiste 330-1453)."""
    fr = _dunkel((26, 22, 18))
    k = ease((t - T(90) + .2) / 1.6)
    x0, x1, y = 260, 1660, 600
    X = lambda j: x0 + (j - 300) / (1500 - 300) * (x1 - x0)
    dy = Dyn()
    dy.line([(x0, y), (x1, y)], (90, 84, 74), 4)
    dy.line([(X(330), y), (X(330) + (X(1453) - X(330)) * k, y)], BYZ, 14)
    for j, te in ((330, T(90) - .2), (1453, T(90) + 1.2)):
        a = fade(t, te, 1e9)
        dy.circ((X(j), y), 14, OCKER, int(255 * a))
    dy.draw(fr)
    label(fr, '330', X(330), y + 70, fade(t, T(90) - .2, 1e9), CREME, 40)
    label(fr, '1453', X(1453), y + 70, fade(t, T(90) + 1.2, 1e9), OCKER, 40)
    label(fr, 'EASTERN ROMAN EMPIRE', (X(330) + X(1453)) / 2, y - 60, fade(t, T(90), 1e9), BYZ, 30)
    a91 = fade(t, T(91) - .2, 1e9)
    if a91 > 0:
        dy = Dyn(); dy.line([(X(1453), y - 180), (X(1453), y + 180)], OCKER, 3, int(255 * a91)); dy.draw(fr)
        label(fr, 'MIDDLE AGES', X(1453) - 170, y + 160, a91, CREME, 22)
        label(fr, 'MODERN TIMES', X(1453) + 130, y + 160, a91, CREME, 22)
    headline(fr, t, T(90) - .1, E(90) + .3, 'THE END OF THE EASTERN ROMAN EMPIRE', size=58, cy=170, sp=4)
    unterzeile(fr, t, T(90) + .6, E(90) + .3, 'THE LAST PART OF ANCIENT ROME', cy=255, col=OCKER)
    headline(fr, t, T(91) - .1, 1e9, 'THE END OF THE MIDDLE AGES?', size=76, cy=170, sp=6)
    unterzeile(fr, t, T(91) + .5, 1e9, 'A DATE MANY HISTORIANS USE', cy=255, col=CREME)
    return fr


def s_heute(t, lt, D):
    """Satz 92-94: Letzte Wendung: die Mauern stehen noch; heute kann man in Istanbul an großen Teilen entlanggehen, über 1600 Jahre nach dem Bau."""
    L = _bg(L_heute, 'heute')
    cam = kamera(lt, D, 1.08, 1.0, (0, 10), (0, 0))
    fr = bild(L, cam)
    dy = Dyn()
    for i in range(3):
        u = 600 + i * 200 + 30 * (t - T(92))
        (x, y), z = cam.scr(.9, u, 920); mensch(dy, x, y, 1.5 * z, 'geh', t * 4 + i, 1, (20, 20, 24))
    dy.draw(fr)
    headline(fr, t, T(92) - .1, E(92) + .3, 'THE FINAL TWIST', size=100, cy=170, sp=12, col=OCKER)
    headline(fr, t, T(93) - .1, E(93) + .3, 'THE WALLS ARE STILL THERE', size=84, cy=170, sp=8)
    headline(fr, t, T(94) - .1, 1e9, 'ISTANBUL TODAY', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(94) + .5, 1e9, 'MORE THAN 1,600 YEARS OLD  ·  UNESCO WORLD HERITAGE', cy=255, col=CREME)
    return fr


def s_ausblick(t, lt, D):
    """Satz 95-96: Nächstes Video: Mose und der Auszug aus Ägypten; Abo-Hinweis."""
    L = _bg(L_wueste, 'wueste')
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (30, 0))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(7):
        (x, y), z = cam.scr(.9, 500 + k * 110 + 10 * lt, 900); mensch(dy, x, y, 1.5 * z, 'geh', t * 3 + k, 1, SIL, kleid='mantel')
    dy.draw(fr)
    headline(fr, t, T(95) - .2, E(95) + .3, (('NEXT  ', OCKER), ('MOSES AND THE EXODUS', CREME)), size=76, cy=170, sp=6)
    unterzeile(fr, t, T(95) + .8, E(95) + .3, 'WHAT THE BIBLE TELLS  ·  WHAT HISTORIANS KNOW', cy=255, col=CREME)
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
    (st(4, .5), s_frage, ('fade', .8)),
    (st(8, 1.0), s_gruendung, ('dunkel', 1.0)),
    (st(11), s_lage, ('fade', .7)),
    (st(13), s_querschnitt, ('wipe', .6)),
    (st(14), s_feinde, ('fade', .7)),
    (st(15), s_1204, ('iris', .8)),
    (st(20), s_osmanen, ('fade', .7)),
    (st(22, 1.0), s_mehmed, ('dunkel', 1.0)),
    (st(26), s_festung, ('wipe', .6)),
    (st(30), s_orban, ('iris', .8)),
    (st(33), s_kanone, ('wipe', .6)),
    (st(36, 1.0), s_belagerung, ('dunkel', 1.0)),
    (st(39), s_beschuss, ('fade', .7)),
    (st(42), s_reparatur, ('wipe', .6)),
    (st(46), s_zwischen, ('fade', .7)),
    (st(47), s_horn, ('fade', .7)),
    (st(51), s_seeschlacht, ('iris', .8)),
    (st(53), s_ueberland, ('wipe', .6)),
    (st(56), s_imhafen, ('fade', .7)),
    (st(60, 1.0), s_tunnel, ('dunkel', 1.0)),
    (st(64), s_erschoepft, ('wipe', .6)),
    (st(66), s_mond, ('fade', .7)),
    (st(69, 1.0), s_angriff, ('dunkel', 1.0)),
    (st(73), s_wunde, ('fade', .7)),
    (st(76), s_kerkoporta, ('fade', .7)),
    (st(78), s_fall, ('iris', .8)),
    (st(82, 1.0), s_antwort, ('dunkel', 1.0)),
    (st(88), s_hagia, ('wipe', .6)),
    (st(90), s_ende, ('fade', .7)),
    (st(92), s_heute, ('iris', .8)),
    (st(95, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('mauer_nacht', L_mauer_nacht), ('lager', L_lager), ('bosporus', L_bosporus), ('giesserei', L_giesserei), ('ebene', L_ebene),
                 ('mauer_tag', L_mauer_tag), ('hafen', L_hafen), ('huegel', L_huegel), ('nacht', L_nacht), ('morgen', L_morgen), ('heute', L_heute), ('stadt', L_stadt),
                 ('wueste', L_wueste)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
