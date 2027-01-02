"""Video 11: The Night the Berlin Wall Fell - Bildspur (Baukasten produktion/kit).
Aufruf: python produktion/11_mauerfall/render.py [--still t1,t2] [--bereich a,b] [--jobs N]"""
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
KAPS = [9, 25, 37, 50, 61, 74, 95]


def wort(token, i, nth=0):
    """Wortzeit; fehlt das Wort (andere Schreibung), dann Satzanfang + kleiner Versatz."""
    try: return K.wort(token, i, nth)
    except KeyError:
        print('WARNUNG Wort fehlt:', token, i, file=sys.stderr); return T(i) + .3


def st(i, vor=.35): return T(i) - vor


def KAP(i): return T(KAPS[i])


# ---------- Farben (innerhalb der Marke) ----------
NACHT = [(0, (9, 10, 15)), (420, (22, 24, 32)), (640, (48, 40, 40)), (720, (70, 52, 40))]
NACHT_GLUT = [(0, (10, 10, 14)), (400, (30, 28, 34)), (620, (86, 60, 40)), (720, (120, 80, 44))]
TAG61 = [(0, (20, 22, 28)), (380, (56, 56, 62)), (620, (110, 96, 80)), (720, (140, 118, 90))]
HERBST = [(0, (14, 14, 18)), (400, (40, 36, 40)), (640, (96, 70, 48)), (720, (128, 90, 54))]
WUESTE = [(0, (20, 18, 22)), (380, (70, 54, 46)), (620, (160, 112, 66)), (720, (196, 140, 80))]
BETON, BETON_D, BETON_H = (104, 100, 96), (70, 68, 66), (140, 134, 126)
SAND = (86, 76, 62)
PAPIER, TINTE = (200, 188, 160), (48, 40, 34)
HAUS, HAUS_D = (36, 34, 38), (26, 25, 29)
TV = (170, 190, 210)
STAHL = (44, 46, 52)


def kap(fr, t, a, b, nr, titel):
    """Kapitelkarte mit kräftiger Abdunklung, damit nichts durchscheint."""
    k = fade(t, a, b, .5, .6)
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(170 * k))))
    kapitelkarte(fr, t, a, b, nr, titel)


def KAPKARTE(fr, t, i, titel):
    kap(fr, t, KAP(i) - .4, KAP(i) + 2.0, i + 1, titel)


def nach_kap(i, satz):
    """Frühester Start für Text nach der Kapitelkarte."""
    return max(KAP(i) + 2.1, T(satz) - .15)


def dunkel_ueber(fr, k, a=150):
    if k > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 8, int(a * min(1, k)))))


def _dunkel(warm=(30, 20, 12)):
    fr = Image.new('RGBA', (W, H), (16, 16, 19, 255))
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


def zettel(fr, cx, cy, w, h, a, zeilen=8, k=1.0, winkel=0., col=PAPIER, titel=None, hell=None):
    """Blatt Papier mit Textzeilen (hell: Index der hervorgehobenen Zeile)."""
    if a <= 0: return
    c, s_ = math.cos(winkel), math.sin(winkel)
    R = lambda u, v: (cx + u * c - v * s_, cy + u * s_ + v * c)
    dy = Dyn(); dy.poly([R(-w / 2 + 8, -h / 2 + 10), R(w / 2 + 8, -h / 2 + 10), R(w / 2 + 8, h / 2 + 10), R(-w / 2 + 8, h / 2 + 10)], (0, 0, 0), int(120 * a))
    dy.poly([R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)], col, int(250 * a))
    r = np.random.default_rng(int(w * 3 + h))
    for j in range(zeilen):
        if j / zeilen > k: break
        v = -h / 2 + (90 if titel else 40) + j * (h - (130 if titel else 80)) / max(1, zeilen - 1)
        ww = (w - 80) * r.uniform(.6, 1)
        dy.line([R(-w / 2 + 40, v), R(-w / 2 + 40 + ww, v)], OCKER if hell == j else TINTE, 6 if hell == j else 4, int(210 * a))
    dy.draw(fr)
    if titel: label(fr, titel, *R(0, -h / 2 + 46), a, TINTE, 26)


def uhr(fr, cx, cy, r, stunde, minute, a, col=CREME):
    if a <= 0: return
    dy = Dyn()
    pts = [(cx + r * math.cos(u), cy + r * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 64)]
    dy.line(pts, col, 6, int(230 * a))
    for i in range(12):
        an = i / 12 * 2 * math.pi
        dy.line([(cx + r * .8 * math.sin(an), cy - r * .8 * math.cos(an)), (cx + r * .92 * math.sin(an), cy - r * .92 * math.cos(an))], col, 5, int(200 * a))
    hm = (stunde % 12 + minute / 60) / 12 * 2 * math.pi; mm = minute / 60 * 2 * math.pi
    dy.line([(cx, cy), (cx + r * .5 * math.sin(hm), cy - r * .5 * math.cos(hm))], OCKER, 10, int(255 * a))
    dy.line([(cx, cy), (cx + r * .78 * math.sin(mm), cy - r * .78 * math.cos(mm))], col, 6, int(255 * a))
    dy.circ((cx, cy), 9, OCKER, int(255 * a)); dy.draw(fr)


def liste(fr, t, items, x=420, y0=420, dy_=130, size=40, nr_size=80):
    """items: [(nr, text, t_ein)] als nummerierte Liste."""
    for i, (n, txt, te) in enumerate(items):
        al = fade(t, te - .2, 1e9)
        if al <= 0: continue
        y = y0 + i * dy_
        put(fr, sprite(((n, OCKER),), K.SERIF, nr_size, 4), y, al, cx=x - 90)
        put(fr, sprite(((txt, CREME),), K.SANS, size, 3), y, al, cx=x, links=True)


# ===================== Figuren =====================
def mensch(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, a=255, art='mann', rim=None):
    """Moderne Figur (kein Rock): art = mann | frau | kind | muetze (Schirmmütze) | helm (Polizei mit Schild)."""
    if art == 'kind': s *= .62
    hc = figur(dy, x, y, s, pose, ph, dirn, col, kilt=False, a=a, rim=rim)
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    if art == 'frau':   # Mantel bis zum Knie
        dy.poly([F(-9, -80), F(9, -80), F(15, -24), F(-14, -24)], col, a)
    if art in ('mann', 'muetze', 'helm') and pose in ('steh', 'zeig'):   # Jacke
        dy.poly([F(-9, -80), F(9, -80), F(11, -42), F(-11, -42)], col, a)
    if art == 'muetze':
        hx, hy = hc
        dy.poly([(hx - 11 * s, hy - 6 * s), (hx + 11 * s, hy - 6 * s), (hx + 13 * s, hy - 14 * s), (hx - 10 * s, hy - 15 * s)], col, a)
        dy.line([(hx + dirn * 2 * s, hy - 5 * s), (hx + dirn * 14 * s, hy - 3 * s)], col, 3 * s, a)
    if art == 'helm':
        hx, hy = hc
        dy.poly([(hx - 11 * s, hy - 1 * s)] + [(hx + 11 * s * math.cos(u), hy - 2 * s - 12 * s * math.sin(u)) for u in np.linspace(math.pi, 0, 9)], col, a)
        dy.poly([F(14, -78), F(30, -80), F(30, -22), F(14, -20)], mix(col, (60, 64, 72), .5), a)   # Schild
    return hc


def menge(dy, x0, x1, y, s, n, t, seed, col=SIL, arme=.15, tiefe=0, dirn=None, geh=False, tempo=3.0, a=255, spread=30):
    """Menschenmenge zwischen x0 und x1; gibt Handpositionen (für Kerzen) zurück."""
    r = np.random.default_rng(seed); hands = []
    for i in range(n):
        xx = r.uniform(x0, x1); yy = y + r.uniform(0, spread) * (1 if tiefe else 0) + r.uniform(-3, 3)
        ss = s * r.uniform(.9, 1.08) * (1 + (yy - y) / 900)
        d_ = dirn if dirn else (1 if r.random() < .5 else -1)
        art = ['mann', 'frau', 'mann', 'frau', 'kind'][r.integers(0, 5)] if r.random() < .95 else 'kind'
        pose = 'geh' if geh else ('zeig' if r.random() < arme else 'steh')
        mensch(dy, xx + (d_ * tempo * 9 * t * s if geh else 0), yy, ss, pose, t * tempo + r.uniform(0, 6), d_, col, a, art)
        hands.append((xx + d_ * 14 * ss + (d_ * tempo * 9 * t * s if geh else 0), yy - 50 * ss, ss))
    return hands


def kerzen(fr, hands, t, a=1.0, anteil=.6, seed=5):
    r = np.random.default_rng(seed)
    dy = Dyn()
    pts = []
    for (x, y, s) in hands:
        if r.random() > anteil: continue
        fl = .8 + .2 * math.sin(t * 9 + x)
        dy.line([(x, y), (x, y - 14 * s)], (200, 190, 170), 3 * s, int(230 * a))
        dy.circ((x, y - 18 * s), 3.2 * s * fl, (255, 210, 130), int(255 * a)); pts.append((x, y - 18 * s, s))
    dy.draw(fr)
    if pts:
        g = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        for x, y, s in pts:
            rr = 18 * s / 4; d.ellipse([x / 4 - rr, y / 4 - rr, x / 4 + rr, y / 4 + rr], fill=FENSTER + (int(140 * a),))
        fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR))


def sitzend(dy, x, y, s, col=SIL, a=255, muetze=False):
    """Oberkörper hinter einem Tisch (Tischkante bei y)."""
    dy.poly([(x - 22 * s, y), (x - 18 * s, y - 46 * s), (x + 18 * s, y - 46 * s), (x + 22 * s, y)], col, a)
    dy.circ((x, y - 60 * s), 12 * s, col, a)


def hinterkopf(dy, x, y, s, col=SIL, a=255):
    """Zuschauer von hinten (Kopf und Schultern), Unterkante bei y."""
    dy.poly([(x - 40 * s, y), (x - 34 * s, y - 40 * s), (x - 14 * s, y - 50 * s), (x + 14 * s, y - 50 * s), (x + 34 * s, y - 40 * s), (x + 40 * s, y)], col, a)
    dy.circ((x, y - 70 * s), 22 * s, col, a)


# ===================== Bauten =====================
def mauer_segmente(p, x0, x1, base, h, col=BETON, fuge=BETON_D, rohr=BETON_H, breite=120, schrift=False, seed=0):
    """Mauer aus L-Elementen mit Rohrauflage."""
    r = np.random.default_rng(seed)
    p.rect(x0, base - h, x1, base, col)
    x = x0
    while x < x1:
        p.line([(x, base - h + 6), (x, base)], fuge, 3)
        if r.random() < .5: p.rect(x + 6, base - h + 10, x + breite - 6, base, mix(col, (0, 0, 0), r.uniform(0, .08)))
        x += breite
    p.rect(x0, base - h - 16, x1, base - h + 4, rohr)
    p.line([(x0, base - h - 16), (x1, base - h - 16)], mix(rohr, CREME, .3), 2)
    if schrift:
        for k in range(8):
            xx = r.uniform(x0, x1); yy = r.uniform(base - h * .7, base - h * .2)
            p.line([(xx, yy), (xx + r.uniform(30, 90), yy + r.uniform(-14, 14))], [OCKER, ROT, (70, 90, 120)][k % 3], 7, 160)


def wachturm(p, x, base, h, col=(60, 58, 56), licht=True):
    p.rect(x - 14, base - h, x + 14, base, col)
    p.rect(x - 34, base - h - 60, x + 34, base - h, mix(col, (0, 0, 0), .1))
    p.rect(x - 40, base - h - 70, x + 40, base - h - 58, mix(col, CREME, .1))
    for k in range(3): p.rect(x - 28 + k * 20, base - h - 48, x - 14 + k * 20, base - h - 18, (30, 32, 36) if not licht else (120, 110, 84))
    if licht: p.glow(x + 40, base - h - 40, 50, 30, FENSTER, 120, 20)


def laterne(p, x, base, h, col=(28, 28, 32), licht=FENSTER):
    p.line([(x, base), (x, base - h), (x + 40, base - h - 10)], col, 7)
    p.glow(x + 40, base - h, 80, 60, licht, 140, 40)
    p.ell(x + 40, base - h - 4, 12, 7, (255, 214, 150))


def haeuserzeile(p, base, seed, col, hmin=240, hmax=420, fenster=.25, x0=-MX, x1=W + MX, antennen=False):
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        w = r.uniform(150, 260); h = r.uniform(hmin, hmax)
        p.rect(x, base - h, x + w, base, mix(col, (0, 0, 0), r.uniform(0, .15)))
        for fy in np.arange(base - h + 30, base - 40, 46):
            for fx in np.arange(x + 18, x + w - 24, 38):
                if r.random() < fenster: p.rect(fx, fy, fx + 18, fy + 26, FENSTER, int(r.uniform(120, 220)))
        if antennen and r.random() < .7:
            ax = x + r.uniform(30, w - 30); p.line([(ax, base - h), (ax, base - h - 40)], col, 3)
            for k in range(3): p.line([(ax - 18 + k * 4, base - h - 30 + k * 8), (ax + 18 - k * 4, base - h - 30 + k * 8)], col, 3)
        x += w + r.uniform(0, 8)


