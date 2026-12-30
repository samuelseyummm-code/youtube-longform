"""Video 10: Pompeii - The City Frozen in Time - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/10_pompeji/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import bild as K
from kit import karte as KA
from kit.karte import teil
from kit.bild import (W, H, MX, MY, P, _p, Dyn, place, grund, kamera, sky, stars, ridge_pts, ridge, figur,
                      Particles, headline, unterzeile, etikett, kapitelkarte, zaehler, stempel, iconreihe,
                      sprite, put, fade, ease, ease3, mix, GLUT, KANTE, FENSTER, SIL, VORN, CREME, OCKER, GOLD, ROT, MOND)

HERE = os.path.dirname(os.path.abspath(__file__))
K.init(HERE)
T = lambda i: K.satz(i)[0]
E = lambda i: K.satz(i)[1]


def wort(token, i, nth=0):
    """Wortzeit; fehlt das Wort (andere Schreibung), dann Satzanfang + kleiner Versatz."""
    try: return K.wort(token, i, nth)
    except KeyError:
        print('WARNUNG Wort fehlt:', token, i, file=sys.stderr); return T(i) + .3


def st(i, vor=.35): return T(i) - vor


# ---------- Farben (innerhalb der Marke) ----------
MITTAG = [(0, (26, 26, 32)), (360, (74, 66, 66)), (620, (160, 120, 80)), (720, (192, 146, 92))]
ASCHE = [(0, (14, 13, 15)), (380, (34, 30, 30)), (640, (66, 50, 40)), (720, (84, 62, 44))]
NACHT = [(0, (8, 9, 13)), (420, (20, 21, 28)), (640, (40, 34, 36)), (720, (56, 44, 42))]
GLUTNACHT = [(0, (12, 10, 12)), (380, (40, 24, 22)), (620, (110, 54, 32)), (720, (150, 74, 38))]
HEUTE = [(0, (10, 12, 18)), (420, (26, 28, 38)), (640, (70, 56, 50)), (720, (96, 72, 54))]
PAPIER, TINTE = (196, 182, 152), (52, 42, 34)
MAUER, MAUER_D, ZIEGEL = (92, 80, 68), (62, 54, 48), (110, 62, 44)
BERG, BERG_G = (46, 40, 38), (52, 56, 42)
MEER_C, MEER_H = (28, 36, 46), (60, 74, 88)
BIMS = (150, 144, 132)
GIPS = (200, 192, 176)


def kap(fr, t, a, b, nr, titel):
    """Kapitelkarte mit kräftiger Abdunklung, damit nichts durchscheint."""
    k = fade(t, a, b, .5, .6)
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(170 * k))))
    kapitelkarte(fr, t, a, b, nr, titel)


def KAP(i): return T([8, 19, 27, 37, 52, 62, 77, 93][i])


def dunkel_ueber(fr, k, a=150):
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(a * min(1, k)))))


def _dunkel(warm=(30, 20, 12)):
    fr = Image.new('RGBA', (W, H), (18, 16, 18, 255))
    a = np.asarray(fr).astype(np.float32); a[..., :3] += KA._noise()[..., None] * 8
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([360, 160, 1560, 1000], fill=255); g = g.filter(ImageFilter.GaussianBlur(160))
    a[..., :3] += (np.asarray(g, np.float32)[..., None] / 255) * np.array(warm); return Image.fromarray(a.clip(0, 255).astype(np.uint8))


_DK = {}


def dunkel_bg(warm=(30, 20, 12)):
    if warm not in _DK: _DK[warm] = _dunkel(warm)
    return _DK[warm].copy()


def label(fr, text, x, y, al, col=CREME, size=30, font=None):
    put(fr, sprite(((text, col),), font or K.SANS, size, 4), y, al, cx=x)


def glow(fr, x, y, rx, ry, col, a, blur=60):
    if a <= 0: return
    g = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([(x - rx) / 4, (y - ry) / 4, (x + rx) / 4, (y + ry) / 4], fill=col + (int(255 * min(1, a)),))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BILINEAR))


def kopfband(fr, a=120):
    """Dunkles Band oben, damit Überschriften auf hellen Flächen lesbar bleiben."""
    y = np.arange(H, dtype=np.float32)[:, None]
    g = np.clip(1 - (y - 210) / 140, 0, 1) * a * np.ones((1, W), np.float32)
    lay = Image.new('RGBA', (W, H), (8, 8, 10, 0)); lay.putalpha(Image.fromarray(g.astype(np.uint8))); fr.alpha_composite(lay)


def tafel_bg(fr, x0, y0, x1, y1, a, col=(16, 15, 17), rand=GOLD):
    if a <= 0: return
    dy = Dyn(); dy.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, int(225 * a))
    for p0, p1 in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): dy.line([p0, p1], rand, 2, int(200 * a))
    dy.draw(fr)


def pfeil_linie(fr, pts, k, col=OCKER, a=1.0, w=7, gr=24):
    if a <= 0 or k <= 0: return
    q = teil(pts, k)
    if len(q) < 2: return
    dy = Dyn(); dy.line(q, col, w, int(255 * a)); dy.draw(fr)
    (x0, y0), (x1, y1) = q[-2], q[-1]
    an = math.atan2(y1 - y0, x1 - x0)
    dy = Dyn(); dy.poly([(x1 + gr * math.cos(an), y1 + gr * math.sin(an)), (x1 + gr * .8 * math.cos(an + 2.3), y1 + gr * .8 * math.sin(an + 2.3)),
                         (x1 + gr * .8 * math.cos(an - 2.3), y1 + gr * .8 * math.sin(an - 2.3))], col, int(255 * a)); dy.draw(fr)


# ===================== Figuren und Dinge =====================
def roemer(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, rim=None, last=False, hand=None):
    """Römer in Tunika (figur mit Rock)."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, a=a, rim=rim, hand=hand)
    if last:   # Bündel auf dem Rücken
        dy.circ((x - dirn * 12 * s, y - 70 * s), 13 * s, col, a)
    return hc


def frau(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, kind=False):
    """Römerin: langes Gewand, Tuch über dem Kopf."""
    hc = figur(dy, x, y, s, pose, ph, dirn, col, kilt=False, a=a)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    dy.poly([F(-8, -76), F(8, -76), F(17, -2), F(-16, -2)], col, a)
    dy.poly([(hc[0] - 10 * s, hc[1] - 2 * s), (hc[0] + 9 * s, hc[1] - 10 * s), (hc[0] - dirn * 14 * s, hc[1] + 22 * s)], col, a)
    if kind: figur(dy, x + dirn * 22 * s, y, s * .55, pose, ph + 1, dirn, col, a=a)
    return hc


def kissenmann(dy, x, y, s, ph, dirn=1, col=SIL, a=255):
    hc = figur(dy, x, y, s, 'geh', ph, dirn, col, a=a)
    dy.poly([(hc[0] - 16 * s, hc[1] - 6 * s), (hc[0] + 16 * s, hc[1] - 6 * s), (hc[0] + 13 * s, hc[1] - 18 * s), (hc[0] - 13 * s, hc[1] - 18 * s)], col, a)


def galeere(dy, x, y, s, t=0., col=(24, 20, 20), a=255, dirn=1, segel=True, ruder=True, schief=0.):
    """Kriegsschiff (Seitenansicht), aus Video 2."""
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


def pferd(dy, x, y, s, ph, col=SIL, a=255, dirn=1):
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    for k, (lx, off) in enumerate(((-30, 0), (-20, math.pi), (24, math.pi), (34, 0))):
        sw = math.sin(ph + off) * 12
        dy.line([F(lx, -46), F(lx + sw * .6, -24), F(lx + sw, 0)], col, 6 * s, a)
    dy.poly([F(-40, -48), F(-36, -66), F(30, -68), F(42, -52), F(30, -42), F(-34, -42)], col, a)
    dy.poly([F(30, -66), F(50, -96), F(66, -94), F(70, -84), F(52, -74), F(42, -54)], col, a)
    dy.line([F(-40, -62), F(-58, -40)], col, 5 * s, a)


def vesuv_form(p, cx, base, w, h, col, rim=None, gruen=None, rauch=False):
    """Berg vor 79: breiter Kegel mit flacher Kuppe."""
    pts = [(cx - w, base), (cx - w * .55, base - h * .45), (cx - w * .22, base - h * .92), (cx - w * .08, base - h), (cx + w * .1, base - h * .98),
           (cx + w * .3, base - h * .75), (cx + w * .6, base - h * .35), (cx + w, base)]
    p.poly(pts, col)
    if rim: p.line(pts[1:-1], rim, 2)
    if gruen:   # Weinberge: Reihen von Punkten an den Hängen
        r = np.random.default_rng(4)
        for j in range(9):
            yy = base - h * (.08 + j * .07)
            hw = w * (1 - (base - yy) / h * .85) * .8
            for xx in np.arange(cx - hw, cx + hw, 22):
                p.ell(xx + r.uniform(-4, 4), yy + r.uniform(-3, 3), 6, 4, gruen)


def roemhaus(p, x, base, w, h, col, seed=0, saeulen=False):
    r = np.random.default_rng(seed)
    p.rect(x, base - h, x + w, base, col)
    p.poly([(x - 10, base - h), (x + w + 10, base - h), (x + w * .5, base - h - 34)], mix(col, ZIEGEL, .5))
    p.line([(x - 10, base - h), (x + w * .5, base - h - 34), (x + w + 10, base - h)], mix(ZIEGEL, KANTE, .3), 2)
    for xx in range(int(x + 24), int(x + w - 28), 54):
        if r.random() < .6: p.rect(xx, base - h + 30, xx + 18, base - h + 56, (20, 18, 20))
    p.rect(x + w * .4, base - 70, x + w * .6, base, (18, 16, 18))
    if saeulen:
        for k in range(4): p.rect(x + 12 + k * (w - 34) / 3, base - h + 4, x + 22 + k * (w - 34) / 3, base, mix(col, (230, 220, 200), .25))


def strasse_haeuser(p, base, seed, col, hmin=150, hmax=250):
    r = np.random.default_rng(seed); x = -MX
    while x < W + MX:
        w = r.uniform(170, 280); h = r.uniform(hmin, hmax)
        roemhaus(p, x, base, w, h, mix(col, (0, 0, 0), r.uniform(0, .25)), int(x + MX) + seed, r.random() < .25)
        x += w + r.uniform(4, 30)


def pinienwolke(fr, x, y, k, hoehe=560, breite=430, col=(70, 62, 60), hell=(150, 132, 116), a=1.0, kollaps=0.0, seed=1):
    """Plinianische Säule: Stamm und schirmförmige Krone. k: Wachstum 0..1. kollaps: Säule sackt zusammen (0..1)."""
    if k <= 0 or a <= 0: return
    q = 4; img = Image.new('RGBA', (W // q, H // q), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    r = np.random.default_rng(seed)
    hh = hoehe * ease(min(1, k * 1.4)) * (1 - .45 * kollaps)
    n = 26
    for i in range(n):
        u = i / (n - 1)
        if u * hoehe > hh: break
        cy = y - u * hh; rr = 34 + 40 * u + r.uniform(-6, 6)
        cx = x + r.uniform(-10, 10) + 30 * u
        c = mix(col, hell, .25 + .5 * r.random())
        d.ellipse([(cx - rr) / q, (cy - rr) / q, (cx + rr) / q, (cy + rr) / q], fill=c + (230,))
    kr = ease((k - .45) / .55) * (1 - .5 * kollaps)
    if kr > 0:
        top = y - hh
        for i in range(30):
            ang = r.uniform(-1, 1); dist = breite * kr * r.uniform(.2, 1) * (1 if ang > -2 else 1)
            cx = x + 40 + dist * ang * 1.1 + 90 * kr; cy = top + r.uniform(-50, 40) * kr
            rr = (60 + r.uniform(0, 60)) * (.5 + .5 * kr)
            c = mix(col, hell, r.random() * .7)
            d.ellipse([(cx - rr) / q, (cy - rr * .7) / q, (cx + rr) / q, (cy + rr * .7) / q], fill=c + (220,))
    if kollaps > 0:   # Glutwolke rollt an beiden Hängen hinab
        for i in range(70):
            u = r.uniform(0, 1); side = -1 if i % 2 else 1
            ddx = 40 + 900 * kollaps * u; cx = x + side * ddx; cy = y + 40 + ddx * .55 - r.uniform(0, 90) * (.4 + u)
            rr = (50 + 90 * u) * (.6 + .4 * kollaps)
            c = mix((120, 70, 44), (176, 130, 100), r.random())
            d.ellipse([(cx - rr) / q, (cy - rr * .75) / q, (cx + rr) / q, (cy + rr * .75) / q], fill=c + (int(225 * min(1, kollaps * 3)),))
    img = img.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    if a < 1: img.putalpha(img.getchannel('A').point(lambda v: int(v * a)))
    fr.alpha_composite(img)


def schriftrolle(fr, cx, cy, w, h, a, zeilen=9, k=1.0, col=PAPIER):
    if a <= 0: return
    dy = Dyn(); dy.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], col, int(245 * a))
    for yy in (cy - h / 2, cy + h / 2):
        dy.poly([(cx - w / 2 - 18, yy - 14), (cx + w / 2 + 18, yy - 14), (cx + w / 2 + 18, yy + 14), (cx - w / 2 - 18, yy + 14)], mix(col, (90, 70, 50), .5), int(255 * a))
    r = np.random.default_rng(int(w + h))
    for j in range(zeilen):
        if j / zeilen > k: break
        yy = cy - h / 2 + 40 + j * (h - 80) / max(1, zeilen - 1)
        ww = (w - 80) * r.uniform(.7, 1)
        dy.line([(cx - w / 2 + 40, yy), (cx - w / 2 + 40 + ww, yy)], TINTE, 4, int(200 * a))
    dy.draw(fr)


