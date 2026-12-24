"""Video 5: Napoleon's Retreat 1812 - It Wasn't the Winter - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/05_napoleon/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import bild as K
from kit import mittelmeer as M
from kit.karte import Ansicht, ansicht_zw, teil
from kit.bild import (W, H, MX, MY, P, _p, Dyn, place, grund, kamera, sky, glowlayer, stars, ridge_pts, ridge, figur,
                      Particles, headline, unterzeile, etikett, kapitelkarte, zaehler, stempel, iconreihe,
                      sprite, put, fade, ease, ease3, mix, SKY, GLUT, KANTE, FENSTER, SIL, VORN, CREME, OCKER, GOLD, ROT, MOND)

HERE = os.path.dirname(os.path.abspath(__file__))
K.init(HERE)
T = lambda i: K.satz(i)[0]
E = lambda i: K.satz(i)[1]
wort = K.wort

# ---------- Farben Russland 1812 (innerhalb der Marke) ----------
SOMMER = [(0, (14, 14, 18)), (380, (44, 38, 36)), (620, (128, 86, 48)), (720, (168, 112, 58))]
HITZE = [(0, (40, 30, 24)), (360, (120, 80, 46)), (600, (190, 128, 64)), (720, (210, 150, 80))]
HERBST = [(0, (20, 22, 28)), (380, (60, 56, 56)), (620, (140, 104, 66)), (720, (170, 128, 78))]
NACHT = [(0, (8, 9, 13)), (420, (22, 22, 28)), (640, (40, 36, 40)), (720, (52, 44, 44))]
WINTER = [(0, (14, 16, 22)), (380, (44, 48, 58)), (620, (88, 90, 98)), (720, (110, 108, 112))]
FEUER = [(0, (14, 10, 12)), (380, (40, 22, 20)), (620, (120, 56, 30)), (720, (170, 80, 36))]
STURM = [(0, (10, 12, 16)), (420, (28, 32, 38)), (640, (48, 50, 54)), (720, (60, 58, 58))]
SCHNEE_C = (214, 214, 220)
PAPIER, TINTE = (196, 182, 152), (52, 42, 34)
BRAUN = (176, 140, 96)      # Minard: Hinweg
EIS = (150, 170, 190)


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
def soldat(dy, x, y, s, pose='geh', ph=0., dirn=1, col=SIL, a=255, muskete=True, tornister=True, hut='tschako', mantel=False):
    """Soldat 1812: Tschako, Rock mit Schößen, Tornister, Muskete geschultert. mantel: langer Mantel (Rückzug)."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, kilt=False, a=a)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    lean = .06 if pose == 'geh' else 0; sx = 32 * math.sin(lean)
    if mantel: dy.poly([F(sx - 9, -78), F(sx + 9, -78), F(15, -14), F(-14, -12)], col, a)
    else: dy.poly([F(sx - 9, -78), F(sx + 9, -78), F(11, -44), F(-2, -40), F(-13, -30)], col, a)
    if hut == 'tschako': dy.poly([Hd(-8, -4), Hd(8, -4), Hd(9, -20), Hd(-9, -20)], col, a); dy.line([Hd(-10, -4), Hd(10, -4)], col, 2 * s, a)
    elif hut == 'zweispitz': dy.poly([Hd(-17, -4), Hd(17, -4), Hd(10, -14), Hd(0, -17), Hd(-10, -14)], col, a)
    elif hut == 'muetze': dy.circ(Hd(0, -6), 10 * s, col, a)
    if tornister: dy.poly([F(sx - 20, -76), F(sx - 7, -76), F(-7, -56), F(-20, -56)], col, a)
    if muskete:
        b = F(sx + 2, -70)
        dy.line([(b[0] - dirn * 4 * s, b[1] + 22 * s), (b[0] - dirn * 16 * s, b[1] - 46 * s)], col, 2.6 * s, a)
    return hc