def fernsehturm(p, x, base, h, col=(24, 24, 30)):
    p.poly([(x - 14, base), (x - 7, base - h * .62), (x + 7, base - h * .62), (x + 14, base)], col)
    p.ell(x, base - h * .68, 38, 38, col)
    p.line([(x, base - h * .74), (x, base - h)], col, 6)
    p.glow(x, base - h, 10, 10, (240, 80, 60), 220, 6)


def bruecke(p, base, col=STAHL, x0=-MX, x1=W + MX):
    """Stahlbogenbrücke (Bösebrücke), Fahrbahn bei base."""
    p.rect(x0, base, x1, base + 30, mix(col, (0, 0, 0), .2))
    xs = np.linspace(x0, x1, 80)
    top = [(x, base - 260 * math.sin(math.pi * (x - x0) / (x1 - x0)) - 30) for x in xs]
    p.line(top, col, 14)
    for x, y in top[::5]: p.line([(x, y), (x, base)], col, 5)
    for i in range(0, len(top) - 5, 5): p.line([top[i], (top[i + 5][0], base)], col, 3)


def schlagbaum(dy, x, y, L, k, col=ROT, a=255):
    """Schlagbaum, k=0 zu (waagerecht), k=1 offen (senkrecht). Drehpunkt bei (x,y)."""
    an = -k * math.pi / 2 * .95
    dy.poly([(x - 14, y + 90), (x + 14, y + 90), (x + 14, y - 6), (x - 14, y - 6)], (40, 40, 44), a)
    for j in range(6):
        u0, u1 = j / 6 * L, (j + 1) / 6 * L
        dy.line([(x + u0 * math.cos(an), y + u0 * math.sin(an)), (x + u1 * math.cos(an), y + u1 * math.sin(an))], col if j % 2 == 0 else CREME, 14, a)


def brandenburger_tor(p, cx, base, s, col=(26, 25, 30)):
    w = 620 * s
    p.rect(cx - w / 2, base - 40 * s, cx + w / 2, base, col)
    for k in range(6):
        x = cx - w / 2 + 40 * s + k * (w - 80 * s) / 5
        p.rect(x - 16 * s, base - 330 * s, x + 16 * s, base - 40 * s, col)
    p.rect(cx - w / 2 - 10 * s, base - 400 * s, cx + w / 2 + 10 * s, base - 330 * s, col)
    p.rect(cx - 160 * s, base - 450 * s, cx + 160 * s, base - 400 * s, col)
    p.poly([(cx - 70 * s, base - 450 * s), (cx - 60 * s, base - 500 * s), (cx + 60 * s, base - 500 * s), (cx + 70 * s, base - 450 * s)], col)
    p.line([(cx, base - 500 * s), (cx + 6 * s, base - 560 * s)], col, 10 * s)
    p.ell(cx + 8 * s, base - 566 * s, 18 * s, 14 * s, col)


def kirche(p, cx, base, s, col=(28, 26, 30)):
    """Kirche mit hohem Turm (vereinfacht, St. Nikolai)."""
    p.rect(cx - 320 * s, base - 260 * s, cx + 260 * s, base, col)
    p.poly([(cx - 340 * s, base - 260 * s), (cx + 280 * s, base - 260 * s), (cx + 200 * s, base - 380 * s), (cx - 260 * s, base - 380 * s)], col)
    p.rect(cx - 60 * s, base - 620 * s, cx + 60 * s, base, col)
    p.ell(cx, base - 650 * s, 56 * s, 46 * s, col)
    p.rect(cx - 30 * s, base - 720 * s, cx + 30 * s, base - 650 * s, col)
    p.ell(cx, base - 740 * s, 28 * s, 24 * s, col)
    p.line([(cx, base - 760 * s), (cx, base - 830 * s)], col, 8 * s)
    for k in range(5):
        x = cx - 280 * s + k * 110 * s
        if abs(x - cx) < 80 * s: continue
        p.rect(x, base - 220 * s, x + 44 * s, base - 80 * s, FENSTER, 150)


def botschaft(p, cx, base, s, col=(40, 36, 38)):
    """Barockpalais mit Balkon (vereinfacht)."""
    w = 900 * s
    p.rect(cx - w / 2, base - 360 * s, cx + w / 2, base, col)
    p.poly([(cx - w / 2 - 20 * s, base - 360 * s), (cx + w / 2 + 20 * s, base - 360 * s), (cx + w / 2, base - 400 * s), (cx - w / 2, base - 400 * s)], mix(col, CREME, .08))
    p.poly([(cx - 160 * s, base - 400 * s), (cx + 160 * s, base - 400 * s), (cx, base - 470 * s)], col)
    for row in range(2):
        for k in range(9):
            x = cx - w / 2 + 50 * s + k * (w - 100 * s) / 8
            y = base - 320 * s + row * 150 * s
            p.rect(x - 18 * s, y, x + 18 * s, y + 80 * s, FENSTER, 170 if (k + row) % 3 else 90)
    p.rect(cx - 90 * s, base - 200 * s, cx + 90 * s, base - 186 * s, mix(col, CREME, .15))   # Balkon


# ===================== Karte: Mitteleuropa (vereinfacht) =====================
LAT0, LON0, PX = 50.8, 12.75, .92 * 111      # Pixel pro Grad Breite


def geo(lat, lon):
    return (960 + (lon - LON0) * PX * math.cos(math.radians(51)), 540 + (LAT0 - lat) * PX)


DDR = [(53.95, 10.9), (53.4, 10.6), (53.05, 11.3), (52.9, 10.8), (52.5, 10.95), (52.0, 10.6), (51.6, 10.6), (51.3, 10.2), (51.0, 10.05),
       (50.6, 10.05), (50.35, 10.75), (50.25, 11.9), (50.3, 12.2), (50.2, 12.5), (50.4, 12.95), (50.75, 13.9), (50.85, 14.8), (51.2, 15.0),
       (51.8, 14.65), (52.4, 14.6), (52.9, 14.2), (53.4, 14.35), (53.9, 14.25), (54.1, 13.8), (54.5, 13.4), (54.6, 13.0), (54.2, 12.4),
       (54.05, 11.5), (53.95, 10.9)]
NORDSEE = [(56.0, 3.5), (53.35, 3.5), (53.45, 6.9), (53.9, 8.6), (54.9, 8.6), (56.0, 8.1)]
OSTSEE = [(56.0, 10.6), (54.9, 10.2), (54.4, 10.2), (54.0, 10.8), (53.95, 11.0), (54.1, 11.8), (54.2, 12.4), (54.6, 13.0), (54.45, 13.7),
          (54.0, 14.2), (54.2, 16.0), (54.6, 17.5), (54.8, 18.3), (54.4, 18.6), (54.6, 19.8), (55.2, 21.5), (56.0, 21.5)]
VORHANG_SUED = [(50.3, 12.2), (50.1, 12.35), (49.6, 12.5), (49.0, 13.4), (48.6, 13.8), (48.8, 14.9), (48.6, 15.9), (48.7, 16.9), (48.0, 17.1),
                (47.7, 17.0), (47.6, 16.6), (47.3, 16.5), (46.9, 16.1), (46.5, 16.4)]
ORTE = {'BERLIN': (52.52, 13.40), 'LEIPZIG': (51.34, 12.37), 'PRAGUE': (50.08, 14.43), 'BUDAPEST': (47.50, 19.04), 'VIENNA': (48.21, 16.37),
        'SOPRON': (47.68, 16.59), 'BONN': (50.73, 7.10)}
SEITE = {'BERLIN': (0, -40), 'LEIPZIG': (-80, 30), 'PRAGUE': (0, 40), 'BUDAPEST': (0, 40), 'VIENNA': (-70, 30), 'SOPRON': (95, 0), 'BONN': (0, 40)}
LAENDER = [('EAST GERMANY', 51.75, 12.4, 'ddr'), ('WEST GERMANY', 50.6, 8.6, 'west'), ('POLAND', 52.3, 18.2, 'ost'), ('CZECHOSLOVAKIA', 49.55, 16.0, 'ost'),
           ('AUSTRIA', 47.55, 13.6, 'west'), ('HUNGARY', 46.85, 18.6, 'ost')]
LAND, LAND_O, MEER = (50, 46, 44), (40, 36, 38), (22, 28, 38)


def L_karte():
    def land(p):
        p.rect(-MX, -MY, W + MX, H + MY, LAND)
        p.poly([geo(*q) for q in NORDSEE], MEER); p.poly([geo(*q) for q in OSTSEE], MEER)
        p.line([geo(*q) for q in NORDSEE[1:-1]], (60, 70, 84), 3); p.line([geo(*q) for q in OSTSEE[1:-1]], (60, 70, 84), 3)
    def ddr(p):
        p.poly([geo(*q) for q in DDR], (74, 56, 44))
        p.line([geo(*q) for q in DDR], (120, 90, 62), 3)
    def vorhang(p):
        p.line([geo(*q) for q in DDR[:13]], (150, 60, 48), 5)
        p.line([geo(*q) for q in VORHANG_SUED], (150, 60, 48), 5)
    return {'land': _p(land), 'ddr': _p(ddr), 'vorhang': _p(vorhang)}


def karte_bild(t, cam, orte=(), linien=(), pulse=(), laender=1.0, ddr=1.0, vorhang=1.0, hinweis=1.0, luecke=0.0):
    L = K.layers('karte', L_karte)
    fr = grund(L['land'], cam, 1.0)
    a = np.asarray(fr).astype(np.float32); a[..., :3] += KA._noise()[..., None] * 6; fr = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    place(fr, L['ddr'], cam, 1.0, ddr)
    place(fr, L['vorhang'], cam, 1.0, vorhang)
    if luecke > 0:   # Loch im Vorhang an der ungarisch-österreichischen Grenze
        (x, y), z = cam.scr(1.0, *geo(47.65, 16.62))
        glow(fr, x, y, 60 * z, 60 * z, OCKER, .8 * luecke, 30)
        dy = Dyn(); dy.circ((x, y), 16 * z, LAND, int(255 * luecke)); dy.draw(fr)
    for name, lat, lon, art in LAENDER:
        if laender <= 0: break
        (x, y), z = cam.scr(1.0, *geo(lat, lon))
        label(fr, name, x, y, laender * (.9 if art == 'ddr' else .55), OCKER if art == 'ddr' else (170, 160, 146), int(24 * min(1.6, z)))
    for pts, k, col in linien:
        pfeil_linie(fr, [cam.scr(1.0, *geo(*q))[0] for q in pts], k, col)
    for name, al in orte:
        if al <= 0: continue
        (x, y), z = cam.scr(1.0, *geo(*ORTE[name]))
        dy = Dyn(); dy.circ((x, y), 9, OCKER, int(255 * al))
        if name in pulse:
            ph = (t * .8) % 1; dy.circ((x, y), 9 + 30 * ph, OCKER, int(120 * al * (1 - ph)))
        dy.draw(fr)
        ox, oy = SEITE[name]
        label(fr, name, x + ox, y + oy, al, CREME, 28)
    if hinweis > 0: label(fr, 'SIMPLIFIED MAP', 1700, 900, .55 * hinweis, (150, 140, 120), 20)
    return fr


def kamera_karte(lt, D, z0, z1, c0, c1):
    return kamera(lt, D, z0, z1, (c0[0] - W / 2, c0[1] - H / 2), (c1[0] - W / 2, c1[1] - H / 2))


# ===================== Karte: Berlin (vereinfacht) =====================
B_LAT, B_LON, B_PX = 52.515, 13.40, 2300.0    # Pixel pro Grad Breite
WB = [(52.66, 13.30), (52.63, 13.21), (52.58, 13.13), (52.53, 13.12), (52.47, 13.13), (52.42, 13.10), (52.39, 13.13), (52.40, 13.24),
      (52.40, 13.31), (52.38, 13.40), (52.40, 13.50), (52.44, 13.49), (52.47, 13.46), (52.50, 13.44), (52.507, 13.39), (52.516, 13.377),
      (52.535, 13.385), (52.555, 13.398), (52.58, 13.36), (52.63, 13.35)]
UEBERGAENGE = {'BORNHOLMER STREET': (52.555, 13.398), 'BRANDENBURG GATE': (52.516, 13.377), 'CHECKPOINT CHARLIE': (52.507, 13.39),
               'INVALIDENSTRASSE': (52.529, 13.375), 'SONNENALLEE': (52.466, 13.458)}
U_SEITE = {'BORNHOLMER STREET': (-150, -34), 'BRANDENBURG GATE': (-190, 16), 'CHECKPOINT CHARLIE': (190, 24), 'INVALIDENSTRASSE': (-190, -30),
           'SONNENALLEE': (150, 30)}


def bgeo(lat, lon):
    return (960 + (lon - B_LON) * B_PX * math.cos(math.radians(52.5)), 520 + (B_LAT - lat) * B_PX)


def L_berlin():
    def land(p):
        p.rect(-MX, -MY, W + MX, H + MY, (46, 40, 38))
        p.poly([bgeo(*q) for q in WB], (60, 60, 64))
        for xx, yy in ((bgeo(52.52, 13.41)),):
            p.ell(xx, yy, 14, 14, (70, 56, 46))
    def mauer(p):
        p.line([bgeo(*q) for q in WB] + [bgeo(*WB[0])], (200, 190, 176), 6)
    return {'land': _p(land), 'mauer': _p(mauer)}