def thermometer(fr, x, y0, y1, k, a, col=GLUT):
    if a <= 0: return
    dy = Dyn(); dy.line([(x, y0), (x, y1)], (60, 56, 56), 34, int(255 * a)); dy.circ((x, y1 + 26), 34, (60, 56, 56), int(255 * a))
    dy.circ((x, y1 + 26), 24, col, int(255 * a)); dy.line([(x, y1), (x, y1 - (y1 - y0) * k)], col, 16, int(255 * a))
    for j in range(6): dy.line([(x + 22, y0 + j * (y1 - y0) / 5), (x + 36, y0 + j * (y1 - y0) / 5)], CREME, 3, int(200 * a))
    dy.draw(fr)


# ===================== Partikel =====================
BIMSREGEN = Particles(160, 3, 3.2, 230, 40, 10, 210, col=BIMS, blur=0)
BIMSREGEN2 = Particles(90, 13, 5.0, 320, 60, 8, 230, col=(120, 114, 104), blur=0)
ASCHEREGEN = Particles(220, 5, 1.6, 90, 30, 30, 120, col=(170, 160, 150), blur=1)
STAUB = Particles(60, 7, 1.5, 12, -8, 22, 70, col=(240, 190, 120), rise=True, blur=1)
FUNKEN = Particles(60, 9, 2.0, 60, 20, 24, 150, col=(255, 150, 70), rise=False, blur=1)


# ===================== Ebenen =====================
def L_stadt():
    """Pompeji am Mittag: Vesuv im Hintergrund, Häuserzeile, Straße."""
    def berg(p):
        vesuv_form(p, 1180, 700, 760, 430, BERG, mix(BERG, KANTE, .2), mix(BERG, (70, 80, 50), .5))
        X, Y = ridge_pts(705, 12, 8, 7); ridge(p, X, Y, (40, 36, 36))
    def haeuser(p):
        strasse_haeuser(p, 830, 11, (56, 48, 44), 170, 260)
    def strasse(p):
        p.rect(-MX, 830, W + MX, H + MY, (36, 32, 32))
        for k in range(26):
            for j in range(4): p.rect(k * 90 - 100 + (j % 2) * 45, 845 + j * 55, k * 90 - 20 + (j % 2) * 45, 890 + j * 55, (44, 40, 38))
        for x in (420, 980, 1500): p.rect(x, 860, x + 60, 900, (58, 52, 48))   # Trittsteine
    return {'sky': sky(MITTAG, [(1180, 690, 900, 160, GLUT, .5)]), 'berg': _p(berg), 'haeuser': _p(haeuser), 'strasse': _p(strasse)}


def L_stadt_dunkel():
    def berg(p):
        vesuv_form(p, 1180, 700, 760, 430, (30, 26, 26), mix((30, 26, 26), GLUT, .2))
        X, Y = ridge_pts(705, 12, 8, 7); ridge(p, X, Y, (26, 24, 24))
    def haeuser(p):
        strasse_haeuser(p, 830, 11, (34, 30, 30), 170, 260)
        for x, y in ((300, 760), (720, 740), (1260, 765), (1640, 750)): p.glow(x, y, 26, 20, FENSTER, 200, 16)
    def strasse(p):
        p.rect(-MX, 830, W + MX, H + MY, (40, 38, 36))
        r = np.random.default_rng(2)
        for _ in range(500): p.ell(r.uniform(-MX, W + MX), r.uniform(830, H + MY), r.uniform(3, 8), r.uniform(2, 5), (70, 66, 60))
    return {'sky': sky(ASCHE, [(1180, 400, 700, 300, (90, 60, 44), .4)]), 'berg': _p(berg), 'haeuser': _p(haeuser), 'strasse': _p(strasse)}


def L_land():
    """Vesuv, friedlich, mit Weinbergen; Pompeji klein davor."""
    def berg(p):
        vesuv_form(p, 960, 760, 900, 520, (50, 44, 40), mix((50, 44, 40), KANTE, .25), (64, 72, 46))
    def vorn(p):
        p.poly([(-MX, 830), (W + MX, 800), (W + MX, H + MY), (-MX, H + MY)], (34, 32, 30))
        for x in range(-100, 2050, 70): p.line([(x, 830), (x + 30, 790)], (56, 62, 40), 5); p.ell(x + 30, 786, 16, 12, (60, 68, 44))
    return {'sky': sky(MITTAG, [(960, 600, 1000, 200, GLUT, .45)]), 'stars': stars(60, 3, 300), 'berg': _p(berg), 'vorn': _p(vorn)}


def L_bucht():
    """Blick über die Bucht von Misenum zum Vesuv (ca. 30 km)."""
    def far(p):
        vesuv_form(p, 1240, 640, 360, 190, (40, 36, 38), mix((40, 36, 38), KANTE, .2))
        X, Y = ridge_pts(645, 8, 21, 6); ridge(p, X, Y, (34, 32, 34))
    def meer(p):
        p.rect(-MX, 640, W + MX, H + MY, MEER_C)
        for i in range(14): p.line([(-MX, 660 + i * 22 + i * i), (W + MX, 656 + i * 22 + i * i)], (36, 46, 58), 2)
    def terrasse(p):
        p.poly([(-MX, 860), (760, 860), (760, 880), (-MX, 880)], (30, 26, 26)); p.rect(-MX, 880, 760, H + MY, (22, 20, 22))
        for x in range(0, 760, 60): p.rect(x, 820, x + 14, 860, (36, 30, 30))
        p.rect(-MX, 812, 760, 824, (40, 34, 32))
    return {'sky': sky(MITTAG, [(1240, 620, 800, 140, GLUT, .45)]), 'far': _p(far), 'meer': _p(meer), 'terrasse': _p(terrasse)}


def L_hafen():
    def h(p):
        p.rect(-MX, 700, W + MX, H + MY, MEER_C)
        for i in range(14): p.line([(-MX, 720 + i * 24), (W + MX, 716 + i * 24)], (36, 46, 58), 2)
        p.poly([(-MX, 760), (520, 760), (560, 800), (-MX, 800)], (40, 34, 32)); p.rect(-MX, 800, 560, H + MY, (30, 26, 26))
        p.rect(380, 520, 420, 760, (36, 30, 30)); p.ell(400, 510, 40, 40, (44, 36, 34))
        X, Y = ridge_pts(700, 10, 31, 6);
    def far(p):
        vesuv_form(p, 1500, 700, 300, 150, (40, 36, 38), mix((40, 36, 38), KANTE, .2))
    return {'sky': sky(MITTAG, [(1500, 640, 600, 140, GLUT, .5)]), 'far': _p(far), 'h': _p(h)}


def L_kueste():
    """Dunkle Küste beim Vesuv: Meer, Ufer, Berg."""
    def berg(p):
        vesuv_form(p, 1300, 640, 620, 360, (26, 22, 22), mix((26, 22, 22), GLUT, .35))
    def meer(p):
        p.rect(-MX, 700, W + MX, H + MY, (20, 24, 30))
        for i in range(14): p.line([(-MX, 720 + i * 24), (W + MX, 716 + i * 24)], (30, 36, 44), 2)
    def ufer(p):
        p.poly([(900, 700), (W + MX, 690), (W + MX, 760), (1000, 740)], (30, 26, 26))
    return {'sky': sky(GLUTNACHT, [(1300, 300, 600, 300, (150, 70, 40), .4)]), 'berg': _p(berg), 'meer': _p(meer), 'ufer': _p(ufer)}


def L_strand():
    """Nachtstrand mit Bootshäusern (Herculaneum) oder Stabiae."""
    def boegen(p):
        p.rect(-MX, 300, W + MX, 760, (40, 34, 32))
        for k in range(7):
            x = 120 + k * 250
            p.rect(x, 440, x + 170, 760, (14, 12, 14)); p.ell(x + 85, 440, 85, 70, (14, 12, 14))
        p.rect(-MX, 290, W + MX, 310, (52, 44, 40))
    def sand(p):
        p.rect(-MX, 760, W + MX, H + MY, (46, 40, 36))
        r = np.random.default_rng(5)
        for _ in range(300): p.ell(r.uniform(-MX, W + MX), r.uniform(770, H + MY), 3, 2, (56, 50, 44))
    return {'sky': sky(NACHT, [(960, 200, 900, 200, (90, 50, 36), .4)]), 'boegen': _p(boegen), 'sand': _p(sand)}


def L_meernacht():
    def m(p):
        p.rect(-MX, 640, W + MX, H + MY, (18, 22, 28))
        r = np.random.default_rng(9)
        for i in range(40):
            x = r.uniform(-MX, W + MX); y = r.uniform(660, H + MY); w = r.uniform(40, 140)
            p.line([(x, y), (x + w / 2, y - 10), (x + w, y)], (44, 52, 62), 3)
        p.poly([(-MX, 900), (700, 870), (900, 900), (900, H + MY), (-MX, H + MY)], (30, 26, 26))
    return {'sky': sky(NACHT, [(1500, 500, 700, 200, (120, 60, 36), .45)]), 'm': _p(m)}


def L_innen():
    def r_(p):
        p.rect(-MX, -MY, W + MX, H + MY, (34, 28, 26))
        p.rect(-MX, 760, W + MX, H + MY, (26, 22, 22))
        for x in (260, 1660): p.rect(x - 30, 120, x + 30, 760, (44, 36, 32))
        p.rect(560, 180, 1360, 520, (46, 34, 28)); p.rect(580, 200, 1340, 500, (70, 40, 30))   # Wandbild
        p.rect(560, 640, 1360, 700, (52, 40, 32)); p.rect(580, 700, 600, 760, (40, 30, 26)); p.rect(1320, 700, 1340, 760, (40, 30, 26))  # Liege
    return {'r': _p(r_), 'licht': K.glowlayer([(1500, 560, 260, 200, FENSTER, .5)])}


def L_heute():
    def berg(p):
        vesuv_form(p, 1120, 720, 820, 380, (34, 32, 36), mix((34, 32, 36), KANTE, .15))
        p.poly([(1080, 360), (1160, 340), (1200, 380), (1120, 400)], (24, 22, 24))   # Krater
    def stadt(p):
        p.rect(-MX, 800, W + MX, H + MY, (18, 18, 22))
        r = np.random.default_rng(8)
        for _ in range(900):
            x = r.uniform(-MX, W + MX); y = r.uniform(700, H + MY)
            if y < 820 - 120 * math.exp(-((x - 1120) / 700) ** 2): continue
            p.ell(x, y, 2.2, 2.2, FENSTER, int(r.uniform(80, 220)))
    return {'sky': sky(HEUTE, [(1120, 680, 900, 160, GLUT, .35)]), 'stars': stars(200, 77, 420), 'berg': _p(berg), 'stadt': _p(stadt)}


def L_grabung():
    def g(p):
        p.rect(-MX, -MY, W + MX, H + MY, (60, 52, 46))
        r = np.random.default_rng(3)
        for j in range(10):
            yy = 80 + j * 60; c = mix((96, 86, 76), (64, 56, 50), j % 2)
            p.poly([(-MX, yy + r.uniform(-8, 8)), (W + MX, yy + r.uniform(-8, 8)), (W + MX, yy + 62), (-MX, yy + 62)], c)
        p.poly([(300, 380), (1620, 380), (1720, H + MY), (200, H + MY)], (40, 36, 34))
        for k in range(5): roemhaus(p, 380 + k * 260, 860, 220, 220 + (k % 2) * 40, MAUER_D, k)
        p.rect(-MX, 860, W + MX, H + MY, (48, 42, 38))
    return {'sky': sky(MITTAG, []), 'g': _p(g)}


def _bg(fn, name): return K.layers(name, fn)


