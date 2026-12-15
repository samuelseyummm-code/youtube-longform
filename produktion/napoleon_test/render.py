"""Testszene "Napoleon: The Retreat from Moscow" - Bildspur.
Stil und Farben nach stil/referenz_napoleon.py (verbindliche Marke, STIL.md).
Aufbau: statische Ebenen je Szene (gecacht als PNG) + Kamera mit Parallax,
dynamische Elemente (Soldaten, Schnee, Asche, Glut, Eisschollen), Text-Sprites.
Aufruf: python render.py [--still t1,t2,...] [--jobs N]"""
import json, math, os, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', '..', 'stil', 'fonts')
SANS = os.path.join(FONTS, 'DejaVuSans-Bold.ttf')
SERIF = os.path.join(FONTS, 'DejaVuSerif-Bold.ttf')
W, H, FPS = 1920, 1080, 30
MX, MY = 96, 54                     # Rand für Kamerafahrten
CW, CH = W + 2 * MX, H + 2 * MY
SS = 2                              # Supersampling statischer Ebenen

# ---- Marke (STIL.md, verbindlich) ----
SKY = [(0, (12, 13, 17)), (420, (33, 31, 34)), (640, (92, 62, 40)), (720, (120, 80, 44))]
GLUT, KANTE, FENSTER = (226, 142, 60), (240, 168, 88), (236, 160, 70)
SIL, VORN = (11, 11, 13), (27, 26, 29)
GEL1, GEL2 = (46, 42, 45), (64, 50, 46)
CREME, OCKER, GOLD, ROT, MOND = (230, 220, 198), (217, 164, 65), (176, 140, 82), (128, 46, 38), (198, 194, 184)
SOLD = (19, 18, 21)
SCHNEE = (222, 218, 210)
CITY = (52, 34, 30)

WD = json.load(open(os.path.join(HERE, 'audio', 'woerter.json')))
WORDS, DUR = WD['woerter'], WD['dauer']
NFR = int(round(DUR * FPS))


def satz(i):
    g = [w for w in WORDS if w['satz'] == i]
    return g[0]['start'], g[-1]['end']