def berlin_bild(t, cam, punkte=(), pulse=(), hinweis=1.0, texte=1.0, offen=0.0):
    L = K.layers('berlin', L_berlin)
    fr = grund(L['land'], cam, 1.0)
    a = np.asarray(fr).astype(np.float32); a[..., :3] += KA._noise()[..., None] * 6; fr = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    place(fr, L['mauer'], cam, 1.0)
    (x, y), z = cam.scr(1.0, *bgeo(52.45, 13.22)); label(fr, 'WEST BERLIN', x, y, .8 * texte, CREME, 34)
    (x, y), z = cam.scr(1.0, *bgeo(52.575, 13.62)); label(fr, 'EAST BERLIN', x, y, .8 * texte, OCKER, 34)
    for name, al in punkte:
        if al <= 0: continue
        (x, y), z = cam.scr(1.0, *bgeo(*UEBERGAENGE[name]))
        dy = Dyn(); col = OCKER if offen > 0 else CREME
        dy.circ((x, y), 11, col, int(255 * al))
        if name in pulse:
            ph = (t * .8) % 1; dy.circ((x, y), 11 + 34 * ph, OCKER, int(130 * al * (1 - ph)))
        dy.draw(fr)
        ox, oy = U_SEITE[name]; label(fr, name, x + ox, y + oy, al, CREME, 24)
    if offen > 0:
        for name, al in punkte:
            (x, y), z = cam.scr(1.0, *bgeo(*UEBERGAENGE[name])); glow(fr, x, y, 50, 50, OCKER, .5 * offen * al, 24)
    if hinweis > 0: label(fr, 'SIMPLIFIED MAP', 1700, 900, .55 * hinweis, (150, 140, 120), 20)
    return fr


# ===================== Ebenen =====================
def L_grenze():
    """Übergang Bornholmer Straße bei Nacht: Brücke, Schlagbaum-Bereich, Kontrollhäuschen, Flutlicht."""
    def hinten(p):
        haeuserzeile(p, 700, 4, HAUS_D, 180, 320, .2)
    def bruecke_l(p):
        bruecke(p, 760, STAHL, -MX, W + MX)
    def vorn(p):
        p.rect(-MX, 780, W + MX, H + MY, (34, 33, 36))
        for k in range(12): p.line([(-MX + k * 200, 900), (-MX + k * 200 + 110, 900)], (70, 68, 66), 5)
        p.rect(1380, 560, 1620, 790, (40, 40, 46)); p.rect(1400, 600, 1600, 680, (150, 130, 90))   # Kontrollhäuschen
        p.rect(1370, 545, 1630, 565, (56, 56, 62))
        for x in (260, 1760): laterne(p, x, 790, 420, (30, 30, 34), (250, 235, 200))
    return {'sky': sky(NACHT, [(960, 700, 900, 200, (90, 70, 50), .35)]), 'stars': stars(50, 11, 300), 'hinten': _p(hinten),
            'bruecke': _p(bruecke_l), 'vorn': _p(vorn)}


def grenze_bild(cam):
    L = K.layers('grenze', L_grenze)
    fr = grund(L['sky'], cam, .05)
    for k, d in (('stars', .05), ('hinten', .3), ('bruecke', .6), ('vorn', 1.0)): place(fr, L[k], cam, d)
    return fr


def L_mauer():
    """Mauer mit Todesstreifen, Blick von Osten (1980er)."""
    def hinten(p):
        haeuserzeile(p, 620, 7, HAUS_D, 140, 300, .25, antennen=True)
        fernsehturm(p, 1500, 620, 520)
    def streifen(p):
        p.rect(-MX, 640, W + MX, 800, SAND)
        mauer_segmente(p, -MX, W + MX, 700, 160, BETON, BETON_D, BETON_H, 110, seed=3)
        wachturm(p, 420, 790, 260)
        for x in (900, 1400): laterne(p, x, 790, 300, (40, 40, 44), (250, 235, 200))
    def vorn(p):
        mauer_segmente(p, -MX, W + MX, H + MY, 260, (84, 80, 78), (58, 56, 54), (112, 108, 100), 160, seed=5)
    return {'sky': sky(NACHT, [(1500, 300, 600, 300, (80, 60, 50), .3)]), 'hinten': _p(hinten), 'streifen': _p(streifen), 'vorn': _p(vorn)}


def mauer_bild(cam, vorn=True):
    L = K.layers('mauer', L_mauer)
    fr = grund(L['sky'], cam, .05)
    place(fr, L['hinten'], cam, .3); place(fr, L['streifen'], cam, .65)
    if vorn: place(fr, L['vorn'], cam, 1.0)
    return fr


def L_strasse61():
    """Berliner Straße im August 1961 (Dämmerung), ohne Fernsehturm."""
    def hinten(p):
        haeuserzeile(p, 760, 21, (44, 42, 46), 300, 480, .3)
    def vorn(p):
        p.rect(-MX, 760, W + MX, H + MY, (40, 38, 40))
        for k in range(30): p.line([(-MX + k * 80, 860), (-MX + k * 80 + 40, 860)], (76, 72, 66), 4)
        laterne(p, 1680, 770, 360, (30, 30, 34))
    return {'sky': sky(TAG61, [(960, 700, 1100, 200, GLUT, .35)]), 'hinten': _p(hinten), 'vorn': _p(vorn)}


def L_presse():
    """Pressesaal: Bühne mit Tisch, Vorhang, Scheinwerfer."""
    def wand(p):
        p.rect(-MX, -MY, W + MX, H + MY, (30, 28, 32))
        for k in range(30): p.rect(-MX + k * 76, -MY, -MX + k * 76 + 38, 620, (36, 33, 37))
        p.glow(960, 360, 700, 260, (120, 96, 70), 110, 80)
    def tisch(p):
        p.rect(420, 620, 1500, 700, (70, 52, 40)); p.rect(420, 700, 1500, 760, (54, 40, 32))
        p.line([(420, 620), (1500, 620)], (140, 110, 80), 3)
    return {'wand': _p(wand), 'tisch': _p(tisch)}


def L_zimmer():
    """Wohnzimmer bei Nacht mit Fernseher."""
    def raum(p):
        p.rect(-MX, -MY, W + MX, H + MY, (26, 24, 28))
        p.rect(-MX, 760, W + MX, H + MY, (34, 30, 30))
        p.rect(200, 180, 560, 560, (14, 16, 22)); p.line([(380, 180), (380, 560)], (40, 38, 42), 8); p.line([(200, 370), (560, 370)], (40, 38, 42), 8)
        p.rect(1500, 200, 1700, 520, (40, 36, 34))   # Regal
        for k in range(4): p.rect(1510, 220 + k * 76, 1690, 228 + k * 76, (60, 50, 42))
    def moebel(p):
        p.rect(1040, 560, 1440, 760, (44, 36, 32))   # TV-Schrank
        p.rect(1080, 340, 1400, 560, (30, 30, 34))   # TV-Gehäuse
    return {'raum': _p(raum), 'moebel': _p(moebel)}


def L_tor():
    def hinten(p):
        haeuserzeile(p, 700, 31, HAUS_D, 150, 260, .2)
        brandenburger_tor(p, 960, 760, 1.0, (28, 27, 32))
    def wall(p):
        p.rect(-MX, 760, W + MX, 880, (92, 88, 84)); p.line([(-MX, 760), (W + MX, 760)], (150, 144, 134), 4)
        p.rect(-MX, 880, W + MX, H + MY, (30, 30, 34))
    return {'sky': sky(NACHT_GLUT, [(960, 600, 900, 240, (120, 90, 60), .4)]), 'hinten': _p(hinten), 'wall': _p(wall)}


def L_leipzig():
    def hinten(p):
        haeuserzeile(p, 760, 41, HAUS_D, 260, 420, .3)
        kirche(p, 820, 760, 1.0)
    def vorn(p):
        p.rect(-MX, 760, W + MX, H + MY, (36, 34, 36))
    return {'sky': sky(HERBST, [(820, 500, 700, 300, (80, 60, 44), .3)]), 'hinten': _p(hinten), 'vorn': _p(vorn)}


def L_alex():
    def hinten(p):
        haeuserzeile(p, 760, 51, HAUS_D, 200, 360, .2)
        fernsehturm(p, 1380, 760, 700)
    def vorn(p):
        p.rect(-MX, 760, W + MX, H + MY, (38, 36, 38))
    return {'sky': sky(HERBST, [(1380, 300, 500, 200, (90, 70, 50), .3)]), 'hinten': _p(hinten), 'vorn': _p(vorn)}


def L_prag():
    def hinten(p):
        botschaft(p, 960, 700, 1.0)
    def garten(p):
        p.rect(-MX, 700, W + MX, H + MY, (36, 38, 34))
        for x in np.arange(-MX, W + MX, 34): p.line([(x, 700), (x, 640)], (20, 20, 22), 4)   # Zaun
        p.line([(-MX, 650), (W + MX, 650)], (20, 20, 22), 5)
    return {'sky': sky(HERBST, [(960, 600, 900, 200, (90, 66, 46), .3)]), 'hinten': _p(hinten), 'garten': _p(garten)}


def L_heute():
    def hinten(p):
        haeuserzeile(p, 760, 61, (34, 34, 40), 280, 460, .45)
        fernsehturm(p, 1500, 760, 720, (30, 30, 38))
    def vorn(p):
        p.rect(-MX, 760, W + MX, H + MY, (40, 40, 44))
        for k in range(60):   # doppelte Pflastersteinreihe, schräg durchs Bild
            for j in (0, 1):
                x = -MX + k * 40; y = 960 - k * 2.2 + j * 30
                p.rect(x, y, x + 34, y + 24, (110, 104, 96))
    return {'sky': sky(NACHT, [(1500, 400, 600, 300, (70, 60, 56), .3)]), 'hinten': _p(hinten), 'vorn': _p(vorn)}


def L_jericho():
    def mauer(p):
        p.poly([(-MX, 760), (W + MX, 760), (W + MX, H + MY), (-MX, H + MY)], (70, 56, 44))
        p.rect(200, 480, 1720, 760, (96, 76, 58))
        for x in (200, 640, 1080, 1520): p.rect(x - 20, 400, x + 200, 760, (108, 86, 64))
        for x in range(200, 1720, 40): p.rect(x, 470, x + 22, 490, (96, 76, 58))
        for j in range(7):
            for x in range(200 + (j % 2) * 40, 1720, 80): p.line([(x, 500 + j * 38), (x + 70, 500 + j * 38)], (84, 66, 50), 2)
    return {'sky': sky(WUESTE, [(960, 650, 1100, 200, GLUT, .5)]), 'mauer': _p(mauer)}


def bild(L, cam, keys, d=(.05, .3, .6, 1.0, 1.0)):
    fr = grund(L[keys[0]], cam, d[0])
    for k, dd in zip(keys[1:], d[1:]): place(fr, L[k], cam, dd)
    return fr


FLUTLICHT = Particles(40, 9, 1.4, 8, -6, 20, 60, col=(230, 225, 210), rise=True, blur=1)


# ===================== Szenen: Einstieg =====================
def s_nacht(t, lt, D):
    """Satz 0-1: Bornholmer Straße, 23:30, Menge ruft 'Tor auf!'."""
    cam = kamera(lt, D, 1.12, 1.02, (-80, 30), (0, 0))
    fr = grenze_bild(cam)
    dy = Dyn()
    menge(dy, -60, 1300, 860, 2.2 * cam.z, 60, t, 3, SIL, arme=.35 if t > wort('shouting', 1) else .1, tiefe=1, spread=80)
    dy.draw(fr)
    dy = Dyn(); (bx, by), z = cam.scr(1.0, 1380, 770); schlagbaum(dy, bx, by, 540 * z, 0); dy.draw(fr)
    FLUTLICHT.draw(fr, t, .4, flick=False)
    etikett(fr, t, T(0) - .1, E(0) + .2, 'BORNHOLMER STREET, BERLIN', 'NOVEMBER 9, 1989 · 11:30 PM')
    headline(fr, t, wort('open', 1) - .2, 1e9, (('"OPEN THE ', CREME), ('GATE', OCKER), ('!"', CREME)), size=100, cy=170)
    return fr


def s_offizier(t, lt, D):
    """Satz 2-4: Offizier vor dem Häuschen, Telefon, keine Befehle, 'What now?'."""
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (40, -20))
    fr = grenze_bild(cam)
    dunkel_ueber(fr, 1, 70)
    dy = Dyn()
    for i, x in enumerate((1180, 1700)):
        (xx, yy), zz = cam.scr(1.0, x, 860); mensch(dy, xx, yy, 2.6 * zz, 'steh', 0, -1, SIL, art='muetze', rim=KANTE)
        dy.line([(xx - 30 * zz, yy - 120 * zz), (xx + 10 * zz, yy - 190 * zz)], SIL, 6 * zz)   # Gewehr über der Schulter
    (xx, yy), zz = cam.scr(1.0, 1500, 880); mensch(dy, xx, yy, 3.2 * zz, 'steh', 0, -1, SIL, art='muetze', rim=KANTE)
    dy.draw(fr)
    if t > T(3) - .3:   # Telefonhörer am Ohr
        (xx, yy), zz = cam.scr(1.0, 1500, 880)
        dy = Dyn(); dy.line([(xx - 14 * zz, yy - 270 * zz), (xx - 30 * zz, yy - 230 * zz)], (20, 20, 22), 9 * zz); dy.draw(fr)
    kopfband(fr, 120)
    unterzeile(fr, t, T(2) - .1, E(2) + .2, 'ARMED BORDER GUARDS', cy=170, col=CREME, size=40)
    headline(fr, t, T(3) - .1, E(3) + .3, (('NO ', CREME), ('ORDERS', OCKER)), size=110, cy=170)
    headline(fr, t, T(4) - .1, 1e9, 'WHAT NOW?', size=120, cy=170)
    return fr