def bild(L, cam, keys, d=(.05, .3, .6, 1.0, 1.0)):
    fr = grund(L[keys[0]], cam, d[0])
    for k, dd in zip(keys[1:], d[1:]): place(fr, L[k], cam, dd)
    return fr


# ===================== Karte: Golf von Neapel (vereinfacht) =====================
LON0, LAT0, PXKM = 14.0, 40.90, 25.0


def geo(lat, lon):
    return (310 + (lon - LON0) * 84.3 * PXKM, 100 + (LAT0 - lat) * 111.0 * PXKM)


KUESTE = [(40.80, 13.95), (40.778, 14.09), (40.80, 14.075), (40.823, 14.12), (40.81, 14.17), (40.795, 14.19), (40.83, 14.22), (40.84, 14.26),
          (40.835, 14.31), (40.81, 14.335), (40.805, 14.345), (40.785, 14.365), (40.752, 14.445), (40.745, 14.47), (40.70, 14.48), (40.665, 14.43),
          (40.628, 14.375), (40.605, 14.34), (40.57, 14.325)]
SALERNO = [(40.585, 14.40), (40.62, 14.50), (40.635, 14.66), (40.55, 14.66), (40.55, 14.38)]
ORTE = {'MISENUM': (40.785, 14.085), 'NEAPOLIS': (40.845, 14.25), 'HERCULANEUM': (40.806, 14.348), 'VESUVIUS': (40.821, 14.426),
        'POMPEII': (40.749, 14.485), 'STABIAE': (40.705, 14.49)}
SEITE = {'MISENUM': (0, 46), 'NEAPOLIS': (0, -42), 'HERCULANEUM': (-40, 46), 'VESUVIUS': (0, -60), 'POMPEII': (120, 0), 'STABIAE': (110, 18)}


def L_karte():
    def land(p):
        p.rect(-MX, -MY, W + MX, H + MY, (52, 46, 42))
        sea = [geo(*q) for q in KUESTE] + [geo(40.50, 14.32), geo(40.50, 13.80), geo(40.80, 13.80)]
        p.poly(sea, MEER_C); p.poly([geo(*q) for q in SALERNO], MEER_C)
        p.line([geo(*q) for q in KUESTE], mix(MEER_H, CREME, .2), 3); p.line([geo(*q) for q in SALERNO[:3]], mix(MEER_H, CREME, .2), 3)
        vx, vy = geo(*ORTE['VESUVIUS'])
        for rr, c in ((150, (62, 54, 48)), (100, (72, 62, 54)), (52, (84, 70, 58))): p.ell(vx, vy, rr, rr * .8, c)
        p.ell(vx, vy, 18, 14, (40, 30, 28))
    return {'land': _p(land)}


def karte_bild(t, cam, orte=(), linien=(), pulse=(), wind=0., hinweis=1.0, surge=0.):
    L = _bg(L_karte, 'karte')
    fr = grund(L['land'], cam, 1.0)
    a = np.asarray(fr).astype(np.float32); a[..., :3] += KA._noise()[..., None] * 6; fr = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if wind > 0:   # Aschefahne nach Südosten
        (vx, vy), z = cam.scr(1.0, *geo(*ORTE['VESUVIUS']))
        img = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        for k in range(14):
            u = k / 13 * wind; cx, cy = vx + 520 * u * z, vy + 420 * u * z; rr = (50 + 170 * u) * z
            d.ellipse([(cx - rr) / 4, (cy - rr * .7) / 4, (cx + rr) / 4, (cy + rr * .7) / 4], fill=(150, 140, 128, 120))
        fr.alpha_composite(img.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR))
    if surge > 0:
        (vx, vy), z = cam.scr(1.0, *geo(*ORTE['VESUVIUS']))
        rr = 330 * surge * z
        glow(fr, vx - 40 * z, vy + 60 * z, rr, rr * .8, (220, 110, 50), .55, 40)
    for pts, k, col in linien:
        pfeil_linie(fr, [cam.scr(1.0, *geo(*q))[0] for q in pts], k, col)
    for name, al in orte:
        if al <= 0: continue
        (x, y), z = cam.scr(1.0, *geo(*ORTE[name]))
        dy = Dyn(); dy.circ((x, y), 9, OCKER if name != 'VESUVIUS' else GLUT, int(255 * al))
        if name in pulse:
            ph = (t * .8) % 1; dy.circ((x, y), 9 + 30 * ph, OCKER, int(120 * al * (1 - ph)))
        dy.draw(fr)
        ox, oy = SEITE[name]
        label(fr, name, x + ox, y + oy, al, CREME, 30)
    if hinweis > 0: label(fr, 'SIMPLIFIED MAP', 1700, 900, .55 * hinweis, (150, 140, 120), 20)
    return fr


def kamera_karte(lt, D, z0, z1, c0, c1):
    """Zoom auf Kartenpunkte (Bildschirmkoordinaten der Karte bei z=1)."""
    return kamera(lt, D, z0, z1, (c0[0] - W / 2, c0[1] - H / 2), (c1[0] - W / 2, c1[1] - H / 2))


# ===================== Szenen =====================
VX, VY = 1180, 330          # Gipfel des Vesuv in L_stadt (Ebene d=.3)


def stadt_bild(t, cam, dunkel=0.0):
    L = _bg(L_stadt, 'stadt')
    fr = bild(L, cam, ['sky', 'berg', 'haeuser', 'strasse'], (.05, .3, .7, 1.0))
    if dunkel > 0:
        L2 = _bg(L_stadt_dunkel, 'stadtd')
        f2 = bild(L2, cam, ['sky', 'berg', 'haeuser', 'strasse'], (.05, .3, .7, 1.0))
        fr = Image.blend(fr, f2, min(1, dunkel))
    return fr


def gipfel(cam):
    (x, y), z = cam.scr(.3, VX, VY + 10); return x, y, z


def s_mittag(t, lt, D):
    """Satz 0-1: Pompeji, Mittag 79; Wolke steigt über dem Berg auf."""
    cam = kamera(lt, D, 1.12, 1.0, (-60, 40), (0, 0))
    fr = stadt_bild(t, cam)
    x, y, z = gipfel(cam)
    pinienwolke(fr, x, y, ease((t - T(1) - .4) / 6.0), 270 * z, 420 * z)
    dy = Dyn()
    for i, (u, d_, ph) in enumerate(((300, 1, 0), (520, 1, 1.4), (1450, -1, .7), (1650, -1, 2.0))):
        (xx, yy), zz = cam.scr(1.0, u + d_ * 40 * min(lt, T(1) - T(0)), 900)
        (frau if i == 1 else roemer)(dy, xx, yy, 2.0 * zz, 'geh' if t < T(1) + 1 else 'steh', t * 4 + ph, d_, SIL)
    (xx, yy), zz = cam.scr(1.0, 960, 930); roemer(dy, xx, yy, 2.6 * zz, 'zeig' if t > T(1) + .8 else 'steh', 0, 1, SIL, rim=KANTE)
    dy.draw(fr)
    STAUB.draw(fr, t, .15, flick=False)
    etikett(fr, t, T(0) - .1, E(0) + .2, 'POMPEII, SOUTHERN ITALY', 'AD 79, SHORTLY AFTER MIDDAY')
    return fr


def s_hagel(t, lt, D):
    """Satz 2-4: Bimsstein fällt; 18 Stunden; laufen oder bleiben?"""
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -20))
    k = ease((t - T(2)) / 8)
    fr = stadt_bild(t, cam, .4 + .5 * k)
    x, y, z = gipfel(cam)
    pinienwolke(fr, x, y, 1.0, 270 * z, 420 * z, col=(54, 48, 48))
    dunkel_ueber(fr, k, 90)
    BIMSREGEN.draw(fr, t, min(1, (t - T(2) + .3) * 1.5), flick=False)
    dy = Dyn()
    (xx, yy), zz = cam.scr(1.0, 960, 930); roemer(dy, xx, yy, 2.6 * zz, 'steh', 0, 1, SIL, rim=KANTE)
    dy.draw(fr)
    zaehler(fr, t, T(3) - .1, E(3) + .2, 18, von=0, dauer=1.2, suffix=' HOURS', size=110, cy=170)
    unterzeile(fr, t, T(3) + 1.0, E(3) + .2, 'BEFORE THE CITY DISAPPEARS', cy=260, col=OCKER)
    headline(fr, t, T(4) - .1, 1e9, (('RUN', OCKER), ('  OR  ', CREME), ('STAY', OCKER), ('?', CREME)), size=110, cy=170, sp=10)
    return fr


def s_funde(t, lt, D):
    """Satz 5: die meisten liefen weg, aber ca. 1.150 Menschen gefunden."""
    fr = dunkel_bg((34, 24, 16))
    dy = Dyn()
    n = 46; k = ease((t - wort('remains', 5) + .2) / 2.2)
    for i in range(n):
        x = 200 + (i % 23) * 68; y = 640 + (i // 23) * 150
        al = .9
        col = OCKER if (i < 5 and k > i / 5) else (70, 64, 60)
        dy.circ((x, y - 70), 13, col, int(255 * al)); dy.poly([(x - 18, y), (x - 14, y - 52), (x + 14, y - 52), (x + 18, y)], col, int(255 * al))
    dy.draw(fr)
    headline(fr, t, T(5) - .1, wort('remains', 5) - .2, 'MOST PEOPLE RAN', size=96, cy=200, sp=8)
    zaehler(fr, t, wort('remains', 5) - .2, 1e9, 1150, dauer=1.6, prefix='ABOUT ', size=110, cy=200)
    unterzeile(fr, t, wort('remains', 5) + .3, 1e9, 'PEOPLE FOUND INSIDE THE CITY', cy=300, col=OCKER)
    return fr


def s_frage(t, lt, D):
    """Satz 6-7: Hauptfrage."""
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -30))
    fr = stadt_bild(t, cam, 1.0)
    x, y, z = gipfel(cam)
    pinienwolke(fr, x, y, 1.0, 270 * z, 420 * z, col=(46, 42, 42))
    dunkel_ueber(fr, 1, 150)
    ASCHEREGEN.draw(fr, t, .6, flick=False)
    headline(fr, t, T(6) - .1, T(7) - .1, 'WHY DID SO MANY STAY?', size=90, cy=430, sp=8)
    headline(fr, t, wort('how', 6) - .3, T(7) - .1, (('AND HOW DO WE ', CREME), ('KNOW', OCKER), ('?', CREME)), size=70, cy=560, sp=8)
    unterzeile(fr, t, T(7) + .5, 1e9, 'THE MOUNTAIN NOBODY FEARED', cy=430, col=OCKER, size=40)
    return fr


def s_stadt(t, lt, D):
    """Satz 8-10: Kapitel 1; Stadt mit 11.000 Menschen, Bäckereien, Wände mit Wahlplakaten."""
    cam = kamera(lt, D, 1.0, 1.1, (40, 0), (-60, 10))
    fr = stadt_bild(t, cam)
    dy = Dyn()
    for i in range(9):
        d_ = 1 if i % 2 else -1; u = (200 + i * 210 + d_ * 50 * lt) % 2000 - 40
        (xx, yy), zz = cam.scr(1.0, u, 905 + (i % 3) * 14)
        (frau if i % 3 == 0 else roemer)(dy, xx, yy, 1.9 * zz, 'geh', t * 4 + i, d_, SIL)
    dy.draw(fr)
    kap(fr, t, KAP(0) - .4, KAP(0) + 2.0, 1, 'THE MOUNTAIN NOBODY FEARED')
    a8 = max(KAP(0) + 2.1, T(8))
    zaehler(fr, t, a8, E(8) + .2, 11000, dauer=1.4, prefix='≈ ', suffix=' PEOPLE', size=96, cy=170)
    unterzeile(fr, t, a8 + .4, E(8) + .2, 'ON THE BAY OF NAPLES', cy=255, col=OCKER)
    al = fade(t, T(9) - .2, E(9) + .2)
    if al > 0:
        kopfband(fr, int(150 * al))
        iconreihe(fr, t, [('brot', '31 BAKERIES', T(9)), ('leute', 'AMPHITHEATRE', wort('amphitheatre', 9) - .2),
                          ('krug', 'BATHS', wort('baths', 9) - .2), ('haus', 'SHOPS', wort('shops', 9) - .2)], cy=180, s=1.3, b=E(9) + .2, abstand=360)
    return fr