def wort(token, satz_i, nth=0):
    g = [w for w in WORDS if w['satz'] == satz_i and w['word'].strip('.,:').lower() == token.lower()]
    return g[nth]


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def ease3(x):
    x = min(1, max(0, x)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def fade(t, a, b, fi=.45, fo=.45):
    if t < a or t > b: return 0.
    return min(ease((t - a) / fi) if fi else 1, ease((b - t) / fo) if fo else 1)


# ===================== Malwerkzeug für statische Ebenen =====================
class P:
    def __init__(s):
        s.img = Image.new('RGBA', (CW * SS, CH * SS), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.img)

    @staticmethod
    def to(pts): return [((u + MX) * SS, (v + MY) * SS) for u, v in pts]

    def poly(s, pts, col, a=255): s.d.polygon(s.to(pts), fill=col + (a,))

    def rect(s, x0, y0, x1, y1, col): s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col)

    def ell(s, cx, cy, rx, ry, col):
        s.d.ellipse([(cx - rx + MX) * SS, (cy - ry + MY) * SS, (cx + rx + MX) * SS, (cy + ry + MY) * SS], fill=col + (255,))

    def line(s, pts, col, w): s.d.line(s.to(pts), fill=col + (255,), width=max(1, int(w * SS)), joint='curve')

    def soft(s, fn, blur, col, alpha=255):
        m = Image.new('L', s.img.size, 0); fn(ImageDraw.Draw(m), s.to)
        if blur:
            m = m.resize((CW // 2, CH // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / 2)).resize(s.img.size, Image.BILINEAR)
        if alpha < 255: m = m.point(lambda v: v * alpha // 255)
        lay = Image.new('RGBA', s.img.size, col + (0,)); lay.putalpha(m)
        s.img.alpha_composite(lay)

    def done(s):
        return s.img.convert('RGBa').resize((CW, CH), Image.LANCZOS).convert('RGBA')


ys, xs = np.mgrid[0:CH, 0:CW].astype(np.float32)
ys -= MY; xs -= MX


def sky(stops, glows=()):
    yy = np.array([s[0] for s in stops])
    a = np.dstack([np.interp(ys, yy, [s[1][i] for s in stops]) for i in range(3)])
    for cx, cy, rx, ry, col, k in glows:
        g = np.exp(-(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2))[..., None] * k
        a = a * (1 - g) + np.array(col) * g
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')


def glowlayer(spots):
    """Additiver Lichtschein als RGBA (Farbe + Alpha)."""
    a = np.zeros((CH, CW), np.float32)
    col = np.zeros((CH, CW, 3), np.float32)
    for cx, cy, rx, ry, c, k in spots:
        g = np.exp(-(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)) * k
        col += g[..., None] * np.array(c); a += g
    rgb = col / np.maximum(a, 1e-6)[..., None]
    out = np.dstack([rgb, np.clip(a, 0, 1) * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def ridge_pts(base, amp, seed, n=13):
    r = np.random.default_rng(seed); xk = np.linspace(-MX, W + MX, n); yk = base + r.normal(0, amp, n)
    X = np.linspace(-MX, W + MX, 240); Y = np.interp(X, xk, yk)
    k = np.ones(15) / 15; Y = np.convolve(np.pad(Y, 7, 'edge'), k, 'valid')
    return X, Y


def ridge(p, X, Y, col, rim=None):
    p.poly(list(zip(X, Y)) + [(W + MX, H + MY), (-MX, H + MY)], col)
    if rim: p.line(list(zip(X, Y)), rim, 2)


def dome(p, cx, base, w, h, C=CITY):
    p.rect(cx - w * .55, base - h, cx + w * .55, base, C); t = base - h
    pts = [(cx - w * .55, t), (cx - w * .9, t - w * .55), (cx - w * .7, t - w * 1.1), (cx - w * .15, t - w * 1.55), (cx, t - w * 2.0),
           (cx + w * .15, t - w * 1.55), (cx + w * .7, t - w * 1.1), (cx + w * .9, t - w * .55), (cx + w * .55, t)]
    p.poly(pts, C); p.rect(cx - 1.5, t - w * 2.45, cx + 1.5, t - w * 1.9, C); p.rect(cx - 8, t - w * 2.3, cx + 8, t - w * 2.3 + 3, C)


def city(p, x0, x1, base, k, seed, windows=True, C=CITY, domes=None):
    rng = np.random.default_rng(seed); xx = x0
    while xx < x1:
        w = rng.integers(30, 80) * k; h = rng.integers(25, 75) * k
        p.rect(xx, base - 2 - h, xx + w, base + 18 * k, C); p.poly([(xx - 4 * k, base - 2 - h), (xx + w / 2, base - 2 - h - 22 * k), (xx + w + 4 * k, base - 2 - h)], C)
        if windows:
            for q in range(3):
                if rng.random() < .6: p.rect(xx + (10 + q * 18) * k, base + 8 * k - h, xx + (16 + q * 18) * k, base + 18 * k - h, FENSTER)
        xx += w + 4 * k
    for cx, h, w in (domes or []): dome(p, cx, base, w, h, C)


def smoke(p, x, y, n, spread, rise, drift, seed, col=(34, 29, 30), alpha=110):
    rng = np.random.default_rng(seed)
    for i in range(n):
        t = i / n; cx = x + rng.normal(0, spread) + t * drift; cy = y - t * rise + rng.normal(0, 30); r = 45 + t * 110
        p.soft(lambda d, to: d.ellipse(to([(cx - r, cy - r * .6), (cx + r, cy + r * .6)]), fill=255), 26, col, alpha)


def emperor(p, ox, oy, k, rim=True):
    """Kaiser, Rückenansicht (aus Referenz). Füße bei y=826 (Referenz) -> verschoben/skaliert."""
    def T(pts): return [(ox + (u - 657) * k, oy + (v - 826) * k) for u, v in pts]
    shapes = [[(612, 745), (645, 745), (640, 826), (603, 828), (610, 790)], [(668, 745), (702, 745), (708, 790), (716, 828), (678, 826)],
              [(597, 540), (625, 518), (657, 512), (690, 518), (718, 540), (726, 600), (722, 645), (752, 755), (718, 768), (668, 760), (658, 700),
               (648, 762), (590, 772), (552, 757), (590, 645), (588, 600)],
              [(630, 520), (636, 490), (678, 490), (686, 520)],
              [(562, 478), (580, 452), (615, 428), (657, 416), (700, 428), (736, 452), (756, 480), (718, 466), (690, 462), (657, 466), (622, 462), (596, 466)]]
    head = (657, 478, 27, 30)
    m = Image.new('L', p.img.size, 0); d = ImageDraw.Draw(m)
    for s in shapes: d.polygon(P.to(T(s)), fill=255)
    hx, hy = T([(head[0], head[1])])[0]
    d.ellipse(P.to([(hx - head[2] * k, hy - head[3] * k), (hx + head[2] * k, hy + head[3] * k)]), fill=255)
    if rim:
        lay = Image.new('RGBA', p.img.size, KANTE + (0,)); lay.putalpha(m); p.img.alpha_composite(lay)
        inner = ImageChops.multiply(m, ImageChops.offset(m, int(-5 * SS * k), int(2 * SS * k)))
    else:
        inner = m
    lay = Image.new('RGBA', p.img.size, SIL + (0,)); lay.putalpha(inner); p.img.alpha_composite(lay)
    for pts in [[(598, 545), (594, 610), (624, 668), (652, 676)], [(716, 545), (720, 610), (690, 668), (662, 676)]]:
        p.line(T(pts), (38, 35, 36), 4 * k)
    c = T([(657, 678)])[0]; p.ell(c[0], c[1], 17 * k, 11 * k, (150, 122, 94))
    p.line(T([(657, 700), (657, 755)]), (40, 36, 36), 3 * k)
    for u in (606, 708):
        c = T([(u, 537)])[0]; p.ell(c[0], c[1], 17 * k, 8 * k, GOLD)
        for q in range(-12, 13, 6):
            a, b = T([(u + q - 1, 540), (u + q + 1, 553)]); p.rect(a[0], a[1], b[0], b[1], (150, 118, 70))
    c = T([(657, 440)])[0]; p.ell(c[0], c[1], 7 * k, 7 * k, GOLD)


def flag(p, x, y, k=1.0):
    def T(pts): return [(x + (u - 808) * k, y + (v - 560) * k) for u, v in pts]
    a, b = T([(808, 560), (814, 868)]); p.rect(a[0], a[1], b[0], b[1], (14, 13, 15))
    p.poly(T([(814, 566), (880, 556), (936, 578), (990, 566), (975, 640), (925, 652), (872, 632), (814, 646)]), (30, 29, 36))
    p.poly(T([(872, 560), (936, 578), (930, 650), (872, 632)]), (176, 164, 142))
    p.poly(T([(936, 578), (990, 566), (975, 640), (930, 650)]), ROT)
    c = T([(811, 556)])[0]; p.ell(c[0], c[1], 9 * k, 9 * k, GOLD)


def tree(p, x, base, h, col, rim=None, seed=0, bare=True):
    rng = np.random.default_rng(seed)
    p.poly([(x - h * .025, base), (x - h * .012, base - h), (x + h * .012, base - h), (x + h * .025, base)], col)
    for i in range(9):
        y0 = base - h * (.35 + .07 * i); side = 1 if i % 2 else -1; L = h * (.32 - .025 * i) * rng.uniform(.7, 1.1)
        p.line([(x, y0), (x + side * L * .6, y0 - L * .45), (x + side * L, y0 - L * .8)], col, max(1.5, h * .012 * (1 - i / 11)))
        if rim and side > 0: p.line([(x + side * L * .6, y0 - L * .45 - 1), (x + side * L, y0 - L * .8 - 1)], rim, 1)


def pine(p, x, base, h, col):
    w = h * .34; n = 5
    p.rect(x - h * .02, base - h * .15, x + h * .02, base, col)
    for i in range(n):
        y0 = base - h * .12 - i * h * .17; ww = w * (1 - i / (n + .5))
        p.poly([(x - ww, y0), (x, y0 - h * .32), (x + ww, y0)], col)


def wagon(p, x, base, k, col, cover=(40, 36, 36), horse=True, dirn=-1):
    def T(pts): return [(x + dirn * u * k, base + v * k) for u, v in pts]
    p.poly(T([(-60, -40), (60, -40), (55, -22), (-55, -22)]), col)
    p.poly(T([(-55, -40), (-50, -72), (-30, -88), (30, -88), (50, -72), (55, -40)]), cover)
    for u in (-38, 38):
        c = T([(u, -14)])[0]
        p.d.ellipse(P.to([(c[0] - 15 * k, c[1] - 15 * k), (c[0] + 15 * k, c[1] + 15 * k)]), outline=col + (255,), width=int(4 * k * SS))
        p.ell(c[0], c[1], 3 * k, 3 * k, col)
    if horse:
        p.line(T([(60, -36), (95, -48)]), col, 3 * k)
        p.poly(T([(92, -62), (140, -62), (146, -50), (140, -40), (95, -40), (88, -50)]), col)
        p.poly(T([(132, -60), (150, -88), (162, -92), (168, -84), (156, -78), (146, -56)]), col)
        for u, du in ((96, -4), (106, 4), (128, -3), (138, 5)):
            p.line(T([(u, -42), (u + du, -2)]), col, 3.4 * k)
        p.line(T([(88, -56), (78, -30)]), col, 3 * k)


# ===================== Dynamische Elemente (Bildschirmraum) =====================
class Cam:
    def __init__(s, z, px, py): s.z, s.px, s.py = z, px, py

    def at(s, d):
        z = 1 + (s.z - 1) * d
        return z, CW / 2 + s.px * d, CH / 2 + s.py * d

    def scr(s, d, u, v):
        z, cx, cy = s.at(d)
        return ((u + MX - cx) * z + W / 2, (v + MY - cy) * z + H / 2), z


def place(frame, lay, cam, d, alpha=1.0):
    z, cx, cy = cam.at(d)
    t = lay.transform((W, H), Image.AFFINE, (1 / z, 0, cx - W / 2 / z, 0, 1 / z, cy - H / 2 / z), Image.BILINEAR)
    if alpha < 1:
        a = t.getchannel('A').point(lambda v: int(v * alpha)); t.putalpha(a)
    frame.alpha_composite(t)


def soldier_poly(px, b, s, ph, dirn=1, lean=0., pack=True, gun=True):
    """Marschierender Soldat (Form aus Referenz) mit Schrittanimation. Rückgabe: Polygone, Linien."""
    bob = abs(math.sin(ph)) * 1.6

    def F(u, v):
        v2 = v - (bob if v < -18 else 0)
        u2 = u + lean * (-v2) / 78 * 10
        return (px + dirn * u2 * s, b + v2 * s)
    polys = [[F(-9, -48), F(9, -48), F(13, -16), F(-13, -16)],
             [F(-4, -78), F(10, -78), F(10, -62), F(-4, -62)]]
    sw = math.sin(ph) * 7
    polys.append([F(-7, -18), F(-1, -18), F(-6 + sw, 0), F(-12 + sw, 0)])
    polys.append([F(1, -18), F(7, -18), F(10 - sw, 0), F(4 - sw, 0)])
    if pack: polys.append([F(-15, -46), F(-8, -46), F(-8, -26), F(-15, -26)])
    head = (F(4, -57), 8 * s, 9 * s)
    lines = [(F(-6, -28), F(18, -92), 3 * s)] if gun else []
    return polys, head, lines


def draw_soldiers(frame, items, col=SOLD, alpha=255):
    """items: Liste (x, y, s, phase, dirn, lean, flags). In 2x-Maske gezeichnet, dann verkleinert."""
    if not items: return
    ymin = max(0, int(min(i[1] - 100 * i[2] for i in items)) - 4); ymax = min(H, int(max(i[1] for i in items)) + 6)
    if ymax <= ymin: return
    m = Image.new('L', (W * 2, (ymax - ymin) * 2), 0); d = ImageDraw.Draw(m)
    sc = lambda pt: ((pt[0]) * 2, (pt[1] - ymin) * 2)
    for it in items:
        x, y, s, ph, dirn, lean = it[:6]; fl = it[6] if len(it) > 6 else {}
        polys, (hc, rx, ry), lines = soldier_poly(x, y, s, ph, dirn, lean, **fl)
        for pg in polys: d.polygon([sc(q) for q in pg], fill=alpha)
        c = sc(hc); d.ellipse([c[0] - rx * 2, c[1] - ry * 2, c[0] + rx * 2, c[1] + ry * 2], fill=alpha)
        for a, b, w in lines: d.line([sc(a), sc(b)], fill=alpha, width=max(1, int(w * 2)))
    m = m.resize((W, ymax - ymin), Image.LANCZOS)
    lay = Image.new('RGBA', (W, ymax - ymin), col + (0,)); lay.putalpha(m)
    frame.alpha_composite(lay, (0, ymin))


def column(cam, d, X, Y, t, x0, x1, spacing, speed, dirn, s0, s1, seed, lean=0., keep=1.0, yoff=14, ph_rate=5.2):
    """Kolonne entlang einer Geländelinie (X,Y in Design-Koordinaten). keep<1 lässt Lücken."""
    rng = np.random.default_rng(seed)
    span = x1 - x0; n = int(span / spacing) + 2
    jit = rng.integers(-7, 8, n); yj = rng.integers(-3, 4, n); alive = rng.random(n) < keep; ph0 = rng.uniform(0, 6.28, n)
    pack = rng.random(n) < .6
    out = []
    for i in range(n):
        if not alive[i]: continue
        u = x0 + ((i * spacing + jit[i] + dirn * speed * t) % (n * spacing))
        if u > x1 or u < x0: continue
        v = np.interp(u, X, Y) + yoff + yj[i]
        s = s0 + (s1 - s0) * (u - x0) / span
        (sx, sy), z = cam.scr(d, u, v)
        out.append((sx, sy, s * z, ph0[i] + t * ph_rate, dirn, lean, {'pack': bool(pack[i])}))
    return out


class Particles:
    def __init__(s, n, seed, size, speed, wind, sway, alpha, col=SCHNEE, blur=0, rise=False, life=None, area=(0, 0, W, H)):
        r = np.random.default_rng(seed)
        s.x0 = r.uniform(0, W + 200, n); s.y0 = r.uniform(0, H + 200, n); s.ph = r.uniform(0, 6.28, n)
        s.sz = size * r.uniform(.7, 1.3, n); s.sp = speed * r.uniform(.8, 1.2, n); s.wind, s.sway = wind, sway
        s.alpha, s.col, s.blur, s.rise, s.area = alpha, col, blur, rise, area
        s.fl = r.uniform(.4, 1, n)

    def pos(s, t):
        x = (s.x0 + s.wind * t + s.sway * np.sin(t * 1.3 + s.ph)) % (W + 200) - 100
        y = (s.y0 + (-1 if s.rise else 1) * s.sp * t) % (H + 200) - 100
        return x, y

    def draw(s, frame, t, mul=1.0, streak=1.0, flick=False):
        if mul <= 0: return
        x, y = s.pos(t)
        k = 2 if s.blur else 1
        m = Image.new('L', (W // k, H // k), 0); d = ImageDraw.Draw(m)
        dx = -(s.wind) / 120 * streak; dy = (-1 if s.rise else 1) * s.sp.mean() / 120 * streak
        for i in range(len(x)):
            a = s.alpha * mul * ((.5 + .5 * math.sin(t * 9 + s.ph[i] * 7)) * s.fl[i] if flick else 1)
            r = s.sz[i]
            if s.rise:
                d.ellipse([(x[i] - r) / k, (y[i] - r) / k, (x[i] + r) / k, (y[i] + r) / k], fill=int(a))
            else:
                d.line([(x[i] / k, y[i] / k), ((x[i] - dx * r) / k, (y[i] - dy * r) / k)], fill=int(a), width=max(1, int(r * 1.6 / k)))
        if s.blur: m = m.filter(ImageFilter.GaussianBlur(s.blur / k)).resize((W, H), Image.BILINEAR)
        lay = Image.new('RGBA', (W, H), s.col + (0,)); lay.putalpha(m)
        frame.alpha_composite(lay)


def embers(frame, t, srcs, n, seed, cam=None, d=1.0, mul=1.0):
    """Aufsteigende Glut aus Quellen (Design-Koordinaten). Glühend: Kern + Schein."""
    if mul <= 0: return
    r = np.random.default_rng(seed)
    sx = r.integers(0, len(srcs), n); off = r.uniform(-1, 1, n); t0 = r.uniform(0, 6, n); life = r.uniform(2.5, 5, n)
    vy = r.uniform(25, 60, n); wob = r.uniform(.5, 1.6, n); ph = r.uniform(0, 6.28, n); sz = r.uniform(1.2, 2.6, n)
    core = Image.new('L', (W // 2, H // 2), 0); dc = ImageDraw.Draw(core)
    for i in range(n):
        age = ((t + t0[i]) % life[i]); f = age / life[i]
        cx, cy, spread = srcs[sx[i]]
        u = cx + off[i] * spread + math.sin(age * wob[i] + ph[i]) * 14 + age * 8
        v = cy - age * vy[i]
        if cam: (u, v), _ = cam.scr(d, u, v)
        a = (1 - f) * min(1, f * 6) * (.6 + .4 * math.sin(t * 13 + ph[i] * 5)) * mul
        rr = sz[i] / 2
        dc.ellipse([u / 2 - rr, v / 2 - rr, u / 2 + rr, v / 2 + rr], fill=int(255 * a))
    big = core.filter(ImageFilter.GaussianBlur(3))
    g = ImageChops.add(core, big.point(lambda q: min(255, q * 3))).resize((W, H), Image.BILINEAR)
    lay = Image.new('RGBA', (W, H), (255, 176, 90, 0)); lay.putalpha(g)
    frame.alpha_composite(lay)


# ===================== Text =====================
@lru_cache(maxsize=256)
def sprite(parts, font, size, sp, shadow=True):
    ft = ImageFont.truetype(font, size)
    total = sum(ft.getlength(c) + sp for t, _ in parts for c in t) - sp
    asc, desc = ft.getmetrics()
    pad = 40
    img = Image.new('RGBA', (int(total) + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))
    for sh in ((True, False) if shadow else (False,)):
        lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); cx = pad
        for t, col in parts:
            for c in t:
                d.text((cx, pad + asc / 2 + (5 if sh else 0) + asc * .12), c, font=ft, fill=(0, 0, 0, 220) if sh else col + (255,), anchor='lm')
                cx += ft.getlength(c) + sp
        if sh: lay = lay.filter(ImageFilter.GaussianBlur(6))
        img.alpha_composite(lay)
    return img


def put(frame, spr, cy, alpha=1.0, cx=W / 2, dy=0.):
    if alpha <= 0: return
    s = spr
    if alpha < 1:
        s = spr.copy(); s.putalpha(spr.getchannel('A').point(lambda v: int(v * alpha)))
    frame.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2 + dy)))


def headline(frame, t, a, b, text, size=128, cy=175, font=SERIF, sp=14, col=CREME):
    al = fade(t, a, b, .55, .5)
    if al > 0:
        parts = tuple((x, c) for x, c in (text if isinstance(text, tuple) else ((text, col),)))
        put(frame, sprite(parts, font, size, sp), cy, al, dy=(1 - al) * 12)


# Untertitel: 2-4 Wörter, Bruch an Satzzeichen, aktives Wort in Ocker.
def chunks():
    out = []
    for si in sorted(set(w['satz'] for w in WORDS)):
        g = [w for w in WORDS if w['satz'] == si]; cur = []
        for i, w in enumerate(g):
            cur.append(w)
            txt = ' '.join(x['word'] for x in cur)
            last = i == len(g) - 1
            nxt = g[i + 1]['word'] if not last else ''
            brk = w['word'][-1] in '.,:' or len(cur) == 4 or (len(cur) >= 2 and len(txt) + len(nxt) > 20)
            if last or (brk and len(cur) >= 2) or (w['word'][-1] in '.:' and len(cur) >= 1):
                out.append(cur); cur = []
        if cur: out.append(cur)
    # Zeitfenster: bis zum nächsten Chunk, Ende eines Satzes +0.35 s
    res = []
    for i, c in enumerate(out):
        a = c[0]['start'] - .06
        nxt = out[i + 1][0]['start'] - .06 if i + 1 < len(out) else 1e9
        b = min(nxt, c[-1]['end'] + .35)
        res.append((a, b, c))
    return res


CHUNKS = chunks()


def clean(w): return w.strip('.,:').upper()


def subtitles(frame, t):
    for a, b, c in CHUNKS:
        if a <= t < b:
            act = 0
            for k, w in enumerate(c):
                if t >= w['start'] - .06: act = k
            parts = []
            for k, w in enumerate(c):
                parts.append((clean(w['word']) + (' ' if k < len(c) - 1 else ''), OCKER if k == act else CREME))
            al = min(1, (t - a) / .08, (b - t) / .08)
            put(frame, sprite(tuple(parts), SANS, 50, 3), 985, al)
            return


# ===================== Szenen =====================
LAYDIR = os.path.join(HERE, 'ebenen')
os.makedirs(LAYDIR, exist_ok=True)


def cached(name, fn):
    f = os.path.join(LAYDIR, name + '.png')
    if not os.path.exists(f): fn().save(f)
    return Image.open(f).convert('RGBA')


# --- Geländelinien, die auch dynamisch gebraucht werden
R1 = ridge_pts(722, 9, 2); R2 = ridge_pts(770, 10, 5)
FG1 = [(-MX, 930), (150, 905), (330, 915), (470, 870), (560, 835), (660, 820), (760, 826), (850, 868), (960, 925), (1150, 975), (1450, 995), (W + MX, 960), (W + MX, H + MY), (-MX, H + MY)]


def L1():  # Szene 1: brennendes Moskau, Kaiser von hinten
    return {
        'sky': sky(SKY, [(1280, 660, 520, 170, GLUT, .85), (430, 210, 190, 190, (150, 150, 148), .35)]),
        'moon': _moon(430, 210),
        'smoke': _p(lambda p: smoke(p, 1180, 600, 46, 110, 460, 420, 18)),
        'city': _p(lambda p: city(p, 860, 1760, 712, 1, 18, domes=[(960, 90, 20), (1090, 150, 30), (1190, 200, 38), (1285, 140, 28), (1420, 110, 24), (1560, 160, 26), (1670, 80, 18)])),
        'fire': glowlayer([(cx, 690, 60, 40, (236, 130, 45), .7) for cx in (1040, 1240, 1330, 1500)] + [(cx, 695, 26, 18, (255, 200, 110), .8) for cx in (1040, 1240, 1330, 1500)]),
        'r1': _p(lambda p: ridge(p, *R1, (64, 50, 46))),
        'r2': _p(lambda p: ridge(p, *R2, GEL1)),
        'fg': _p(lambda p: (p.poly(FG1, VORN), p.line(FG1[:-2], (120, 100, 80), 3), emperor(p, 657, 826, 1.0), flag(p, 808, 560))),
    }


def _p(fn):
    p = P(); fn(p); return p.done()


def _moon(x, y, r=62):
    def f(p):
        p.ell(x, y, r, r, MOND); p.ell(x - 20 * r / 62, y - 15 * r / 62, 13 * r / 62, 11 * r / 62, (178, 174, 166)); p.ell(x + 18 * r / 62, y + 22 * r / 62, 17 * r / 62, 15 * r / 62, (180, 176, 168))
    return _p(f)


def L2():  # Szene 2: Warten im Kreml - Fenster auf das brennende Moskau
    def outside(p):
        smoke(p, 1000, 640, 30, 90, 380, 260, 4)
        city(p, 640, 1300, 690, .8, 7, domes=[(760, 120, 24), (880, 170, 30), (1010, 110, 22), (1130, 150, 26), (1240, 90, 18)])

    def wall(p):
        p.rect(-MX, -MY, W + MX, H + MY, (24, 22, 25))
        # Fensteröffnung freistellen
        m = Image.new('L', p.img.size, 0); d = ImageDraw.Draw(m)
        d.rectangle(P.to([(700, 520), (1220, 880)]), fill=255)
        d.ellipse(P.to([(700, 320), (1220, 720)]), fill=255)
        p.img.putalpha(ImageChops.subtract(p.img.getchannel('A'), m))
        # Laibung, Sprossen, Sims
        p.d.rectangle(P.to([(690, 516), (700, 880)]), fill=(46, 40, 38, 255)); p.d.rectangle(P.to([(1220, 516), (1230, 880)]), fill=(46, 40, 38, 255))
        p.d.arc(P.to([(690, 310), (1230, 730)]), 180, 360, fill=(46, 40, 38, 255), width=10 * SS)
        for xx in (870, 1050): p.rect(xx - 5, 330, xx + 5, 880, (20, 18, 20))
        for yy in (520, 700): p.rect(700, yy - 5, 1220, yy + 5, (20, 18, 20))
        p.rect(660, 880, 1260, 902, (40, 34, 32)); p.line([(660, 880), (1260, 880)], (150, 110, 70), 2)
        # Boden
        p.rect(-MX, 940, W + MX, H + MY, (17, 16, 18)); p.line([(-MX, 940), (W + MX, 940)], (60, 50, 44), 2)
        # Säulen und Rahmen
        for xx in (330, 1590): p.rect(xx - 28, 300, xx + 28, 940, (19, 18, 20))

    def room(p):
        # Lichtfleck auf dem Boden
        p.soft(lambda d, to: d.polygon(to([(720, 945), (1200, 945), (1420, 1100), (540, 1100)]), fill=255), 30, GLUT, 60)
        # Tisch mit Kerze und Brief
        p.rect(330, 800, 600, 818, (30, 27, 28)); p.rect(345, 818, 360, 945, (22, 20, 22)); p.rect(570, 818, 585, 945, (22, 20, 22))
        p.poly([(420, 800), (500, 798), (504, 792), (424, 794)], (176, 164, 142))
        p.rect(530, 760, 540, 800, (210, 200, 180)); p.rect(522, 798, 548, 802, GOLD)
        # Stuhl
        p.rect(250, 760, 262, 945, (20, 19, 21)); p.rect(250, 840, 330, 852, (20, 19, 21)); p.rect(318, 852, 330, 945, (20, 19, 21))
        emperor(p, 960, 930, 1.12)

    def curtain(p):
        p.poly([(1640, -MY), (W + MX, -MY), (W + MX, H + MY), (1700, H + MY), (1665, 700), (1690, 350)], (14, 13, 16))
        p.line([(1640, -MY), (1690, 350), (1665, 700), (1700, H + MY)], (120, 90, 60), 2)
        for xx in (1730, 1790, 1850): p.line([(xx, -MY), (xx + 15, 500), (xx - 5, H + MY)], (24, 22, 26), 6)
    return {
        'sky': sky([(0, (12, 13, 17)), (300, (33, 31, 34)), (560, (92, 62, 40)), (690, (130, 86, 46))], [(960, 650, 360, 160, GLUT, .8)]),
        'out': _p(outside),
        'fire': glowlayer([(cx, 680, 40, 30, (236, 130, 45), .7) for cx in (820, 960, 1100, 1190)]),
        'wall': _p(wall), 'room': _p(room),
        'candle': glowlayer([(535, 752, 70, 70, (255, 190, 110), .55), (535, 752, 14, 18, (255, 220, 150), .9)]),
        'curtain': _p(curtain),
    }


R3a = ridge_pts(700, 8, 11); R3b = ridge_pts(760, 9, 12)


def L3():  # Szene 3/6: Abmarsch 19. Oktober, milder Herbstabend
    def hills(p):
        ridge(p, *R3a, (70, 52, 46))
        city(p, 1500, 1880, 698, .55, 3, windows=False, C=(62, 42, 36), domes=[(1560, 90, 14), (1650, 120, 18), (1740, 80, 12), (1820, 100, 14)])
        smoke(p, 1650, 640, 20, 40, 300, -160, 9, col=(60, 46, 42), alpha=90)

    def road(p):
        ridge(p, *R3b, (46, 40, 42), rim=(140, 104, 70))

    def fg(p):
        F = [(-MX, 905), (200, 890), (420, 930), (700, 960), (1100, 975), (1500, 950), (1750, 915), (W + MX, 900), (W + MX, H + MY), (-MX, H + MY)]
        p.poly(F, VORN); p.line(F[:-2], (120, 100, 80), 3)
        tree(p, 120, 905, 520, SIL, KANTE, 1); tree(p, 1790, 910, 460, SIL, KANTE, 2)
        rng = np.random.default_rng(4)
        for i in range(70):
            x = rng.uniform(-MX, W + MX); y = np.interp(x, [q[0] for q in F[:-2]], [q[1] for q in F[:-2]]); h = rng.uniform(10, 34)
            p.line([(x, y + 4), (x + rng.uniform(-8, 8), y - h)], SIL, 2.2)

    def wagons(p):
        for x in (520, 1180):
            v = np.interp(x, *R3b) + 18; wagon(p, x, v, .55, SOLD, dirn=-1)
    return {
        'sky': sky([(0, (16, 16, 20)), (360, (40, 34, 34)), (600, (112, 74, 44)), (700, (150, 98, 52))], [(260, 690, 520, 170, GLUT, .7), (1660, 660, 260, 120, GLUT, .35)]),
        'hills': _p(hills), 'road': _p(road), 'fg': _p(fg), 'wagons': _p(wagons),
    }


R4a = ridge_pts(690, 10, 21); R4b = ridge_pts(810, 12, 22)


def L4():  # Szene 4/5: Schneesturm
    def far(p):
        ridge(p, *R4a, (58, 52, 54))
        for i, x in enumerate(np.linspace(-60, W + 60, 34)):
            pine(p, x + (i % 3) * 13, np.interp(x, *R4a) + 6, 60 + (i * 37) % 50, (44, 40, 44))

    def ground(p):
        ridge(p, *R4b, (70, 64, 66), rim=(150, 140, 130))

    def fg(p):
        F = [(-MX, 930), (240, 900), (520, 935), (900, 985), (1300, 965), (1640, 925), (W + MX, 940), (W + MX, H + MY), (-MX, H + MY)]
        p.poly(F, (36, 33, 36)); p.line(F[:-2], (170, 160, 150), 3)
        tree(p, 1760, 935, 560, SIL, (150, 140, 130), 7)
        # halb verschneites Rad
        p.d.ellipse(P.to([(300, 860), (400, 960)]), outline=SIL + (255,), width=7 * SS)
        for a in range(0, 360, 45):
            p.line([(350, 910), (350 + 46 * math.cos(math.radians(a)), 910 + 46 * math.sin(math.radians(a)))], SIL, 4)
        p.poly([(250, 905), (300, 896), (420, 912), (470, 930), (250, 940)], (36, 33, 36))
    return {
        'sky': sky([(0, (12, 13, 17)), (420, (30, 29, 33)), (620, (60, 50, 46)), (720, (84, 66, 54))], [(900, 650, 700, 160, (140, 110, 80), .45)]),
        'far': _p(far), 'ground': _p(ground), 'fg': _p(fg),
    }


ROUTE = [(260, 600), (520, 585), (780, 610), (1000, 590), (1240, 575), (1460, 595), (1650, 585)]


def route_at(u):  # u: 0..1 -> Punkt und Richtung entlang der Route
    xs_ = np.array([q[0] for q in ROUTE], float); ys_ = np.array([q[1] for q in ROUTE], float)
    x = xs_[0] + u * (xs_[-1] - xs_[0])
    return x, float(np.interp(x, xs_, ys_))


def L7():  # Szene 7: Karte (Minard-Prinzip)
    def mapbase(p):
        rng = np.random.default_rng(31)
        for k in range(9):
            yy = 330 + k * 70; pts = [(x, yy + 18 * math.sin(x / 210 + k) + rng.normal(0, 2)) for x in range(-MX, W + MX, 40)]
            p.line(pts, (44, 38, 38), 2)
        # Flüsse
        for pts in ([(300, 300), (280, 470), (250, 600), (275, 760), (240, 900)],
                    [(680, 320), (700, 520), (690, 700), (720, 900)],
                    [(1000, 380), (1060, 560), (1010, 760), (1060, 920)]):
            p.line(pts, (58, 64, 74), 4)

    def labels(p):
        for x, name in ((250, 'NIEMEN'), (1000, 'SMOLENSK'), (1650, 'MOSCOW')):
            y = route_at((x - 260) / 1390)[1] if x > 255 else 600
            p.ell(x, y, 9, 9, CREME)
        return
    return {'sky': sky([(0, (14, 14, 18)), (540, (30, 28, 30)), (1080, (40, 34, 32))], [(960, 600, 900, 330, (70, 52, 40), .5)]),
            'map': _p(mapbase), 'dots': _p(labels)}


def L8():  # Szene 8: Beresina bei Nacht
    def far(p):
        F = [(x, 640 + 10 * math.sin(x / 140)) for x in range(-MX, W + MX + 1, 20)]
        p.poly(F + [(W + MX, 712), (-MX, 712)], (30, 28, 32))
        rng = np.random.default_rng(41)
        for x in np.arange(-MX, W + MX, 26):
            pine(p, x + rng.uniform(-8, 8), 652 + 10 * math.sin(x / 140), rng.uniform(60, 130), (22, 21, 25))

    def river(p):
        p.rect(-MX, 700, W + MX, 870, (24, 26, 32))
        p.soft(lambda d, to: d.rectangle(to([(330, 705), (530, 865)]), fill=255), 40, MOND, 40)

    def bridges(p):
        for xn, xf in ((560, 760), (1180, 1080)):
            for k in range(14):
                u = k / 13; y = 880 - u * 185; x = xn + (xf - xn) * u; w = 120 * (1 - u) + 28 * u
                p.line([(x - w / 2, y), (x - w / 2, y + 40 * (1 - u * .7))], (20, 19, 22), 4 * (1 - u * .6))
                p.line([(x + w / 2, y), (x + w / 2, y + 40 * (1 - u * .7))], (20, 19, 22), 4 * (1 - u * .6))
            p.poly([(xn - 60, 880), (xn + 60, 880), (xf + 14, 695), (xf - 14, 695)], (34, 30, 30))
            p.line([(xn - 60, 880), (xf - 14, 695)], (150, 120, 84), 2); p.line([(xn + 60, 880), (xf + 14, 695)], (90, 72, 56), 2)

    def near(p):
        F = [(-MX, 860), (300, 880), (700, 905), (1100, 895), (1500, 870), (W + MX, 880), (W + MX, H + MY), (-MX, H + MY)]
        p.poly(F, VORN); p.line(F[:-2], (170, 160, 150), 3)
        tree(p, 1820, 900, 600, SIL, (150, 140, 130), 11)
    return {
        'sky': sky(SKY, [(1300, 660, 600, 150, GLUT, .55), (300, 240, 190, 190, (150, 150, 148), .35)]),
        'moon': _moon(300, 240), 'far': _p(far), 'river': _p(river), 'bridges': _p(bridges), 'near': _p(near),
        'fire': glowlayer([(cx, 650, 46, 30, (236, 130, 45), .75) for cx in (1180, 1360, 1520, 1700)] + [(cx, 655, 12, 9, (255, 200, 110), .9) for cx in (1180, 1360, 1520, 1700)]),
    }


LAYERS = {}


def layers(n):
    if n not in LAYERS:
        fn = {1: L1, 2: L2, 3: L3, 4: L4, 7: L7, 8: L8}[n]
        f = os.path.join(LAYDIR, f's{n}_keys.json')
        if os.path.exists(f):
            LAYERS[n] = {k: Image.open(os.path.join(LAYDIR, f's{n}_{k}.png')).convert('RGBA') for k in json.load(open(f))}
        else:
            d = fn()
            for k, v in d.items(): v.save(os.path.join(LAYDIR, f's{n}_{k}.png'))
            json.dump(list(d.keys()), open(f, 'w')); LAYERS[n] = d
    return LAYERS[n]


# ---- Zeitplan aus den Satzzeiten ----
S = [satz(i) for i in range(10)]
CUT = [0, S[1][0] - .25, S[2][0] - .25, S[3][0] - .2, S[4][0] - .3, S[5][0] - .2, S[6][0] - .25, S[8][0] - .35, DUR]
# Übergänge am Anfang der Szene: (typ, dauer)
TRANS = {2: ('wipe', .5), 3: ('iris', .7), 4: ('wipe', .5), 5: (None, 0), 6: ('whip', .5), 7: ('wipe', .6), 8: ('wipe', .55)}


def cam_for(n, lt, D):
    e = ease3(lt / D)
    c = {1: (1.0, 1.06, (-40, 0), (35, -12)), 2: (1.0, 1.05, (-50, 0), (40, -6)), 3: (1.02, 1.06, (50, 0), (-50, -6)),
         4: (1.0, 1.05, (30, 0), (-30, 4)), 5: (1.05, 1.08, (-30, 4), (-36, 4)), 6: (1.04, 1.0, (-30, -4), (30, 0)),
         7: (1.0, 1.04, (-60, 0), (60, -4)), 8: (1.0, 1.06, (-30, -8), (40, 8))}[n]
    z = c[0] + (c[1] - c[0]) * e
    px = c[2][0] + (c[3][0] - c[2][0]) * e; py = c[2][1] + (c[3][1] - c[2][1]) * e
    if n in (4, 5):  # leichtes Wackeln im Sturm
        px += 3 * math.sin(lt * 1.7) + 2 * math.sin(lt * 3.1); py += 2 * math.sin(lt * 2.3)
    return Cam(z, px, py)


SNOW = [Particles(520, 1, 1.1, 70, -30, 8, 120), Particles(150, 2, 2.4, 110, -50, 14, 160), Particles(26, 3, 6.5, 170, -80, 20, 100, blur=4)]
STORM = [Particles(900, 4, 1.1, 260, -320, 10, 130), Particles(260, 5, 2.4, 380, -460, 16, 170), Particles(40, 6, 7, 520, -640, 20, 110, blur=4)]
ASH = [Particles(220, 7, 1.3, 30, 20, 20, 110, col=(150, 132, 120)), Particles(50, 8, 2.6, 45, 30, 26, 120, col=(170, 150, 130), blur=1)]
DUST = [Particles(90, 9, 1.4, 12, -10, 22, 90, col=(240, 190, 120), rise=True, blur=1)]


def scene(n, t):
    """Bild der Szene n zur globalen Zeit t (ohne Untertitel)."""
    a, b = CUT[n - 1], CUT[n]; lt = t - a; D = b - a
    cam = cam_for(n, lt, D)
    if n == 1:
        Ls = layers(1)
        fr = Ls['sky'].transform((W, H), Image.AFFINE, (1 / cam.at(.1)[0], 0, cam.at(.1)[1] - W / 2 / cam.at(.1)[0], 0, 1 / cam.at(.1)[0], cam.at(.1)[2] - H / 2 / cam.at(.1)[0]), Image.BILINEAR)
        place(fr, Ls['moon'], cam, .1); place(fr, Ls['smoke'], Cam(cam.z, cam.px + lt * 6, cam.py), .2)
        place(fr, Ls['city'], cam, .35)
        place(fr, Ls['fire'], cam, .35, .65 + .35 * (.5 + .5 * math.sin(t * 7.3) * math.sin(t * 3.1)))
        embers(fr, t, [(1040, 690, 30), (1240, 690, 30), (1330, 690, 30), (1500, 690, 30)], 60, 1, cam, .35)
        place(fr, Ls['r1'], cam, .45); place(fr, Ls['r2'], cam, .55)
        draw_soldiers(fr, column(cam, .55, *R2, t, 60, 1200, 34, 16, 1, .55, .8, 18))
        place(fr, Ls['fg'], cam, 1.0)
        for P_ in ASH: P_.draw(fr, t)
        headline(fr, t, wort('1812', 0)['start'] - .2, CUT[1] - .3, '1812')
    elif n == 2:
        Ls = layers(2)
        fr = Image.new('RGBA', (W, H)); place(fr, Ls['sky'], cam, .2)
        place(fr, Ls['out'], Cam(cam.z, cam.px + lt * 4, cam.py), .3)
        place(fr, Ls['fire'], cam, .3, .6 + .4 * (.5 + .5 * math.sin(t * 6.1) * math.sin(t * 2.3)))
        embers(fr, t, [(820, 680, 40), (960, 680, 40), (1100, 680, 40)], 40, 2, cam, .3)
        for P_ in ASH: P_.draw(fr, t, .7)
        place(fr, Ls['wall'], cam, 1.0); place(fr, Ls['room'], cam, 1.0)
        place(fr, Ls['candle'], cam, 1.0, .7 + .3 * math.sin(t * 11) * math.sin(t * 4.7))
        place(fr, Ls['curtain'], cam, 1.3)
        headline(fr, t, wort('five', 1)['start'] - .15, CUT[2] - .3, '5 WEEKS')
    elif n in (3, 6):
        Ls = layers(3)
        fr = Image.new('RGBA', (W, H)); place(fr, Ls['sky'], cam, .15)
        place(fr, Ls['hills'], cam, .35)
        place(fr, Ls['road'], cam, .6)
        if n == 3:
            place(fr, Ls['wagons'], Cam(cam.z, cam.px + lt * 22 / .6, cam.py), .6)
            draw_soldiers(fr, column(cam, .6, *R3b, t, -60, 1900, 30, 22, -1, .6, .85, 33))
        else:
            place(fr, Ls['wagons'], cam, .6)
            draw_soldiers(fr, column(cam, .6, *R3b, t, -60, 1900, 30, 14, -1, .6, .85, 33, lean=.3, keep=.16))
        for P_ in DUST: P_.draw(fr, t, 1.0, flick=True)
        place(fr, Ls['fg'], cam, 1.25)
        if n == 3: headline(fr, t, wort('October', 2)['start'] - .15, CUT[3] - .3, '19 OCTOBER 1812', size=96, sp=8)
    elif n in (4, 5):
        Ls = layers(4)
        fr = Image.new('RGBA', (W, H)); place(fr, Ls['sky'], cam, .15)
        if n == 4: ts = t; sm = 1.0
        else:
            # Schnee friert ein: Zeit läuft aus
            t0 = CUT[4]; k = 1.1
            ts = t0 + (k * (1 - math.exp(-(t - t0) / k * 1.4)) / 1.4 if t > t0 else 0); sm = max(0, 1 - (t - t0) / .9)
        place(fr, Ls['far'], cam, .3)
        STORM[0].draw(fr, ts, .8, streak=sm + .05)
        place(fr, Ls['ground'], cam, .6)
        draw_soldiers(fr, column(cam, .7, *R4b, ts, -60, 1900, 62, 11, -1, .95, 1.25, 44, lean=.35, keep=.8, yoff=16, ph_rate=3.6))
        for P_ in STORM[1:]: P_.draw(fr, ts, 1.0, streak=sm + .05)
        place(fr, Ls['fg'], cam, 1.25)
        if n == 5:
            fr = frost(fr, ease((t - CUT[4]) / 1.0))
            headline(fr, t, wort('hard', 4)['start'] - .1, CUT[5] + .05, 'THE HARD FROST ONLY CAME IN', size=34, cy=110, font=SANS, sp=4)
            headline(fr, t, wort('November', 4)['start'] - .1, CUT[5] + .05, 'NOVEMBER', size=120, cy=200)
    elif n == 7:
        fr = scene7(t, lt, cam)
    elif n == 8:
        Ls = layers(8)
        fr = Image.new('RGBA', (W, H)); place(fr, Ls['sky'], cam, .1); place(fr, Ls['moon'], cam, .1)
        place(fr, Ls['far'], cam, .35)
        place(fr, Ls['fire'], cam, .35, .6 + .4 * (.5 + .5 * math.sin(t * 6.7) * math.sin(t * 2.9)))
        embers(fr, t, [(1180, 650, 20), (1360, 650, 20), (1520, 650, 20), (1700, 650, 20)], 50, 3, cam, .35)
        place(fr, Ls['river'], cam, .55)
        floes(fr, t, cam)
        place(fr, Ls['bridges'], cam, .7)
        bridge_soldiers(fr, t, cam)
        place(fr, Ls['near'], cam, 1.0)
        draw_soldiers(fr, column(cam, 1.0, np.array([-MX, 300, 700, 1100, 1500, W + MX]), np.array([860, 880, 905, 895, 870, 880.]), t, 640, 2000, 58, 20, -1, 1.15, 1.25, 81, lean=.5, yoff=6, ph_rate=3.8))
        for P_ in SNOW: P_.draw(fr, t)
        bz = wort('Berezina', 9)
        headline(fr, t, bz['start'] - .1, DUR + 1, 'THE BEREZINA', size=96, cy=150, sp=10)
        headline(fr, t, bz['start'] + .25, DUR + 1, '26–29 NOVEMBER 1812', size=34, cy=240, font=SANS, sp=4, col=OCKER)
    return fr


def frost(fr, k):
    if k <= 0: return fr
    a = np.asarray(fr.convert('RGB')).astype(np.float32)
    g = a.mean(2, keepdims=True)
    a = (a * (1 - .5 * k) + g * .5 * k) * (1 - .18 * k)
    v = np.clip((((xx_ - 960) / 1000) ** 2 + ((yy_ - 540) / 620) ** 2), 0, 1.4)[..., None]
    edge = np.clip((v - .55) * 1.2, 0, 1) * k
    a = a * (1 - .12 * edge) + np.array(SCHNEE) * .12 * edge
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')


def floes(fr, t, cam):
    r = np.random.default_rng(51)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for i in range(40):
        y = r.uniform(712, 860); x = (r.uniform(-200, W + 200) + t * (12 + (y - 700) * .15)) % (W + 400) - 200
        w = r.uniform(30, 90) * (.5 + (y - 700) / 300); h = w * .18
        (sx, sy), z = cam.scr(.55, x, y)
        d.polygon([(sx - w * z / 2, sy), (sx - w * z / 3, sy - h * z), (sx + w * z / 2, sy - h * z * .7), (sx + w * z / 2.4, sy + h * z * .3)], fill=int(r.uniform(90, 160)))
    lay = Image.new('RGBA', (W, H), (150, 148, 144, 0)); lay.putalpha(m); fr.alpha_composite(lay)


def bridge_soldiers(fr, t, cam):
    items = []
    for bi, (xn, xf) in enumerate(((560, 760), (1180, 1080))):
        for k in range(12):
            u = ((k / 12) + t * .025 + bi * .04) % 1.0
            if u < .04: continue
            x = xn + (xf - xn) * u; y = 870 - u * 180
            (sx, sy), z = cam.scr(.7, x, y)
            items.append((sx, sy, (.75 * (1 - u) + .22 * u) * z, t * 4 + k, -1 if xf < xn else 1, .4, {}))
    draw_soldiers(fr, sorted(items, key=lambda q: q[1]))


def scene7(t, lt, cam):
    Ls = layers(7)
    fr = Image.new('RGBA', (W, H)); place(fr, Ls['sky'], cam, .2); place(fr, Ls['map'], cam, .6)
    a0 = S[6][0]; mo = wort('Moscow', 6); a1 = mo['end']
    prog = ease3((t - a0 - .2) / (a1 - a0 - .2))
    # Band: Breite proportional zur Stärke (400.000 -> 100.000)
    m = Image.new('L', (W * 2, H * 2), 0); d = ImageDraw.Draw(m)
    N = 120; pts_top, pts_bot = [], []
    for i in range(N + 1):
        u = prog * i / N; x, y = route_at(u)
        wdt = 150 - 112 * u
        (sx, sy), z = cam.scr(1.0, x, y)
        pts_top.append((sx * 2, (sy - wdt * z / 2) * 2)); pts_bot.append((sx * 2, (sy + wdt * z / 2) * 2))
    if prog > 0.002: d.polygon(pts_top + pts_bot[::-1], fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    xs_lin = np.linspace(0, 1, W)[None, :]
    colarr = np.array(GOLD)[None, None, :] * (1 - xs_lin[..., None]) + np.array(OCKER)[None, None, :] * xs_lin[..., None]
    band = Image.fromarray(np.repeat(colarr, H, 0).astype(np.uint8)).convert('RGBA'); band.putalpha(m.point(lambda v: v * 235 // 255))
    fr.alpha_composite(band)
    place(fr, Ls['dots'], cam, 1.0)
    # Ortsnamen (unter der Route, nie unter den Untertiteln)
    for x, name, tt in ((250, 'NIEMEN', a0 - .1), (1000, 'SMOLENSK', a0 + (a1 - a0) * .55), (1650, 'MOSCOW', mo['start'] - .1)):
        y = 600 if x < 255 else route_at((x - 260) / 1390)[1]
        (sx, sy), z = cam.scr(1.0, x, y)
        al = fade(t, tt, CUT[7] + 1, .4, .1)
        put(fr, sprite(((name, CREME),), SANS, 26, 4), sy + 105 * z if x != 1650 else sy - 70 * z, al, cx=sx)
    # Zähler oben mittig
    # Nur belegte Werte zeigen (Minard): >400.000 beim Einmarsch, ca. 100.000 in Moskau
    al = fade(t, a0 - .1, CUT[7] - .2, .4, .4); k2 = ease((prog - .93) / .07)
    put(fr, sprite((('400,000+', CREME),), SERIF, 120, 10), 170, al * (1 - k2), dy=-k2 * 14)
    put(fr, sprite((('≈ 100,000', CREME),), SERIF, 120, 10), 170, al * k2, dy=(1 - k2) * 14)
    put(fr, sprite((('SOLDIERS (ESTIMATE)', OCKER),), SANS, 30, 4), 262, al)
    # Ursachen bei den gesprochenen Wörtern
    for i, (tok, x) in enumerate((('Hunger', 560), ('disease', 960), ('desertion', 1360))):
        w = wort(tok, 7); al = fade(t, w['start'] - .05, CUT[7] + 1, .35, .1)
        put(fr, sprite((('◆ ', OCKER), (tok.upper(), CREME)), SANS, 40, 4), 790, al, cx=x, dy=(1 - al) * 14)
    for P_ in SNOW[:2]: P_.draw(fr, t, .45)
    return fr


yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .55 * np.clip((((xx_ - 960) / 1250) ** 2 + ((yy_ - 540) / 760) ** 2), 0, 1))[..., None]
GRAIN = [np.random.default_rng(100 + i).normal(0, 2.2, (H, W, 1)).astype(np.float32) for i in range(6)]


def which(t):
    for i in range(8):
        if CUT[i] <= t < CUT[i + 1]: return i + 1
    return 8


def frame(fi):
    t = fi / FPS; n = which(t)
    fr = scene(n, t)
    tr = TRANS.get(n)
    if tr and tr[0] and t - CUT[n - 1] < tr[1]:
        k = ease3((t - CUT[n - 1]) / tr[1])
        old = scene(n - 1, t)
        fr = transition(old, fr, k, tr[0])
    a = np.asarray(fr.convert('RGB')).astype(np.float32)
    a = a * VIG + GRAIN[fi % 6]
    g = min(1, t / .8, (DUR - t) / 1.2)          # Auf- und Abblende
    a *= max(0, g)
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
    subtitles(img, t)
    return img.convert('RGB')


def transition(old, new, k, kind):
    if kind == 'iris':
        r = k * 1200
        m = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(m).ellipse([(960 - r) / 4, (540 - r) / 4, (960 + r) / 4, (540 + r) / 4], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
        dark = Image.blend(old, Image.new('RGBA', (W, H), (0, 0, 0, 255)), min(1, k * 1.6))
        return Image.composite(new, dark, m)
    if kind == 'wipe':
        x = -300 + k * (W + 600)
        g = np.clip((x - np.arange(W) - 0.3 * (np.arange(H)[:, None] - 540)) / 260 + .5, 0, 1)
        m = Image.fromarray((g * 255).astype(np.uint8))
        return Image.composite(new, old, m)
    if kind == 'whip':
        z = 1.12; bl = int(22 * math.sin(math.pi * k)) + 1
        def sh(img, dx):
            return img.transform((W, H), Image.AFFINE, (1 / z, 0, (W - W / z) / 2 + dx, 0, 1 / z, (H - H / z) / 2), Image.BILINEAR)
        o = sh(old, k * 90); nw = sh(new, -(1 - k) * 90)
        out = Image.blend(o, nw, k)
        a = np.asarray(out).astype(np.float32)
        kern = np.ones(bl) / bl
        a = np.apply_along_axis(lambda r: np.convolve(r, kern, 'same'), 1, a[::2, ::2]) if bl > 2 else a[::2, ::2]
        return Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return new


def render_range(args):
    f0, f1, path = args
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait()
    return path


if __name__ == '__main__':
    import multiprocessing as mp
    for n in (1, 2, 3, 4, 7, 8): layers(n)
    if '--still' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--still') + 1].split(',')]
        os.makedirs(os.path.join(HERE, 'check'), exist_ok=True)
        for t in ts: frame(int(t * FPS)).save(os.path.join(HERE, 'check', f'still_{t:05.2f}.png'))
        print('Standbilder', ts); sys.exit()
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 8
    seg = os.path.join(HERE, 'frames'); os.makedirs(seg, exist_ok=True)
    step = math.ceil(NFR / (jobs * 3))
    parts = [(i, min(NFR, i + step), os.path.join(seg, f'teil_{i:05d}.mp4')) for i in range(0, NFR, step)]
    with mp.Pool(jobs) as pool:
        for k, r in enumerate(pool.imap(render_range, parts)): print('fertig', k + 1, '/', len(parts), flush=True)
    with open(os.path.join(seg, 'liste.txt'), 'w') as f:
        for _, _, pth in parts: f.write(f"file '{pth}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(seg, 'liste.txt'), '-c', 'copy', os.path.join(HERE, 'bild.mp4')], check=True)
    print('Bildspur fertig', NFR, 'Frames')