def s_sechs(t, lt, D):
    """Satz 5-6: 6 Stunden vorher; 28 Jahre Mauer."""
    cam = kamera(lt, D, 1.05, 1.0, (30, 0), (0, 0))
    fr = mauer_bild(cam)
    dunkel_ueber(fr, 1, 90)
    uhr(fr, 960, 560, 150, 17, 30 + 0 * lt, fade(t, T(5) - .2, E(5) + .2))
    headline(fr, t, T(5) - .1, E(5) + .2, (('6 HOURS ', OCKER), ('EARLIER', CREME)), size=100, cy=170)
    zaehler(fr, t, T(6) - .1, 1e9, 28, dauer=1.2, suffix=' YEARS', size=120, cy=170)
    unterzeile(fr, t, T(6) + .6, 1e9, 'A CITY DIVIDED', cy=265, col=OCKER)
    return fr


def s_frage(t, lt, D):
    """Satz 7-8: Hauptfrage."""
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -30))
    fr = mauer_bild(cam)
    dunkel_ueber(fr, 1, 150)
    headline(fr, t, T(7) - .1, T(8) - .1, 'HOW DID THE WALL FALL', size=84, cy=360, sp=6)
    headline(fr, t, T(7) + .3, T(8) - .1, (('IN ', CREME), ('ONE NIGHT', OCKER), ('?', CREME)), size=84, cy=485, sp=6)
    headline(fr, t, wort('why', 7) - .3, T(8) - .1, (('AND WHY BY ', CREME), ('MISTAKE', OCKER), ('?', CREME)), size=64, cy=620, sp=6)
    headline(fr, t, T(8) + .3, 1e9, (('BACK TO ', CREME), ('1961', OCKER)), size=100, cy=470)
    return fr


# ===================== Kapitel 1: Barbed Wire Sunday =====================
def draht(dy, x0, x1, y, k, col=(150, 146, 140), a=255):
    """Stacheldrahtrolle von x0 bis x0+(x1-x0)*k."""
    xe = x0 + (x1 - x0) * k
    n = int(abs(xe - x0) / 18)
    pts = [(x0 + j * 18 * (1 if x1 > x0 else -1) + 14 * math.cos(j * 1.3), y - 30 + 26 * math.sin(j * 1.3)) for j in range(n)]
    if len(pts) > 1: dy.line(pts, col, 2.4, a)
    for xx in np.arange(x0, xe, 220 * (1 if x1 > x0 else -1)): dy.line([(xx, y), (xx, y - 80)], (60, 50, 40), 7, a)


def s_draht(t, lt, D):
    """Satz 9-11: 13.8.1961; Stacheldraht durch die Stadt; Straßen geteilt; Draht wird Beton."""
    L = K.layers('strasse61', L_strasse61)
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (-30, -10))
    fr = bild(L, cam, ['sky', 'hinten', 'vorn'], (.05, .4, 1.0))
    KAPKARTE(fr, t, 0, 'BARBED WIRE SUNDAY')
    a = nach_kap(0, 9)
    k = ease((t - a) / 5.0)
    dy = Dyn()
    (x0, y0), z = cam.scr(1.0, -100, 880); draht(dy, x0, x0 + 2200 * z, y0, k)
    for i in range(4):   # Soldaten/Arbeiter rollen Draht aus
        xx = -100 + 2200 * k - 160 * i
        (sx, sy), zz = cam.scr(1.0, xx, 900); mensch(dy, sx, sy, 2.3 * zz, 'geh' if k < 1 else 'steh', t * 3 + i, 1, SIL, art='helm' if i % 2 else 'muetze')
    if t > T(10) - .3:   # Familien auf beiden Seiten
        for i, (x, d_) in enumerate(((500, 1), (660, 1), (1240, -1), (1380, -1))):
            (sx, sy), zz = cam.scr(1.0, x, 820 if i % 2 else 830); mensch(dy, sx, sy, 2.0 * zz, 'zeig' if i in (1, 2) else 'steh', 0, d_, SIL, art=['mann', 'frau', 'frau', 'kind'][i])
    dy.draw(fr)
    kb = ease((t - T(11)) / 2.0)
    if kb > 0:
        dy = Dyn(); (x0, y0), z = cam.scr(1.0, -MX, 900)
        for j in range(18):
            xx = x0 + j * 120 * z; hh = 230 * z * min(1, max(0, kb * 18 - j * .6))
            if hh > 0: dy.poly([(xx, y0), (xx + 116 * z, y0), (xx + 116 * z, y0 - hh), (xx, y0 - hh)], BETON, 255)
        dy.draw(fr)
    etikett(fr, t, a, E(9) + .2, 'BERLIN', 'NIGHT OF AUGUST 13, 1961')
    headline(fr, t, T(10) - .1, E(10) + .2, (('STREETS ', CREME), ('CUT IN HALF', OCKER)), size=96, cy=170)
    headline(fr, t, T(11) - .1, 1e9, (('WIRE ', CREME), ('→', OCKER), (' CONCRETE', CREME)), size=100, cy=170)
    return fr


def s_karte_berlin(t, lt, D):
    """Satz 12-13: DDR, Berlin darin; West-Berlin gehört zur Bundesrepublik."""
    c0 = geo(51.5, 11.5); c1 = geo(52.5, 13.4)
    k = ease3((t - T(13) + .2) / 2.5)
    cam = kamera_karte(1, 1, 1.0 + 1.2 * k, 1.0 + 1.2 * k, (c0[0] + (c1[0] - c0[0]) * k, c0[1] + (c1[1] - c0[1]) * k), c1)
    fr = karte_bild(t, cam, orte=[('BERLIN', fade(t, T(12), 1e9) * (1 - k))], pulse=('BERLIN',), laender=1 - k,
                    linien=[([ORTE['BERLIN'], (52.2, 11.4), (51.6, 9.4)], ease((t - wort('West', 13, 1) + .3) / 1.2), CREME)] if t > T(13) else ())
    if k > .3:
        (x, y), z = cam.scr(1.0, *geo(*ORTE['BERLIN']))
        dy = Dyn(); dy.circ((x - 12 * z, y), 14 * z * min(1, (k - .3) * 3), CREME, 230); dy.draw(fr)
        label(fr, 'WEST BERLIN', x + 10, y + 44, min(1, (k - .3) * 3), CREME, 30)
        label(fr, 'EAST GERMANY', x + 60, y + 180, min(1, (k - .3) * 3), OCKER, 30)
    if t > wort('West', 13, 1) - .3:
        (x, y), z = cam.scr(1.0, *geo(51.4, 9.2)); label(fr, 'WEST GERMANY', x, y + 40, fade(t, wort('West', 13, 1) + .6, 1e9), CREME, 30)
    kopfband(fr, 100)
    headline(fr, t, T(12) - .1, E(12) + .2, (('EAST GERMANY', OCKER), (': ONE-PARTY STATE', CREME)), size=76, cy=170, sp=5)
    headline(fr, t, T(13) - .1, 1e9, (('WEST BERLIN', CREME), (': AN ISLAND', OCKER)), size=80, cy=170, sp=6)
    return fr


def s_name(t, lt, D):
    """Satz 14-15: Offizieller Name 'Antifaschistischer Schutzwall'."""
    fr = dunkel_bg((28, 22, 18))
    unterzeile(fr, t, T(14) - .1, 1e9, 'THE OFFICIAL NAME', cy=380, col=OCKER, size=36)
    headline(fr, t, wort('anti-fascist', 14) - .3, 1e9, 'ANTI-FASCIST', size=100, cy=480, sp=8)
    headline(fr, t, wort('anti-fascist', 14) + .2, 1e9, 'PROTECTION RAMPART', size=90, cy=600, sp=8)
    al = fade(t, T(15) - .1, 1e9)
    if al > 0:
        pfeil_linie(fr, [(1240, 800), (560, 800)], ease((t - T(15)) / 1.0), CREME, al)
        label(fr, 'AGAINST ENEMIES IN THE WEST?', 900, 860, al, CREME, 30)
    return fr


def s_streifen(t, lt, D):
    """Satz 16-18: Querschnitt; alles zeigt nach innen; Mauer hält die eigenen Leute fest."""
    fr = dunkel_bg((24, 20, 18))
    dy = Dyn()
    gy = 780
    dy.poly([(100, gy), (1820, gy), (1820, gy + 40), (100, gy + 40)], (54, 48, 42))
    dy.poly([(560, gy), (1420, gy), (1420, gy - 6), (560, gy - 6)], SAND)   # Todesstreifen
    dy.poly([(520, gy), (560, gy), (560, gy - 130), (520, gy - 130)], BETON_D)    # Hinterlandmauer
    dy.poly([(1420, gy), (1460, gy), (1460, gy - 190), (1420, gy - 190)], BETON)  # Grenzmauer
    dy.poly([(1410, gy - 190), (1470, gy - 190), (1470, gy - 204), (1410, gy - 204)], BETON_H)
    dy.poly([(900, gy), (924, gy), (924, gy - 250), (900, gy - 250)], (70, 68, 66))   # Turm
    dy.poly([(870, gy - 250), (954, gy - 250), (954, gy - 320), (870, gy - 320)], (84, 80, 76))
    for x in (700, 1120, 1300): dy.line([(x, gy), (x, gy - 160), (x - 24, gy - 170)], (60, 60, 64), 5)
    dy.draw(fr)
    label(fr, 'EAST', 280, 700, fade(t, T(16) - .2, 1e9), OCKER, 44, K.SERIF)
    label(fr, 'WEST', 1660, 700, fade(t, T(16) - .2, 1e9), CREME, 44, K.SERIF)
    al = fade(t, T(17) - .2, 1e9)
    if al > 0:
        glow(fr, 840, gy - 290, 200, 60, (250, 235, 200), .35 * al, 30)
        label(fr, 'DEATH STRIP', 990, gy + 80, al, CREME, 30)
        for i, y in enumerate((gy - 290, gy - 80)):
            pfeil_linie(fr, [(860 if i == 0 else 1000, y), (620, y)], ease((t - T(17) - i * .3) / 1.0), OCKER, al)
    headline(fr, t, T(16) - .1, E(16) + .2, 'WHERE DO THE GUNS POINT?', size=80, cy=170, sp=6)
    headline(fr, t, T(17) - .1, E(17) + .2, (('ALL FACING ', CREME), ('INWARDS', OCKER)), size=90, cy=170)
    headline(fr, t, T(18) - .1, 1e9, (('TO KEEP ', CREME), ('ITS OWN PEOPLE', OCKER), (' IN', CREME)), size=80, cy=170, sp=6)
    return fr


def s_zahlen1961(t, lt, D):
    """Satz 19: 3,5 Millionen vor 1961, jeder Fünfte."""
    fr = dunkel_bg((30, 22, 16))
    zaehler(fr, t, T(19) - .1, 1e9, 3.5, dauer=1.4, fmt='{:.1f}', suffix=' MILLION', size=110, cy=200)
    unterzeile(fr, t, T(19) + .5, 1e9, 'LEFT EAST GERMANY BEFORE 1961', cy=300, col=OCKER)
    al = fade(t, wort('1', 19) - .3, 1e9)
    if al > 0:
        dy = Dyn()
        for i in range(5):
            x = 560 + i * 200; y = 760; col = OCKER if i == 0 else (74, 68, 64)
            dy.circ((x, y - 150), 30, col, int(255 * al)); dy.poly([(x - 44, y), (x - 36, y - 110), (x + 36, y - 110), (x + 44, y)], col, int(255 * al))
        dy.draw(fr)
        label(fr, '1 IN 5', 560, 820, al, OCKER, 40, K.SERIF)
    return fr


def s_zahlen1989(t, lt, D):
    """Satz 20-21: 155 km, 302 Wachtürme; ca. 5.000 Fluchten, mind. 140 Tote."""
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (30, -10))
    fr = mauer_bild(cam, vorn=False)
    dunkel_ueber(fr, 1, 140)
    kopfband(fr, 120)
    zaehler(fr, t, T(20) - .1, E(20) + .2, 155, dauer=1.2, suffix=' KM', size=110, cy=170)
    unterzeile(fr, t, wort('302', 20) - .2, E(20) + .2, '302 WATCHTOWERS', cy=265, col=OCKER, size=40)
    al = fade(t, T(21) - .2, 1e9)
    if al > 0:
        tafel_bg(fr, 300, 360, 900, 640, al); tafel_bg(fr, 1000, 360, 1620, 640, al * fade(t, wort('140', 21) - .4, 1e9))
        label(fr, '≈ 5,000', 600, 460, al, CREME, 90, K.SERIF); label(fr, 'ESCAPED', 600, 560, al, OCKER, 34)
        a2 = al * fade(t, wort('140', 21) - .4, 1e9)
        label(fr, 'AT LEAST 140', 1310, 460, a2, CREME, 64, K.SERIF); label(fr, 'DIED AT THE WALL', 1310, 560, a2, OCKER, 34)
    return fr