def s_wand(t, lt, D):
    """Satz 10: Wand mit gemalten Wahlplakaten und Kritzeleien."""
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (30, 0))
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    dy = Dyn()
    (x0, y0), z = cam.scr(1.0, 140, 330); (x1, y1), _ = cam.scr(1.0, 1780, 900)
    dy.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (150, 132, 108))
    dy.poly([(x0, y1 - 120 * z), (x1, y1 - 120 * z), (x1, y1), (x0, y1)], (122, 60, 44))
    dy.draw(fr)
    a = np.asarray(fr).astype(np.float32); a[..., :3] += KA._noise()[..., None] * 18; fr = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    # gemalte Plakate (rote Großbuchstaben, lateinisch, frei erfunden im Stil)
    for i, (txt, cx, cy, sz) in enumerate((('C IVLIVM POLYBIVM', 620, 470, 64), ('AED  O  V  F', 620, 560, 54), ('M HOLCONIVM', 1300, 640, 58))):
        al = fade(t, T(10) + i * .4, 1e9, .5)
        (xx, yy), z = cam.scr(1.0, cx, cy)
        put(fr, sprite(((txt, (140, 40, 32)),), K.SERIF, int(sz * z), 6, shadow=False), yy, al * .9, cx=xx)
    al = fade(t, wort('scratched', 10) - .1, 1e9, .4)
    dy = Dyn(); r = np.random.default_rng(6)
    for j in range(7):
        bx, by = 300 + r.uniform(0, 1300), 690 + r.uniform(0, 100)
        (xx, yy), z = cam.scr(1.0, bx, by)
        for q in range(5): dy.line([(xx + q * 14 * z, yy), (xx + q * 14 * z + 8 * z, yy - 18 * z)], (70, 60, 50), 2, int(200 * al))
    dy.draw(fr)
    etikett(fr, t, T(10) - .1, 1e9, 'ELECTION POSTERS AND GRAFFITI', 'PAINTED AND SCRATCHED ON THE WALLS')
    return fr


def s_berg(t, lt, D):
    """Satz 11-14: Vesuv mit Weinbergen, 10 km; 'Surely they knew?' Etna."""
    L = _bg(L_land, 'land')
    cam = kamera(lt, D, 1.0, 1.1, (0, 20), (0, -30))
    fr = bild(L, cam, ['sky', 'stars', 'berg', 'vorn'], (.05, .05, .4, 1.0))
    headline(fr, t, T(11) - .1, E(11) + .2, 'MOUNT VESUVIUS', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('10', 11) - .2, E(11) + .2, 'ABOUT 10 KM FROM POMPEII', cy=255, col=OCKER)
    unterzeile(fr, t, T(12) - .1, E(12) + .2, 'VINEYARDS ON ITS SLOPES', cy=170, col=CREME, size=44)
    unterzeile(fr, t, wort('wine', 12) - .2, E(12) + .2, 'WINE SOLD ACROSS THE EMPIRE', cy=240, col=OCKER, size=32)
    k = fade(t, T(13) - .2, 1e9, .6)
    dunkel_ueber(fr, k, 140)
    headline(fr, t, T(13) - .1, 1e9, (('SURELY THEY ', CREME), ('KNEW', OCKER), ('?', CREME)), size=100, cy=430, sp=8)
    unterzeile(fr, t, T(14) - .1, 1e9, 'THE ROMANS KNEW THE VOLCANO ETNA ON SICILY', cy=540, col=CREME, size=36)
    return fr


def s_strabo(t, lt, D):
    """Satz 15-17: kein Ausbruch in Erinnerung; Strabo; Plinius 37 Bücher."""
    fr = dunkel_bg((30, 22, 14))
    headline(fr, t, T(15) - .1, E(15) + .2, 'NO ERUPTION', size=100, cy=420, sp=10)
    unterzeile(fr, t, T(15) + .5, E(15) + .2, 'IN LIVING MEMORY', cy=520, col=OCKER, size=44)
    al = fade(t, T(16) - .2, E(16) + .2)
    schriftrolle(fr, 960, 600, 760, 380, al, 8, ease((t - T(16)) / 2))
    etikett(fr, t, T(16) - .1, E(16) + .2, 'STRABO, GREEK GEOGRAPHER', 'ROCKS LOOK BURNT, BUT THE FIRE IS DEAD')
    al = fade(t, T(17) - .2, 1e9)
    if al > 0:
        dy = Dyn()
        for j in range(37):
            x = 420 + (j % 19) * 58; y = 700 if j < 19 else 860
            hh = 120 + (j * 7) % 30; c = mix((90, 60, 40), (120, 90, 56), (j * 13 % 7) / 7)
            if j / 37 <= ease((t - T(17)) / 1.6): dy.poly([(x, y), (x + 44, y), (x + 44, y - hh), (x, y - hh)], c, int(255 * al))
        dy.draw(fr)
        zaehler(fr, t, T(17) - .1, 1e9, 37, dauer=1.6, suffix=' BOOKS ON NATURE', size=80, cy=170)
        unterzeile(fr, t, wort('volcano', 17) - .3, 1e9, 'BY PLINY THE ELDER: VESUVIUS NOT CALLED A VOLCANO', cy=255, col=OCKER, size=30)
    return fr


def s_beben(t, lt, D):
    """Satz 18-21: Warnung 17 Jahre vorher; Erdbeben 5.2.62; Schäden; noch Reparaturen."""
    sh = 0.
    if T(19) < t < T(19) + 2.4: sh = math.sin(t * 40) * 10 * (1 - (t - T(19)) / 2.4)
    cam = kamera(lt, D, 1.0, 1.06, (sh, 0), (sh, -10))
    fr = stadt_bild(t, cam)
    dy = Dyn()
    if t > T(19) + .6:   # Risse in den Häusern
        for (x, y) in ((420, 700), (900, 690), (1460, 710)):
            (xx, yy), z = cam.scr(.7, x, y)
            dy.line([(xx, yy), (xx + 14, yy + 30), (xx - 6, yy + 60), (xx + 10, yy + 96)], (14, 12, 12), 4)
    if t > T(21) - .3:   # Gerüst
        (xx, yy), z = cam.scr(.7, 900, 830)
        for k in range(4): dy.line([(xx - 120 + k * 80, yy), (xx - 120 + k * 80, yy - 300 * z)], (90, 70, 50), 5)
        for k in range(4): dy.line([(xx - 130, yy - 70 * k * z - 40), (xx + 130, yy - 70 * k * z - 40)], (90, 70, 50), 4)
        (fx, fy), z = cam.scr(1.0, 1040, 920); roemer(dy, fx, fy, 2.0 * z, 'hau', t * 5, -1)
    dy.draw(fr)
    kap(fr, t, KAP(1) - .4, KAP(1) + 2.0, 2, 'THE WARNING')
    headline(fr, t, T(18) - .1, KAP(1) - .5, (('17', OCKER), (' YEARS EARLIER', CREME)), size=96, cy=170, sp=8)
    a = KAP(1) + 2.1
    headline(fr, t, a, E(19) + .2, 'FEBRUARY 5, AD 62', size=96, cy=170, sp=8)
    unterzeile(fr, t, a + .4, E(19) + .2, 'A STRONG EARTHQUAKE', cy=255, col=OCKER)
    unterzeile(fr, t, T(20) - .1, E(20) + .2, 'TEMPLES AND HOUSES DAMAGED', cy=170, col=CREME, size=44)
    headline(fr, t, T(21) - .1, 1e9, (('AD 79: ', OCKER), ('STILL REPAIRING', CREME)), size=84, cy=170, sp=8)
    return fr


def s_warnung(t, lt, D):
    """Satz 22-25: Warnung übersehen? Beben galten nicht als Vorzeichen; Plinius: kleine Beben, häufig."""
    fr = dunkel_bg((26, 20, 14))
    headline(fr, t, T(22) - .1, E(22) + .2, (('THE WARNING THEY ', CREME), ('IGNORED', OCKER), ('?', CREME)), size=84, cy=480, sp=8)
    stempel(fr, t, T(23) + .2, E(23) + .3, 'PROBABLY NOT', cy=560, size=90)
    al = fade(t, T(24) - .2, 1e9)
    if al > 0:   # Seismogramm
        dy = Dyn(); pts = []
        k = ease((t - T(24)) / 4)
        for i in range(int(400 * k) + 2):
            x = 160 + i * 4; amp = 18 + 60 * (1 if (i % 90) < 12 else 0) * abs(math.sin(i * .7))
            pts.append((x, 560 + amp * math.sin(i * 1.3)))
        if len(pts) > 1: dy.line(pts, OCKER, 3, int(255 * al))
        dy.draw(fr)
        headline(fr, t, T(24) - .1, E(24) + .2, 'THE GROUND SHOOK OFTEN', size=80, cy=170, sp=8)
    al = fade(t, T(25) - .2, 1e9)
    if al > 0:
        tafel_bg(fr, 260, 680, 1660, 890, al)
        put(fr, sprite((('SMALL TREMORS FOR SEVERAL DAYS,', CREME),), K.SERIF, 38, 3), 740, al)
        put(fr, sprite((('NOT ALARMING, BECAUSE THEY WERE COMMON', CREME),), K.SERIF, 38, 3), 800, al * fade(t, wort('nobody', 25) - .2, 1e9))
        put(fr, sprite((('PLINY THE YOUNGER, LETTER 6.20 (IN SHORT)', OCKER),), K.SANS, 24, 4), 856, al)
    return fr


def s_auf(t, lt, D):
    """Satz 26: das Leben ging weiter, bis der Berg sich öffnete."""
    cam = kamera(lt, D, 1.0, 1.15, (0, -40), (60, -120))
    fr = stadt_bild(t, cam)
    x, y, z = gipfel(cam)
    k = ease((t - wort('opened', 26) + .2) / 1.2)
    glow(fr, x, y, 260 * z, 150 * z, (250, 160, 80), 1.0 * k, 50)
    pinienwolke(fr, x, y, k * .5, 270 * z, 420 * z)
    return fr


def s_misenum(t, lt, D):
    """Satz 27-28: Zeuge auf der anderen Seite der Bucht; Karte Misenum - Vesuv 30 km."""
    pM = geo(*ORTE['MISENUM']); pV = geo(*ORTE['VESUVIUS'])
    mid = ((pM[0] + pV[0]) / 2, (pM[1] + pV[1]) / 2 - 30)
    cam = kamera_karte(lt, D, 1.0, 1.25, (W / 2, H / 2), mid)
    k = ease((t - T(28) - .6) / 1.8)
    fr = karte_bild(t, cam, [(n, fade(t, T(27) + .3, 1e9) if n in ('MISENUM', 'VESUVIUS') else fade(t, T(27) + 1.0, 1e9) * .6)
                             for n in ('MISENUM', 'NEAPOLIS', 'HERCULANEUM', 'VESUVIUS', 'POMPEII')],
                    linien=[([ORTE['MISENUM'], ORTE['VESUVIUS']], k, OCKER)], pulse=('MISENUM',))
    kap(fr, t, KAP(2) - .4, KAP(2) + 2.0, 3, 'THE CLOUD')
    a = KAP(2) + 2.1
    headline(fr, t, max(a, T(28)), 1e9, 'PLINY THE YOUNGER, 17', size=84, cy=170, sp=8)
    if k > .9:
        (x, y), z = cam.scr(1.0, (pM[0] + pV[0]) / 2, (pM[1] + pV[1]) / 2)
        label(fr, '≈ 30 KM', x, y + 110, fade(t, T(28) + 2.2, 1e9), OCKER, 40, K.SERIF)
    return fr


def s_pinie(t, lt, D):
    """Satz 29-31: Mutter zeigt die Wolke; wie eine Pinie; Säule > 15 km."""
    L = _bg(L_bucht, 'bucht')
    cam = kamera(lt, D, 1.0, 1.08, (-40, 0), (40, -20))
    fr = bild(L, cam, ['sky', 'far', 'meer', 'terrasse'], (.05, .3, .5, 1.0))
    (x, y), z = cam.scr(.3, 1240, 455)
    pinienwolke(fr, x, y, .55 + .45 * ease((t - T(29)) / 5), 420 * z, 300 * z, seed=3)
    dy = Dyn()
    (xx, yy), zz = cam.scr(1.0, 360, 870); frau(dy, xx, yy, 2.6 * zz, 'zeig', 0, 1, SIL)
    (xx, yy), zz = cam.scr(1.0, 520, 870); roemer(dy, xx, yy, 2.5 * zz, 'steh', 0, 1, SIL, rim=KANTE)
    if T(30) - .2 < t < E(30) + .3:   # Pinie zum Vergleich
        al = fade(t, T(30) - .2, E(30) + .3)
        px, py = 1650, 880
        dy.line([(px, py), (px - 10, py - 200), (px + 10, py - 300)], SIL, 16, int(255 * al))
        for dx_, dy_ in ((-80, -320), (0, -340), (80, -320), (-40, -350), (40, -350)): dy.circ((px + dx_, py + dy_), 60, SIL, int(255 * al))
    dy.draw(fr)
    etikett(fr, t, T(29) - .1, E(29) + .2, 'MISENUM, ACROSS THE BAY', 'EARLY AFTERNOON')
    headline(fr, t, T(30) - .1, E(30) + .2, (('LIKE A ', CREME), ('PINE TREE', OCKER)), size=96, cy=170, sp=8)
    al = fade(t, T(31) - .1, 1e9)
    if al > 0:   # Höhenmaßstab
        (x2, y2), z = cam.scr(.3, 1240, 455)
        top = max(300, y2 - 400 * z)
        dy = Dyn(); dy.line([(x2 + 330 * z, y2), (x2 + 330 * z, top)], OCKER, 4, int(255 * al)); dy.draw(fr)
        label(fr, '15+ KM', x2 + 460 * z, (y2 + top) / 2, al, OCKER, 40, K.SERIF)
        headline(fr, t, T(31) - .1, 1e9, 'HOT GAS, ASH AND STONE', size=80, cy=170, sp=8)
    return fr