def kaiser(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, rim=None):
    """Napoleon: Zweispitz quer, langer grauer Mantel."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, kilt=False, a=a)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    Hd = lambda u, v: (hc[0] + dirn * u * s, hc[1] + v * s)
    dy.poly([F(-10, -80), F(10, -80), F(17, -16), F(-16, -14)], col, a)
    dy.poly([Hd(-20, -2), Hd(-14, -10), Hd(0, -15), Hd(14, -10), Hd(20, -2), Hd(0, -6)], col, a)
    if rim: dy.line([Hd(-20, -2), Hd(-14, -10), Hd(0, -15), Hd(14, -10), Hd(20, -2)], rim, 1.6 * s, a)
    return hc


def pferd(dy, x, y, s, ph=0., dirn=1, col=SIL, a=255, lauf=1.0):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    for lx, off in ((-36, 0), (-26, math.pi), (24, math.pi), (34, 0)):
        sw = math.sin(ph + off) * 9 * lauf
        dy.line([F(lx, -48), F(lx + sw * .5, -24), F(lx + sw, 0)], col, 6 * s, a)
    dy.poly([F(-46, -52), F(-38, -72), F(30, -74), F(46, -62), F(42, -46), F(-40, -44)], col, a)
    dy.poly([F(30, -68), F(48, -100), F(58, -108), F(80, -94), F(76, -86), F(60, -90), F(50, -62)], col, a)
    dy.line([F(-46, -66), F(-58, -48), F(-60, -30)], col, 5 * s, a)


def reiter(dy, x, y, s, ph=0., dirn=1, col=SIL, a=255, art='kosak', lauf=1.0):
    """Reiter: art = kosak (Fellmütze, Lanze) | kaiser (Zweispitz)."""
    pferd(dy, x, y, s, ph, dirn, col, a, lauf)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    dy.line([F(-4, -70), F(0, -112)], col, 14 * s, a)
    dy.line([F(-2, -74), F(10, -54), F(4, -40)], col, 6 * s, a)
    hc = F(2, -124); dy.circ(hc, 8.6 * s, col, a)
    if art == 'kosak':
        dy.poly([F(-8, -128), F(10, -128), F(9, -142), F(-7, -142)], col, a)
        dy.line([F(14, -70), F(40, -170)], col, 2.4 * s, a)
        dy.poly([F(38, -168), F(44, -170), F(44, -186)], col, a)
    else:
        dy.poly([F(-18, -126), F(-12, -134), F(2, -139), F(16, -134), F(22, -126), F(2, -130)], col, a)
        dy.poly([F(-8, -110), F(8, -110), F(10, -70), F(-12, -66)], col, a)
    return hc


def wagen(dy, x, y, s, t, dirn=1, col=SIL, a=255, pferde=1, tempo=1.0, plane=True, rad_stop=False):
    """Versorgungswagen mit Plane; x = Mitte, y = Boden."""
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    ang = 0 if rad_stop else t * 3 * tempo
    for u in (-40, 40):
        c = F(u, -24); r = 24
        dy.line([(c[0] + r * s * math.cos(q), c[1] + r * s * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)], col, 4 * s, a)
        for k in range(6):
            q = ang + k * math.pi / 3; dy.line([c, (c[0] + r * s * math.cos(q), c[1] + r * s * math.sin(q))], col, 1.6 * s, a)
    dy.poly([F(-70, -40), F(70, -40), F(74, -62), F(-74, -62)], col, a)
    if plane: dy.poly([F(-66, -62), F(66, -62), F(58, -100), F(30, -116), F(-30, -116), F(-58, -100)], mix(col, (90, 80, 66), .35), a)
    if pferde:
        dy.line([F(70, -50), F(110, -48)], col, 3 * s, a)
        for i in range(pferde): pferd(dy, *F(150 + i * 95, 0), s, t * 6 * tempo + i * 1.1, dirn, col, a, 1.0 if tempo else 0)


def kanone(dy, x, y, s, dirn=1, col=SIL, a=255):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    c = F(-10, -26)
    dy.line([(c[0] + 26 * s * math.cos(q), c[1] + 26 * s * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)], col, 5 * s, a)
    dy.poly([F(-60, -10), F(-50, -4), F(-6, -30), F(-14, -38)], col, a)
    dy.poly([F(-24, -44), F(60, -58), F(62, -48), F(-20, -30)], col, a)


def kolonne(dy, cam, d, x0, x1, base, n, t, s, seed, dirn=1, tempo=1.0, col=SIL, a=255, tiefe=2, mantel=False, luecke=0., wagen_jede=0, keep=1.0):
    """Marschkolonne; keep < 1 lässt zufällig Männer weg (Verluste)."""
    r = np.random.default_rng(seed)
    for row in range(tiefe - 1, -1, -1):
        c = mix(col, (44, 38, 38), row * .22)
        for i in range(n):
            u0 = x0 + (x1 - x0) * (i + r.uniform(-.3, .3)) / max(1, n - 1)
            dropped = r.random() > keep
            u = u0 + dirn * tempo * 36 * t
            span = (x1 - x0) * 1.1
            u = x0 + ((u - x0) % span) if dirn > 0 else x1 - ((x1 - u) % span)
            if dropped: continue
            (x, yy), z = cam.scr(d, u, base - row * 16 + r.uniform(-3, 3))
            if x < -80 or x > W + 80: continue
            if wagen_jede and i % wagen_jede == wagen_jede - 1 and row == 0:
                wagen(dy, x, yy, s * z * .55, t, dirn, c, a, 1, tempo); continue
            soldat(dy, x, yy, s * z * (1 - row * .1) * r.uniform(.94, 1.04), 'geh' if tempo else 'steh', t * 5 * max(tempo, .3) + i * 1.7, dirn, c, a,
                   mantel=mantel, muskete=r.random() < .8)


def laus(dy, cx, cy, s, col=CREME, a=255, t=0.):
    F = lambda u, v: (cx + u * s, cy + v * s)
    for k, v in enumerate((-10, 4, 18)):
        w = math.sin(t * 6 + k) * 4
        for sd in (-1, 1): dy.line([F(sd * 14, v), F(sd * 38, v - 10 + w), F(sd * 48, v + 8 + w)], col, 4 * s, a)
    dy.poly([F(-16, -6), F(-12, -22), F(12, -22), F(16, -6), F(20, 26), F(10, 44), F(-10, 44), F(-20, 26)], col, a)
    dy.circ(F(0, -32), 11 * s, col, a)
    for sd in (-1, 1): dy.line([F(sd * 6, -40), F(sd * 14, -56)], col, 3 * s, a)


def zahn(dy, cx, cy, s, col=CREME, a=255):
    F = lambda u, v: (cx + u * s, cy + v * s)
    dy.poly([F(-40, -40), F(-20, -54), F(0, -46), F(20, -54), F(40, -40), F(38, -6), F(28, 20), F(22, 60), F(10, 64), F(4, 24),
             F(-4, 24), F(-10, 64), F(-22, 60), F(-28, 20), F(-38, -6)], col, a)


def brief(dy, cx, cy, s, col=PAPIER, a=255, rot=0.):
    pts = [(-60, -40), (60, -40), (60, 40), (-60, 40)]
    c, sn = math.cos(rot), math.sin(rot)
    R = lambda u, v: (cx + (u * c - v * sn) * s, cy + (u * sn + v * c) * s)
    dy.poly([R(*q) for q in pts], col, a)
    dy.line([R(-60, -40), R(0, 6), R(60, -40)], mix(col, TINTE, .5), 3 * s, a)
    dy.circ(R(0, 8), 9 * s, ROT, a)


def thermometer(fr, x, y0, y1, k, a, beschr=None):
    """Thermometer; k = 0 (warm) .. 1 (sehr kalt)."""
    dy = Dyn()
    dy.line([(x, y0), (x, y1)], (60, 60, 66), 30, int(255 * a)); dy.circ((x, y1 + 20), 30, (60, 60, 66), int(255 * a))
    col = mix((200, 90, 50), (120, 170, 220), k)
    top = y1 - (y1 - y0) * (1 - k) * .92
    dy.line([(x, top), (x, y1)], col, 16, int(255 * a)); dy.circ((x, y1 + 20), 20, col, int(255 * a))
    for i in range(6): dy.line([(x + 22, y0 + 20 + i * (y1 - y0 - 40) / 5), (x + 38, y0 + 20 + i * (y1 - y0 - 40) / 5)], CREME, 3, int(200 * a))
    dy.draw(fr)
    if beschr: label(fr, beschr, x, y1 + 84, a, CREME, 28)


def regen(fr, t, mul, seed=3, n=260):
    if mul <= 0: return
    r = np.random.default_rng(seed)
    x0 = r.uniform(0, W + 300, n); y0 = r.uniform(0, H, n); sp = r.uniform(1400, 1900, n)
    dy = Dyn()
    for i in range(n):
        y = (y0[i] + sp[i] * t) % (H + 100) - 50; x = (x0[i] - .25 * sp[i] * t) % (W + 300) - 150
        dy.line([(x, y), (x - 10, y + 40)], (150, 160, 176), 1.6, int(110 * mul))
    dy.draw(fr)


SCHNEE = Particles(140, 8, 1.8, 46, -30, 22, 140, col=SCHNEE_C, blur=1)
SCHNEE_STARK = Particles(260, 9, 2.2, 90, -110, 30, 170, col=SCHNEE_C, blur=1)
STAUB = Particles(70, 5, 2.4, 10, 26, 30, 70, col=(210, 170, 120), blur=2)
FUNKEN = Particles(80, 6, 1.8, 34, 10, 24, 130, col=(255, 160, 80), rise=True, blur=1)
RAUCH = Particles(46, 10, 28, 18, 14, 30, 24, col=(120, 110, 104), blur=10, rise=True)
PULVER = Particles(40, 12, 34, 6, 20, 40, 30, col=(150, 140, 130), blur=14, rise=True)


# ===================== Ebenen =====================
def _ebene(p, seed, col1=(46, 40, 38), col2=(60, 48, 40), birken=True, kahl=False, schnee=0.):
    X, Y = ridge_pts(640, 12, seed + 10, 9); ridge(p, X, Y, col1, mix(col1, KANTE, .18), 1.2)
    r = np.random.default_rng(seed)
    if birken:   # Waldrand am Horizont
        for _ in range(70):
            x = r.uniform(-MX, W + MX); h = r.uniform(30, 70)
            yb = float(np.interp(x, X, Y)) + 4
            p.poly([(x - 8, yb), (x, yb - h), (x + 8, yb)], mix(col1, (20, 20, 20), .3))
    pts = [(-MX, 790), (500, 770), (1100, 784), (1500, 772), (W + MX, 786)]
    p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], col2); p.line(pts, mix(col2, KANTE, .25), 2)
    if schnee > 0:
        p.poly([(q[0], q[1]) for q in pts] + [(W + MX, H + MY), (-MX, H + MY)], (150, 150, 158), int(255 * schnee))
    # Straße
    p.poly([(-MX, 850), (W + MX, 840), (W + MX, 900), (-MX, 912)], mix(col2, (90, 74, 56), .45) if schnee < .5 else (120, 118, 124))
    for _ in range(40):
        x = r.uniform(-MX, W + MX); y = r.uniform(930, H + MY); rr = r.uniform(3, 7)
        p.ell(x, y, rr * 1.8, rr, mix(col2, (0, 0, 0), .25))


def L_sommer():
    return {'sky': sky(SOMMER, [(1400, 660, 900, 170, GLUT, .6)]), 'land': _p(lambda p: _ebene(p, 1)),
            'fg': _p(lambda p: p.poly([(-MX, 1000), (700, 985), (1400, 996), (W + MX, 980), (W + MX, H + MY), (-MX, H + MY)], (22, 19, 18)))}


def L_hitze():
    return {'sky': sky(HITZE, [(960, 300, 260, 260, (250, 210, 140), .55)]), 'land': _p(lambda p: _ebene(p, 2, (90, 70, 52), (120, 92, 62)))}


def L_sturm():
    return {'sky': sky(STURM, [(700, 300, 900, 300, (70, 74, 84), .4)]), 'land': _p(lambda p: _ebene(p, 3, (34, 34, 36), (46, 40, 36)))}


def L_herbst():
    return {'sky': sky(HERBST, [(1500, 600, 800, 200, (230, 170, 100), .5)]), 'land': _p(lambda p: _ebene(p, 4, (52, 46, 42), (70, 56, 44)))}


def L_winter():
    return {'sky': sky(WINTER, [(900, 640, 1000, 160, (150, 150, 160), .3)]), 'land': _p(lambda p: _ebene(p, 5, (70, 72, 80), (110, 110, 118), schnee=.7))}


def L_dorf_feuer():
    def f(p):
        _ebene(p, 6, (40, 30, 28), (50, 40, 34), birken=False)
        r = np.random.default_rng(6)
        for x in range(180, 1800, 210):   # Holzhäuser
            w = r.uniform(110, 150); h = r.uniform(60, 80); b = 790 - r.uniform(0, 12)
            p.rect(x, b - h, x + w, b, (26, 20, 20)); p.poly([(x - 12, b - h), (x + w / 2, b - h - 50), (x + w + 12, b - h)], (22, 17, 17))
        for y in range(800, 840, 8): p.line([(-MX, y), (W + MX, y - 6)], (92, 74, 40), 2)   # Felder
    return {'sky': sky(FEUER, [(960, 560, 900, 220, (230, 110, 50), .55)]), 'land': _p(f)}


def _moskau(p, glut=False):
    pts = [(-MX, 800), (500, 780), (1400, 786), (W + MX, 796)]
    r = np.random.default_rng(12)
    col = (24, 18, 18) if glut else (30, 26, 28)
    x = 120
    while x < 1820:   # Häuser
        w = r.uniform(60, 120); h = r.uniform(50, 110); p.rect(x, 790 - h, x + w, 790, col)
        if not glut:
            for k in range(int(w // 34)): p.rect(x + 10 + k * 34, 790 - h + 20, x + 22 + k * 34, 790 - h + 34, FENSTER, 150)
        x += w + r.uniform(2, 14)
    for cx, h, w in ((520, 300, 40), (700, 360, 46), (900, 420, 56), (1080, 340, 44), (1260, 380, 50), (1440, 280, 38)):   # Zwiebeltürme
        p.rect(cx - w / 2, 790 - h, cx + w / 2, 790, col)
        p.poly([(cx - w * .9, 790 - h), (cx - w * .8, 790 - h - w * .9), (cx, 790 - h - w * 1.9), (cx + w * .8, 790 - h - w * .9), (cx + w * .9, 790 - h)], col)
        p.line([(cx, 790 - h - w * 1.9), (cx, 790 - h - w * 1.9 - 34)], col, 4); p.line([(cx - 12, 790 - h - w * 1.9 - 22), (cx + 12, 790 - h - w * 1.9 - 22)], col, 4)
    p.poly(pts + [(W + MX, H + MY), (-MX, H + MY)], (34, 30, 30))


def L_moskau():
    return {'sky': sky(HERBST, [(960, 620, 1000, 180, GLUT, .5)]), 'land': _p(lambda p: _moskau(p)), 'stars': stars(80, 3, 360)}


def L_moskau_feuer():
    return {'sky': sky(FEUER, [(960, 560, 1000, 240, (240, 120, 50), .65)]), 'land': _p(lambda p: _moskau(p, True))}


def L_kreml():
    def f(p):
        p.rect(-MX, 640, W + MX, 900, (40, 34, 34))   # Wand
        for x in range(-MX, W + MX, 60): p.poly([(x, 640), (x + 14, 610), (x + 34, 610), (x + 48, 640)], (40, 34, 34))   # Zinnen
        p.rect(-MX, 900, W + MX, H + MY, (26, 22, 22))
        p.rect(700, 380, 1220, 900, (30, 26, 28))   # Palast mit Fenster
        p.rect(880, 520, 1040, 720, (14, 12, 14)); p.rect(890, 530, 1030, 710, FENSTER, 200)
        p.line([(960, 530), (960, 710)], (30, 26, 28), 6); p.line([(890, 620), (1030, 620)], (30, 26, 28), 6)
        p.poly([(680, 380), (960, 250), (1240, 380)], (26, 22, 24))
        p.glow(960, 620, 200, 160, FENSTER, 90, 60)
    return {'sky': sky(NACHT, []), 'stars': stars(220, 7, 600), 'land': _p(f)}


def L_berezina():
    def f(p):
        X, Y = ridge_pts(600, 10, 51, 9); ridge(p, X, Y, (70, 72, 80), mix((70, 72, 80), (200, 200, 210), .2), 1.2)
        p.poly([(-MX, 640), (W + MX, 630), (W + MX, 690), (-MX, 700)], (120, 120, 128))   # ferne Ufer, Schnee
        p.rect(-MX, 690, W + MX, 900, (36, 46, 58))   # Fluss
        p.poly([(-MX, 900), (W + MX, 890), (W + MX, H + MY), (-MX, H + MY)], (130, 130, 138))   # nahes Ufer, Schnee
    return {'sky': sky(WINTER, [(960, 620, 900, 160, (160, 160, 170), .3)]), 'land': _p(f)}


def _bg(fn, name): return K.layers(name, fn)


def bild(L, cam, stars_=True):
    fr = grund(L['sky'], cam, .05)
    if stars_ and 'stars' in L: place(fr, L['stars'], cam, .05)
    place(fr, L['land'], cam, .6)
    return fr


# ===================== Karten =====================
ORTE = {'KOVNO': (54.90, 23.90), 'VILNA': (54.69, 25.28), 'VITEBSK': (55.19, 30.20), 'SMOLENSK': (54.78, 32.05), 'VYAZMA': (55.21, 34.30),
        'BORODINO': (55.52, 35.82), 'MOSCOW': (55.75, 37.62), 'MALOYAROSLAVETS': (55.01, 36.46), 'MOZHAYSK': (55.50, 36.03), 'ORSHA': (54.51, 30.42),
        'BORISOV': (54.23, 28.50), 'STUDENKA': (54.33, 28.35), 'MOLODECHNO': (54.31, 26.85), 'SMORGON': (54.48, 26.40), 'PARIS': (48.86, 2.35),
        'LONDON': (51.50, -0.12), 'ST PETERSBURG': (59.94, 30.31), 'VILNIUS': (54.69, 25.28)}
NIEMEN = [(53.60, 25.60), (53.68, 23.90), (54.00, 24.00), (54.40, 24.05), (54.90, 23.90), (55.08, 22.77), (55.08, 21.88), (55.30, 21.30)]
BEREZINA = [(54.95, 28.65), (54.55, 28.42), (54.23, 28.50), (53.90, 28.72), (53.50, 29.00), (53.10, 29.20)]
HINWEG = [(54.95, 23.70), (54.90, 23.90), (54.69, 25.28), (55.14, 27.68), (55.19, 30.20), (54.78, 32.05), (55.21, 34.30), (55.52, 35.82), (55.75, 37.62)]
RUECKWEG_SUED = [(55.75, 37.62), (55.40, 37.10), (55.01, 36.46)]
RUECKWEG = [(55.01, 36.46), (55.25, 36.10), (55.50, 36.03), (55.21, 34.30), (54.78, 32.05), (54.51, 30.42), (54.33, 28.35), (54.31, 26.85),
            (54.48, 26.40), (54.69, 25.28), (54.90, 23.90)]
RUSSLAND = [[(60.5, 21.0), (75, 21.0), (75, 80), (44.0, 80), (45.3, 28.2), (50.5, 24.3), (52.3, 23.3), (53.6, 23.6), (54.2, 23.5), (55.08, 22.6), (55.4, 21.2), (57.0, 21.0)]]
BRITANNIEN = [[(49.8, -6.5), (59.0, -6.5), (59.0, 2.2), (49.8, 2.2)]]
V_EUROPA = Ansicht(51.5, 15.0, 34)
V_WEST = Ansicht(54.9, 24.6, 520)          # Njemen
V_RUSS = Ansicht(55.0, 30.6, 150)          # Kowno bis Moskau
V_MOSKAU = Ansicht(55.4, 36.6, 520)
V_BEREZINA = Ansicht(54.4, 28.2, 420)


def ort(name, a, seite='r', col=OCKER, puls=None, lab=None):
    return (name if lab is None else lab, ORTE[name], a, seite, col, puls)


def pfeil_ende(fr, v, pts, k, col, a=1.0, gr=20):
    """Pfeilspitze am Ende des gezeichneten Linienstücks."""
    q = teil([v.xy(*p) for p in pts], k)
    if len(q) < 2 or a <= 0: return
    (x0, y0), (x1, y1) = q[-2], q[-1]
    if math.dist((x0, y0), (x1, y1)) < 1e-3 and len(q) > 2: x0, y0 = q[-3]
    an = math.atan2(y1 - y0, x1 - x0)
    dy = Dyn(); dy.poly([(x1 + gr * math.cos(an), y1 + gr * math.sin(an)), (x1 + gr * .8 * math.cos(an + 2.3), y1 + gr * .8 * math.sin(an + 2.3)),
                         (x1 + gr * .8 * math.cos(an - 2.3), y1 + gr * .8 * math.sin(an - 2.3))], col, int(255 * a)); dy.draw(fr)


# ===================== Szenen =====================
def s_hook(t, lt, D):
    """Satz 0-2: Du bist einer von 400.000 Soldaten, Juni 1812; kurzer Krieg versprochen; 3 von 4 sind weg, bevor Schnee fällt."""
    L = _bg(L_sommer, 'sommer')
    cam = kamera(lt, D, 1.14, 1.02, (-80, 30), (40, 0))
    fr = bild(L, cam)
    dy = Dyn()
    kolonne(dy, cam, .6, -200, 2100, 790, 34, t, .5, 1, 1, .7, tiefe=2, wagen_jede=9)
    kolonne(dy, cam, .8, -200, 2100, 880, 16, t, .9, 2, 1, .8, tiefe=1)
    dy.draw(fr)
    place(fr, L['fg'], cam, 1.0)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 560, 1010); soldat(dy, x, y, 3.0 * z, 'geh', t * 4, 1, SIL); dy.draw(fr)
    STAUB.draw(fr, t, .6, flick=False)
    headline(fr, t, T(0) + .1, E(1) + .2, 'JUNE 1812', size=110, cy=170, sp=14)
    zaehler(fr, t, wort('400', 0) - .1, E(0) + .4, 400000, 0, 1.2, '{:,.0f}', size=44, cy=255, col=OCKER, suffix=' SOLDIERS')
    unterzeile(fr, t, T(1) - .1, E(1) + .2, 'NAPOLEON PROMISES A SHORT WAR', cy=255, col=CREME)
    a = fade(t, T(2) - .2, 1e9)
    if a > 0:
        dunkel_ueber(fr, a, 170)
        dy = Dyn(); g = ease((t - wort('gone', 2) + .3) / .8)
        for k in range(4):
            al = a * (1 - .8 * g) if k > 0 else a
            soldat(dy, 690 + k * 180, 700, 2.6, 'steh', 0, 1, mix(CREME, (0, 0, 0), .1), int(255 * al))
        dy.draw(fr)
        headline(fr, t, T(2) - .1, 1e9, (('3 OUT OF 4 ', OCKER), ('WILL BE GONE', CREME)), size=84, cy=170, sp=8)
        unterzeile(fr, t, wort('snowflake', 2) - .3, 1e9, 'BEFORE A SINGLE SNOWFLAKE FALLS', cy=255, col=CREME)
    return fr


def s_frage(t, lt, D):
    """Satz 3-6: Alle sagen: der Winter. Aber was zerstörte die Armee wirklich? Wir folgen ihr vom ersten Tag an."""
    L = _bg(L_winter, 'winter')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = bild(L, cam)
    w = 1 - fade(t, T(4) - .3, 1e9, .9)
    dy = Dyn(); kolonne(dy, cam, .6, -200, 2100, 800, 22, t, .7, 3, -1, .35, mantel=True, keep=.6); dy.draw(fr)
    SCHNEE_STARK.draw(fr, t, w, flick=False)
    headline(fr, t, T(3) - .1, E(3) + .2, (('THE RUSSIAN WINTER', CREME), ('?', OCKER)), size=90, cy=170, sp=10)
    unterzeile(fr, t, T(3) + .5, E(3) + .2, 'THE FAMOUS ANSWER', cy=255, col=OCKER)
    dunkel_ueber(fr, ease((t - T(4) + .2) / .9), 180)
    headline(fr, t, T(4) - .1, 1e9, (('MOST WERE LOST IN ', CREME), ('SUMMER AND AUTUMN', OCKER)), size=54, cy=420, sp=4)
    headline(fr, t, wort('really', 4) - .3, 1e9, (('WHAT REALLY DESTROYED IT', CREME), ('?', OCKER)), size=80, cy=530, sp=6)
    unterzeile(fr, t, T(5) - .1, 1e9, 'FOLLOW THE ARMY FROM DAY 1', cy=650, col=CREME, size=36)
    return fr


def s_niemen(t, lt, D):
    """Satz 7-9: Kapitel 1, 24. Juni 1812: Übergang über die Memel (Njemen); größtes Heer Europas, über 400.000."""
    k = ease3((t - T(7) - .8) / 3.0)
    v = ansicht_zw(Ansicht(54.0, 24.0, 90), V_WEST, k)
    a = fade(t, T(7) + .6, 1e9)
    lin = [(NIEMEN, (90, 120, 150), 6, 1, 1, False), (HINWEG[:3], OCKER, 6, ease((t - wort('crossing', 7) - .2) / 2.0), a, True)]
    pk = [ort('KOVNO', fade(t, wort('crossing', 7), 1e9), 'l', OCKER, t, 'KOVNO')]
    tx = [('RIVER NIEMEN', (55.35, 22.6), fade(t, wort('Niemen', 7) - .3, 1e9), (150, 180, 210), 26),
          ('RUSSIAN EMPIRE', (55.15, 25.4), fade(t, wort('Russian', 7) - .3, 1e9), CREME, 30)]
    fr = M.karte(v, [(RUSSLAND, ROT, fade(t, wort('Russian', 7) - .3, 1e9) * .7, None, .5)], lin, pk, texte=tx)
    pfeil_ende(fr, v, HINWEG[:3], ease((t - wort('crossing', 7) - .2) / 2.0), OCKER, a)
    kapitelkarte(fr, t, T(7) - .9, T(7) + 1.3, 1, 'THE CROSSING')
    headline(fr, t, T(7) + 1.4, E(7) + .3, 'JUNE 24, 1812', size=96, cy=170, sp=12)
    headline(fr, t, T(8) - .1, E(8) + .3, 'THE BIGGEST ARMY IN EUROPE', size=76, cy=170, sp=6)
    zaehler(fr, t, T(9) - .1, 1e9, 400000, 0, 1.4, '{:,.0f}', size=100, cy=170, suffix='+')
    unterzeile(fr, t, T(9) + .6, 1e9, 'MAIN ARMY  ·  HISTORIANS ESTIMATE', cy=255)
    return fr


def s_voelker(t, lt, D):
    """Satz 10-12: Viele keine Franzosen: Polen, Deutsche, Italiener, Niederländer, Schweizer. Warum so viele?"""
    fr = _dunkel((34, 26, 18))
    namen = [('Poles', 'POLES'), ('Germans', 'GERMANS'), ('Italians', 'ITALIANS'), ('Dutch', 'DUTCH'), ('Swiss', 'SWISS')]
    dy = Dyn(); labs = []
    for i, (tok, lab) in enumerate(namen):
        te = wort(tok, 11) - .3
        al = fade(t, te, 1e9)
        x = 400 + i * 280
        if al <= 0 and t > T(10) - .2:
            soldat(dy, x, 760, 3.0, 'steh', 0, 1, (60, 54, 48), int(200 * fade(t, T(10) - .2, 1e9)), hut='zweispitz' if i == 3 else 'tschako')
        if al > 0:
            soldat(dy, x, 760 - (1 - ease((t - te) / .5)) * 14, 3.0, 'steh', 0, 1, (150, 136, 112), int(255 * al), hut='zweispitz' if i == 3 else 'tschako')
            labs.append((lab, x, al))
    dy.draw(fr)
    for lab, x, al in labs: label(fr, lab, x, 820, al, OCKER, 32)
    headline(fr, t, T(10) - .1, 1e9 if t < T(12) - .2 else E(11) + .2, (('MANY WERE ', CREME), ('NOT FRENCH', OCKER)), size=84, cy=170, sp=8)
    unterzeile(fr, t, T(11) + .2, E(11) + .2, "FROM ALL OVER NAPOLEON'S EMPIRE", cy=255, col=CREME)
    headline(fr, t, T(12) - .1, 1e9, (('WHY SO MANY', CREME), ('?', OCKER)), size=90, cy=170, sp=10)
    return fr


def s_blockade(t, lt, D):
    """Satz 13-15: Kontinentalsperre gegen Großbritannien; 1810 macht der Zar nicht mehr mit; Napoleon will ihn zwingen."""
    v = ansicht_zw(V_EUROPA, Ansicht(53.0, 18.0, 30), ease3(lt / D))
    ab = fade(t, wort('Britain', 13) - .3, 1e9)
    ar = fade(t, T(14) - .2, 1e9)
    geb = [(BRITANNIEN, (70, 90, 130), ab, None, .5), (RUSSLAND, ROT, ar, None, .5)]
    pk = [ort('LONDON', ab, 'r', CREME), ort('PARIS', fade(t, T(13), 1e9), 'r', OCKER), ort('ST PETERSBURG', ar, 'r', CREME, None, 'ST PETERSBURG')]
    tx = [('BRITAIN', (55.8, -9.0), ab, CREME, 26), ('RUSSIA', (56.5, 38.0), ar, CREME, 30)]
    fr = M.karte(v, geb, (), pk, texte=tx)
    g = fade(t, wort('trade', 13) - .2, 1e9)
    if g > 0:   # Sperrlinie vor der Küste
        dy = Dyn()
        pts = [v.xy(*q) for q in [(43.0, -2.0), (46.5, -2.6), (48.6, -5.0), (50.4, 0.4), (51.6, 3.0), (53.8, 7.5), (57.5, 8.0)]]
        q = teil(pts, ease((t - wort('trade', 13)) / 1.6))
        for i in range(len(q) - 1):
            x0, y0 = q[i]; x1, y1 = q[i + 1]; n = max(1, int(math.dist(q[i], q[i + 1]) / 22))
            for j in range(n):
                if j % 2 == 0: dy.line([(x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n), (x0 + (x1 - x0) * (j + 1) / n, y0 + (y1 - y0) * (j + 1) / n)], OCKER, 5, int(255 * g))
        dy.draw(fr)
    headline(fr, t, T(13) - .1, E(13) + .3, 'NO TRADE WITH BRITAIN', size=80, cy=170, sp=8)
    unterzeile(fr, t, wort('Continental', 13) - .3, E(13) + .3, 'THE CONTINENTAL SYSTEM', cy=255)
    headline(fr, t, T(14) - .1, E(14) + .3, '1810', size=110, cy=170, sp=14)
    unterzeile(fr, t, T(14) + .3, E(14) + .3, 'TSAR ALEXANDER I STOPS FOLLOWING IT', cy=255, col=CREME)
    headline(fr, t, T(15) - .1, 1e9, (('FORCE HIM ', CREME), ('BACK', OCKER)), size=90, cy=170, sp=10)
    return fr


def s_plan(t, lt, D):
    """Satz 16-18: Plan: einmarschieren, eine Schlacht, Frieden in wenigen Wochen. Ein Problem: Die Russen kämpfen nicht."""
    fr = _dunkel((30, 24, 16))
    schritte = [('march', 'MARCH IN', 'pfeil'), ('battle', 'ONE BIG BATTLE', 'kanone'), ('peace', 'PEACE', 'brief')]
    for i, (tok, lab, ic) in enumerate(schritte):
        te = wort(tok, 16) - .3; al = fade(t, te, 1e9 if t < T(17) else E(16) + .3) if t < T(17) else fade(t, te, E(16) + .3)
        al = fade(t, te, E(17) + .3)
        if al <= 0: continue
        x = 560 + i * 400; up = (1 - ease((t - te) / .5)) * 14
        dy = Dyn()
        if ic == 'pfeil': dy.line([(x - 70, 560 + up), (x + 50, 560 + up)], CREME, 14, int(255 * al)); dy.poly([(x + 50, 530 + up), (x + 90, 560 + up), (x + 50, 590 + up)], CREME, int(255 * al))
        elif ic == 'kanone': kanone(dy, x + 10, 610 + up, 1.6, 1, CREME, int(255 * al))
        else: brief(dy, x, 560 + up, 1.1, PAPIER, int(255 * al))
        if i < 2: dy.line([(x + 130, 560), (x + 270, 560)], mix(OCKER, (0, 0, 0), .2), 4, int(200 * al))
        dy.draw(fr)
        label(fr, lab, x, 690 + up, al, OCKER, 32)
    headline(fr, t, T(16) - .1, E(16) + .3, "NAPOLEON'S PLAN", size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('weeks', 16) - .4, E(16) + .3, 'ALL WITHIN A FEW WEEKS', cy=255, col=CREME)
    headline(fr, t, T(17) - .1, 1e9, (('JUST ONE ', CREME), ('PROBLEM', OCKER)), size=90, cy=170, sp=10)
    b = fade(t, T(18) - .2, 1e9)
    if b > 0:
        dy = Dyn()
        for k in range(7): soldat(dy, 1300 + k * 70 + 220 * ease((t - T(18)) / 3), 760, 2.0, 'geh', t * 5 + k, 1, (60, 30, 28), int(255 * b), hut='muetze')
        dy.draw(fr)
        unterzeile(fr, t, T(18) - .1, 1e9, 'THE RUSSIANS DID NOT STAY TO FIGHT', cy=255, col=CREME)
    return fr


def s_rueckzug(t, lt, D):
    """Satz 19: Kapitel 2, die russischen Armeen ziehen sich tiefer ins Land zurück."""
    v = ansicht_zw(Ansicht(55.0, 27.5, 190), V_RUSS, ease3(lt / D))
    k = ease((t - T(19) - .2) / 3.2)
    ru = [(55.0, 25.6), (55.15, 27.8), (55.2, 30.3), (54.8, 32.2), (55.2, 34.4)]
    fr_ = [(54.9, 23.9), (54.69, 25.28), (55.14, 27.68), (55.19, 30.20)]
    lin = [(ru, (170, 70, 60), 7, k, 1, True), (fr_, OCKER, 6, k * .8, 1, True)]
    pk = [ort('VILNA', 1, 'u', CREME), ort('VITEBSK', fade(t, T(19) + 1, 1e9), 'o', CREME), ort('SMOLENSK', fade(t, T(19) + 2, 1e9), 'u', CREME),
          ort('MOSCOW', 1, 'r', OCKER)]
    fr = M.karte(v, [(RUSSLAND, ROT, .35, None, .3)], lin, pk, texte=[('RUSSIANS', (55.95, 33.2), fade(t, T(19) + .4, 1e9), (220, 120, 100), 28),
                                                                       ('NAPOLEON', (54.55, 28.6), fade(t, T(19) + .4, 1e9), OCKER, 28)])
    pfeil_ende(fr, v, ru, k, (170, 70, 60)); pfeil_ende(fr, v, fr_, k * .8, OCKER)
    kapitelkarte(fr, t, T(19) - .9, T(19) + 1.3, 2, 'THE EMPTY ROAD')
    headline(fr, t, T(19) + 1.4, 1e9, 'DEEPER AND DEEPER', size=90, cy=170, sp=10)
    return fr


def s_verbrannt(t, lt, D):
    """Satz 20-22: Felder, Dörfer und Vorräte verbrannt: verbrannte Erde. Die Armee brauchte viel Essen."""
    L = _bg(L_dorf_feuer, 'dorffeuer')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (40, -20))
    fr = bild(L, cam)
    RAUCH.draw(fr, t, .9, flick=False); FUNKEN.draw(fr, t, 1)
    dy = Dyn()
    for k in range(5): reiter(dy, 300 + k * 160 + 120 * ease(lt / D), 900, 1.0, t * 6 + k, 1, SIL, 255, 'kosak')
    dy.draw(fr)
    headline(fr, t, T(20) - .1, E(20) + .3, 'CROPS, VILLAGES, FOOD: BURNED', size=72, cy=170, sp=6)
    headline(fr, t, T(21) - .1, E(21) + .3, 'SCORCHED EARTH', size=100, cy=170, sp=12, col=OCKER)
    unterzeile(fr, t, T(21) + .5, E(21) + .3, 'LEAVE THE ENEMY NOTHING TO EAT', cy=255, col=CREME)
    headline(fr, t, T(22) - .1, 1e9, (('AND THE ARMY WAS ', CREME), ('HUNGRY', OCKER)), size=80, cy=170, sp=8)
    return fr


def s_wagen(t, lt, D):
    """Satz 23-27: Wagen mit Essen für wenige Wochen; Gewitter, Schlamm; ca. 10.000 Pferde tot; ohne Pferde keine Wagen, kein Brot."""
    sturm = t > T(24) - .3
    L = _bg(L_sturm if sturm else L_sommer, 'sturm' if sturm else 'sommer')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-40, -10))
    fr = bild(L, cam, stars_=False)
    stop = t > T(25)
    dy = Dyn()
    for k in range(3):
        (x, y), z = cam.scr(.8, 300 + k * 560 + (0 if stop else 60 * (t - T(23))), 900)
        wagen(dy, x, y, 1.7 * z, t, 1, SIL, 255, 0 if (stop and k != 1) else 1, 0 if stop else 1, rad_stop=stop)
    dy.draw(fr)
    if sturm:
        regen(fr, t, fade(t, T(24) - .3, 1e9, .6))
        blitz = max(0, 1 - abs(((t - T(24) - .3) % 3.1) - .1) * 8) if t < E(25) else 0
        if blitz > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (220, 225, 240, int(90 * blitz))))
        dy = Dyn(); dy.poly([(-10, 905), (W + 10, 895), (W + 10, 1080), (-10, 1080)], (48, 38, 30), int(200 * fade(t, T(24) + .5, 1e9))); dy.draw(fr)
    headline(fr, t, T(23) - .1, E(23) + .3, 'FOOD FOR ONLY A FEW WEEKS', size=76, cy=170, sp=6)
    unterzeile(fr, t, wort('keep', 23) - .3, E(23) + .3, 'AND THE WAGONS FELL BEHIND', cy=255, col=CREME)
    headline(fr, t, T(24) - .1, E(24) + .3, 'END OF JUNE: A HUGE STORM', size=76, cy=170, sp=6)
    zaehler(fr, t, wort('10', 25) - .2, E(25) + .3, 10000, 0, 1.2, '≈ {:,.0f}', size=100, cy=170)
    unterzeile(fr, t, wort('horses', 25) - .2, E(25) + .3, 'HORSES DIED WITHIN DAYS  ·  ESTIMATE', cy=255, col=CREME)
    a = fade(t, T(26) - .2, 1e9)
    if a > 0:
        dunkel_ueber(fr, a, 160)
        items = [('NO HORSES', T(26) - .2), ('NO WAGONS', wort('wagons', 27) - .3), ('NO BREAD', wort('bread', 27) - .3)]
        for i, (lab, te) in enumerate(items):
            al = fade(t, te, 1e9)
            label(fr, lab, 500 + i * 460, 540, al, OCKER if i == 2 else CREME, 44)
            if i < 2:
                dy = Dyn(); dy.line([(665 + i * 460, 540), (755 + i * 460, 540)], OCKER, 4, int(220 * fade(t, items[i + 1][1], 1e9))); dy.draw(fr)
    return fr


def s_hitze(t, lt, D):
    """Satz 28-30: Hitze im Juli, Staub, wenig sauberes Wasser; Tausende verlassen die Armee auf Nahrungssuche."""
    L = _bg(L_hitze, 'hitze')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (30, 0))
    fr = bild(L, cam)
    dy = Dyn()
    kolonne(dy, cam, .7, -200, 2100, 860, 22, t, .8, 4, 1, .4, tiefe=2)
    g = fade(t, T(30) - .2, 1e9)
    if g > 0:   # einzelne Männer gehen weg vom Weg
        for k in range(4):
            u = ease((t - T(30) - k * .3) / 3)
            soldat(dy, 380 + k * 380 + 40 * u, 870 + 60 * u, 1.3 * (1 + .2 * u), 'geh', t * 4 + k, 1 if k % 2 else -1, (40, 30, 26), int(255 * g * (1 - .6 * u)))
    dy.draw(fr)
    STAUB.draw(fr, t, 1.4, flick=False)
    headline(fr, t, T(28) - .1, E(29) + .3, 'JULY  ·  HEAT', size=96, cy=170, sp=12)
    unterzeile(fr, t, T(29) - .1, E(29) + .3, 'DUST AND LITTLE CLEAN WATER', cy=255, col=CREME)
    headline(fr, t, T(30) - .1, 1e9, (('THOUSANDS ', OCKER), ('LEFT TO FIND FOOD', CREME)), size=76, cy=170, sp=6)
    unterzeile(fr, t, wort('never', 30) - .3, 1e9, 'MANY NEVER CAME BACK', cy=255, col=CREME)
    return fr


def s_unsichtbar(t, lt, D):
    """Satz 31-36: Kapitel 3, der schlimmste Feind war zu klein zum Sehen: Läuse und Fleckfieber, Ruhr durch schlechtes Wasser; Ärzte wussten die Ursache nicht."""
    fr = _dunkel((40, 24, 14))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([760, 640, 1160, 900], fill=(240, 140, 60, 120))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    dy = Dyn()
    dy.poly([(-10, 840), (W + 10, 830), (W + 10, H), (-10, H)], (26, 22, 22))
    for q in range(6):
        fl = 50 + 26 * math.sin(t * 8 + q * 1.9)
        dy.poly([(910 + q * 18, 830), (920 + q * 18, 830 - fl), (930 + q * 18, 830)], (240, 150, 60), 230)
    for k, x in enumerate((380, 600, 1320, 1540)):   # Schlafende Soldaten unter Decken
        dy.poly([(x - 90, 840), (x - 70, 806), (x - 10, 796), (x + 60, 804), (x + 90, 840)], (16, 14, 16))
        dy.circ((x - 94, 822), 18, (16, 14, 16))
        dy.line([(x - 70, 806), (x - 10, 796), (x + 60, 804)], mix((16, 14, 16), KANTE, .75), 3)
    dy.draw(fr)
    FUNKEN.draw(fr, t, .6)
    zoom = fade(t, T(33) + .4, 1e9)
    if zoom > 0:
        dunkel_ueber(fr, zoom, 160)
        dy = Dyn(); dy.circ((960, 560), 230, (40, 36, 34), int(230 * zoom)); dy.draw(fr)
        dy = Dyn(); dy.line([(960 + 236 * math.cos(q), 560 + 236 * math.sin(q)) for q in np.linspace(0, 6.3, 70)], OCKER, 5, int(255 * zoom))
        laus(dy, 960, 560, 2.6 * (0.7 + .3 * ease((t - T(33) - .4) / .8)), CREME, int(255 * zoom), t); dy.draw(fr)
        label(fr, 'LOUSE  ·  ABOUT 3 MM', 960, 840, zoom, CREME, 28)
    headline(fr, t, T(31) - .1, E(31) + .3, (('NOT ONLY ', CREME), ('HUNGER', OCKER)), size=90, cy=170, sp=10)
    headline(fr, t, T(32) - .1, E(32) + .3, 'TOO SMALL TO SEE', size=96, cy=170, sp=12)
    headline(fr, t, T(33) - .1, E(33) + .3, 'LICE', size=110, cy=170, sp=14, col=OCKER)
    headline(fr, t, T(34) - .1, E(34) + .3, 'TYPHUS', size=110, cy=170, sp=14, col=OCKER)
    unterzeile(fr, t, T(34) + .3, E(34) + .3, 'A FEVER SPREAD BY LICE', cy=255, col=CREME)
    headline(fr, t, T(35) - .1, E(35) + .3, 'DYSENTERY', size=110, cy=170, sp=14, col=OCKER)
    unterzeile(fr, t, T(35) + .3, E(35) + .3, 'FROM BAD WATER  ·  A STOMACH DISEASE', cy=255, col=CREME)
    headline(fr, t, T(36) - .1, 1e9, 'NOBODY KNEW THE CAUSE', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(36) + .4, 1e9, 'DOCTORS COULD NOT STOP IT', cy=255, col=CREME)
    return fr


def s_vilnius(t, lt, D):
    """Satz 37-39: Woher wissen wir das? 2001 Massengrab in Vilnius; Zähne auf alte DNA untersucht."""
    if t < T(39) - .2:
        k = ease3((t - T(38) + .2) / 2.4)
        v = ansicht_zw(V_RUSS, Ansicht(54.69, 25.28, 900), k * .7)
        pk = [ort('VILNIUS', fade(t, T(38) - .2, 1e9), 'r', OCKER, t if t > T(38) else None, 'VILNIUS, LITHUANIA')]
        fr = M.karte(v, (), [(HINWEG, (90, 80, 70), 4, 1, .6, False)], pk)
        headline(fr, t, T(37) - .1, E(37) + .3, (('HOW DO WE KNOW', CREME), ('?', OCKER)), size=90, cy=170, sp=10)
        headline(fr, t, T(38) - .1, 1e9, '2001', size=110, cy=170, sp=14)
        unterzeile(fr, t, wort('builders', 38) - .3, 1e9, 'BUILDERS FIND A MASS GRAVE FROM 1812', cy=255, col=CREME)
        return fr
    fr = _dunkel((20, 26, 34))
    dy = Dyn(); zahn(dy, 700, 560, 3.0, (220, 212, 196))
    for kk in range(2):
        ph = kk * math.pi
        dy.line([(1180 + 200 * math.sin(v_ / 60 + t * .8 + ph), v_) for v_ in np.linspace(360, 780, 60)], (120, 150, 180) if kk else OCKER, 5, 230)
    for v_ in np.linspace(370, 770, 15):
        dy.line([(1180 + 200 * math.sin(v_ / 60 + t * .8), v_), (1180 + 200 * math.sin(v_ / 60 + t * .8 + math.pi), v_)], (90, 96, 104), 2, 200)
    dy.draw(fr)
    label(fr, 'TEETH', 700, 830, 1, OCKER, 32); label(fr, 'OLD DNA', 1180, 830, 1, OCKER, 32)
    headline(fr, t, T(39) - .1, 1e9, 'SCIENTISTS TEST THE TEETH', size=80, cy=170, sp=8)
    return fr


def s_dna(t, lt, D):
    """Satz 40-43: 2006 Fleckfieber und Schützengrabenfieber; 2025 zwei weitere; Krankheiten begleiteten die Armee bis Moskau; Mitte August Zehntausende verloren."""
    if t < T(42) - .2:
        fr = _dunkel((26, 22, 30))
        a = fade(t, T(40) - .2, 1e9); b = fade(t, T(41) - .2, 1e9)
        dy = Dyn()
        for i, (x, al) in enumerate(((560, a), (1360, b))):
            if al > 0: dy.poly([(x - 330, 380), (x + 330, 380), (x + 330, 800), (x - 330, 800)], (34, 30, 34), int(240 * al))
        dy.draw(fr)
        if a > 0:
            label(fr, '2006', 560, 440, a, OCKER, 64)
            label(fr, 'TYPHUS', 560, 560, a, CREME, 38); label(fr, 'TRENCH FEVER', 560, 630, a * fade(t, wort('trench', 40) - .3, 1e9), CREME, 38)
            label(fr, 'BOTH SPREAD BY LICE', 560, 730, a * fade(t, wort('lice', 40) - .3, 1e9), (170, 160, 140), 24)
        if b > 0:
            label(fr, '2025', 1360, 440, b, OCKER, 64)
            label(fr, 'RELAPSING FEVER', 1360, 560, b * fade(t, wort('fever', 41) - .3, 1e9), CREME, 38)
            label(fr, 'PARATYPHOID', 1360, 630, b * fade(t, wort('disease', 41) - .3, 1e9), CREME, 38)
            label(fr, 'LICE  ·  DIRTY FOOD AND WATER', 1360, 730, b * fade(t, wort('disease', 41) - .3, 1e9), (170, 160, 140), 24)
        headline(fr, t, T(40) - .1, 1e9, 'WHAT THE DNA SHOWED', size=84, cy=170, sp=8)
        return fr
    v = V_RUSS
    k = ease((t - T(42)) / 2.4)
    lin = [(HINWEG, OCKER, 6, k, 1, True)]
    pk = [ort('VILNA', 1, 'u', CREME), ort('SMOLENSK', fade(t, T(43) - .2, 1e9), 'u', CREME, t if t > T(43) else None), ort('MOSCOW', 1, 'r', OCKER)]
    fr = M.karte(v, [(RUSSLAND, ROT, .3, None, .3)], lin, pk)
    pfeil_ende(fr, v, HINWEG, k, OCKER)
    headline(fr, t, T(42) - .1, E(42) + .3, 'DISEASE MARCHED WITH THEM', size=80, cy=170, sp=8)
    unterzeile(fr, t, wort('Moscow', 42) - .4, E(42) + .3, 'ALL THE WAY TO MOSCOW', cy=255, col=CREME)
    headline(fr, t, T(43) - .1, 1e9, 'MID-AUGUST', size=100, cy=170, sp=12)
    unterzeile(fr, t, T(43) + .3, 1e9, 'TENS OF THOUSANDS LOST  ·  NO BIG BATTLE YET', cy=255)
    return fr


def s_borodino_karte(t, lt, D):
    """Satz 44-45: Kapitel 4, im September halten die Russen; 7. Sept. 1812, Borodino, über 100 km westlich von Moskau."""
    k = ease3((t - T(45) + .3) / 2.6)
    v = ansicht_zw(V_RUSS, V_MOSKAU, k)
    pk = [ort('MOSCOW', 1, 'r', CREME), ort('BORODINO', fade(t, wort('Borodino', 45) - .3, 1e9), 'o', OCKER, t if t > T(45) else None)]
    fr = M.karte(v, [(RUSSLAND, ROT, .3 * (1 - k), None, .3)], [(HINWEG, OCKER, 6, 1, 1, True)], pk)
    kapitelkarte(fr, t, T(44) - .9, T(44) + 1.3, 4, 'BORODINO')
    headline(fr, t, T(44) + 1.4, E(44) + .3, 'THE RUSSIANS STOP', size=90, cy=170, sp=10)
    headline(fr, t, T(45) - .1, 1e9, 'SEPTEMBER 7, 1812', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('kilometres', 45) - .4, 1e9, 'MORE THAN 100 KM WEST OF MOSCOW', cy=255, col=CREME)
    return fr


def s_schlacht(t, lt, D):
    """Satz 46-48: Wurde hier die Armee zerstört? Blutigster Tag der Napoleonischen Kriege; ca. 30.000 Tote und Verwundete bei Napoleon, mehr Russen."""
    L = _bg(L_herbst, 'herbst')
    cam = kamera(lt, D, 1.06, 1.0, (40, 0), (-40, -10))
    fr = bild(L, cam)
    PULVER.draw(fr, t, 1.0, flick=False)
    dy = Dyn(); rauch = Dyn()
    for k in range(5):
        (x, y), z = cam.scr(.8, 200 + k * 380, 880); kanone(dy, x, y, 1.5 * z, 1, SIL)
        rk = ((t * .7 + k * .37) % 1)
        if rk < .25: rauch.circ((x + 100 * z, y - 60 * z), 30 * z * (1 + rk * 4), (200, 190, 170), int(120 * (1 - rk * 4)))
    kolonne(dy, cam, .6, -200, 2100, 800, 26, t, .55, 7, 1, 0, tiefe=2)
    dy.draw(fr); rauch.draw(fr, blur=8)
    headline(fr, t, T(46) - .1, E(46) + .3, (('WAS THIS WHERE IT HAPPENED', CREME), ('?', OCKER)), size=72, cy=170, sp=6)
    headline(fr, t, T(47) - .1, E(47) + .3, 'THE BLOODIEST SINGLE DAY', size=80, cy=170, sp=8)
    unterzeile(fr, t, T(47) + .3, E(47) + .3, "OF ALL OF NAPOLEON'S WARS", cy=255, col=CREME)
    zaehler(fr, t, wort('30', 48) - .2, 1e9, 30000, 0, 1.2, '≈ {:,.0f}', size=100, cy=170)
    unterzeile(fr, t, wort('killed', 48) - .3, 1e9, "OF NAPOLEON'S MEN KILLED OR WOUNDED  ·  EVEN MORE RUSSIANS", cy=255, col=CREME, size=30)
    return fr


def balken(fr, x, y, w, h, anteil, col, a, lab, wert, sub=None):
    dy = Dyn()
    dy.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (30, 28, 30), int(220 * a))
    dy.poly([(x, y), (x + w * anteil, y), (x + w * anteil, y + h), (x, y + h)], col, int(255 * a)); dy.draw(fr)
    put(fr, sprite(((lab, CREME),), K.SANS, 30, 4), y - 30, a, cx=x, links=True)
    put(fr, sprite(((wert, OCKER),), K.SERIF, 40, 3), y + h / 2, a, cx=x + w + 30, links=True)
    if sub: put(fr, sprite(((sub, (170, 160, 140)),), K.SANS, 22, 3), y + h + 26, a, cx=x, links=True)


def s_zahlen(t, lt, D):
    """Satz 49-52: Schau auf die Zahlen: bei Borodino nur noch ca. 130.000, also fast 300.000 schon vorher weg. Die Schlacht zerstörte die Armee nicht."""
    fr = _dunkel((26, 22, 18))
    a = fade(t, T(49) - .2, 1e9)
    b = fade(t, T(50) - .2, 1e9); kb = ease((t - wort('130', 50) + .2) / 1.0)
    balken(fr, 360, 420, 1000, 70, ease((t - T(49)) / 1.0), BRAUN, a, 'JUNE 1812  ·  NIEMEN', '≈ 422,000')
    if b > 0: balken(fr, 360, 600, 1000, 70, 130 / 422 * kb, BRAUN, b, 'SEPTEMBER 7  ·  BORODINO', '≈ 130,000')
    c = fade(t, T(51) - .2, 1e9)
    if c > 0:
        x0 = 360 + 1000 * 130 / 422
        dy = Dyn(); kc = ease((t - T(51)) / 1.0)
        dy.poly([(x0, 600), (x0 + (1360 - x0) * kc, 600), (x0 + (1360 - x0) * kc, 670), (x0, 670)], ROT, int(200 * c))
        dy.line([(x0, 700), (1360, 700)], OCKER, 3, int(255 * c)); dy.line([(x0, 690), (x0, 710)], OCKER, 3, int(255 * c)); dy.line([(1360, 690), (1360, 710)], OCKER, 3, int(255 * c))
        dy.draw(fr)
        label(fr, '≈ 300,000 GONE BEFORE THE BATTLE', (x0 + 1360) / 2, 750, c, OCKER, 32)
        label(fr, 'SICK  ·  DEAD  ·  LOST  ·  LEFT TO GUARD THE ROAD', (x0 + 1360) / 2, 800, c * fade(t, wort('sick', 51) - .3, 1e9), CREME, 24)
    headline(fr, t, T(49) - .1, E(50) + .3, 'LOOK AT THE NUMBERS', size=84, cy=170, sp=8)
    headline(fr, t, T(51) - .1, E(51) + .3, 'BEFORE THE BATTLE', size=84, cy=170, sp=8)
    headline(fr, t, T(52) - .1, 1e9, (('THE BATTLE ', CREME), ('DID NOT ', OCKER), ('DESTROY IT', CREME)), size=76, cy=170, sp=6)
    return fr


def s_sieg(t, lt, D):
    """Satz 53-55: Napoleon gewinnt auf dem Papier; die Russen ziehen ab, der Weg nach Moskau ist frei. Schließt der Zar jetzt Frieden?"""
    L = _bg(L_herbst, 'herbst')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (60, -10))
    fr = bild(L, cam)
    dy = Dyn()
    (x, y), z = cam.scr(1.0, 600, 960); reiter(dy, x, y, 2.2 * z, 0, 1, SIL, 255, 'kaiser', 0)
    g = fade(t, T(54) - .2, 1e9)
    for k in range(8): soldat(dy, 1300 + k * 70 + 300 * ease((t - T(54)) / 4), 800, 1.0, 'geh', t * 5 + k, 1, (60, 30, 28), int(255 * g), hut='muetze')
    dy.draw(fr)
    headline(fr, t, T(53) - .1, E(53) + .3, (('NAPOLEON WON', CREME), ('  ·  ON PAPER', OCKER)), size=80, cy=170, sp=8)
    headline(fr, t, T(54) - .1, E(54) + .3, 'THE ROAD TO MOSCOW IS OPEN', size=76, cy=170, sp=6)
    headline(fr, t, T(55) - .1, 1e9, (('WILL THE TSAR MAKE PEACE', CREME), ('?', OCKER)), size=80, cy=170, sp=8)
    return fr


def s_moskau(t, lt, D):
    """Satz 56-59: Kapitel 5, 14. Sept.: Napoleon reitet in Moskau ein; erwartet die Schlüssel; niemand kommt; die meisten Menschen sind fort."""
    L = _bg(L_moskau, 'moskau')
    cam = kamera(lt, D, 1.08, 1.0, (0, -20), (0, 0))
    fr = bild(L, cam)
    dy = Dyn(); (x, y), z = cam.scr(1.0, 360, 980); kaiser(dy, x, y, 3.4 * z, 'steh', 0, 1, SIL, rim=KANTE); dy.draw(fr)
    kapitelkarte(fr, t, T(56) - .9, T(56) + 1.3, 5, 'MOSCOW')
    headline(fr, t, T(56) + 1.4, E(56) + .3, 'SEPTEMBER 14, 1812', size=90, cy=170, sp=10)
    headline(fr, t, T(57) - .1, E(57) + .3, 'WAITING FOR THE KEYS', size=84, cy=170, sp=8)
    headline(fr, t, T(58) - .1, 1e9, (('NOBODY ', OCKER), ('CAME', CREME)), size=100, cy=170, sp=12)
    unterzeile(fr, t, T(59) - .1, 1e9, 'MOST OF THE PEOPLE HAD LEFT', cy=255, col=CREME)
    return fr


def s_feuer(t, lt, D):
    """Satz 60-62: Noch in der Nacht brennt es überall; Gouverneur (Rostoptschin) gilt als Urheber, umstritten; nach 4 Tagen ca. 3/4 der Gebäude verbrannt."""
    L = _bg(L_moskau_feuer, 'moskaufeuer')
    cam = kamera(lt, D, 1.0, 1.1, (0, 0), (0, -30))
    fr = bild(L, cam)
    RAUCH.draw(fr, t, 1.0, flick=False); FUNKEN.draw(fr, t, 1.3)
    headline(fr, t, T(60) - .1, E(60) + .3, 'THAT SAME NIGHT: FIRE', size=84, cy=170, sp=8)
    headline(fr, t, T(61) - .1, E(61) + .3, 'ORDERED BY THE GOVERNOR?', size=80, cy=170, sp=8)
    unterzeile(fr, t, wort('argue', 61) - .5, E(61) + .3, 'FYODOR ROSTOPCHIN  ·  HISTORIANS STILL ARGUE', cy=255, col=CREME)
    a = fade(t, T(62) - .2, 1e9)
    if a > 0:
        k = ease((t - wort('3', 62) + .2) / 1.4)
        dunkel_ueber(fr, a, 150)
        dy = Dyn(); cx, cy = 960, 560
        dy.circ((cx, cy), 150, (30, 26, 26), int(220 * a))
        pts = [(cx, cy)] + [(cx + 150 * math.cos(-math.pi / 2 + q), cy + 150 * math.sin(-math.pi / 2 + q)) for q in np.linspace(0, 2 * math.pi * .75 * k, 50)]
        if k > 0: dy.poly(pts, (200, 90, 40), int(240 * a))
        dy.draw(fr)
        headline(fr, t, T(62) - .1, 1e9, '≈ 3/4 OF ALL BUILDINGS', size=84, cy=170, sp=8, col=OCKER)
        unterzeile(fr, t, T(62) + .2, 1e9, 'BURNED IN 4 DAYS', cy=255, col=CREME)
    return fr


def s_kreml(t, lt, D):
    """Satz 63-66: Napoleon im Kreml (alte Festung), Briefe an den Zaren; keine Antwort; 5 Wochen Warten, die Armee wird schwächer."""
    L = _bg(L_kreml, 'kreml')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -20))
    fr = bild(L, cam)
    dy = Dyn(); (x, y), z = cam.scr(.6, 960, 712); kaiser(dy, x, y, 1.5 * z, 'steh', 0, 1, (20, 16, 16)); dy.draw(fr)
    etikett(fr, t, T(63) - .1, E(63) + .3, 'THE KREMLIN, MOSCOW', 'THE OLD FORTRESS IN THE CITY CENTRE')
    a = fade(t, T(64) - .2, E(65) + .3)
    if a > 0:
        k = ease((t - T(64)) / 2.6)
        dy = Dyn(); brief(dy, 960 + 700 * k, 560 - 260 * math.sin(k * math.pi) * .6, 1.0 - .4 * k, PAPIER, int(255 * a * (1 - .7 * k)), k * .5); dy.draw(fr)
    headline(fr, t, T(64) - .1, E(64) + .3, 'LETTERS TO THE TSAR', size=84, cy=170, sp=8)
    headline(fr, t, T(65) - .1, E(65) + .3, (('NO ', OCKER), ('ANSWER', CREME)), size=100, cy=170, sp=12)
    b = fade(t, T(66) - .2, 1e9)
    if b > 0:
        n = min(5, int((t - T(66) + .2) / .35) + 1)
        for i in range(5):
            al = b * (1 if i < n else .2)
            put(fr, sprite(((f'WEEK {i + 1}', OCKER if i < n else (90, 84, 74)),), K.SANS, 28, 4), 860, al, cx=560 + i * 200)
        headline(fr, t, T(66) - .1, 1e9, '5 WEEKS OF WAITING', size=84, cy=170, sp=8)
        unterzeile(fr, t, wort('weaker', 66) - .4, 1e9, 'THE ARMY GETS WEAKER', cy=255, col=CREME)
    return fr


def s_abmarsch(t, lt, D):
    """Satz 67-70: 19. Okt.: Rückzug; ca. 100.000 Mann mit Tausenden Karren voller Beute; mildes, sonniges Herbstwetter; der Winter konnte sie noch nicht erwischt haben."""
    L = _bg(L_herbst, 'herbst')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (-40, 0))
    fr = bild(L, cam)
    dy = Dyn()
    kolonne(dy, cam, .7, -200, 2100, 860, 26, t, .75, 8, -1, .55, tiefe=2, wagen_jede=4)
    dy.draw(fr)
    sonne = fade(t, T(69) - .3, 1e9, .9)
    if sonne > 0:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(g)
        dd.ellipse([1460, 240, 1620, 400], fill=(250, 214, 150, int(230 * sonne))); g = g.filter(ImageFilter.GaussianBlur(4))
        fr.alpha_composite(g)
        fr.alpha_composite(Image.new('RGBA', (W, H), (255, 190, 110, int(26 * sonne))))
    headline(fr, t, T(67) - .1, E(67) + .3, 'OCTOBER 19, 1812', size=90, cy=170, sp=10)
    unterzeile(fr, t, wort('retreat', 67) - .4, E(67) + .3, 'THE RETREAT BEGINS', cy=255, col=CREME)
    zaehler(fr, t, T(68) - .1, E(68) + .3, 100000, 0, 1.2, '≈ {:,.0f}', size=100, cy=170)
    unterzeile(fr, t, wort('carts', 68) - .4, E(68) + .3, 'AND THOUSANDS OF CARTS FULL OF LOOT', cy=255, col=CREME)
    headline(fr, t, T(69) - .1, 1e9, 'MILD AUTUMN WEATHER', size=84, cy=170, sp=8)
    unterzeile(fr, t, T(70) - .1, 1e9, 'NO WINTER YET', cy=255, col=OCKER)
    return fr


def s_route_heim(t, lt, D):
    """Satz 71-75: Kapitel 6, Napoleon will südlich zurück; 24. Okt. Malojaroslawez, Russen blockieren; keine neue Schlacht; nach Norden auf die alte Straße."""
    v = ansicht_zw(V_MOSKAU, Ansicht(55.1, 34.8, 300), ease3((t - T(75) + .3) / 2.4))
    ks = ease((t - T(72) - .2) / 2.2)
    kn = ease((t - T(75) - .2) / 2.6)
    lin = [(HINWEG, (110, 90, 66), 6, 1, .8, False), (RUECKWEG_SUED, (200, 200, 210), 6, ks, 1, False)]
    if kn > 0: lin.append((RUECKWEG[:5], (200, 200, 210), 6, kn, 1, False))
    pk = [ort('MOSCOW', 1, 'r', CREME), ort('MALOYAROSLAVETS', fade(t, wort('Maloyaroslavets', 73) - .3, 1e9), 'l', OCKER, t if T(73) < t < T(75) else None),
          ort('MOZHAYSK', fade(t, T(75), 1e9), 'o', CREME), ort('BORODINO', .6 * (1 - fade(t, T(75) - .3, 1e9)), 'l', (150, 140, 120))]
    tx = [('SOUTHERN ROUTE', (54.75, 37.1), fade(t, T(72), E(74)), CREME, 24), ('THE OLD ROAD', (55.85, 34.6), fade(t, T(75) + .5, 1e9), OCKER, 26)]
    fr = M.karte(v, (), lin, pk, texte=tx)
    pfeil_ende(fr, v, RUECKWEG_SUED, ks, (200, 200, 210), 1, 22)
    if kn > 0: pfeil_ende(fr, v, RUECKWEG[:5], kn, (200, 200, 210), 1, 22)
    x = fade(t, wort('block', 73) - .2, E(74) + .3)
    if x > 0:
        cx, cy = v.xy(54.92, 36.62); dy = Dyn()
        dy.line([(cx - 30, cy - 30), (cx + 30, cy + 30)], (200, 60, 50), 9, int(255 * x)); dy.line([(cx - 30, cy + 30), (cx + 30, cy - 30)], (200, 60, 50), 9, int(255 * x)); dy.draw(fr)
    kapitelkarte(fr, t, T(71) - .9, T(71) + 1.3, 6, 'THE ROAD HOME')
    headline(fr, t, T(71) + 1.4, E(71) + .3, 'IT GETS WORSE', size=90, cy=170, sp=10)
    headline(fr, t, T(72) - .1, E(72) + .3, 'A SOUTHERN WAY HOME', size=84, cy=170, sp=8)
    headline(fr, t, T(73) - .1, E(73) + .3, 'OCTOBER 24  ·  BLOCKED', size=84, cy=170, sp=8)
    headline(fr, t, T(74) - .1, E(74) + .3, 'NO RISK OF ANOTHER BATTLE', size=80, cy=170, sp=8)
    headline(fr, t, T(75) - .1, 1e9, (('BACK ON THE ', CREME), ('SAME ROAD', OCKER)), size=84, cy=170, sp=8)
    return fr


def s_leer(t, lt, D):
    """Satz 76-78: Die Straße war im Sommer leergegessen: kein Essen, kein Gras; Kosaken greifen Nachzügler an."""
    L = _bg(L_herbst, 'herbst')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-50, -10))
    fr = bild(L, cam)
    dy = Dyn()
    for k in range(4):   # verbrannte Häuser (Ruinen)
        (x, y), z = cam.scr(.7, 260 + k * 480, 800)
        dy.poly([(x - 60 * z, y), (x - 60 * z, y - 50 * z), (x - 20 * z, y - 70 * z), (x + 10 * z, y - 40 * z), (x + 60 * z, y - 46 * z), (x + 60 * z, y)], (22, 18, 18))
    kolonne(dy, cam, .7, -200, 2100, 870, 20, t, .75, 9, -1, .35, tiefe=2, keep=.75)
    g = fade(t, T(78) - .2, 1e9)
    if g > 0:
        for k in range(3): reiter(dy, -200 + 700 * ease((t - T(78)) / 3) + k * 170, 980 - k * 20, 1.5, t * 7 + k, 1, (16, 14, 16), int(255 * g), 'kosak')
    dy.draw(fr)
    headline(fr, t, T(76) - .1, E(76) + .3, 'EATEN EMPTY IN THE SUMMER', size=80, cy=170, sp=8)
    iconreihe(fr, t, [('brot', 'NO FOOD', T(77) - .2), ('speicher', 'NO GRASS FOR HORSES', wort('grass', 77) - .3)], cy=420, s=1.2, b=E(77) + .3, abstand=460)
    headline(fr, t, T(78) - .1, 1e9, 'COSSACKS', size=100, cy=170, sp=12, col=OCKER)
    unterzeile(fr, t, T(78) + .3, 1e9, 'FAST RIDERS ATTACK ANYONE WHO FALLS BEHIND', cy=255, col=CREME)
    return fr


def s_winter(t, lt, D):
    """Satz 79-82: Anfang November schlägt das Wetter um; Schnee, nachts weit unter null; der Winter ist da; Pferde sterben, Wagen werden verbrannt."""
    L = _bg(L_winter, 'winter')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (40, -10))
    fr = bild(L, cam)
    dy = Dyn()
    kolonne(dy, cam, .7, -200, 2100, 860, 18, t, .75, 10, -1, .25, tiefe=2, mantel=True, keep=.6)
    dy.draw(fr)
    f = fade(t, T(82) - .2, 1e9)
    if f > 0:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(g)
        dd.ellipse([1250, 800, 1450, 960], fill=(240, 140, 60, int(150 * f))); g = g.filter(ImageFilter.GaussianBlur(50)); fr.alpha_composite(g)
        dy = Dyn(); wagen(dy, 1350, 960, 1.6, 0, 1, (16, 14, 16), 255, 0, 0, rad_stop=True)
        for q in range(5):
            fl = 30 + 18 * math.sin(t * 9 + q * 1.7)
            dy.poly([(1290 + q * 25, 900), (1302 + q * 25, 900 - fl), (1314 + q * 25, 900)], (240, 150, 60), int(230 * f))
        dy.draw(fr)
        FUNKEN.draw(fr, t, f * .8)
    SCHNEE_STARK.draw(fr, t, fade(t, T(80) - .4, 1e9, .9), flick=False)
    thermometer(fr, 1680, 380, 760, ease((t - T(80)) / 2.0), fade(t, T(80) - .2, E(81) + .3), 'FAR BELOW ZERO')
    headline(fr, t, T(79) - .1, E(79) + .3, 'EARLY NOVEMBER', size=96, cy=170, sp=12)
    headline(fr, t, T(80) - .1, E(80) + .3, 'SNOW AND FROST', size=96, cy=170, sp=12)
    headline(fr, t, T(81) - .1, E(81) + .3, (('NOW ', CREME), ('THE WINTER', OCKER), (' HAD COME', CREME)), size=84, cy=170, sp=8)
    headline(fr, t, T(82) - .1, 1e9, 'CARTS BURNED FOR WARMTH', size=80, cy=170, sp=8)
    return fr


def s_berezina(t, lt, D):
    """Satz 83-86: Ende November, Fluss Beresina; nicht fest zugefroren, Brücke zerstört; Pioniere bauen im eisigen Wasser 2 Holzbrücken; ein Teil kommt hinüber."""
    L = _bg(L_berezina, 'berezina')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = bild(L, cam)
    dy = Dyn()
    r = np.random.default_rng(4)
    for i in range(18):   # Eisschollen
        x = (r.uniform(-100, W + 100) + 30 * t) % (W + 200) - 100; y = r.uniform(710, 880)
        dy.poly([(x - 40, y), (x - 10, y - 8), (x + 46, y - 4), (x + 30, y + 8)], EIS, 200)
    b = fade(t, T(85) - .2, 1e9)
    for j, bx in enumerate((640, 1260)):
        kb = ease((t - T(85) - j * .8) / 3.0) if t > T(85) else 0
        if kb <= 0: continue
        n = 9
        for i in range(n):   # Böcke im Wasser
            y = 900 - i * 24
            if i / n > kb: break
            dy.line([(bx - 60 + i * 4, y), (bx - 60 + i * 4, y + 40)], (30, 24, 20), 6); dy.line([(bx + 60 - i * 4, y), (bx + 60 - i * 4, y + 40)], (30, 24, 20), 6)
            dy.line([(bx - 70 + i * 4, y), (bx + 70 - i * 4, y)], (60, 46, 34), 10)
        for k in range(3): soldat(dy, bx - 90 + k * 60, 860 - k * 40 * kb, 1.2, 'steh', 0, 1, (14, 12, 14), 255, muskete=False, tornister=False, hut='muetze')
    dy.draw(fr)
    SCHNEE.draw(fr, t, .7, flick=False)
    etikett(fr, t, T(83) - .1, E(84) + .3, 'RIVER BEREZINA', 'NOVEMBER 26-29, 1812')
    unterzeile(fr, t, T(84) - .1, E(84) + .3, 'NOT FROZEN SOLID  ·  BRIDGE DESTROYED', cy=255, col=CREME)
    headline(fr, t, T(85) - .1, E(85) + .3, '2 WOODEN BRIDGES', size=96, cy=170, sp=12)
    unterzeile(fr, t, wort('engineers', 85) - .3, E(85) + .3, 'BUILT BY ENGINEERS STANDING IN ICY WATER', cy=255, col=CREME)
    headline(fr, t, T(86) - .1, 1e9, (('PART ', OCKER), ('OF THE ARMY GOT ACROSS', CREME)), size=76, cy=170, sp=6)
    return fr


def s_heimweg(t, lt, D):
    """Satz 87-88: 5. Dez.: Napoleon verlässt die Armee im Schlitten nach Paris; Mitte Dezember überqueren die letzten den Njemen."""
    v = ansicht_zw(V_RUSS, Ansicht(53.5, 16.0, 44), ease3((t - T(87)) / 3.0) if t < T(88) - .2 else 1)
    if t > T(88) - .2: v = V_RUSS
    pk = [ort('SMORGON', 1, 'u', CREME)]
    lin = [(RUECKWEG, (200, 200, 210), 5, 1, .9, False)]
    if t < T(88) - .2:
        pk.append(ort('PARIS', fade(t, wort('Paris', 87) - .3, 1e9), 'r', OCKER))
        lin.append(([ORTE['SMORGON'], (54.0, 20.5), (52.5, 13.4), (50.5, 7.5), ORTE['PARIS']], OCKER, 5, ease((t - T(87) - .3) / 2.6), 1, True))
    else:
        pk.append(ort('KOVNO', 1, 'l', OCKER, t))
        lin.append((NIEMEN, (90, 120, 150), 6, 1, 1, False))
    fr = M.karte(v, [(RUSSLAND, ROT, .3, None, .3)], lin, pk)
    headline(fr, t, T(87) - .1, E(87) + .3, 'DECEMBER 5, 1812', size=90, cy=170, sp=10)
    unterzeile(fr, t, T(87) + .4, E(87) + .3, 'NAPOLEON LEAVES BY SLEDGE FOR PARIS', cy=255, col=CREME)
    headline(fr, t, T(88) - .1, 1e9, 'MID-DECEMBER', size=96, cy=170, sp=12)
    unterzeile(fr, t, T(88) + .3, 1e9, 'BACK ACROSS THE NIEMEN', cy=255, col=CREME)
    return fr


# ---------- Minard-Grafik (nach Charles Minard 1869, vereinfacht) ----------
MIN_X0, MIN_X1, MIN_Y = 220, 1700, 470
HIN = [(0, 422), (.08, 400), (.38, 175), (.50, 145), (.72, 127), (.85, 100), (1.0, 100)]   # Anteil Strecke, Tsd. Mann (Minard, Hauptheer)
ZURUECK = [(1.0, 100), (.85, 96), (.72, 87), (.62, 55), (.50, 37), (.40, 24), (.30, 20), (.24, 28), (.22, 12), (.14, 14), (.10, 12), (.06, 8), (0, 10)]
TEMP = [(.98, 0), (.82, 0), (.62, -11), (.48, -26), (.24, -14), (.18, -25), (.12, -30), (.08, -38)]   # °C, aus Réaumur umgerechnet


def _band(dy, pts, y_mitte, sc, col, a, k, rueck=False):
    if k <= 0: return
    xs = [MIN_X0 + p[0] * (MIN_X1 - MIN_X0) for p in pts]
    ws = [max(2.5, p[1] * sc) for p in pts]
    if rueck: xs, ws = xs, ws
    L = sum(abs(xs[i + 1] - xs[i]) for i in range(len(xs) - 1)) * k
    up, dn = [], []
    for i in range(len(xs)):
        up.append((xs[i], y_mitte - ws[i] / 2)); dn.append((xs[i], y_mitte + ws[i] / 2))
        if i < len(xs) - 1:
            d = abs(xs[i + 1] - xs[i])
            if L <= d:
                f = L / d if d else 0
                x = xs[i] + (xs[i + 1] - xs[i]) * f; w = ws[i] + (ws[i + 1] - ws[i]) * f
                up.append((x, y_mitte - w / 2)); dn.append((x, y_mitte + w / 2)); break
            L -= d
    dy.poly(up + dn[::-1], col, a)


def s_minard(t, lt, D):
    """Satz 89-98: Kapitel 7, Minards Karte 1869: dickes Band = Marsch nach Moskau (422.000 -> 100.000, Sommer/Herbst); schwarzes Band = Rückweg; Temperatur unten, Kälte erst im November; am Ende ca. 10.000."""
    fr = _dunkel((30, 26, 20))
    dy = Dyn(); dy.poly([(140, 300), (1780, 300), (1780, 930), (140, 930)], (196, 184, 156), int(255 * fade(t, T(90) - .2, 1e9))); dy.draw(fr)
    a = fade(t, T(90) - .2, 1e9)
    if a > 0:
        put(fr, sprite((('AFTER CHARLES MINARD, 1869  ·  SIMPLIFIED', (90, 76, 60)),), K.SANS, 22, 4, shadow=False), 912, a, cx=180, links=True)
        put(fr, sprite((('KOVNO', TINTE),), K.SANS, 22, 3, shadow=False), 650, a, cx=MIN_X0)
        put(fr, sprite((('MOSCOW', TINTE),), K.SANS, 22, 3, shadow=False), 650, a, cx=MIN_X1)
    kh = ease((t - wort('thick', 91) + .2) / 3.2) if t > T(91) - .3 else 0
    if t > T(93): kh = 1
    kr = ease((t - T(95) - .2) / 3.0) if t > T(95) - .2 else 0
    if t > T(98): kr = 1
    dy = Dyn()
    _band(dy, HIN, MIN_Y, .24, BRAUN, int(255 * a), kh)
    zr = [(1 - (1 - p[0]), p[1]) for p in ZURUECK]
    if kr > 0:   # Rückweg von rechts nach links zeichnen
        xs = [MIN_X0 + p[0] * (MIN_X1 - MIN_X0) for p in ZURUECK]; ws = [max(2.5, p[1] * .24) for p in ZURUECK]
        y = MIN_Y + 90; xend = MIN_X1 - (MIN_X1 - MIN_X0) * kr
        up, dn = [], []
        for i in range(len(xs)):
            if xs[i] < xend:
                w = ws[i - 1] + (ws[i] - ws[i - 1]) * (xs[i - 1] - xend) / max(1e-6, xs[i - 1] - xs[i])
                up.append((xend, y - w / 2)); dn.append((xend, y + w / 2)); break
            up.append((xs[i], y - ws[i] / 2)); dn.append((xs[i], y + ws[i] / 2))
        if len(up) > 1: dy.poly(up + dn[::-1], (20, 18, 18), int(255 * a))
    dy.draw(fr)
    if kh > 0:
        put(fr, sprite((('422,000', TINTE),), K.SERIF, 34, 2, shadow=False), MIN_Y - 80, a * fade(t, T(92) - .3, 1e9), cx=MIN_X0 + 60)
    if kh >= 1 or t > T(93) - .2:
        put(fr, sprite((('≈ 100,000', TINTE),), K.SERIF, 34, 2, shadow=False), MIN_Y - 50, a * fade(t, T(93) - .3, 1e9), cx=MIN_X1 - 70)
    s = fade(t, T(94) - .2, E(94) + .3)
    if s > 0:
        dy = Dyn(); dy.line([(MIN_X0 + 260, MIN_Y - 82), (MIN_X1 - 260, MIN_Y - 82)], ROT, 3, int(255 * s)); dy.draw(fr)
        put(fr, sprite((('JUNE TO SEPTEMBER  ·  SUMMER AND EARLY AUTUMN', ROT),), K.SANS, 24, 3, shadow=False), MIN_Y - 110, s, cx=(MIN_X0 + MIN_X1) / 2)
    tk = ease((t - T(96)) / 2.4) if t > T(96) - .2 else 0
    if tk > 0:   # Temperaturkurve unten
        y0 = 720; sc = 3.4
        dy = Dyn(); dy.line([(MIN_X0, y0), (MIN_X1, y0)], (120, 108, 90), 2, int(255 * a))
        pts = [(MIN_X0 + p[0] * (MIN_X1 - MIN_X0), y0 - p[1] * sc) for p in TEMP]
        q = teil(pts, tk)
        if len(q) > 1: dy.line(q, (60, 80, 120), 4, int(255 * a))
        dy.draw(fr)
        put(fr, sprite((('TEMPERATURE ON THE WAY BACK', (80, 70, 58)),), K.SANS, 22, 3, shadow=False), y0 - 30, a, cx=MIN_X1 - 220)
        put(fr, sprite((('0 °C', TINTE),), K.SANS, 22, 3, shadow=False), y0, a, cx=MIN_X0 - 40)
        nov = fade(t, wort('November', 97) - .3, 1e9)
        put(fr, sprite((('NOV 14: −26 °C', (40, 60, 100)),), K.SANS, 22, 3, shadow=False), y0 + 26 * sc + 28, nov, cx=MIN_X0 + .48 * (MIN_X1 - MIN_X0))
        put(fr, sprite((('DEC 7: −38 °C', (40, 60, 100)),), K.SANS, 22, 3, shadow=False), y0 + 38 * sc - 10, nov * tk, cx=MIN_X0 + .08 * (MIN_X1 - MIN_X0) + 250)
    e = fade(t, T(98) - .2, 1e9)
    if e > 0: put(fr, sprite((('≈ 10,000', (20, 18, 18)),), K.SERIF, 34, 2, shadow=False), MIN_Y + 128, e, cx=MIN_X0 + 70)
    kapitelkarte(fr, t, T(89) - .9, T(89) + 1.3, 7, 'THE ANSWER')
    headline(fr, t, T(89) + 1.4, E(89) + .3, (('WHAT REALLY DESTROYED IT', CREME), ('?', OCKER)), size=76, cy=170, sp=6)
    headline(fr, t, T(90) - .1, E(90) + .3, 'CHARLES MINARD, 1869', size=84, cy=170, sp=8)
    headline(fr, t, T(91) - .1, E(91) + .3, 'THE MARCH TO MOSCOW', size=84, cy=170, sp=8)
    headline(fr, t, T(92) - .1, E(93) + .3, (('422,000 ', OCKER), ('→ 100,000', CREME)), size=96, cy=170, sp=8)
    headline(fr, t, T(94) - .1, E(94) + .3, 'BEFORE ANY WINTER', size=90, cy=170, sp=10, col=OCKER)
    headline(fr, t, T(95) - .1, E(95) + .3, 'THE WAY BACK', size=90, cy=170, sp=10)
    headline(fr, t, T(96) - .1, E(97) + .3, (('THE DEEP COLD: ', CREME), ('NOVEMBER', OCKER)), size=84, cy=170, sp=8)
    headline(fr, t, T(98) - .1, 1e9, (('≈ 10,000 ', OCKER), ('MEN OF THE MAIN ARMY', CREME)), size=72, cy=170, sp=6)
    return fr


def s_antwort(t, lt, D):
    """Satz 99-101: Antwort: Hunger, Hitze, Krankheit und die endlose Entfernung; der Winter begann die Katastrophe nicht, er beendete sie."""
    fr = _dunkel((30, 22, 16))
    items = [('brot', 'HUNGER', wort('hunger', 99) - .2), ('sonne', 'HEAT', wort('heat', 99) - .2), ('laus', 'DISEASE', wort('disease', 99) - .2),
             ('weg', 'DISTANCE', wort('distance', 99) - .2)]
    for i, (ic, lab, te) in enumerate(items):
        al = fade(t, te, E(99) + .5)
        if al <= 0: continue
        x = 960 + (i - 1.5) * 360; up = (1 - ease((t - te) / .5)) * 14; y = 520 + up
        dy = Dyn()
        if ic == 'brot': K.icon(dy, 'brot', x, y, 1.4, CREME, int(235 * al))
        elif ic == 'sonne':
            dy.circ((x, y), 34, CREME, int(235 * al))
            for q in range(8): dy.line([(x + 46 * math.cos(q * .785), y + 46 * math.sin(q * .785)), (x + 66 * math.cos(q * .785), y + 66 * math.sin(q * .785))], CREME, 6, int(235 * al))
        elif ic == 'laus': laus(dy, x, y, 1.1, CREME, int(235 * al), t)
        else:
            dy.line([(x - 70, y + 30), (x - 20, y - 10), (x + 20, y + 10), (x + 70, y - 30)], CREME, 7, int(235 * al))
            dy.poly([(x + 70, y - 46), (x + 86, y - 22), (x + 58, y - 20)], CREME, int(235 * al))
        dy.draw(fr)
        label(fr, lab, x, y + 110, al, OCKER, 34)
    headline(fr, t, T(99) - .1, E(99) + .3, (('BEFORE ', CREME), ('THE WINTER', OCKER), (' CAME', CREME)), size=84, cy=170, sp=8)
    headline(fr, t, T(100) - .1, 1e9, 'THE WINTER DID NOT START IT', size=80, cy=440, sp=8)
    headline(fr, t, T(101) - .1, 1e9, (('IT ', CREME), ('FINISHED', OCKER), (' IT', CREME)), size=110, cy=580, sp=12)
    return fr


def s_bulletin(t, lt, D):
    """Satz 102-107: Warum gibt man dem Winter die Schuld? Napoleon selbst: Bericht vom 3. Dez. 1812 (29. Bulletin) in den Zeitungen; er gab der Kälte die Schuld."""
    fr = _dunkel((34, 26, 16))
    a = fade(t, T(104) - .2, 1e9)
    if a > 0:
        k = ease((t - T(104)) / .8)
        dy = Dyn(); x0, y0 = 620, 340 + (1 - k) * 40
        dy.poly([(x0, y0), (x0 + 680, y0), (x0 + 680, y0 + 560), (x0, y0 + 560)], PAPIER, int(255 * a))
        dy.line([(x0 + 40, y0 + 120), (x0 + 640, y0 + 120)], TINTE, 3, int(255 * a))
        for i in range(9):
            y = y0 + 300 + i * 26
            if y > y0 + 530: break
            dy.line([(x0 + 40, y), (x0 + (640 if i % 3 else 520), y)], mix(PAPIER, TINTE, .45), 3, int(255 * a))
        dy.draw(fr)
        put(fr, sprite((('29TH BULLETIN', TINTE),), K.SERIF, 52, 3, shadow=False), y0 + 70, a, cx=x0 + 340)
        put(fr, sprite((('OF THE GRAND ARMY  ·  3 DECEMBER 1812', mix(TINTE, PAPIER, .3)),), K.SANS, 22, 3, shadow=False), y0 + 150, a, cx=x0 + 340)
        c = fade(t, T(105) - .2, 1e9)
        if c > 0:
            put(fr, sprite((('"THE COLD"', ROT),), K.SERIF, 64, 3, shadow=False), y0 + 228, c, cx=x0 + 340)
            dy = Dyn(); dy.line([(x0 + 160 + i, y0 + 262) for i in range(0, 360, 20)], ROT, 4, int(255 * c * ease((t - T(105)) / .6))); dy.draw(fr)
    headline(fr, t, T(102) - .1, E(102) + .3, (('WHY BLAME THE WINTER', CREME), ('?', OCKER)), size=84, cy=170, sp=8)
    headline(fr, t, T(103) - .1, E(103) + .3, 'NAPOLEON HIMSELF', size=96, cy=170, sp=12, col=OCKER)
    headline(fr, t, T(104) - .1, E(104) + .3, 'A REPORT FOR THE NEWSPAPERS', size=76, cy=170, sp=6)
    headline(fr, t, T(105) - .1, E(105) + .3, 'HE BLAMED THE COLD', size=90, cy=170, sp=10)
    headline(fr, t, T(106) - .1, E(106) + .3, 'EASIER THAN BLAMING HIS PLAN', size=76, cy=170, sp=6)
    unterzeile(fr, t, T(106) + .3, E(106) + .3, 'WHAT MANY HISTORIANS THINK', cy=255, col=CREME)
    headline(fr, t, T(107) - .1, 1e9, (('A LEGEND ', OCKER), ('IS BORN', CREME)), size=96, cy=170, sp=12)
    return fr


def s_thron(t, lt, D):
    """Satz 108: Innerhalb von 2 Jahren verliert Napoleon den Thron (1814)."""
    L = _bg(L_kreml, 'kreml')
    fr = _dunkel((26, 22, 30))
    dy = Dyn(); hc = kaiser(dy, 960, 900, 4.0, 'steh', 0, 1, SIL, rim=KANTE)
    k = ease((t - T(108) - .4) / 1.4)
    kx, ky = hc[0] + 160 * k, hc[1] - 110 + 420 * k ** 2
    dy.poly([(kx - 50, ky), (kx + 50, ky), (kx + 56, ky - 46), (kx + 24, ky - 20), (kx, ky - 54), (kx - 24, ky - 20), (kx - 56, ky - 46)], OCKER, int(255 * (1 - .5 * k)))
    dy.draw(fr)
    headline(fr, t, T(108) - .1, 1e9, '1814', size=110, cy=170, sp=14)
    unterzeile(fr, t, T(108) + .3, 1e9, 'NAPOLEON LOSES HIS THRONE', cy=255, col=CREME)
    return fr


def s_ausblick(t, lt, D):
    """Satz 109-110: Nächstes Video: der Schwarze Tod 1347; Abo-Hinweis."""
    fr = _dunkel((26, 20, 24))
    dy = Dyn()
    for k in range(8):
        x = 300 + k * 190; h = 120 + (k % 3) * 40
        dy.poly([(x - 50, 860), (x - 50, 860 - h), (x, 860 - h - 50), (x + 50, 860 - h), (x + 50, 860)], (20, 18, 20))
    dy.draw(fr)
    headline(fr, t, T(109) - .2, E(109) + .3, (('NEXT  ', OCKER), ('THE BLACK DEATH', CREME)), size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('1347', 109) - .4, E(109) + .3, 'THE PLAGUE THAT SWEPT ACROSS EUROPE  ·  1347', cy=255, col=CREME)
    al = fade(t, T(110) - .3, 1e9, .5)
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
    (st(7, 1.0), s_niemen, ('dunkel', 1.0)),
    (st(10), s_voelker, ('wipe', .6)),
    (st(13), s_blockade, ('fade', .7)),
    (st(16), s_plan, ('wipe', .6)),
    (st(19, 1.0), s_rueckzug, ('dunkel', 1.0)),
    (st(20), s_verbrannt, ('fade', .7)),
    (st(23), s_wagen, ('wipe', .6)),
    (st(28), s_hitze, ('fade', .7)),
    (st(31, 1.0), s_unsichtbar, ('dunkel', 1.0)),
    (st(37), s_vilnius, ('iris', .8)),
    (st(40), s_dna, ('wipe', .6)),
    (st(44, 1.0), s_borodino_karte, ('dunkel', 1.0)),
    (st(46), s_schlacht, ('fade', .7)),
    (st(49), s_zahlen, ('wipe', .6)),
    (st(53), s_sieg, ('fade', .7)),
    (st(56, 1.0), s_moskau, ('dunkel', 1.0)),
    (st(60), s_feuer, ('fade', .7)),
    (st(63), s_kreml, ('iris', .8)),
    (st(67), s_abmarsch, ('fade', .7)),
    (st(71, 1.0), s_route_heim, ('dunkel', 1.0)),
    (st(76), s_leer, ('wipe', .6)),
    (st(79), s_winter, ('fade', .8)),
    (st(83), s_berezina, ('iris', .8)),
    (st(87), s_heimweg, ('fade', .7)),
    (st(89, 1.0), s_minard, ('dunkel', 1.0)),
    (st(99), s_antwort, ('fade', .7)),
    (st(102), s_bulletin, ('wipe', .6)),
    (st(108), s_thron, ('fade', .7)),
    (st(109, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('sommer', L_sommer), ('hitze', L_hitze), ('sturm', L_sturm), ('herbst', L_herbst), ('winter', L_winter), ('dorffeuer', L_dorf_feuer),
                 ('moskau', L_moskau), ('moskaufeuer', L_moskau_feuer), ('kreml', L_kreml), ('berezina', L_berezina)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