def s_honecker(t, lt, D):
    """Satz 22-24: Honecker, Januar 1989: 50 und 100 Jahre; zehn Monate später offen; was änderte sich?"""
    fr = dunkel_bg((34, 24, 16))
    al = fade(t, T(22) - .3, E(23) + .3)
    if al > 0:
        dy = Dyn(); dy.poly([(1380, 900), (1620, 900), (1580, 700), (1420, 700)], (60, 46, 36), int(255 * al))
        mensch(dy, 1500, 720, 3.4, 'zeig', 0, -1, SIL, int(255 * al)); dy.draw(fr)
        glow(fr, 1500, 500, 260, 220, (120, 90, 60), .3 * al, 60)
    etikett(fr, t, T(22) - .1, E(22) + .2, 'ERICH HONECKER', 'JANUARY 1989')
    al2 = fade(t, wort('50', 22) - .3, E(22) + .3)
    if al2 > 0:
        put(fr, sprite((('"50 AND EVEN', CREME),), K.SERIF, 84, 6), 440, al2, cx=700)
        put(fr, sprite((('100 YEARS"', OCKER),), K.SERIF, 110, 6), 570, al2, cx=700)
    headline(fr, t, T(23) - .1, E(23) + .3, (('10 MONTHS LATER: ', CREME), ('OPEN', OCKER)), size=70, cy=500, cx=720)
    headline(fr, t, T(24) - .1, 1e9, (('WHAT CHANGED IN ', CREME), ('1989', OCKER), ('?', CREME)), size=96, cy=500)
    return fr


# ===================== Kapitel 2: The First Crack =====================
def s_ungarn(t, lt, D):
    """Satz 25-29: Riss in Ungarn; Gorbatschow; Zaun weg; Grenze offen 11.9.; Zehntausende."""
    c0 = geo(50.3, 13.6); c1 = geo(48.9, 16.3)
    k = ease3((t - T(25) - .5) / 3.0)
    zz = 1.3 + .3 * k
    cam = kamera_karte(1, 1, zz, zz, (c0[0] + (c1[0] - c0[0]) * k, c0[1] + (c1[1] - c0[1]) * k), c1)
    lu = ease((t - wort('fence', 27) + .2) / 1.2)
    route = [ORTE['BERLIN'], ORTE['PRAGUE'], ORTE['BUDAPEST'], ORTE['SOPRON'], ORTE['VIENNA']]
    kr = ease((t - T(28) - .8) / 3.0)
    fr = karte_bild(t, cam, orte=[('BERLIN', 1), ('BUDAPEST', fade(t, T(25), 1e9)), ('SOPRON', fade(t, T(27), 1e9)), ('VIENNA', fade(t, T(28), 1e9)),
                                  ('PRAGUE', fade(t, T(28), 1e9))], pulse=('SOPRON',) if t > T(27) else ('BUDAPEST',),
                    linien=[(route, kr, OCKER)] if kr > 0 else (), luecke=lu, laender=1 - k)
    kopfband(fr, 110)
    KAPKARTE(fr, t, 1, 'THE FIRST CRACK')
    a = nach_kap(1, 25)
    headline(fr, t, a, E(25) + .2, (('THE FIRST CRACK: ', CREME), ('HUNGARY', OCKER)), size=84, cy=170, sp=6)
    etikett(fr, t, T(26) - .1, E(26) + .2, 'SOVIET UNION', 'MIKHAIL GORBACHEV: REFORMS')
    headline(fr, t, T(27) - .1, E(27) + .2, (('MAY 1989: ', OCKER), ('THE FENCE COMES DOWN', CREME)), size=70, cy=170, sp=5)
    headline(fr, t, T(28) - .1, E(28) + .2, (('SEPTEMBER 11: ', OCKER), ('BORDER OPEN', CREME)), size=76, cy=170, sp=5)
    headline(fr, t, T(29) - .1, 1e9, (('TENS OF THOUSANDS', OCKER), (' LEAVE', CREME)), size=84, cy=170, sp=6)
    return fr


def s_prag(t, lt, D):
    """Satz 30-31: Prager Botschaft, Zelte im Schlamm; 30.9. Genscher auf dem Balkon."""
    L = K.layers('prag', L_prag)
    cam = kamera(lt, D, 1.0, 1.1, (0, 20), (0, -40))
    fr = bild(L, cam, ['sky', 'hinten', 'garten'], (.05, .5, 1.0))
    dy = Dyn()
    r = np.random.default_rng(4)
    for i in range(9):   # Zelte
        (x, y), z = cam.scr(1.0, 140 + i * 200 + r.uniform(-30, 30), 900 + (i % 2) * 40)
        dy.poly([(x - 80 * z, y), (x + 80 * z, y), (x, y - 90 * z)], [(70, 74, 60), (90, 70, 50), (60, 64, 80)][i % 3])
    (x0, y0), z = cam.scr(1.0, 0, 930)
    menge(dy, x0, x0 + 1920 * z, y0, 1.8 * z, 34, t, 8, SIL, arme=.5 if t > T(31) + 1.0 else .05, tiefe=1, spread=50)
    if t > T(31) - .5:
        (bx, by), zb = cam.scr(.5, 960, 500); mensch(dy, bx, by, 1.5 * zb, 'zeig', 0, 1, SIL, rim=KANTE)
    dy.draw(fr)
    if t > T(31) - .5:
        (bx, by), zb = cam.scr(.5, 960, 480); glow(fr, bx, by, 160, 110, (250, 220, 170), .4, 40)
    etikett(fr, t, T(30) - .1, E(30) + .2, 'PRAGUE', 'WEST GERMAN EMBASSY')
    headline(fr, t, T(31) - .1, 1e9, (('SEPTEMBER 30: ', OCKER), ('"YOU CAN LEAVE"', CREME)), size=76, cy=170, sp=5)
    unterzeile(fr, t, wort('Genscher', 31) - .2, 1e9, 'FOREIGN MINISTER HANS-DIETRICH GENSCHER', cy=255, col=CREME, size=30)
    return fr


def s_bleiben(t, lt, D):
    """Satz 32-36: Die anderen bleiben ruhig? Das Gegenteil. Wir bleiben! Kirche in Leipzig."""
    fr = dunkel_bg((26, 22, 20))
    dy = Dyn()
    kg = ease((t - T(32)) / 8)
    for i in range(6):   # gehen weg nach links
        mensch(dy, 700 - i * 70 - 300 * kg, 820 + (i % 2) * 12, 2.2, 'geh', t * 3 + i, -1, (50, 46, 44), art=['mann', 'frau'][i % 2])
    hands = menge(dy, 1000, 1700, 820, 2.3, 14, t, 12, SIL, arme=.6 if t > T(35) - .2 else .0, tiefe=1, spread=30)
    dy.draw(fr)
    if t > T(36) - .3: kerzen(fr, hands, t, fade(t, T(36) - .3, 1e9))
    headline(fr, t, T(32) - .1, E(33) + .2, (('THE REST WOULD ', CREME), ('STAY QUIET', OCKER), ('?', CREME)), size=84, cy=170, sp=6)
    headline(fr, t, T(34) - .1, E(34) + .2, (('THE ', CREME), ('OPPOSITE', OCKER)), size=110, cy=170)
    headline(fr, t, T(35) - .1, E(35) + .3, (('"WE ARE NOT LEAVING"', OCKER),), size=90, cy=170, sp=6)
    headline(fr, t, T(36) - .1, 1e9, (('NEXT: ', CREME), ('LEIPZIG', OCKER)), size=100, cy=170)
    return fr


# ===================== Kapitel 3: We Are the People =====================
def leipzig_bild(t, cam, n=40, arme=.1, seed=21, kerz=1.0, zug=0.0):
    L = K.layers('leipzig', L_leipzig)
    fr = bild(L, cam, ['sky', 'hinten', 'vorn'], (.05, .45, 1.0))
    dy = Dyn()
    (x0, y0), z = cam.scr(1.0, -60, 860)
    hands = menge(dy, x0 + zug, x0 + 2040 * z + zug, y0, 1.9 * z, n, t * 0, seed, SIL, arme=arme, tiefe=1, spread=110)
    dy.draw(fr)
    if kerz > 0: kerzen(fr, hands, t, kerz, .7)
    return fr


def s_leipzig(t, lt, D):
    """Satz 37-38: Montagsgebete St. Nikolai; 9.10.: ca. 70.000."""
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-40, -20))
    n = 26 if t < T(38) else 60
    fr = leipzig_bild(t, cam, n)
    KAPKARTE(fr, t, 2, 'WE ARE THE PEOPLE')
    a = nach_kap(2, 37)
    etikett(fr, t, a, E(37) + .2, 'LEIPZIG, ST. NICHOLAS CHURCH', 'EVERY MONDAY SINCE SEPTEMBER 4')
    kopfband(fr, 100)
    zaehler(fr, t, T(38) - .1, 1e9, 70000, dauer=1.6, prefix='≈ ', size=110, cy=170)
    unterzeile(fr, t, T(38) + .6, 1e9, 'MONDAY, OCTOBER 9, 1989', cy=265, col=OCKER)
    return fr


def s_angst(t, lt, D):
    """Satz 39-42: Angst; bewaffnete Kräfte; China im Juni; Wird geschossen?"""
    L = K.layers('leipzig', L_leipzig)
    cam = kamera(lt, D, 1.05, 1.0, (40, 0), (0, 0))
    fr = bild(L, cam, ['sky', 'hinten', 'vorn'], (.05, .45, 1.0))
    dunkel_ueber(fr, 1, 110)
    dy = Dyn()
    for i in range(14):
        (x, y), z = cam.scr(1.0, 100 + i * 130, 900); mensch(dy, x, y, 2.4 * z, 'steh', 0, 1 if i % 2 else -1, SIL, art='helm', rim=(110, 120, 140))
    dy.draw(fr)
    for x in (300, 1600): glow(fr, x, 640, 240, 90, (160, 180, 220), .18, 40)
    kopfband(fr, 120)
    headline(fr, t, T(39) - .1, E(39) + .2, (('THIS TIME, THEY WERE ', CREME), ('AFRAID', OCKER)), size=80, cy=170, sp=6)
    unterzeile(fr, t, T(40) - .1, E(40) + .2, 'POLICE, SOLDIERS AND ARMED UNITS', cy=170, col=CREME, size=44)
    headline(fr, t, T(41) - .1, E(41) + .2, (('JUNE 1989: ', OCKER), ('BEIJING', CREME)), size=90, cy=170)
    unterzeile(fr, t, T(41) + .8, E(41) + .2, 'A PROTEST CRUSHED BY THE ARMY', cy=260, col=CREME, size=34)
    headline(fr, t, T(42) - .1, 1e9, (('HERE TOO', OCKER), ('?', CREME)), size=110, cy=170)
    return fr


def s_volk(t, lt, D):
    """Satz 43-45: 'Wir sind das Volk!'; Rückzug; niemand erschossen."""
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (20, -10))
    fr = leipzig_bild(t, cam, 64, arme=.45, seed=23)
    kr = ease((t - T(44) - .3) / 2.0)
    if kr < 1:
        dy = Dyn()
        for i in range(10):
            (x, y), z = cam.scr(1.0, 200 + i * 170 + (1 if i % 2 else -1) * 700 * kr, 940)
            mensch(dy, x, y, 2.8 * z, 'steh' if kr == 0 else 'geh', t * 3, 1 if i % 2 else -1, SIL, int(255 * (1 - kr)), art='helm')
        dy.draw(fr)
    kopfband(fr, 100)
    headline(fr, t, T(43) - .1, E(43) + .3, (('"WE ARE ', CREME), ('THE PEOPLE', OCKER), ('!"', CREME)), size=96, cy=170)
    headline(fr, t, T(44) - .1, E(44) + .2, (('THE FORCES ', CREME), ('PULL BACK', OCKER)), size=90, cy=170)
    headline(fr, t, T(45) - .1, 1e9, (('NOBODY ', CREME), ('WAS SHOT', OCKER)), size=100, cy=170)
    return fr


def s_krenz(t, lt, D):
    """Satz 46-47: 18.10. Honecker tritt zurück, Krenz; 4.11. Alexanderplatz."""
    if t < T(47) - .3:
        fr = dunkel_bg((30, 22, 16))
        k = ease((t - T(46) - .8) / 1.0)
        dy = Dyn()
        mensch(dy, 700, 800, 3.4, 'steh', 0, 1, mix(SIL, (60, 56, 52), k), int(255 * (1 - .6 * k)))
        mensch(dy, 1220, 800, 3.4, 'steh', 0, -1, SIL, int(255 * k), rim=KANTE)
        dy.draw(fr)
        label(fr, 'HONECKER', 700, 860, fade(t, T(46) - .2, 1e9) * (1 - .5 * k), CREME, 34)
        label(fr, 'EGON KRENZ', 1220, 860, k, OCKER, 34)
        headline(fr, t, T(46) - .1, 1e9, (('OCTOBER 18: ', OCKER), ('HONECKER RESIGNS', CREME)), size=76, cy=170, sp=5)
        return fr
    L = K.layers('alex', L_alex)
    cam = kamera(lt, D, 1.0, 1.05, (0, 0), (-20, -10))
    fr = bild(L, cam, ['sky', 'hinten', 'vorn'], (.05, .45, 1.0))
    dy = Dyn(); (x0, y0), z = cam.scr(1.0, -60, 820)
    menge(dy, x0, x0 + 2040 * z, y0, 1.6 * z, 90, 0, 31, SIL, arme=.3, tiefe=1, spread=160); dy.draw(fr)
    kopfband(fr, 100)
    etikett(fr, t, T(47) - .2, E(47) + .2, 'EAST BERLIN, ALEXANDERPLATZ', 'NOVEMBER 4, 1989')
    headline(fr, t, wort('hundreds', 47) - .2, E(47) + .2, (('HUNDREDS OF ', CREME), ('THOUSANDS', OCKER)), size=84, cy=300, sp=6)
    headline(fr, t, T(48) - .1, 1e9, (('KRENZ NEEDS ', CREME), ('SOMETHING FAST', OCKER)), size=84, cy=300, sp=6)
    return fr