def s_flotte(t, lt, D):
    """Satz 32-36: Plinius d. Ä., Flottenkommandant; Schiff; Rectinas Hilferuf; Rettung."""
    L = _bg(L_hafen, 'hafen')
    cam = kamera(lt, D, 1.05, 1.0, (40, 0), (-20, 0))
    fr = bild(L, cam, ['sky', 'far', 'h'], (.05, .3, 1.0))
    (x, y), z = cam.scr(.3, 1500, 560)
    pinienwolke(fr, x, y, 1.0, 360 * z, 240 * z, seed=3)
    dy = Dyn()
    aus = ease((t - T(36)) / 5)
    for i, (u, v) in enumerate(((900, 800), (1280, 860))):
        (xx, yy), zz = cam.scr(1.0, u + 500 * aus * (1 + i * .3), v)
        galeere(dy, xx, yy, 1.1 * zz, t, dirn=1)
    (xx, yy), zz = cam.scr(1.0, 300, 800); roemer(dy, xx, yy, 2.8 * zz, 'zeig' if t > T(33) else 'steh', 0, 1, SIL, rim=KANTE)
    dy.draw(fr)
    headline(fr, t, T(32) - .1, E(32) + .2, 'PLINY THE ELDER', size=96, cy=170, sp=10)
    unterzeile(fr, t, wort('commanded', 32) - .2, E(32) + .2, 'SCIENTIST AND COMMANDER OF THE FLEET', cy=255, col=OCKER)
    unterzeile(fr, t, T(33) - .1, E(33) + .2, 'HE WANTS A CLOSER LOOK', cy=170, col=CREME, size=44)
    al = fade(t, T(34) - .1, E(35) + .3)
    if al > 0:   # Wachstafel mit Nachricht
        dunkel_ueber(fr, al, 120)
        tafel_bg(fr, 480, 360, 1440, 700, al, (60, 44, 30), GOLD)
        put(fr, sprite((('A MESSAGE FROM RECTINA', OCKER),), K.SANS, 34, 4), 430, al)
        put(fr, sprite((('SHE BEGS FOR HELP', CREME),), K.SERIF, 52, 3), 530, al * fade(t, T(35) - .2, 1e9))
        put(fr, sprite((('ESCAPE IS ONLY POSSIBLE BY BOAT', CREME),), K.SERIF, 34, 3), 610, al * fade(t, wort('boat', 35) - .4, 1e9))
    headline(fr, t, T(36) - .1, 1e9, (('A ', CREME), ('RESCUE MISSION', OCKER)), size=96, cy=170, sp=8)
    return fr


def s_wind(t, lt, D):
    """Satz 37-38: Kapitel 4; Wind trägt die Wolke nach Pompeji."""
    pV = geo(*ORTE['VESUVIUS']); pP = geo(*ORTE['POMPEII'])
    cam = kamera_karte(lt, D, 1.25, 1.5, ((pV[0] + pP[0]) / 2 - 150, pV[1] + 20), ((pV[0] + pP[0]) / 2, (pV[1] + pP[1]) / 2 + 40))
    w = ease((t - T(38) + .2) / 2.4)
    fr = karte_bild(t, cam, [(n, 1.0) for n in ('HERCULANEUM', 'VESUVIUS', 'POMPEII', 'STABIAE')], wind=max(.35, w), pulse=('POMPEII',))
    if w > 0:
        (x0, y0), _ = cam.scr(1.0, pV[0] + 110, pV[1] - 90); (x1, y1), _ = cam.scr(1.0, pV[0] + 470, pV[1] + 200)
        pfeil_linie(fr, [(x0, y0), (x1, y1)], w, CREME, .9, 6)
        label(fr, 'WIND', x0 + 70, y0 - 10, w, CREME, 30)
    kap(fr, t, KAP(3) - .4, KAP(3) + 2.0, 4, 'STONES FROM THE SKY')
    return fr


def s_bims(t, lt, D):
    """Satz 39-41: Bimsstein; Stunde um Stunde; dunkel am Tag."""
    if t < T(40) - .3:
        fr = dunkel_bg((24, 20, 16))
        dy = Dyn(); r = np.random.default_rng(2)
        cx, cy = 960, 600; pts = []
        for i in range(24):
            an = i / 24 * 2 * math.pi; rr = 240 + r.uniform(-30, 30); pts.append((cx + rr * math.cos(an) * 1.2, cy + rr * math.sin(an)))
        dy.poly(pts, BIMS)
        for _ in range(120):
            an = r.uniform(0, 6.28); rr = r.uniform(0, 220)
            dy.circ((cx + rr * math.cos(an) * 1.2, cy + rr * math.sin(an)), r.uniform(4, 12), (96, 90, 82))
        dy.draw(fr)
        headline(fr, t, T(39) - .1, 1e9, 'PUMICE', size=110, cy=170, sp=16)
        unterzeile(fr, t, wort('light', 39) - .2, 1e9, 'A LIGHT STONE FULL OF TINY HOLES', cy=255, col=OCKER)
        return fr
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (0, -10))
    k = ease((t - T(40)) / 6)
    fr = stadt_bild(t, cam, .6 + .4 * k)
    dunkel_ueber(fr, .5 + .5 * k, 140)
    BIMSREGEN.draw(fr, t, 1, flick=False); BIMSREGEN2.draw(fr, t, .7, flick=False)
    dy = Dyn()   # Bimsschicht wächst auf der Straße
    hh = 30 + 70 * k
    dy.poly([(0, 930 - hh * .6), (W, 925 - hh * .6), (W, H), (0, H)], (46, 44, 42), 255); dy.draw(fr)
    if t > T(41) - .3:
        for x in (420, 1100, 1560):
            glow(fr, x, 760, 50, 40, FENSTER, .7 * fade(t, T(41) - .3, 1e9), 20)
    headline(fr, t, T(40) - .1, E(40) + .2, 'HOUR AFTER HOUR', size=96, cy=170, sp=10)
    headline(fr, t, T(41) - .1, 1e9, (('DARK AT ', CREME), ('MIDDAY', OCKER)), size=96, cy=170, sp=10)
    return fr


def s_wahl(t, lt, D):
    """Satz 42-45: Fliehen oder bleiben; Gründe fürs Warten."""
    fr = dunkel_bg((22, 18, 14))
    al = fade(t, T(42) - .2, 1e9)
    dy = Dyn()
    # links: Tor ins Dunkle (fliehen), rechts: Haus mit Licht (bleiben)
    dy.poly([(330, 760), (330, 460), (450, 380), (570, 460), (570, 760)], (40, 36, 36), int(255 * al))
    dy.poly([(380, 760), (380, 500), (450, 450), (520, 500), (520, 760)], (8, 8, 10), int(255 * al))
    dy.poly([(1340, 760), (1340, 520), (1600, 520), (1600, 760)], (46, 40, 38), int(255 * al))
    dy.poly([(1320, 520), (1620, 520), (1470, 430)], mix((46, 40, 38), ZIEGEL, .5), int(255 * al))
    dy.draw(fr)
    glow(fr, 1470, 640, 60, 50, FENSTER, .8 * al, 20)
    dy = Dyn(); dy.poly([(1440, 600), (1500, 600), (1500, 680), (1440, 680)], FENSTER, int(255 * al)); roemer(dy, 960, 780, 2.4, 'steh', 0, 1, SIL, rim=KANTE); dy.draw(fr)
    label(fr, 'RUN', 450, 830, al, OCKER, 52, K.SERIF); label(fr, 'WAIT INSIDE', 1470, 830, al, OCKER, 52, K.SERIF)
    if t > T(43) - .2:
        hi = fade(t, T(43) - .2, 1e9)
        glow(fr, 1470, 600, 260, 260, (230, 170, 90), .25 * hi, 60)
    headline(fr, t, T(42) - .1, E(42) + .2, 'A CHOICE', size=100, cy=170, sp=14)
    headline(fr, t, T(43) - .1, E(43) + .2, (('WAITING SEEMS ', CREME), ('SMARTER', OCKER)), size=84, cy=170, sp=8)
    al44 = fade(t, T(44) - .2, E(44) + .3)
    if al44 > 0:
        for i, (txt, w_) in enumerate((('THE STONES HURT', 'hurt'), ('ROADS BLOCKED', 'blocked'), ('NO VISIBILITY', 'see'))):
            unterzeile(fr, t, wort(w_, 44) - .3, E(44) + .3, txt, cy=150 + i * 60, col=CREME, size=40)
    headline(fr, t, T(45) - .1, 1e9, '"IT WILL PASS."', size=96, cy=170, sp=8)
    return fr


def s_last(t, lt, D):
    """Satz 46-49: es hört nicht auf; fast 3 m Bims; Dächer stürzen ein; mehr als ein Drittel."""
    fr = dunkel_bg((24, 18, 14))
    k = ease((t - T(47)) / 3.0)
    einsturz = ease((t - wort('collapse', 48) + .3) / .9)
    dy = Dyn()
    x0, x1, base, top = 640, 1280, 900, 520
    dy.poly([(x0, base), (x0, top), (x0 + 36, top), (x0 + 36, base)], MAUER)          # Wände
    dy.poly([(x1 - 36, base), (x1 - 36, top), (x1, top), (x1, base)], MAUER)
    dy.poly([(x0 + 36, base), (x1 - 36, base), (x1 - 36, top), (x0 + 36, top)], (30, 26, 26))   # Raum
    hp = 300 * k   # Bims außen (bis knapp unter das Dach)
    dy.poly([(260, base), (x0, base), (x0, base - hp), (260, base - hp + 20)], (124, 118, 108))
    dy.poly([(x1, base), (1660, base), (1660, base - hp + 20), (x1, base - hp)], (124, 118, 108))
    rp = 110 * k   # Bims auf dem Dach
    if einsturz <= 0:
        dy.poly([(x0 - 30, top), (x1 + 30, top), (x1 + 30, top - 22), (x0 - 30, top - 22)], ZIEGEL)
        dy.poly([(x0 - 10, top - 22), (x1 + 10, top - 22), (x1 - 40, top - 22 - rp), (x0 + 40, top - 22 - rp)], BIMS)
        roemer(dy, 960, base, 2.4, 'steh', 0, 1, (70, 64, 62))
    else:
        yl = top + (base - 40 - top) * einsturz; yr = top + (base - 140 - top) * einsturz
        dy.poly([(x0 + 36, yl), (x1 - 36, yr), (x1 - 36, yr - 22), (x0 + 36, yl - 22)], ZIEGEL)
        dy.poly([(x0 + 36, yl - 22), (x1 - 36, yr - 22), (x1 - 80, yr - 22 - rp), (x0 + 80, yl - 22 - rp)], BIMS)
    dy.draw(fr)
    BIMSREGEN.draw(fr, t, .8, flick=False)
    headline(fr, t, T(46) - .1, E(46) + .2, 'BUT IT DID NOT PASS', size=96, cy=170, sp=8)
    headline(fr, t, T(47) - .1, E(48) + .2, (('ALMOST ', CREME), ('3 METRES', OCKER), (' OF PUMICE', CREME)), size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('roofs', 48) - .3, E(48) + .2, 'ROOFS COLLAPSE UNDER THE WEIGHT', cy=255, col=OCKER)
    al = fade(t, T(49) - .2, 1e9)
    if al > 0:
        dunkel_ueber(fr, al, 160)
        zaehler(fr, t, T(49) - .1, 1e9, 38, dauer=1.4, suffix=' %', size=130, cy=170)
        unterzeile(fr, t, T(49) + .4, 1e9, 'OF THE VICTIMS FOUND DIED IN THIS PHASE', cy=270, col=OCKER)
    return fr


def s_flucht(t, lt, D):
    """Satz 50-51: die meisten gingen; die Gefahr hatte noch nicht begonnen."""
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (40, -10))
    fr = stadt_bild(t, cam, 1.0)
    dunkel_ueber(fr, 1, 120)
    ASCHEREGEN.draw(fr, t, .8, flick=False)
    dy = Dyn()
    for i in range(10):
        u = (-200 + i * 150 + 70 * lt) % 2200 - 100
        (xx, yy), zz = cam.scr(1.0, u, 910 + (i % 3) * 12)
        if i % 4 == 0: frau(dy, xx, yy, 2.0 * zz, 'geh', t * 4 + i, 1, SIL, kind=(i == 4))
        elif i % 4 == 2: kissenmann(dy, xx, yy, 2.0 * zz, t * 4 + i, 1)
        else: roemer(dy, xx, yy, 2.0 * zz, 'geh', t * 4 + i, 1, SIL, last=True)
    dy.draw(fr)
    headline(fr, t, T(50) - .1, E(50) + .2, (('MOST PEOPLE ', CREME), ('LEFT', OCKER)), size=96, cy=170, sp=8)
    unterzeile(fr, t, wort('hoping', 50) - .3, E(50) + .2, 'PROBABLY HOPING TO COME BACK SOON', cy=255, col=OCKER)
    k = fade(t, T(51) - .2, 1e9)
    dunkel_ueber(fr, k, 120)
    headline(fr, t, T(51) - .1, 1e9, 'THE WORST HAD NOT BEGUN', size=90, cy=170, sp=8)
    return fr


def s_kueste(t, lt, D):
    """Satz 52-55: Kapitel 5; Plinius an der Küste, Steine fallen; Steuermann; 'Fortune favours the bold'."""
    L = _bg(L_kueste, 'kueste')
    cam = kamera(lt, D, 1.0, 1.08, (-30, 0), (30, -10))
    fr = bild(L, cam, ['sky', 'berg', 'meer', 'ufer'], (.05, .3, .8, .8))
    (x, y), z = cam.scr(.3, 1300, 290)
    pinienwolke(fr, x, y, 1.0, 400 * z, 300 * z, col=(44, 36, 36), seed=5)
    dy = Dyn()
    (xx, yy), zz = cam.scr(1.0, 700 + 30 * lt, 820); galeere(dy, xx, yy, 1.6 * zz, t, col=(58, 46, 40), dirn=1, segel=True)
    roemer(dy, xx - 40 * zz, yy - 58 * zz, 1.3 * zz, 'zeig', 0, 1, (14, 12, 14))
    dy.draw(fr)
    FUNKEN.draw(fr, t, .7)
    BIMSREGEN.draw(fr, t, .6, flick=False)
    kap(fr, t, KAP(4) - .4, KAP(4) + 2.0, 5, 'FORTUNE FAVOURS THE BOLD')
    a = max(KAP(4) + 2.1, T(53) - .2)
    headline(fr, t, a, E(53) + .2, 'HOT ASH AND STONES', size=90, cy=170, sp=8)
    unterzeile(fr, t, a + .5, E(53) + .2, 'THE SHORE IS BLOCKED', cy=255, col=OCKER)
    unterzeile(fr, t, T(54) - .1, E(54) + .2, 'THE HELMSMAN ADVISES TURNING BACK', cy=170, col=CREME, size=48)
    al = fade(t, T(55) - .2, 1e9)
    dunkel_ueber(fr, al, 150)
    headline(fr, t, T(55) - .1, 1e9, '"FORTUNE FAVOURS', size=96, cy=450, sp=8)
    headline(fr, t, T(55) + .4, 1e9, (('THE ', CREME), ('BOLD', OCKER), ('."', CREME)), size=96, cy=570, sp=8)
    return fr


def s_stabiae(t, lt, D):
    """Satz 56: Rectina nicht erreichbar, weiter nach Stabiae."""
    pS = geo(*ORTE['STABIAE']); pV = geo(*ORTE['VESUVIUS'])
    cam = kamera_karte(lt, D, 1.4, 1.5, ((pS[0] + pV[0]) / 2 - 80, (pS[1] + pV[1]) / 2 - 60), ((pS[0] + pV[0]) / 2 - 40, (pS[1] + pV[1]) / 2 - 40))
    route = [(40.80, 14.20), (40.785, 14.27), (40.76, 14.33), (40.73, 14.40), (40.71, 14.462)]
    k = ease((t - T(56)) / 3.0)
    fr = karte_bild(t, cam, [(n, 1.0) for n in ('HERCULANEUM', 'VESUVIUS', 'POMPEII', 'STABIAE')], linien=[(route, k, OCKER)], pulse=('STABIAE',), wind=.9)
    al = fade(t, wort('Pomponianus', 56) - .3, 1e9)
    kopfband(fr, int(140 * al))
    unterzeile(fr, t, wort('Pomponianus', 56) - .3, 1e9, 'TO HIS FRIEND POMPONIANUS', cy=150, col=CREME, size=44)
    return fr


def s_schlaf(t, lt, D):
    """Satz 57-58: Bad, Essen, Schlaf mit Schnarchen; Bims vor der Tür."""
    L = _bg(L_innen, 'innen')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -10))
    fr = bild(L, cam, ['r', 'licht'], (1.0, 1.0))
    dy = Dyn()
    (x, y), z = cam.scr(1.0, 960, 640)
    dy.circ((x - 330 * z, y - 30 * z), 26 * z, SIL); dy.poly([(x - 300 * z, y - 10 * z), (x + 340 * z, y - 10 * z), (x + 340 * z, y - 56 * z), (x - 300 * z, y - 56 * z)], SIL)
    if t > T(58) - .3:   # Bims kommt durch die Tür
        k = ease((t - T(58)) / 3)
        (dx, dy_), z = cam.scr(1.0, 1500, 760)
        dy.poly([(dx - 200 * z, dy_), (dx + 260 * z, dy_), (dx + 260 * z, dy_ - 220 * z * k), (dx - 100 * z, dy_ - 60 * z * k)], BIMS)
    dy.draw(fr)
    if T(57) + 1.5 < t < E(57) + .3:
        for j in range(3):
            ph = (t * .7 + j / 3) % 1
            label(fr, 'Z', x - 300 * z + 40 * ph * 3, y - 120 * z - 160 * ph, (1 - ph) * .8, CREME, int(30 + 30 * ph), K.SERIF)
    etikett(fr, t, T(57) - .1, E(57) + .2, 'STABIAE, EVENING', 'A BATH, DINNER, THEN SLEEP')
    headline(fr, t, T(58) - .1, 1e9, (('THEY ', CREME), ('WAKE HIM', OCKER)), size=90, cy=170, sp=8)
    return fr


def s_kissen(t, lt, D):
    """Satz 59-60: zum Strand mit Kissen auf dem Kopf; Meer zu wild."""
    L = _bg(L_meernacht, 'meernacht')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (40, -10))
    fr = bild(L, cam, ['sky', 'm'], (.05, 1.0))
    BIMSREGEN.draw(fr, t, .6, flick=False)
    dy = Dyn()
    for i in range(5):
        (xx, yy), zz = cam.scr(1.0, 200 + i * 140 + 30 * min(lt, 3), 900 - i * 3)
        kissenmann(dy, xx, yy, 2.7 * zz, t * 3 + i, 1, SIL if i != 2 else (8, 8, 10))
    dy.draw(fr)
    headline(fr, t, T(59) - .1, E(59) + .2, (('PILLOWS', OCKER), (' AGAINST THE STONES', CREME)), size=80, cy=170, sp=8)
    headline(fr, t, T(60) - .1, 1e9, 'THE SEA IS TOO WILD', size=90, cy=170, sp=8)
    unterzeile(fr, t, wort('stuck', 60) - .2, 1e9, 'THEY ARE STUCK', cy=255, col=OCKER)
    return fr


def s_boote(t, lt, D):
    """Satz 61: Herculaneum, ca. 300 Menschen in den Bootshäusern."""
    L = _bg(L_strand, 'strand')
    cam = kamera(lt, D, 1.08, 1.0, (0, -20), (0, 0))
    fr = bild(L, cam, ['sky', 'boegen', 'sand'], (.05, 1.0, 1.0))
    dy = Dyn(); r = np.random.default_rng(4)
    for k in range(7):
        for j in range(4):
            (xx, yy), zz = cam.scr(1.0, 150 + k * 250 + j * 34 + r.uniform(-6, 6), 760)
            (frau if (k + j) % 3 == 0 else roemer)(dy, xx, yy, 1.3 * zz, 'steh', 0, 1 if j % 2 else -1, (30, 26, 28))
    dy.draw(fr)
    etikett(fr, t, T(61) - .1, wort('300', 61) - .3, 'HERCULANEUM, THE BEACH', 'BOAT SHEDS BY THE SEA')
    al = fade(t, wort('300', 61) - .3, 1e9)
    if al > 0:
        kopfband(fr, int(80 * al))
        zaehler(fr, t, wort('300', 61) - .3, 1e9, 300, dauer=1.3, prefix='ABOUT ', suffix=' PEOPLE WAITING', size=84, cy=170)
    return fr


def s_kollaps(t, lt, D):
    """Satz 62-64: Kapitel 6; die Säule bricht zusammen; pyroklastische Glutwolke."""
    L = _bg(L_land, 'land')
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (0, -10))
    fr = bild(L, cam, ['sky', 'stars', 'berg', 'vorn'], (.05, .05, .4, 1.0))
    a = np.asarray(fr).astype(np.float32) * .45; fr = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    (x, y), z = cam.scr(.4, 960, 250)
    kol = ease((t - T(63) - .4) / 3.5)
    pinienwolke(fr, x, y, 1.0, 560 * z, 440 * z, col=(50, 42, 40), kollaps=kol, seed=7)
    if kol > .3: glow(fr, x, y + 200, 600 * kol, 260 * kol, (220, 110, 50), .35 * kol, 60)
    kap(fr, t, KAP(5) - .4, KAP(5) + 2.0, 6, 'THE SURGE')
    a6 = max(KAP(5) + 2.1, T(63) - .2)
    headline(fr, t, a6, E(63) + .2, 'THE CLOUD COLLAPSES', size=90, cy=170, sp=8)
    headline(fr, t, T(64) - .1, 1e9, (('A ', CREME), ('PYROCLASTIC SURGE', OCKER)), size=90, cy=170, sp=8)
    return fr


def s_wort(t, lt, D):
    """Satz 65-66: pyroklastisch = durch Feuer zerbrochen; schneller als ein Pferd."""
    fr = dunkel_bg((40, 20, 10))
    al = fade(t, T(65) - .2, E(65) + .3)
    if al > 0:
        put(fr, sprite((('PYRO', OCKER), (' + ', CREME), ('KLASTOS', OCKER)), K.SERIF, 110, 8), 440, al)
        put(fr, sprite((('FIRE', CREME), ('     ', CREME), ('BROKEN', CREME)), K.SANS, 40, 6), 560, al * fade(t, wort('broken', 65) - .4, 1e9))
        put(fr, sprite((('GREEK', GOLD),), K.SANS, 26, 8), 640, al)
    al = fade(t, T(66) - .2, 1e9)
    if al > 0:
        k = ease((t - T(66)) / 4)
        dy = Dyn(); dy.line([(0, 880), (W, 880)], (60, 50, 44), 3, int(255 * al)); dy.draw(fr)
        sx = -200 + 1750 * k
        img = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(img); r = np.random.default_rng(3)
        for i in range(30):
            cx = sx - r.uniform(0, 700); cy = 880 - r.uniform(0, 300); rr = r.uniform(40, 120)
            d.ellipse([(cx - rr) / 4, (cy - rr) / 4, (cx + rr) / 4, (cy + rr) / 4], fill=mix((150, 80, 44), (180, 140, 110), r.random()) + (int(220 * al),))
        fr.alpha_composite(img.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR))
        dy = Dyn(); pferd(dy, 520 + 900 * k, 880, 2.2, t * 9, SIL, int(255 * al)); dy.draw(fr)
        headline(fr, t, T(66) - .1, 1e9, (('FASTER THAN ', CREME), ('ANY HORSE', OCKER)), size=90, cy=170, sp=8)
        unterzeile(fr, t, T(66) + .6, 1e9, 'HOT GAS AND ASH, ROLLING ALONG THE GROUND', cy=255, col=CREME)
    return fr