def s_papier(t, lt, D):
    """Satz 48-49: Krenz braucht schnell etwas; ein Stück Papier."""
    fr = dunkel_bg((30, 24, 18))
    k = ease((t - T(49) + .2) / 1.0)
    zettel(fr, 960, 600 + 40 * (1 - k), 420, 520, k, 9, 1.0, -.05)
    headline(fr, t, T(49) - .1, 1e9, (('A PIECE OF ', CREME), ('PAPER', OCKER)), size=100, cy=170)
    return fr


# ===================== Kapitel 4: The Note =====================
def s_gesetz(t, lt, D):
    """Satz 50-53: Entwurf 6.11. abgelehnt; neue Regel am 9.11.; Inhalt."""
    fr = dunkel_bg((30, 24, 18))
    KAPKARTE(fr, t, 3, 'THE NOTE')
    a = nach_kap(3, 50)
    al = fade(t, a, E(51) + .3)
    zettel(fr, 960, 600, 440, 520, al, 9, 1.0, -.04, titel='DRAFT TRAVEL LAW')
    headline(fr, t, a, E(51) + .3, (('NOVEMBER 6: ', OCKER), ('A DRAFT LAW', CREME)), size=84, cy=170, sp=6)
    stempel(fr, t, wort('rejected', 51) - .1, E(51) + .3, 'REJECTED', cx=980, cy=640, size=100)
    al2 = fade(t, T(52) - .2, 1e9)
    if al2 > 0:
        zettel(fr, 560, 600, 380, 460, al2, 8, ease((t - T(52)) / 2.5), .03, titel='TEMPORARY RULE')
        uhr(fr, 560, 940 - 80, 0, 0, 0, 0)
    headline(fr, t, T(52) - .1, E(52) + .2, (('NOVEMBER 9, MORNING: ', OCKER), ('A NEW RULE', CREME)), size=76, cy=170, sp=5)
    liste(fr, t, [('1', 'APPLY FOR TRIPS TO THE WEST', wort('trips', 53)), ('2', 'APPLY FOR PERMANENT EXIT', wort('permanent', 53)),
                  ('3', 'AT ALL BORDER CROSSINGS', wort('all', 53))], x=900, y0=440, dy_=130, size=38, nr_size=70)
    return fr


def s_plan(t, lt, D):
    """Satz 54-58: Der Plan, die Mauer zu öffnen? Nicht ganz: 4 Uhr, Visum, geordnete Schlange."""
    fr = dunkel_bg((28, 22, 18))
    headline(fr, t, T(54) - .1, E(55) + .2, (('THE PLAN TO ', CREME), ('OPEN THE WALL', OCKER), ('?', CREME)), size=84, cy=170, sp=6)
    headline(fr, t, T(55) - .1, E(55) + .3, 'NOT QUITE', size=120, cy=520)
    al = fade(t, T(56) - .2, E(56) + .3)
    uhr(fr, 960, 580, 170, 4, 0, al)
    headline(fr, t, T(56) - .1, E(56) + .3, (('4:00 AM', OCKER), (', NOVEMBER 10', CREME)), size=84, cy=170, sp=6)
    al2 = fade(t, T(57) - .2, 1e9)
    if al2 > 0:
        dy = Dyn()
        dy.poly([(1380, 860), (1700, 860), (1700, 520), (1380, 520)], (46, 42, 40), int(255 * al2))
        dy.poly([(1420, 860), (1500, 860), (1500, 700), (1420, 700)], (30, 28, 28), int(255 * al2))
        for i in range(9): mensch(dy, 1300 - i * 120, 860, 2.4, 'steh', 0, 1, SIL, int(255 * al2), ['mann', 'frau', 'mann'][i % 3])
        dy.draw(fr)
        label(fr, 'POLICE OFFICE', 1540, 580, al2, OCKER, 26)
    headline(fr, t, T(57) - .1, E(57) + .2, (('A ', CREME), ('VISA', OCKER), (' FIRST', CREME)), size=100, cy=170)
    headline(fr, t, T(58) - .1, 1e9, (('AN ', CREME), ('ORDERLY QUEUE', OCKER)), size=96, cy=170)
    unterzeile(fr, t, T(58) + .6, 1e9, 'NOT AN OPEN GATE', cy=265, col=CREME, size=40)
    return fr


def s_uebergabe(t, lt, D):
    """Satz 59-60: Krenz gibt Schabowski den Zettel; niemand sagt ihm von der Sperrfrist."""
    fr = dunkel_bg((30, 24, 18))
    dy = Dyn()
    mensch(dy, 700, 820, 3.6, 'zeig', 0, 1, SIL, rim=KANTE)
    mensch(dy, 1220, 820, 3.6, 'steh', 0, -1, SIL, rim=KANTE)
    dy.draw(fr)
    k = ease((t - T(59) - .6) / 1.4)
    zettel(fr, 830 + 230 * k, 540, 70, 90, 1.0, 3, 1.0, .2)
    label(fr, 'EGON KRENZ', 700, 880, fade(t, T(59) - .2, 1e9), CREME, 32)
    label(fr, 'GÜNTER SCHABOWSKI', 1220, 880, fade(t, wort('Schabowski', 59) - .2, 1e9), OCKER, 32)
    unterzeile(fr, t, wort('spokesman', 59) - .2, E(59) + .3, 'PARTY SPOKESMAN', cy=170, col=CREME, size=40)
    headline(fr, t, T(60) - .1, 1e9, (('NOBODY SAID: ', CREME), ('WAIT', OCKER)), size=96, cy=170)
    unterzeile(fr, t, wort('morning', 60) - .3, 1e9, 'NOT AT THE MEETINGS · NOT TOLD ABOUT 4 AM', cy=265, col=CREME, size=32)
    return fr


# ===================== Kapitel 5: The Press Conference =====================
def presse_bild(t, cam, lesen=0.0, hand=0.0):
    L = K.layers('presse', L_presse)
    fr = grund(L['wand'], cam, .5)
    dy = Dyn()
    for i, x in enumerate((620, 820, 1100, 1300)):
        (xx, yy), z = cam.scr(.8, x, 620); sitzend(dy, xx, yy, 2.2 * z, SIL)
    (xx, yy), z = cam.scr(.8, 960, 620); sitzend(dy, xx, yy, 2.4 * z, SIL)
    dy.draw(fr)
    place(fr, L['tisch'], cam, .8)
    dy = Dyn()
    for x in (640, 840, 960, 1120, 1320):
        (mx, my), z = cam.scr(.8, x, 620); dy.line([(mx, my), (mx + 6 * z, my - 60 * z)], (20, 20, 22), 4 * z); dy.circ((mx + 7 * z, my - 64 * z), 7 * z, (20, 20, 22))
    if lesen > 0:
        (mx, my), z = cam.scr(.8, 960, 620); dy.poly([(mx - 40 * z, my - 50 * z), (mx + 40 * z, my - 50 * z), (mx + 44 * z, my - 100 * z * lesen), (mx - 36 * z, my - 100 * z * lesen)], PAPIER)
    dy.draw(fr)
    (gx, gy), z = cam.scr(.6, 960, 420); glow(fr, gx, gy, 700 * z, 260 * z, (240, 220, 180), .12, 60)
    dy = Dyn()
    r = np.random.default_rng(6)
    for i in range(12):
        (xx, yy), z = cam.scr(1.0, 60 + i * 170 + r.uniform(-30, 30), 1080 + r.uniform(0, 40)); hinterkopf(dy, xx, yy, 2.4 * z, (14, 14, 16))
    (cx, cy), z = cam.scr(1.0, 1650, 1000)   # Fernsehkamera
    dy.poly([(cx - 90 * z, cy - 240 * z), (cx + 90 * z, cy - 240 * z), (cx + 90 * z, cy - 140 * z), (cx - 90 * z, cy - 140 * z)], (20, 20, 24))
    dy.poly([(cx - 160 * z, cy - 220 * z), (cx - 90 * z, cy - 230 * z), (cx - 90 * z, cy - 150 * z), (cx - 160 * z, cy - 160 * z)], (26, 26, 30))
    for u in (-60, 0, 60): dy.line([(cx, cy - 140 * z), (cx + u * z, cy + 80 * z)], (20, 20, 24), 6 * z)
    if hand > 0:
        (hx, hy), z = cam.scr(1.0, 420, 1030); dy.line([(hx, hy - 60 * z), (hx + 10 * z, hy - 60 * z - 170 * z * hand)], (14, 14, 16), 14 * z)
    dy.draw(fr)
    return fr


def s_presse(t, lt, D):
    """Satz 61-64: Pressekonferenz 18 Uhr live; knapp eine Stunde; 18:53 Frage Ehrman; Schabowski liest."""
    cam = kamera(lt, D, 1.0, 1.18, (0, 0), (0, -40))
    fr = presse_bild(t, cam, lesen=ease((t - T(64) - .5) / 1.0), hand=ease((t - wort('journalist', 63)) / .6) * (1 - ease((t - T(64)) / .6)))
    KAPKARTE(fr, t, 4, 'THE PRESS CONFERENCE')
    a = nach_kap(4, 61)
    kopfband(fr, 130)
    etikett(fr, t, a, E(61) + .2, 'EAST BERLIN, PRESS CENTRE', '6:00 PM · LIVE ON TELEVISION')
    headline(fr, t, T(62) - .1, E(62) + .2, (('ALMOST ', CREME), ('AN HOUR', OCKER), (' OF PARTY TALK', CREME)), size=70, cy=170, sp=5)
    headline(fr, t, T(63) - .1, E(63) + .3, (('6:53 PM', OCKER),), size=110, cy=170)
    unterzeile(fr, t, wort('Riccardo', 63) - .2, E(63) + .3, 'QUESTION FROM RICCARDO EHRMAN, ITALIAN JOURNALIST', cy=265, col=CREME, size=30)
    headline(fr, t, T(64) - .1, 1e9, (('HE READS ', CREME), ('THE NOTE', OCKER)), size=96, cy=170)
    return fr


def s_zitat(t, lt, D):
    """Satz 65-68: Inhalt; 'Wann tritt das in Kraft?'; kein Datum; 'sofort, unverzüglich'."""
    fr = dunkel_bg((30, 24, 18))
    if t < T(68) - .2:
        al = fade(t, T(65) - .2, 1e9)
        zettel(fr, 960, 620, 760, 520, al, 7, 1.0, 0, hell=2 if t < T(66) else None)
        if t < T(66) - .2:
            tafel_bg(fr, 420, 520, 1500, 720, al, (230, 220, 196), OCKER)
            label(fr, 'PERMANENT EXIT THROUGH', 960, 580, al, TINTE, 44)
            label(fr, 'ALL BORDER CROSSINGS', 960, 650, al, TINTE, 44)
        headline(fr, t, T(65) - .1, E(65) + .2, (('EVEN TO ', CREME), ('WEST BERLIN', OCKER)), size=90, cy=170)
        headline(fr, t, T(66) - .1, E(66) + .3, (('"WHEN DOES THIS ', CREME), ('START', OCKER), ('?"', CREME)), size=90, cy=170, sp=6)
        if t > T(67) - .2:
            ak = fade(t, T(67) - .2, 1e9)
            dy = Dyn(); pts = [(960 + 80 * math.cos(u), 600 + 80 * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 40)]
            dy.line(pts, OCKER, 8, int(255 * ak)); dy.line([(1017, 657), (1110, 750)], OCKER, 14, int(255 * ak)); dy.draw(fr)
            headline(fr, t, T(67) - .1, 1e9, (('NO ', CREME), ('DATE', OCKER), (' ON THE PAPER', CREME)), size=84, cy=170, sp=6)
        return fr
    dunkel_ueber(fr, 1, 60)
    headline(fr, t, T(68) - .1, 1e9, 'AS FAR AS I KNOW:', size=60, cy=390, font=K.SANS, sp=6)
    headline(fr, t, wort('immediately', 68) - .2, 1e9, (('"IMMEDIATELY,', OCKER),), size=110, cy=530)
    headline(fr, t, wort('without', 68) - .2, 1e9, (('WITHOUT DELAY."', CREME),), size=110, cy=670)
    unterzeile(fr, t, wort('without', 68) + .1, 1e9, 'GÜNTER SCHABOWSKI, LIVE ON TELEVISION', cy=800, col=CREME, size=30)
    return fr