def s_herc(t, lt, D):
    """Satz 67-68: erste Glutwolke erreicht Herculaneum nachts (ohne drastische Darstellung)."""
    L = _bg(L_strand, 'strand')
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (0, -10))
    fr = bild(L, cam, ['sky', 'boegen', 'sand'], (.05, 1.0, 1.0))
    dy = Dyn()
    for k in range(7):
        for j in range(4):
            (xx, yy), zz = cam.scr(1.0, 150 + k * 250 + j * 34, 760)
            roemer(dy, xx, yy, 1.3 * zz, 'steh', 0, 1 if j % 2 else -1, (30, 26, 28))
    dy.draw(fr)
    g = ease((t - T(67) - .5) / 3.0)
    glow(fr, 960, 300, 1400 * g, 500 * g + 1, (200, 110, 60), .75 * g, 80)
    dunkel_ueber(fr, ease((t - T(68) - .8) / 2.5), 230)
    headline(fr, t, T(67) - .1, E(67) + .2, (('HERCULANEUM, ', CREME), ('NIGHT', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, T(68) + .1, 1e9, 'DEATH WITHIN MOMENTS, FROM THE HEAT', cy=170, col=CREME, size=44)
    return fr


def s_pompeji_surge(t, lt, D):
    """Satz 69-72: frühmorgens erreicht die Glutwolke Pompeji; ca. 200 °C; 6 von 10 Opfern."""
    if t < T(70) - .3:
        pV = geo(*ORTE['VESUVIUS']); pP = geo(*ORTE['POMPEII'])
        cam = kamera_karte(lt, D, 1.4, 1.5, ((pV[0] + pP[0]) / 2, (pV[1] + pP[1]) / 2), ((pV[0] + pP[0]) / 2, (pV[1] + pP[1]) / 2 + 20))
        k = ease((t - T(69)) / 3)
        fr = karte_bild(t, cam, [(n, 1.0) for n in ('HERCULANEUM', 'VESUVIUS', 'POMPEII', 'STABIAE')], surge=.4 + .8 * k, pulse=('POMPEII',))
        headline(fr, t, T(69) - .1, 1e9, 'EARLY MORNING', size=96, cy=170, sp=10)
        unterzeile(fr, t, wort('18', 69) - .2, 1e9, 'ABOUT 18 HOURS AFTER THE ERUPTION BEGAN', cy=255, col=OCKER)
        return fr
    fr = dunkel_bg((44, 22, 12))
    al = fade(t, T(70) - .3, E(71) + .3)
    thermometer(fr, 960, 380, 760, .6 * ease((t - T(70)) / 1.5), al)
    if al > 0:
        zaehler(fr, t, T(70) - .1, E(71) + .3, 200, dauer=1.5, prefix='≈ ', suffix=' °C', size=110, cy=170)
        unterzeile(fr, t, T(71) - .1, E(71) + .3, 'NO CHANCE FOR ANYONE STILL IN TOWN', cy=270, col=OCKER)
    al = fade(t, T(72) - .2, 1e9)
    if al > 0:
        dy = Dyn()
        for i in range(10):
            x = 960 + (i - 4.5) * 120; y = 700
            col = OCKER if i < 6 else (80, 74, 70)
            dy.circ((x, y - 110), 22, col, int(255 * al)); dy.poly([(x - 32, y), (x - 26, y - 82), (x + 26, y - 82), (x + 32, y)], col, int(255 * al))
        dy.draw(fr)
        headline(fr, t, T(72) - .1, 1e9, (('6', OCKER), (' OUT OF ', CREME), ('10', OCKER)), size=110, cy=170, sp=8)
        unterzeile(fr, t, T(72) + .4, 1e9, 'OF THE VICTIMS FOUND DIED IN THE SURGES', cy=270, col=CREME)
    return fr


def s_ende_plinius(t, lt, D):
    """Satz 73-75: Plinius d. Ä. stirbt am Strand; Tageslicht; Neffe flieht mit der Mutter in der Dunkelheit."""
    if t < T(75) - .3:
        L = _bg(L_meernacht, 'meernacht')
        cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -10))
        fr = bild(L, cam, ['sky', 'm'], (.05, 1.0))
        ASCHEREGEN.draw(fr, t, .7, flick=False)
        dy = Dyn(); (xx, yy), zz = cam.scr(1.0, 560, 900); zz *= 1.8
        dy.poly([(xx - 120 * zz, yy), (xx + 120 * zz, yy), (xx + 100 * zz, yy - 14 * zz), (xx - 110 * zz, yy - 12 * zz)], (120, 104, 84))  # Segeltuch
        dy.circ((xx - 30 * zz, yy - 70 * zz), 18 * zz, SIL); dy.poly([(xx - 50 * zz, yy - 12 * zz), (xx + 40 * zz, yy - 12 * zz), (xx + 20 * zz, yy - 60 * zz), (xx - 46 * zz, yy - 56 * zz)], SIL)
        dy.draw(fr)
        hell = ease((t - T(74)) / 2.0)
        if hell > 0: fr = Image.blend(fr, Image.new('RGBA', (W, H), (120, 110, 100, 255)), .18 * hell)
        etikett(fr, t, T(73) - .1, E(73) + .2, 'STABIAE, THE BEACH', 'PLINY THE ELDER, 55 YEARS OLD')
        headline(fr, t, T(74) - .1, 1e9, 'WHEN DAYLIGHT RETURNED', size=84, cy=170, sp=8)
        unterzeile(fr, t, wort('without', 74) - .2, 1e9, 'NO VISIBLE INJURIES', cy=255, col=OCKER)
        return fr
    fr = Image.new('RGBA', (W, H), (10, 10, 12, 255))
    ASCHEREGEN.draw(fr, t, .5, flick=False)
    dy = Dyn()
    for i in range(8):
        u = (100 + i * 230 + 40 * (t - T(75))) % 2100 - 100
        (frau if i % 3 == 0 else roemer)(dy, u, 900 + (i % 2) * 10, 2.0, 'geh', t * 3.5 + i, 1, (26, 24, 26))
    frau(dy, 900 + 40 * (t - T(75)), 910, 2.4, 'geh', t * 3.5, 1, (40, 38, 40)); roemer(dy, 980 + 40 * (t - T(75)), 910, 2.5, 'geh', t * 3.5 + 1, 1, (40, 38, 40), rim=KANTE)
    dy.draw(fr)
    headline(fr, t, T(75) - .1, 1e9, 'PLINY THE YOUNGER SURVIVED', size=84, cy=170, sp=8)
    unterzeile(fr, t, wort('darkness', 75) - .2, 1e9, '"LIKE A CLOSED ROOM WITH THE LAMPS PUT OUT"', cy=255, col=OCKER)
    return fr


def s_begraben(t, lt, D):
    """Satz 76-77: bis 6 m Asche, vergessen; wie wissen wir das?"""
    cam = kamera(lt, D, 1.0, 1.04, (0, 0), (0, 0))
    fr = stadt_bild(t, cam, 1.0)
    k = ease((t - T(76)) / 4.0)
    dy = Dyn(); top = 940 - 620 * k
    dy.poly([(0, top), (W, top - 20), (W, H), (0, H)], (88, 80, 72))
    for j in range(6):
        yy = top + j * (940 - top) / 6
        dy.line([(0, yy), (W, yy - 20)], (110, 100, 90) if j % 2 else (70, 64, 58), 3)
    dy.draw(fr)
    zaehler(fr, t, T(76) - .1, E(76) + .2, 6, dauer=3, prefix='UP TO ', suffix=' METRES', size=96, cy=170)
    unterzeile(fr, t, wort('forgotten', 76) - .3, E(76) + .2, 'AND SLOWLY FORGOTTEN', cy=255, col=OCKER)
    al = fade(t, T(77) - .2, 1e9)
    dunkel_ueber(fr, al, 120)
    zaehler(fr, t, T(77) - .1, 1e9, 1500, dauer=1.4, prefix='', suffix='+ YEARS', size=96, cy=170)
    headline(fr, t, wort('how', 77) - .2, 1e9, (('SO HOW DO WE ', CREME), ('KNOW', OCKER), ('?', CREME)), size=96, cy=520, sp=8)
    return fr