def s_fehler(t, lt, D):
    """Satz 69-73: Ein Fehler; reicht das? Nicht allein; Grenzer nicht informiert; Fernsehen."""
    if t < T(71) - .2:
        fr = dunkel_bg((30, 20, 16))
        stempel(fr, t, T(69) - .05, E(69) + .4, 'A MISTAKE', cy=540, size=130)
        headline(fr, t, T(70) - .1, 1e9, (('ENOUGH TO ', CREME), ('OPEN THE WALL', OCKER), ('?', CREME)), size=84, cy=520, sp=6)
        return fr
    cam = kamera(lt, D, 1.06, 1.0, (30, 0), (0, 0))
    fr = grenze_bild(cam)
    dunkel_ueber(fr, 1, 60)
    dy = Dyn(); (bx, by), z = cam.scr(1.0, 1380, 770); schlagbaum(dy, bx, by, 540 * z, 0)
    (xx, yy), zz = cam.scr(1.0, 1500, 880); mensch(dy, xx, yy, 3.0 * zz, 'steh', 0, -1, SIL, art='muetze', rim=KANTE)
    dy.draw(fr)
    kopfband(fr, 120)
    headline(fr, t, T(71) - .1, E(71) + .2, (('NOT ', CREME), ('ON ITS OWN', OCKER)), size=100, cy=170)
    headline(fr, t, T(72) - .1, E(72) + .2, (('GUARDS ', CREME), ('NOT INFORMED', OCKER)), size=90, cy=170)
    unterzeile(fr, t, wort('gates', 72) - .2, E(72) + .2, 'THE GATES ARE STILL CLOSED', cy=265, col=CREME, size=38)
    headline(fr, t, T(73) - .1, 1e9, (('THE KEY: ', CREME), ('TELEVISION', OCKER)), size=96, cy=170)
    return fr


# ===================== Kapitel 6: Bornholmer Street =====================
def zimmer_bild(t, cam, bild_tv=0):
    L = K.layers('zimmer', L_zimmer)
    fr = grund(L['raum'], cam, .6)
    place(fr, L['moebel'], cam, .8)
    (x0, y0), z = cam.scr(.8, 1100, 360); (x1, y1), _ = cam.scr(.8, 1380, 540)
    fl = .85 + .15 * math.sin(t * 11) * math.sin(t * 3.7)
    dy = Dyn(); dy.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], mix(TV, (40, 50, 70), .3 * (1 - fl)))
    dy.poly([(x0 + 80 * z, y1), (x0 + 200 * z, y1), (x0 + 190 * z, y0 + 90 * z), (x0 + 90 * z, y0 + 90 * z)], (60, 70, 90))   # Sprecher
    dy.circ((x0 + 140 * z, y0 + 70 * z), 24 * z, (60, 70, 90))
    dy.draw(fr)
    glow(fr, (x0 + x1) / 2, (y0 + y1) / 2 + 80, 700, 420, (120, 150, 200), .22 * fl, 80)
    dy = Dyn()
    (sx, sy), z = cam.scr(1.0, 960, 1080)
    dy.poly([(sx - 520 * z, sy), (sx - 520 * z, sy - 170 * z), (sx + 420 * z, sy - 170 * z), (sx + 420 * z, sy)], (20, 18, 20))   # Sofa
    for u, s_ in ((-300, 2.6), (-60, 2.3), (200, 2.7)):
        (hx, hy), z = cam.scr(1.0, 960 + u, 960); hinterkopf(dy, hx, hy, s_ * z * .8, (10, 10, 12))
    dy.draw(fr)
    return fr


def strasse_vorn(fr):
    dy = Dyn(); dy.poly([(0, 640), (W, 640), (W, H), (0, H)], (30, 29, 32))
    for k in range(14): dy.line([(k * 150, 820), (k * 150 + 80, 820)], (60, 58, 56), 5)
    dy.draw(fr)


def s_tv(t, lt, D):
    """Satz 74-79: dpa 19:04; Tagesschau 20 Uhr; Westfernsehen; Tagesthemen 22:42 'Tore weit offen'; nicht wahr; Leute gehen los."""
    if t < T(76) - .2 or (T(77) - .2 < t < T(79) - .2):
        cam = kamera(lt, D, 1.0, 1.12, (0, 0), (60, -30))
        fr = zimmer_bild(t, cam)
        KAPKARTE(fr, t, 5, 'BORNHOLMER STREET')
        a = nach_kap(5, 74)
        kopfband(fr, 130)
        headline(fr, t, a, E(74) + .2, (('7:04 PM: ', OCKER), ('"EAST GERMANY OPENS BORDERS"', CREME)), size=60, cy=170, sp=4)
        unterzeile(fr, t, a + .6, E(74) + .2, 'WEST GERMAN NEWS AGENCY', cy=255, col=CREME, size=32)
        headline(fr, t, T(75) - .1, E(75) + .2, (('8:00 PM: ', OCKER), ('TOP STORY ON THE NEWS', CREME)), size=70, cy=170, sp=5)
        headline(fr, t, T(77) - .1, E(77) + .3, (('10:42 PM', OCKER),), size=90, cy=170)
        unterzeile(fr, t, wort('said', 77) - .1, E(77) + .3, '"THE GATES IN THE WALL STAND WIDE OPEN."', cy=265, col=CREME, size=40)
        headline(fr, t, T(78) - .1, 1e9, (('NOT EVEN ', CREME), ('TRUE', OCKER), (' YET', CREME)), size=100, cy=170)
        return fr
    if t < T(77) - .2:
        L = K.layers('mauer', L_mauer)
        cam = kamera(lt, D, 1.0, 1.04, (0, 0), (0, -10))
        fr = grund(L['sky'], cam, .05); place(fr, L['hinten'], cam, .3); strasse_vorn(fr)
        for x in range(120, 1900, 190): glow(fr, x, 600, 60, 40, (150, 170, 210), .25, 30)
        kopfband(fr, 120)
        headline(fr, t, T(76) - .1, 1e9, (('MOST EAST GERMANS WATCHED ', CREME), ('WEST TV', OCKER)), size=64, cy=170, sp=5)
        return fr
    # Satz 79: Menschen gehen aus den Häusern los
    L = K.layers('mauer', L_mauer)
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (40, -10))
    fr = grund(L['sky'], cam, .05); place(fr, L['hinten'], cam, .3); strasse_vorn(fr)
    dy = Dyn(); (x0, y0), z = cam.scr(1.0, -200, 900)
    menge(dy, x0, x0 + 1400 * z, y0, 2.2 * z, 24, t - T(79), 41, SIL, geh=True, dirn=1, tempo=3, tiefe=1, spread=60); dy.draw(fr)
    kopfband(fr, 120)
    headline(fr, t, T(79) - .1, 1e9, (('THEY WENT ', CREME), ('TO SEE', OCKER)), size=100, cy=170)
    return fr


def s_jaeger(t, lt, D):
    """Satz 80-84: Bornholmer Straße; Harald Jäger; Tausende vor dem Tor; Anruf; 'nach Hause schicken'."""
    cam = kamera(lt, D, 1.0, 1.08, (-40, 0), (30, -20))
    fr = grenze_bild(cam)
    n = 12 if t < T(82) else 48
    dy = Dyn(); (x0, y0), z = cam.scr(1.0, -60, 860)
    menge(dy, x0, x0 + 1300 * z, y0, 2.1 * z, n, t, 5, SIL, arme=.2, tiefe=1, spread=80)
    (bx, by), zb = cam.scr(1.0, 1380, 770); schlagbaum(dy, bx, by, 540 * zb, 0)
    (xx, yy), zz = cam.scr(1.0, 1500, 880); mensch(dy, xx, yy, 3.1 * zz, 'steh', 0, -1, SIL, art='muetze', rim=KANTE)
    dy.draw(fr)
    if t > T(83) - .3:
        dy = Dyn(); dy.line([(xx - 14 * zz, yy - 270 * zz), (xx - 30 * zz, yy - 230 * zz)], (20, 20, 22), 9 * zz); dy.draw(fr)
    kopfband(fr, 120)
    etikett(fr, t, T(80) - .1, E(80) + .3, 'BORNHOLMER STREET', 'BETWEEN PRENZLAUER BERG AND WEDDING')
    headline(fr, t, T(81) - .1, E(81) + .3, (('HARALD ', CREME), ('JÄGER', OCKER)), size=100, cy=170)
    unterzeile(fr, t, wort('Stasi', 81) - .2, E(81) + .3, 'STASI OFFICER · HEAD OF PASSPORT CONTROL', cy=265, col=CREME, size=32)
    headline(fr, t, T(82) - .1, E(82) + .2, (('THOUSANDS', OCKER), (' AT HIS GATE', CREME)), size=90, cy=170)
    headline(fr, t, T(83) - .1, E(83) + .2, 'HE CALLS HIS BOSSES', size=84, cy=170, sp=6)
    headline(fr, t, T(84) - .1, 1e9, (('"SEND THEM ', CREME), ('HOME', OCKER), ('"', CREME)), size=100, cy=170)
    return fr


def pass_bild(fr, cx, cy, s, a, stempel_k=0.0):
    if a <= 0: return
    dy = Dyn()
    dy.poly([(cx - 220 * s, cy - 150 * s), (cx + 220 * s, cy - 150 * s), (cx + 220 * s, cy + 150 * s), (cx - 220 * s, cy + 150 * s)], (60, 66, 80), int(255 * a))
    dy.poly([(cx - 200 * s, cy - 130 * s), (cx + 200 * s, cy - 130 * s), (cx + 200 * s, cy + 130 * s), (cx - 200 * s, cy + 130 * s)], PAPIER, int(255 * a))
    dy.poly([(cx - 180 * s, cy - 100 * s), (cx - 60 * s, cy - 100 * s), (cx - 60 * s, cy + 60 * s), (cx - 180 * s, cy + 60 * s)], (150, 140, 124), int(255 * a))
    dy.circ((cx - 120 * s, cy - 40 * s), 30 * s, (90, 84, 76), int(255 * a))
    dy.poly([(cx - 165 * s, cy + 60 * s), (cx - 150 * s, cy + 5 * s), (cx - 90 * s, cy + 5 * s), (cx - 75 * s, cy + 60 * s)], (90, 84, 76), int(255 * a))
    for j in range(5): dy.line([(cx - 20 * s, cy - 80 * s + j * 40 * s), (cx + 170 * s, cy - 80 * s + j * 40 * s)], TINTE, 4 * s, int(180 * a))
    dy.draw(fr)


def s_stempel(t, lt, D):
    """Satz 85-87: 21:20 einige durch; Pass gestempelt; ausgebürgert ohne es zu wissen."""
    if t < T(86) - .2:
        cam = kamera(lt, D, 1.0, 1.05, (0, 0), (30, -10))
        fr = grenze_bild(cam); dunkel_ueber(fr, 1, 70)
        dy = Dyn()
        for i in range(5):
            (xx, yy), zz = cam.scr(1.0, 1100 + i * 150 + 120 * ease((t - T(85)) / 3), 880)
            mensch(dy, xx, yy, 2.4 * zz, 'geh', t * 3 + i, 1, SIL, art=['mann', 'frau'][i % 2])
        (bx, by), zb = cam.scr(1.0, 1380, 770); schlagbaum(dy, bx, by, 540 * zb, .45)
        (xx, yy), zz = cam.scr(1.0, 1300, 900); mensch(dy, xx, yy, 2.8 * zz, 'steh', 0, 1, SIL, art='muetze', rim=KANTE)
        dy.draw(fr)
        kopfband(fr, 120)
        headline(fr, t, T(85) - .1, E(85) + .2, (('9:20 PM: ', OCKER), ('A FEW MAY PASS', CREME)), size=84, cy=170, sp=6)
        return fr
    fr = dunkel_bg((28, 24, 20))
    al = fade(t, T(86) - .2, 1e9)
    pass_bild(fr, 960, 580, 1.4, al)
    headline(fr, t, T(86) - .1, E(86) + .2, (('A ', CREME), ('SPECIAL', OCKER), (' STAMP', CREME)), size=96, cy=170)
    stempel(fr, t, wort('stamped', 86) + .1, 1e9, 'INVALID', cx=900, cy=560, size=80, winkel=-14)
    headline(fr, t, T(87) - .1, 1e9, (('CITIZENSHIP ', CREME), ('TAKEN AWAY', OCKER)), size=84, cy=170, sp=6)
    unterzeile(fr, t, wort('knowing', 87) - .2, 1e9, 'WITHOUT THEM KNOWING', cy=900, col=CREME, size=36)
    return fr