def s_briefe(t, lt, D):
    """Satz 78-81: Kapitel 7; Briefe an Tacitus; plinianische Eruption."""
    fr = dunkel_bg((30, 22, 14))
    kap(fr, t, KAP(6) - .4, KAP(6) + 2.0, 7, 'HOW WE KNOW')
    headline(fr, t, KAP(6) + 2.1, T(78) - .3, (('SO HOW DO WE ', CREME), ('KNOW', OCKER), ('?', CREME)), size=90, cy=520, sp=8)
    a = max(KAP(6) + 2.1, T(78) - .2)
    etikett(fr, t, a, E(78) + .2, 'CLUE 1', 'AN EYEWITNESS')
    alw = fade(t, a, E(78) + .3)
    if alw > 0:
        glow(fr, 1120, 620, 160, 120, FENSTER, .6 * alw, 40)
        dy = Dyn(); dy.poly([(760, 760), (1180, 760), (1180, 730), (760, 730)], (50, 38, 30), int(255 * alw))
        figur(dy, 900, 760, 3.0, 'schreib', 0, 1, SIL, a=int(255 * alw)); dy.draw(fr)
    al = fade(t, T(79) - .2, 1e9)
    for i in range(2):
        schriftrolle(fr, 700 + i * 520, 620, 420, 360, al * fade(t, (wort('2', 80) - .3) if i else T(79) - .2, 1e9), 7, 1.0)
    headline(fr, t, T(79) - .1, E(80) + .2, (('LETTERS TO ', CREME), ('TACITUS', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, T(79) + .5, E(80) + .2, 'WRITTEN ABOUT 25 YEARS LATER', cy=255, col=CREME)
    headline(fr, t, T(81) - .1, 1e9, (('"', CREME), ('PLINIAN', OCKER), ('" ERUPTION', CREME)), size=96, cy=170, sp=8)
    unterzeile(fr, t, T(81) + .3, 1e9, 'SCIENTISTS STILL USE HIS NAME', cy=255, col=CREME)
    return fr


def s_schichten(t, lt, D):
    """Satz 82-83: Schichten wie Buchseiten: Bims unten, Asche der Glutwolken darüber."""
    fr = dunkel_bg((26, 20, 14))
    lagen = [(BIMS, 'PUMICE (FIRST DAY)', 200, 'pumice'), ((104, 92, 80), 'SURGE ASH', 70, 'ash'), ((140, 128, 112), 'PUMICE', 40, 'ash'),
             ((96, 84, 74), 'SURGE ASH', 80, 'surges')]
    y = 880; dy = Dyn(); labels = []
    for i, (c, lab, hh, w_) in enumerate(lagen):
        te = (T(83) - .2 + i * .7) if i else T(82) + .4
        al = fade(t, te, 1e9, .4)
        if al > 0: dy.poly([(500, y), (1420, y), (1420, y - hh), (500, y - hh)], c, int(255 * al))
        if i in (0, 1): labels.append((lab, y - hh / 2, al))
        y -= hh
    dy.draw(fr)
    for lab, yy, al in labels: label(fr, lab, 1640, yy, al, OCKER, 30)
    etikett(fr, t, T(82) - .1, 1e9, 'CLUE 2', 'THE LAYERS IN THE GROUND')
    headline(fr, t, wort('pages', 82) - .3, 1e9, 'LIKE THE PAGES OF A BOOK', size=80, cy=330, sp=8)
    return fr


def s_grabung(t, lt, D):
    """Satz 84: Ausgrabung ab 1748."""
    L = _bg(L_grabung, 'grabung')
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (30, -10))
    fr = bild(L, cam, ['g'], (1.0,))
    dy = Dyn()
    for i in range(4):
        (xx, yy), zz = cam.scr(1.0, 400 + i * 330, 905); roemer(dy, xx, yy, 2.0 * zz, 'hau', t * 4 + i * 1.3, 1 if i % 2 else -1)
    dy.draw(fr)
    kopfband(fr, 120)
    headline(fr, t, T(84) - .1, 1e9, '1748', size=120, cy=170, sp=16)
    unterzeile(fr, t, T(84) + .4, 1e9, 'THE DIGGING BEGINS', cy=260, col=OCKER)
    return fr


def s_fiorelli(t, lt, D):
    """Satz 85-87: Fiorelli; Hohlräume in der Asche; Gips."""
    fr = dunkel_bg((26, 20, 14))
    dy = Dyn()
    dy.poly([(360, 900), (1560, 900), (1560, 420), (360, 420)], (92, 84, 74))
    a = fade(t, T(86) - .2, 1e9)
    # Hohlraum in Form einer liegenden Gestalt (stilisiert, ohne Details)
    hohl = [(640, 760), (700, 700), (900, 690), (1080, 700), (1260, 720), (1290, 760), (1250, 790), (900, 800), (700, 800)]
    if a > 0: dy.poly(hohl, (30, 26, 24), int(255 * a)); dy.circ((600, 740), 46, (30, 26, 24), int(255 * a))
    g = ease((t - wort('plaster', 87) + .1) / 2.0)
    if g > 0: dy.poly(hohl, GIPS, int(255 * g)); dy.circ((600, 740), 46, GIPS, int(255 * g))
    if T(87) - .2 < t:   # Eingussröhre
        dy.line([(900, 420), (900, 690)], (60, 54, 50), 14, int(255 * fade(t, T(87) - .2, 1e9)))
    dy.draw(fr)
    headline(fr, t, T(85) - .1, 1e9, 'GIUSEPPE FIORELLI', size=90, cy=170, sp=8)
    unterzeile(fr, t, T(85) + .4, E(85) + .2, 'ARCHAEOLOGIST, FROM 1863', cy=255, col=OCKER)
    unterzeile(fr, t, T(86) - .1, E(86) + .2, 'HOLLOW SPACES IN THE HARDENED ASH', cy=255, col=OCKER)
    unterzeile(fr, t, T(87) - .1, 1e9, 'FILLED WITH PLASTER', cy=255, col=OCKER)
    return fr


def abguss(dy, x, y, s, a=255, col=GIPS, sitz=False):
    """Stilisierter Gipsabguss (sitzend/kauernd), ohne Details."""
    F = lambda u, v: (x + u * s, y + v * s)
    if sitz:
        dy.poly([F(-40, 0), F(40, 0), F(36, -40), F(10, -80), F(-20, -82), F(-36, -50)], col, a); dy.circ(F(-6, -96), 18 * s, col, a)
    else:
        dy.poly([F(-60, 0), F(60, 0), F(50, -26), F(0, -40), F(-50, -30)], col, a); dy.circ(F(-66, -16), 16 * s, col, a)


def s_dna(t, lt, D):
    """Satz 88-91: Geschichten über die Abgüsse; DNA 2024: Mann, nicht verwandt."""
    fr = dunkel_bg((24, 20, 16))
    dy = Dyn()
    al = fade(t, T(88) - .2, 1e9)
    abguss(dy, 700, 760, 2.4, int(255 * al), sitz=True); abguss(dy, 800, 790, 1.2, int(255 * al), sitz=True)
    abguss(dy, 1240, 780, 2.0, int(255 * al)); abguss(dy, 1290, 740, 2.0, int(255 * al))
    dy.draw(fr)
    if t < T(90) - .3:
        label(fr, '"MOTHER AND CHILD"', 740, 870, fade(t, wort('mother', 88) - .2, T(90) - .3), CREME, 34, K.SERIF)
        label(fr, '"2 SISTERS"', 1270, 870, fade(t, wort('sisters', 88) - .2, T(90) - .3), CREME, 34, K.SERIF)
    headline(fr, t, T(88) - .1, E(88) + .2, 'STORIES WE TOLD', size=96, cy=170, sp=10)
    al = fade(t, T(89) - .2, E(90) + .3)
    if al > 0:   # DNA-Helix
        dy = Dyn()
        for i in range(40):
            x = 560 + i * 20; y1 = 360 + 50 * math.sin(i * .45 + t * 2); y2 = 360 - 50 * math.sin(i * .45 + t * 2)
            dy.line([(x, y1), (x, y2)], (90, 84, 78), 2, int(200 * al)); dy.circ((x, y1), 6, OCKER, int(255 * al)); dy.circ((x, y2), 6, CREME, int(255 * al))
        dy.draw(fr)
        headline(fr, t, T(89) - .1, E(90) + .3, (('2024: ', OCKER), ('DNA TESTS', CREME)), size=90, cy=170, sp=8)
    if t > T(90) - .3:
        label(fr, 'A MAN, NOT RELATED', 740, 870, fade(t, T(90) - .2, 1e9), OCKER, 34, K.SANS)
        label(fr, 'AT LEAST ONE A MAN', 1270, 870, fade(t, wort('pair', 90) - .2, 1e9), OCKER, 34, K.SANS)
    headline(fr, t, T(91) - .1, 1e9, (('REAL PEOPLE, ', CREME), ('NEW STORIES', OCKER)), size=84, cy=170, sp=8)
    return fr


def s_datum(t, lt, D):
    """Satz 92: Kohleinschrift 2018: Oktober statt August?"""
    fr = dunkel_bg((26, 20, 14))
    dy = Dyn(); dy.poly([(460, 420), (1460, 420), (1460, 760), (460, 760)], (150, 132, 108)); dy.draw(fr)
    k = ease((t - T(92) - .5) / 2)
    put(fr, sprite((('XVI K NOV', (40, 34, 30)),), K.SERIF, 110, 14, shadow=False), 590, k)
    headline(fr, t, T(92) - .1, 1e9, (('AUGUST', CREME), (' OR ', OCKER), ('OCTOBER', CREME), ('?', OCKER)), size=90, cy=170, sp=8)
    unterzeile(fr, t, T(92) + .8, 1e9, 'CHARCOAL NOTE FOUND IN 2018: "17 OCTOBER"', cy=255, col=OCKER, size=30)
    label(fr, 'YEAR NOT WRITTEN, STILL DEBATED', 960, 840, fade(t, wort('October', 92) - .2, 1e9), CREME, 28)
    return fr


def s_antwort(t, lt, D):
    """Satz 93-96: Kapitel 8; drei Gründe."""
    fr = dunkel_bg((30, 22, 14))
    kap(fr, t, KAP(7) - .4, KAP(7) + 2.0, 8, 'THE ANSWER')
    a = max(KAP(7) + 2.1, T(93) - .1)
    headline(fr, t, a, 1e9, 'WHY DID SO MANY STAY?', size=84, cy=170, sp=8)
    gr = [('1', 'THEY DID NOT KNOW IT WAS A VOLCANO', T(94)), ('2', 'THE FIRST DANGER SEEMED SURVIVABLE INDOORS', T(95)),
          ('3', 'THE DEADLY SURGES CAME HOURS LATER, TOO FAST', T(96))]
    for i, (n, txt, te) in enumerate(gr):
        al = fade(t, te - .2, 1e9)
        if al <= 0: continue
        y = 420 + i * 150
        put(fr, sprite(((n, OCKER),), K.SERIF, 96, 4), y, al, cx=300)
        put(fr, sprite(((txt, CREME),), K.SANS, 36, 3), y, al, cx=400, links=True)
    return fr


def s_wahl2(t, lt, D):
    """Satz 97-99: nicht dumm; vernünftige Wahl; Briefe und Asche."""
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (20, -10))
    fr = stadt_bild(t, cam, .8)
    dunkel_ueber(fr, 1, 130)
    for x in (420, 1100, 1560): glow(fr, x, 760, 50, 40, FENSTER, .6, 20)
    headline(fr, t, T(97) - .1, E(98) + .2, (('NOT ', CREME), ('FOOLISH', OCKER)), size=100, cy=170, sp=10)
    unterzeile(fr, t, T(98) - .1, E(98) + .2, 'A SENSIBLE CHOICE WITH WHAT THEY KNEW', cy=255, col=CREME)
    al = fade(t, T(99) - .2, 1e9)
    if al > 0:
        dunkel_ueber(fr, al, 120)
        schriftrolle(fr, 640, 600, 380, 320, al, 7)
        dy = Dyn()
        for j in range(5): dy.poly([(1100, 760 - j * 50), (1500, 760 - j * 50), (1500, 712 - j * 50), (1100, 712 - j * 50)], mix(BIMS, (90, 80, 70), j % 2), int(255 * al))
        dy.draw(fr)
        label(fr, '2 LETTERS', 640, 820, al, OCKER, 34); label(fr, 'THE ASH', 1300, 820, al * fade(t, wort('ash', 99) - .3, 1e9), OCKER, 34)
        headline(fr, t, T(99) - .1, 1e9, 'HOW WE KNOW', size=90, cy=170, sp=10)
    return fr


def s_heute(t, lt, D):
    """Satz 100-102: Vesuv heute; 1944; 600.000 in der Roten Zone; ein Drittel unausgegraben."""
    L = _bg(L_heute, 'heute')
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-30, -20))
    fr = bild(L, cam, ['sky', 'stars', 'berg', 'stadt'], (.05, .05, .3, .7))
    headline(fr, t, T(100) - .1, E(100) + .2, (('LAST ERUPTION: ', CREME), ('1944', OCKER)), size=90, cy=170, sp=8)
    al = fade(t, T(101) - .2, E(101) + .3)
    if al > 0:
        (x, y), z = cam.scr(.3, 1120, 600)
        dy = Dyn(); pts = [(x + 520 * z * math.cos(a_), y + 300 * z * math.sin(a_)) for a_ in np.linspace(0, 2 * math.pi, 60)]
        dy.line(pts, (200, 60, 44), 4, int(255 * al * ease((t - T(101)) / 1.2))); dy.draw(fr)
        zaehler(fr, t, T(101) - .1, E(101) + .3, 600000, dauer=1.6, prefix='≈ ', size=96, cy=170)
        unterzeile(fr, t, T(101) + .4, E(101) + .3, 'PEOPLE LIVE IN THE RED ZONE', cy=260, col=OCKER)
    headline(fr, t, T(102) - .1, 1e9, (('1/3', OCKER), (' STILL BURIED', CREME)), size=96, cy=170, sp=8)
    return fr


def s_ausblick(t, lt, D):
    """Satz 103-104: Nächstes Video Berliner Mauer; Abo."""
    fr = Image.new('RGBA', (W, H), (14, 14, 18, 255))
    dy = Dyn()
    dy.poly([(0, 900), (W, 900), (W, H), (0, H)], (24, 24, 28))
    for k in range(16): dy.poly([(k * 124, 900), (k * 124 + 118, 900), (k * 124 + 118, 560), (k * 124, 560)], (54, 52, 54))
    dy.poly([(0, 540), (W, 540), (W, 570), (0, 570)], (70, 68, 68))
    dy.draw(fr)
    for x in (300, 960, 1620): glow(fr, x, 420, 200, 140, (200, 170, 120), .25, 50)
    headline(fr, t, T(103) - .2, E(103) + .3, (('NEXT  ', OCKER), ('BERLIN, 1989', CREME)), size=84, cy=170, sp=6)
    unterzeile(fr, t, T(103) + .8, E(103) + .3, 'THE NIGHT THE WALL FELL', cy=255, col=CREME)
    al = fade(t, T(104) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(215 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
K.SZENEN = [
    (0, s_mittag, None),
    (st(2, .4), s_hagel, ('fade', .7)),
    (st(5, .4), s_funde, ('dunkel', .9)),
    (st(6, .4), s_frage, ('fade', .8)),
    (KAP(0) - .9, s_stadt, ('dunkel', 1.0)),
    (st(10), s_wand, ('wipe', .6)),
    (st(11), s_berg, ('fade', .8)),
    (st(15), s_strabo, ('dunkel', .8)),
    (st(18), s_beben, ('fade', .8)),
    (st(22), s_warnung, ('dunkel', .8)),
    (st(26), s_auf, ('fade', .7)),
    (KAP(2) - .9, s_misenum, ('dunkel', 1.0)),
    (st(29), s_pinie, ('iris', .8)),
    (st(32), s_flotte, ('wipe', .6)),
    (KAP(3) - .9, s_wind, ('dunkel', 1.0)),
    (st(39), s_bims, ('fade', .6)),
    (st(42), s_wahl, ('dunkel', .8)),
    (st(46), s_last, ('whip', .5)),
    (st(50), s_flucht, ('fade', .8)),
    (KAP(4) - .9, s_kueste, ('dunkel', 1.0)),
    (st(56), s_stabiae, ('iris', .8)),
    (st(57), s_schlaf, ('fade', .7)),
    (st(59), s_kissen, ('fade', .7)),
    (st(61), s_boote, ('wipe', .6)),
    (KAP(5) - .9, s_kollaps, ('dunkel', 1.0)),
    (st(65), s_wort, ('fade', .6)),
    (st(67), s_herc, ('dunkel', .8)),
    (st(69), s_pompeji_surge, ('iris', .8)),
    (st(73), s_ende_plinius, ('dunkel', .9)),
    (st(76), s_begraben, ('fade', .8)),
    (KAP(6) - .9, s_briefe, ('dunkel', 1.0)),
    (st(82), s_schichten, ('wipe', .6)),
    (st(84), s_grabung, ('fade', .7)),
    (st(85), s_fiorelli, ('fade', .7)),
    (st(88), s_dna, ('dunkel', .8)),
    (st(92), s_datum, ('wipe', .6)),
    (KAP(7) - .9, s_antwort, ('dunkel', 1.0)),
    (st(97), s_wahl2, ('fade', .8)),
    (st(100), s_heute, ('iris', .8)),
    (st(103, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('stadt', L_stadt), ('stadtd', L_stadt_dunkel), ('land', L_land), ('bucht', L_bucht), ('hafen', L_hafen), ('kueste', L_kueste),
                 ('strand', L_strand), ('meernacht', L_meernacht), ('innen', L_innen), ('heute', L_heute), ('grabung', L_grabung), ('karte', L_karte)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