def s_druck(t, lt, D):
    """Satz 88-91: 23:30 zu viele Menschen; kein Befehl; er entscheidet; Tor auf."""
    cam = kamera(lt, D, 1.0, 1.12, (0, 0), (60, -30))
    fr = grenze_bild(cam)
    dy = Dyn(); (x0, y0), z = cam.scr(1.0, -80, 860)
    menge(dy, x0, x0 + 1440 * z, y0, 2.2 * z, 80, t, 7, SIL, arme=.4, tiefe=1, spread=120)
    ko = ease((t - wort('open', 91) + .1) / 1.2)
    (bx, by), zb = cam.scr(1.0, 1380, 770); schlagbaum(dy, bx, by, 540 * zb, ko)
    (xx, yy), zz = cam.scr(1.0, 1560, 900); mensch(dy, xx, yy, 3.0 * zz, 'zeig' if t > T(91) else 'steh', 0, -1, SIL, art='muetze', rim=KANTE)
    dy.draw(fr)
    FLUTLICHT.draw(fr, t, .4, flick=False)
    kopfband(fr, 120)
    headline(fr, t, T(88) - .1, E(88) + .2, (('11:30 PM: ', OCKER), ('FAR TOO MANY', CREME)), size=84, cy=170, sp=6)
    headline(fr, t, T(89) - .1, E(89) + .2, (('NO ORDER', OCKER), (' FROM ABOVE', CREME)), size=90, cy=170)
    headline(fr, t, T(90) - .1, E(90) + .2, (('HIS OWN ', CREME), ('DECISION', OCKER)), size=100, cy=170)
    headline(fr, t, T(91) - .1, 1e9, (('OPEN ', OCKER), ('THE GATE', CREME)), size=110, cy=170)
    return fr


def s_bruecke(t, lt, D):
    """Satz 92-93: 20.000 in 45 Minuten über die Brücke; bis Mitternacht alle Übergänge offen."""
    if t < T(93) - .2:
        cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-40, -10))
        fr = grenze_bild(cam)
        dy = Dyn(); (x0, y0), z = cam.scr(1.0, -600, 860)
        menge(dy, x0, x0 + 2400 * z, y0, 2.1 * z, 90, t - T(92), 9, SIL, geh=True, dirn=1, tempo=3.2, tiefe=1, spread=110, arme=0)
        (bx, by), zb = cam.scr(1.0, 1380, 770); schlagbaum(dy, bx, by, 540 * zb, 1.0)
        dy.draw(fr)
        kopfband(fr, 130)
        zaehler(fr, t, T(92) - .1, 1e9, 20000, dauer=2.0, prefix='≈ ', size=110, cy=170)
        unterzeile(fr, t, T(92) + .8, 1e9, 'IN 45 MINUTES, INTO WEST BERLIN', cy=265, col=OCKER)
        return fr
    c = bgeo(52.536, 13.37)
    cam = kamera_karte(lt, D, 1.02, 1.06, c, c)
    names = ['BORNHOLMER STREET', 'INVALIDENSTRASSE', 'BRANDENBURG GATE', 'CHECKPOINT CHARLIE', 'SONNENALLEE']
    fr = berlin_bild(t, cam, punkte=[(n, fade(t, T(93) + i * .35, 1e9)) for i, n in enumerate(names)], pulse=names, offen=1.0)
    kopfband(fr, 120)
    headline(fr, t, T(93) - .1, 1e9, (('MIDNIGHT: ', OCKER), ('EVERY CROSSING OPEN', CREME)), size=76, cy=170, sp=5)
    return fr


def s_tor(t, lt, D):
    """Satz 94: 10.11.: Millionen besuchen den Westen, 100 D-Mark Begrüßungsgeld."""
    L = K.layers('tor', L_tor)
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -30))
    fr = bild(L, cam, ['sky', 'hinten', 'wall'], (.05, .4, 1.0))
    dy = Dyn(); (x0, y0), z = cam.scr(1.0, -60, 760)
    menge(dy, x0, x0 + 2040 * z, y0, 1.7 * z, 44, t, 13, SIL, arme=.55)
    (x0, y0), z = cam.scr(1.0, -60, 1000)
    menge(dy, x0, x0 + 2040 * z, y0, 2.4 * z, 30, t, 14, (14, 14, 16), arme=.3)
    dy.draw(fr)
    kopfband(fr, 120)
    headline(fr, t, T(94) - .1, 1e9, (('NOVEMBER 10: ', OCKER), ('MILLIONS VISIT', CREME)), size=76, cy=170, sp=5)
    unterzeile(fr, t, wort('100', 94) - .2, 1e9, '100 DEUTSCHMARKS OF WELCOME MONEY EACH', cy=260, col=CREME, size=34)
    etikett(fr, t, T(94) + .5, 1e9, 'BRANDENBURG GATE', 'PEOPLE ON THE WALL', x=110, y=380)
    return fr


# ===================== Kapitel 7: The Answer =====================
def s_antwort(t, lt, D):
    """Satz 95-99: Funke und Feuer."""
    fr = dunkel_bg((34, 22, 14))
    KAPKARTE(fr, t, 6, 'THE ANSWER')
    a = nach_kap(6, 95)
    headline(fr, t, a, E(95) + .2, (('HOW DID IT FALL IN ', CREME), ('ONE NIGHT', OCKER), ('?', CREME)), size=80, cy=170, sp=6)
    al = fade(t, T(96) - .2, E(97) + .3)
    if al > 0:
        glow(fr, 960, 560, 60 + 20 * math.sin(t * 20), 60, (255, 200, 120), al, 20)
        dy = Dyn()
        for i in range(10):
            an = i / 10 * 2 * math.pi + t; rr = 50 + 40 * ((t * 2 + i * .3) % 1)
            dy.line([(960 + rr * math.cos(an), 560 + rr * math.sin(an)), (960 + (rr + 14) * math.cos(an), 560 + (rr + 14) * math.sin(an))], (255, 210, 140), 3, int(255 * al))
        dy.draw(fr)
    headline(fr, t, T(96) - .1, E(96) + .2, (('THE SLIP = ', CREME), ('THE SPARK', OCKER)), size=96, cy=170)
    headline(fr, t, T(97) - .1, E(97) + .3, (('WITHOUT IT: ', OCKER), ('SLOWER, WITH VISAS', CREME)), size=70, cy=170, sp=5)
    if t > T(98) - .3:
        af = fade(t, T(98) - .3, 1e9)
        glow(fr, 960, 760, 700, 180, GLUT, .35 * af, 80)
        headline(fr, t, T(98) - .1, E(98) + .2, (('THE ', CREME), ('FIRE', OCKER), (': MONTHS OF PRESSURE', CREME)), size=76, cy=170, sp=5)
        liste(fr, t, [('1', 'PEOPLE WHO FLED THROUGH HUNGARY', wort('fled', 98)), ('2', 'PEOPLE WHO STAYED AND MARCHED', wort('stayed', 98))],
              x=520, y0=400, dy_=120, size=40, nr_size=80)
    if t > T(99) - .2:
        liste(fr, t, [('3', 'TV SPREAD ONE WRONG SENTENCE', T(99)), ('4', 'THOUSANDS BELIEVED IT', wort('thousands', 99)),
                      ('5', 'ONE OFFICER DID NOT STOP THEM', wort('officer', 99))], x=520, y0=660, dy_=96, size=36, nr_size=64)
    return fr


def s_keinbefehl(t, lt, D):
    """Satz 100-101: Kein Befehl von oben; kein Schuss."""
    cam = kamera(lt, D, 1.0, 1.06, (0, 0), (0, -20))
    fr = grenze_bild(cam)
    dunkel_ueber(fr, 1, 120)
    dy = Dyn(); (bx, by), zb = cam.scr(1.0, 1380, 770); schlagbaum(dy, bx, by, 540 * zb, 1.0); dy.draw(fr)
    kopfband(fr, 120)
    headline(fr, t, T(100) - .1, E(100) + .2, (('NO ORDER', OCKER), (' FROM THE TOP', CREME)), size=90, cy=170)
    headline(fr, t, T(101) - .1, 1e9, (('NOT ONE ', CREME), ('SHOT', OCKER), (' FIRED', CREME)), size=100, cy=170)
    return fr


def s_einheit(t, lt, D):
    """Satz 102: 3.10.1990 Einheit."""
    c = geo(51.3, 10.5)
    cam = kamera_karte(lt, D, 1.35, 1.45, c, c)
    k = ease((t - T(102) - 1.0) / 1.6)
    fr = karte_bild(t, cam, orte=[('BERLIN', 1)], vorhang=1 - k, ddr=1 - .6 * k, laender=1 - k)
    kopfband(fr, 110)
    headline(fr, t, T(102) - .1, 1e9, (('OCTOBER 3, 1990: ', OCKER), ('GERMANY UNITED', CREME)), size=76, cy=170, sp=5)
    return fr


def s_heute(t, lt, D):
    """Satz 103: Doppelte Pflastersteinreihe heute."""
    L = K.layers('heute', L_heute)
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (-30, 20))
    fr = bild(L, cam, ['sky', 'hinten', 'vorn'], (.05, .4, 1.0))
    dy = Dyn()
    for i, x in enumerate((500, 1300)):
        (xx, yy), zz = cam.scr(1.0, x + 40 * lt * (1 if i else -1), 900); mensch(dy, xx, yy, 2.2 * zz, 'geh', t * 3 + i, -1 if i else 1, SIL, art=['frau', 'mann'][i])
    dy.draw(fr)
    kopfband(fr, 120)
    headline(fr, t, T(103) - .1, 1e9, (('BERLIN ', CREME), ('TODAY', OCKER)), size=100, cy=170)
    unterzeile(fr, t, wort('stones', 103) - .2, 1e9, 'A DOUBLE ROW OF STONES MARKS THE WALL', cy=265, col=CREME, size=34)
    return fr


def s_ausblick(t, lt, D):
    """Satz 104-107: Nächstes Video: Mauern von Jericho; Abo."""
    L = K.layers('jericho', L_jericho)
    cam = kamera(lt, D, 1.0, 1.08, (0, 0), (0, -20))
    fr = bild(L, cam, ['sky', 'mauer'], (.05, .6))
    kopfband(fr, 130)
    headline(fr, t, T(104) - .1, E(104) + .2, (('NOT THE ', CREME), ('ONLY', OCKER), (' WALL', CREME)), size=96, cy=170)
    headline(fr, t, T(105) - .1, E(106) + .3, (('NEXT  ', OCKER), ('THE WALLS OF JERICHO', CREME)), size=76, cy=170, sp=5)
    unterzeile(fr, t, T(106) - .1, E(106) + .3, 'WHAT THE BIBLE TELLS · WHAT ARCHAEOLOGISTS FOUND', cy=260, col=CREME, size=30)
    al = fade(t, T(107) - .3, 1e9, .5)
    if al > 0:
        fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(215 * al))))
        dy = Dyn(); dy.poly([(760, 470), (1160, 470), (1160, 560), (760, 560)], ROT, int(255 * al)); dy.draw(fr)
        put(fr, sprite((('SUBSCRIBE', CREME),), K.SANS, 50, 6), 515, al)
        put(fr, sprite((('SCHWARZE EPOCHEN', OCKER),), K.SERIF, 60, 8), 640, al)
    return fr


# ---------- Zeitplan ----------
K.SZENEN = [
    (0, s_nacht, None),
    (st(2, .4), s_offizier, ('dunkel', .7)),
    (st(5, .4), s_sechs, ('dunkel', .9)),
    (st(7, .4), s_frage, ('dunkel', .7)),
    (KAP(0) - .9, s_draht, ('dunkel', 1.0)),
    (st(12), s_karte_berlin, ('iris', .8)),
    (st(14), s_name, ('dunkel', .8)),
    (st(16), s_streifen, ('dunkel', .7)),
    (st(19), s_zahlen1961, ('wipe', .6)),
    (st(20), s_zahlen1989, ('dunkel', .7)),
    (st(22), s_honecker, ('dunkel', .8)),
    (KAP(1) - .9, s_ungarn, ('dunkel', 1.0)),
    (st(30), s_prag, ('iris', .8)),
    (st(32), s_bleiben, ('dunkel', .8)),
    (KAP(2) - .9, s_leipzig, ('dunkel', 1.0)),
    (st(39), s_angst, ('dunkel', .7)),
    (st(43), s_volk, ('dunkel', .7)),
    (st(46), s_krenz, ('wipe', .6)),
    (st(49), s_papier, ('dunkel', .8)),
    (KAP(3) - .9, s_gesetz, ('dunkel', 1.0)),
    (st(54), s_plan, ('wipe', .6)),
    (st(59), s_uebergabe, ('dunkel', .7)),
    (KAP(4) - .9, s_presse, ('dunkel', 1.0)),
    (st(65), s_zitat, ('whip', .5)),
    (st(69), s_fehler, ('dunkel', .6)),
    (KAP(5) - .9, s_tv, ('dunkel', 1.0)),
    (st(80), s_jaeger, ('iris', .8)),
    (st(85), s_stempel, ('wipe', .6)),
    (st(88), s_druck, ('dunkel', .7)),
    (st(92), s_bruecke, ('whip', .5)),
    (st(94), s_tor, ('dunkel', .7)),
    (KAP(6) - .9, s_antwort, ('dunkel', 1.0)),
    (st(100), s_keinbefehl, ('dunkel', .7)),
    (st(102), s_einheit, ('iris', .8)),
    (st(103), s_heute, ('dunkel', .7)),
    (st(104, .6), s_ausblick, ('dunkel', 1.0)),
]


def vorbereiten():
    for n, f in (('grenze', L_grenze), ('mauer', L_mauer), ('strasse61', L_strasse61), ('presse', L_presse), ('zimmer', L_zimmer),
                 ('tor', L_tor), ('leipzig', L_leipzig), ('alex', L_alex), ('prag', L_prag), ('heute', L_heute), ('jericho', L_jericho),
                 ('karte', L_karte), ('berlin', L_berlin)):
        K.layers(n, f)


if __name__ == '__main__':
    K.main(sys.argv[1:], vorbereiten)
