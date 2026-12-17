"""Baukasten Bild für Langvideos @SchwarzeEpochen (Stil und Farben nach STIL.md, verbindlich).

Enthält: Malwerkzeug für statische Ebenen (supersampled, gecacht), Kamera mit Parallax, Figuren mit Posen,
dynische Formen (2x geglättet), Partikel, Text-Bauteile (Überschrift, Kapitelkarte, Quellen-Etikett, Zähler,
Icon-Reihe, Stempel, Untertitel), Übergänge, Nachbearbeitung und paralleles Rendern.
Ein Video-Skript importiert das Modul, ruft init(ordner) auf und definiert SZENEN."""
import json, math, os, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FONTS = os.path.join(ROOT, 'stil', 'fonts')
SANS = os.path.join(FONTS, 'DejaVuSans-Bold.ttf')
SERIF = os.path.join(FONTS, 'DejaVuSerif-Bold.ttf')
W, H, FPS = 1920, 1080, 30
MX, MY = 120, 70                    # Rand für Kamerafahrten
CW, CH = W + 2 * MX, H + 2 * MY
SS = 2

# ---- Marke (STIL.md, verbindlich) ----
SKY = [(0, (12, 13, 17)), (420, (33, 31, 34)), (640, (92, 62, 40)), (720, (120, 80, 44))]
GLUT, KANTE, FENSTER = (226, 142, 60), (240, 168, 88), (236, 160, 70)
SIL, VORN = (11, 11, 13), (27, 26, 29)
GEL1, GEL2 = (46, 42, 45), (64, 50, 46)
CREME, OCKER, GOLD, ROT, MOND = (230, 220, 198), (217, 164, 65), (176, 140, 82), (128, 46, 38), (198, 194, 184)
WASSER, WASSER_HELL = (34, 40, 50), (70, 82, 96)

# ---- Zeiten aus der Stimme ----
WORDS, SAETZE, DUR, KAPSTART = [], [], 0., []
HERE = None


def init(ordner):
    global WORDS, SAETZE, DUR, HERE, KAPSTART, CHUNKS
    HERE = os.path.abspath(ordner)
    d = json.load(open(os.path.join(HERE, 'audio', 'woerter.json')))
    WORDS, SAETZE, DUR, KAPSTART = d['woerter'], d['saetze'], d['dauer'], d.get('kapitelStart', [])
    CHUNKS = chunks()
    os.makedirs(os.path.join(HERE, 'ebenen'), exist_ok=True)


def satz(i): return SAETZE[i]['start'], SAETZE[i]['end']


def wort(token, satz_i, nth=0):
    """Zeit eines Wortes im Satz satz_i (Vergleich ohne Satzzeichen, klein)."""
    g = [w for w in WORDS if w['satz'] == satz_i and w['word'].strip('.,:;?!"\'').lower() == token.lower()]
    if not g: raise KeyError(f'{token!r} nicht in Satz {satz_i}: {SAETZE[satz_i]["text"]}')
    return g[nth]['start']


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def ease3(x):
    x = min(1, max(0, x)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def fade(t, a, b, fi=.45, fo=.45):
    if t < a or t > b: return 0.
    return min(ease((t - a) / fi) if fi else 1, ease((b - t) / fo) if fo else 1)


def mix(c1, c2, k): return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


# ===================== Statische Ebenen =====================
class P:
    def __init__(s):
        s.img = Image.new('RGBA', (CW * SS, CH * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.img)

    @staticmethod
    def to(pts): return [((u + MX) * SS, (v + MY) * SS) for u, v in pts]

    def poly(s, pts, col, a=255): s.d.polygon(s.to(pts), fill=col + (a,))

    def rect(s, x0, y0, x1, y1, col, a=255): s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, a)

    def ell(s, cx, cy, rx, ry, col, a=255):
        s.d.ellipse([(cx - rx + MX) * SS, (cy - ry + MY) * SS, (cx + rx + MX) * SS, (cy + ry + MY) * SS], fill=col + (a,))

    def line(s, pts, col, w, a=255): s.d.line(s.to(pts), fill=col + (a,), width=max(1, int(w * SS)), joint='curve')

    def soft(s, fn, blur, col, alpha=255):
        m = Image.new('L', s.img.size, 0); fn(ImageDraw.Draw(m), s.to)
        if blur: m = m.resize((CW // 2, CH // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / 2)).resize(s.img.size, Image.BILINEAR)
        if alpha < 255: m = m.point(lambda v: v * alpha // 255)
        lay = Image.new('RGBA', s.img.size, col + (0,)); lay.putalpha(m); s.img.alpha_composite(lay)

    def glow(s, cx, cy, rx, ry, col, alpha=255, blur=40):
        s.soft(lambda d, to: d.ellipse(to([(cx - rx, cy - ry), (cx + rx, cy + ry)]), fill=255), blur, col, alpha)

    def done(s): return s.img.convert('RGBa').resize((CW, CH), Image.LANCZOS).convert('RGBA')


def _p(fn):
    p = P(); fn(p); return p.done()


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
    a = np.zeros((CH, CW), np.float32); col = np.zeros((CH, CW, 3), np.float32)
    for cx, cy, rx, ry, c, k in spots:
        g = np.exp(-(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)) * k
        col += g[..., None] * np.array(c); a += g
    rgb = col / np.maximum(a, 1e-6)[..., None]
    return Image.fromarray(np.dstack([rgb, np.clip(a, 0, 1) * 255]).clip(0, 255).astype(np.uint8), 'RGBA')


def stars(n, seed, ymax=520):
    r = np.random.default_rng(seed)
    def f(p):
        for _ in range(n):
            x, y = r.uniform(-MX, W + MX), r.uniform(-MY, ymax) ** 1.0; rr = r.uniform(.6, 1.6)
            p.ell(x, y, rr, rr, MOND, int(r.uniform(60, 200) * (1 - y / ymax * .7)))
    return _p(f)


def ridge_pts(base, amp, seed, n=13, x0=-MX, x1=W + MX):
    r = np.random.default_rng(seed); xk = np.linspace(x0, x1, n); yk = base + r.normal(0, amp, n)
    X = np.linspace(x0, x1, 260); Y = np.interp(X, xk, yk)
    k = np.ones(15) / 15; Y = np.convolve(np.pad(Y, 7, 'edge'), k, 'valid')
    return X, Y


def ridge(p, X, Y, col, rim=None, rimw=2):
    p.poly(list(zip(X, Y)) + [(W + MX, H + MY), (-MX, H + MY)], col)
    if rim: p.line(list(zip(X, Y)), rim, rimw)


def palm(p, x, base, h, col, seed=0, lean=0.):
    r = np.random.default_rng(seed)
    pts = [(x + lean * h * (k / 10) ** 2, base - h * k / 10) for k in range(11)]
    for i in range(10): p.line([pts[i], pts[i + 1]], col, h * (.035 - .015 * i / 10))
    tx, ty = pts[-1]
    for a in np.linspace(0, 2 * math.pi, 9, endpoint=False) + r.uniform(0, .5):
        L = h * r.uniform(.32, .45); dx, dy = math.cos(a), math.sin(a) * .5 - .25
        q = [(tx + dx * L * u, ty + dy * L * u + (u ** 2) * L * .45) for u in np.linspace(0, 1, 8)]
        p.line(q, col, h * .028)
        for u in np.linspace(.25, .95, 6):
            bx, by = tx + dx * L * u, ty + dy * L * u + (u ** 2) * L * .45
            p.line([(bx, by), (bx + dy * 14 * (1 - u), by + 10 + 6 * u)], col, 2)


# ===================== Kamera =====================
class Cam:
    def __init__(s, z, px, py): s.z, s.px, s.py = z, px, py

    def at(s, d):
        z = 1 + (s.z - 1) * d
        return z, CW / 2 + s.px * d, CH / 2 + s.py * d

    def scr(s, d, u, v):
        z, cx, cy = s.at(d)
        return ((u + MX - cx) * z + W / 2, (v + MY - cy) * z + H / 2), z


def kamera(lt, D, z0, z1, p0=(0, 0), p1=(0, 0), kurve=ease3):
    e = kurve(lt / D) if D > 0 else 1
    return Cam(z0 + (z1 - z0) * e, p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e)


def place(frame, lay, cam, d, alpha=1.0, dx=0., dy=0.):
    if alpha <= 0: return
    z, cx, cy = cam.at(d); cx -= dx; cy -= dy
    t = lay.transform((W, H), Image.AFFINE, (1 / z, 0, cx - W / 2 / z, 0, 1 / z, cy - H / 2 / z), Image.BILINEAR)
    if alpha < 1: t.putalpha(t.getchannel('A').point(lambda v: int(v * alpha)))
    frame.alpha_composite(t)


def grund(lay, cam, d):
    z, cx, cy = cam.at(d)
    return lay.transform((W, H), Image.AFFINE, (1 / z, 0, cx - W / 2 / z, 0, 1 / z, cy - H / 2 / z), Image.BILINEAR)


# ===================== Dynamische Formen (Bildschirmraum, 2x geglättet) =====================
class Dyn:
    """Formen sammeln, dann gemeinsam glatt zeichnen. Farben je Form; Alpha 0..255."""
    def __init__(s): s.items = []

    def poly(s, pts, col, a=255): s.items.append(('p', [tuple(q) for q in pts], col, a))

    def line(s, pts, col, w, a=255): s.items.append(('l', [tuple(q) for q in pts], col, a, w))

    def circ(s, c, r, col, a=255): s.items.append(('c', c, col, a, r))

    def draw(s, frame, blur=0):
        if not s.items: return
        xs_, ys_ = [], []
        for it in s.items:
            if it[0] == 'c': xs_ += [it[1][0] - it[4], it[1][0] + it[4]]; ys_ += [it[1][1] - it[4], it[1][1] + it[4]]
            else:
                pad = it[4] if it[0] == 'l' else 0
                xs_ += [q[0] - pad for q in it[1]] + [q[0] + pad for q in it[1]]; ys_ += [q[1] - pad for q in it[1]] + [q[1] + pad for q in it[1]]
        x0, y0 = max(0, int(min(xs_)) - 4), max(0, int(min(ys_)) - 4); x1, y1 = min(W, int(max(xs_)) + 5), min(H, int(max(ys_)) + 5)
        if x1 <= x0 or y1 <= y0: return
        img = Image.new('RGBA', ((x1 - x0) * 2, (y1 - y0) * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        T = lambda q: ((q[0] - x0) * 2, (q[1] - y0) * 2)
        for it in s.items:
            if it[0] == 'p': d.polygon([T(q) for q in it[1]], fill=it[2] + (it[3],))
            elif it[0] == 'l':
                pts = [T(q) for q in it[1]]; w = max(1, int(it[4] * 2))
                d.line(pts, fill=it[2] + (it[3],), width=w, joint='curve')
                for q in (pts[0], pts[-1]): d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=it[2] + (it[3],))
            else:
                c = T(it[1]); r = it[4] * 2; d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=it[2] + (it[3],))
        img = img.resize((x1 - x0, y1 - y0), Image.LANCZOS)
        if blur: img = img.filter(ImageFilter.GaussianBlur(blur))
        frame.alpha_composite(img, (x0, y0))


# ===================== Figuren =====================
def _pt(x, y, s, dirn, u, v): return (x + dirn * u * s, y + v * s)


def figur(dy, x, y, s, pose='steh', ph=0., dirn=1, col=SIL, hand=None, kilt=True, a=255, rim=None, kopf='rund'):
    """Menschliche Silhouette, Füße bei (x,y), ca. 100*s px hoch. Posen: steh, geh, zieh, hau, schreib, trag, zeig.
    hand: Zielpunkt (Bildschirm) der Hände beim Ziehen. kopf: rund | nemes (Königskopftuch) | kahl."""
    lean = {'steh': 0, 'geh': .06, 'zieh': .5, 'hau': .14, 'schreib': .05, 'trag': .02, 'zeig': .02}.get(pose, 0)
    bob = abs(math.sin(ph)) * 1.5 if pose in ('geh', 'zieh', 'trag') else 0
    hip = (0, -46 + (6 if pose == 'zieh' else 0) - bob)
    if pose == 'schreib': hip = (0, -18)
    sh = (hip[0] + 32 * math.sin(lean), hip[1] - 32 * math.cos(lean))
    F = lambda u, v: _pt(x, y, s, dirn, u, v)
    # Beine
    if pose == 'schreib':
        legs = [[hip, (14, -6), (-6, -2)], [hip, (16, -10), (2, -4)]]
    else:
        amp = {'geh': .42, 'zieh': .55, 'trag': .38}.get(pose, 0)
        legs = []
        for k in (0, 1):
            ang = amp * math.sin(ph + k * math.pi) + (.25 if pose == 'zieh' else 0) * (1 if k == 0 else -.6)
            kn = (hip[0] + 24 * math.sin(ang), hip[1] + 24 * math.cos(ang))
            bend = max(0, -math.sin(ph + k * math.pi)) * .5 if amp else 0
            ft = (kn[0] + 23 * math.sin(ang - bend), kn[1] + 23 * math.cos(ang - bend))
            legs.append([hip, kn, ft])
        if pose == 'steh': legs = [[hip, (-4, -23), (-6, 0)], [hip, (4, -23), (6, 0)]]
    for L in legs: dy.line([F(*q) for q in L], col, 7.5 * s, a)
    dy.line([F(*hip), F(*sh)], col, 15 * s, a)                      # Rumpf
    dy.circ(F(sh[0] * 1.02, sh[1] + 3), 8.5 * s, col, a)
    if kilt and pose != 'schreib':
        dy.poly([F(hip[0] - 8, hip[1] - 4), F(hip[0] + 8, hip[1] - 4), F(hip[0] + 13, hip[1] + 15), F(hip[0] - 11, hip[1] + 15)], col, a)
    hc = (sh[0] + 6 * math.sin(lean), sh[1] - 12)
    dy.circ(F(*hc), 8.6 * s, col, a)
    if pose == 'trag':   # Korb/Last auf dem Kopf
        dy.poly([F(hc[0] - 15, hc[1] - 8), F(hc[0] + 15, hc[1] - 8), F(hc[0] + 12, hc[1] - 24), F(hc[0] - 12, hc[1] - 24)], col, a)
    if kopf == 'nemes':   # Königskopftuch: Flügel bis auf die Schultern, Zopf hinten
        dy.poly([F(hc[0] - 9, hc[1] - 6), F(hc[0] + 8, hc[1] - 8), F(hc[0] + 13, hc[1] + 14), F(hc[0] + 6, hc[1] + 16),
                 F(hc[0] - 2, hc[1] + 6), F(hc[0] - 12, hc[1] + 18), F(hc[0] - 15, hc[1] + 14)], col, a)
    # Arme
    sp = F(sh[0], sh[1] + 2)
    if pose == 'zieh' and hand:
        for o in (0, 3): dy.line([sp, (hand[0] - dirn * o * s, hand[1] + o * s * .3)], col, 6 * s, a)
    else:
        arms = {'steh': [(-.15, .1), (.15, .1)], 'geh': [(.5 * math.sin(ph), .1), (-.5 * math.sin(ph), .1)],
                'trag': [(-2.6, .6), (2.7, -.6)], 'schreib': [(.9, 1.3), (1.1, 1.0)], 'zeig': [(-.1, .1), (1.9, 0)]}.get(pose)
        if pose == 'hau':
            cyc = (ph / (2 * math.pi)) % 1; up = ease(cyc / .7) if cyc < .7 else 1 - ease((cyc - .7) / .12) if cyc < .82 else 0
            arms = [(.3 + 2.4 * up, .2 * (1 - up)), (.9, 1.2)]
        if arms is None: arms = [(0, 0), (0, 0)]
        for a1, a2 in arms:
            el = (sh[0] + 17 * math.sin(a1), sh[1] + 2 + 17 * math.cos(a1))
            hd = (el[0] + 16 * math.sin(a1 + a2), el[1] + 16 * math.cos(a1 + a2))
            dy.line([F(*(sh[0], sh[1] + 2)), F(*el), F(*hd)], col, 6 * s, a)
        if pose == 'hau':   # Schlegel in der Schlaghand
            a1, a2 = arms[0]; el = (sh[0] + 17 * math.sin(a1), sh[1] + 2 + 17 * math.cos(a1))
            hd = (el[0] + 16 * math.sin(a1 + a2), el[1] + 16 * math.cos(a1 + a2)); ang = a1 + a2 + 1.4
            dy.line([F(*hd), F(hd[0] + 14 * math.sin(ang), hd[1] + 14 * math.cos(ang))], col, 8 * s, a)
    return F(*hc)


def zugmannschaft(dy, x_schlitten, y, s, n, t, dirn=-1, abstand=34, col=SIL, seil_col=(120, 98, 70), a=255, tempo=4.2, seed=0):
    """Ziehtrupp vor einem Schlitten. x_schlitten = Vorderkante des Schlittens. Gibt Zugpunkt zurück."""
    r = np.random.default_rng(seed)
    hook = (x_schlitten, y - 26 * s)
    lead_x = x_schlitten + dirn * (abstand * n + 40) * s
    rope_y = lambda xx: hook[1] + (xx - hook[0]) / (lead_x - hook[0]) * (-12 * s)
    dy.line([hook, (lead_x, rope_y(lead_x))], seil_col, 2.4 * s, a)
    for i in range(n):
        fx = x_schlitten + dirn * (40 + abstand * i + r.uniform(-4, 4)) * s
        hx = fx + dirn * 30 * s
        figur(dy, fx, y + r.uniform(-2, 2) * s, s * r.uniform(.94, 1.04), 'zieh', t * tempo + i * 1.7, dirn, col, hand=(hx, rope_y(hx)), a=a)


def schlitten(dy, x, y, s, dirn=-1, block=(112, 88, 64), kante=KANTE, wood=(36, 28, 24), bw=70, bh=46):
    """Schlitten mit Steinblock; x = Mitte, y = Boden."""
    F = lambda u, v: (x + dirn * u * s, y + v * s)
    dy.poly([F(-bw * .75, -4), F(bw * .7, -4), F(bw * .82, -12), F(bw * .7, -9), F(-bw * .75, -9)], wood)
    for u in (-bw * .5, -bw * .1, bw * .3): dy.line([F(u, -9), F(u, -13)], wood, 3 * s)
    dy.poly([F(-bw * .55, -13), F(bw * .5, -13), F(bw * .5, -13 - bh), F(-bw * .55, -13 - bh)], block)
    dy.poly([F(bw * .5, -13), F(bw * .62, -18), F(bw * .62, -18 - bh), F(bw * .5, -13 - bh)], mix(block, (0, 0, 0), .35))
    dy.poly([F(-bw * .55, -13 - bh), F(bw * .5, -13 - bh), F(bw * .62, -18 - bh), F(-bw * .43, -18 - bh)], mix(block, kante, .35))
    dy.line([F(-bw * .55, -13 - bh), F(bw * .5, -13 - bh)], kante, 1.6 * s, 200)
    return F(bw * .82 * (1 if dirn < 0 else 1), -12)


# ===================== Partikel =====================
class Particles:
    def __init__(s, n, seed, size, speed, wind, sway, alpha, col=CREME, blur=0, rise=False):
        r = np.random.default_rng(seed)
        s.x0 = r.uniform(0, W + 200, n); s.y0 = r.uniform(0, H + 200, n); s.ph = r.uniform(0, 6.28, n)
        s.sz = size * r.uniform(.7, 1.3, n); s.sp = speed * r.uniform(.8, 1.2, n); s.wind, s.sway = wind, sway
        s.alpha, s.col, s.blur, s.rise = alpha, col, blur, rise; s.fl = r.uniform(.4, 1, n)

    def draw(s, frame, t, mul=1.0, flick=True):
        if mul <= 0: return
        x = (s.x0 + s.wind * t + s.sway * np.sin(t * 1.3 + s.ph)) % (W + 200) - 100
        y = (s.y0 + (-1 if s.rise else 1) * s.sp * t) % (H + 200) - 100
        k = 2
        m = Image.new('L', (W // k, H // k), 0); d = ImageDraw.Draw(m)
        for i in range(len(x)):
            a = s.alpha * mul * ((.5 + .5 * math.sin(t * 3 + s.ph[i] * 7)) * s.fl[i] if flick else 1); r = s.sz[i] / k
            d.ellipse([x[i] / k - r, y[i] / k - r, x[i] / k + r, y[i] / k + r], fill=int(a))
        if s.blur: m = m.filter(ImageFilter.GaussianBlur(s.blur / k))
        m = m.resize((W, H), Image.BILINEAR)
        lay = Image.new('RGBA', (W, H), s.col + (0,)); lay.putalpha(m); frame.alpha_composite(lay)


# ===================== Text-Bauteile =====================
@lru_cache(maxsize=512)
def sprite(parts, font, size, sp, shadow=True):
    ft = ImageFont.truetype(font, size)
    total = sum(ft.getlength(c) + sp for t, _ in parts for c in t) - sp
    asc, desc = ft.getmetrics(); pad = 40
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


def text_breite(text, font, size, sp): return sprite(((text, CREME),), font, size, sp).width - 80


def put(frame, spr, cy, alpha=1.0, cx=W / 2, dy=0., links=False):
    if alpha <= 0: return
    s = spr
    if alpha < 1: s = spr.copy(); s.putalpha(spr.getchannel('A').point(lambda v: int(v * alpha)))
    x = int(cx - 40) if links else int(cx - s.width / 2)
    frame.alpha_composite(s, (x, int(cy - s.height / 2 + dy)))


def _parts(text, col):
    return tuple(text) if isinstance(text, tuple) else ((text, col),)


def headline(frame, t, a, b, text, size=110, cy=170, font=SERIF, sp=10, col=CREME, cx=W / 2):
    al = fade(t, a, b, .55, .5)
    if al > 0: put(frame, sprite(_parts(text, col), font, size, sp), cy, al, cx=cx, dy=(1 - al) * 12)


def unterzeile(frame, t, a, b, text, cy=255, col=OCKER, size=34, cx=W / 2):
    headline(frame, t, a, b, text, size=size, cy=cy, font=SANS, sp=5, col=col, cx=cx)


def etikett(frame, t, a, b, titel, sub=None, x=110, y=118):
    """Quellen-/Orts-Etikett oben links: Ockerstrich wächst, Titel creme, Unterzeile ocker."""
    al = fade(t, a, b, .4, .45)
    if al <= 0: return
    k = ease((t - a) / .6)
    dy = Dyn(); dy.line([(x, y - 26), (x, y - 26 + 64 * k + (40 if sub else 0) * k)], OCKER, 4, int(255 * al)); dy.draw(frame)
    put(frame, sprite(((titel, CREME),), SANS, 34, 4), y, al * k, cx=x + 22, links=True, dy=0)
    if sub: put(frame, sprite(((sub, OCKER),), SANS, 24, 4), y + 44, al * ease((t - a - .2) / .6), cx=x + 22, links=True)


def kapitelkarte(frame, t, a, b, nr, titel):
    """Kapitelkarte: Bild abgedunkelt, 'CHAPTER n' + Titel + wachsende Linie."""
    al = fade(t, a, b, .5, .6)
    if al <= 0: return frame
    dk = Image.new('RGBA', (W, H), (8, 8, 10, int(150 * al))); frame.alpha_composite(dk)
    put(frame, sprite((('CHAPTER ' + str(nr), OCKER),), SANS, 28, 10), 455, al, dy=(1 - al) * 8)
    put(frame, sprite(((titel, CREME),), SERIF, 88, 6), 540, al, dy=(1 - al) * 14)
    k = ease((t - a - .3) / .9); half = 260 * k
    if half > 1:
        dy = Dyn(); dy.line([(W / 2 - half, 612), (W / 2 + half, 612)], OCKER, 3, int(255 * al)); dy.draw(frame)
    return frame


def zahl_text(v, fmt='{:,.0f}'): return fmt.format(v)


def zaehler(frame, t, a, b, bis, von=0, dauer=1.4, fmt='{:,.0f}', size=120, cy=170, suffix='', col=CREME, prefix=''):
    al = fade(t, a, b, .35, .5)
    if al <= 0: return
    v = von + (bis - von) * ease3((t - a) / dauer)
    put(frame, sprite(((prefix + fmt.format(v) + suffix, col),), SERIF, size, 6), cy, al, dy=(1 - al) * 10)


def stempel(frame, t, a, b, text, cx=W / 2, cy=520, col=(176, 52, 40), size=120, winkel=-8):
    al = fade(t, a, b, .12, .5)
    if al <= 0: return
    k = ease((t - a) / .18); sc = 1.35 - .35 * k
    ft = ImageFont.truetype(SANS, size); tw = ft.getlength(text)
    img = Image.new('RGBA', (int(tw + 120), size + 110), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([10, 10, img.width - 10, img.height - 10], 18, outline=col + (255,), width=10)
    d.text((img.width / 2, img.height / 2 + 4), text, font=ft, fill=col + (255,), anchor='mm', stroke_width=0)
    rng = np.random.default_rng(3); n = np.asarray(img).copy()
    mask = rng.random(n.shape[:2]) < .12; n[..., 3] = np.where(mask, n[..., 3] * .3, n[..., 3]).astype(np.uint8)
    img = Image.fromarray(n).rotate(winkel, expand=True, resample=Image.BICUBIC)
    img = img.resize((int(img.width * sc), int(img.height * sc)), Image.BILINEAR)
    put(frame, img, cy, al, cx=cx)


# Icons als Linienzeichnungen (Einheitsgröße 100)
def icon(dy, name, cx, cy, s, col, a):
    F = lambda u, v: (cx + u * s, cy + v * s)
    L = lambda pts, w=5: dy.line([F(*q) for q in pts], col, w * s, a)
    if name == 'meissel':
        L([(-32, 30), (22, -24)], 9); L([(22, -24), (34, -36)], 4)
    elif name == 'keil':
        dy.poly([F(-30, 30), F(30, 30), F(4, -34), F(-4, -34)], col, a)
    elif name == 'hammer':
        dy.circ(F(10, -16), 26 * s, col, a); L([(-30, 34), (2, -4)], 8)
    elif name == 'brot':
        dy.poly([F(-36, 20), F(-30, -4), F(-12, -18), F(12, -18), F(30, -4), F(36, 20)], col, a)
    elif name == 'krug':
        dy.poly([F(-14, -36), F(14, -36), F(10, -26), F(26, -6), F(20, 24), F(0, 38), F(-20, 24), F(-26, -6), F(-10, -26)], col, a)
    elif name == 'fleisch':
        dy.circ(F(-6, -6), 26 * s, col, a); L([(12, 12), (34, 34)], 8); dy.circ(F(36, 30), 7 * s, col, a); dy.circ(F(30, 38), 7 * s, col, a)
    elif name == 'ofen':
        dy.poly([F(-34, 34), F(-34, -6), F(-20, -26), F(0, -34), F(20, -26), F(34, -6), F(34, 34)], col, a)
    elif name == 'speicher':
        for u in (-24, 0, 24): dy.poly([F(u - 11, 34), F(u - 11, -14), F(u, -30), F(u + 11, -14), F(u + 11, 34)], col, a)
    elif name == 'haus':
        dy.poly([F(-34, 34), F(-34, -10), F(34, -10), F(34, 34)], col, a); dy.poly([F(-40, -10), F(40, -10), F(34, -22), F(-34, -22)], col, a)
    elif name == 'boot':
        dy.poly([F(-44, 6), F(44, 6), F(32, 22), F(-32, 22)], col, a); L([(0, 6), (0, -38)], 4); dy.poly([F(2, -36), F(26, -4), F(2, -2)], col, a)
    elif name == 'rampe':
        dy.poly([F(-44, 30), F(44, 30), F(44, -30)], col, a); dy.poly([F(-6, 2), F(12, 2), F(12, -14), F(-6, -14)], (14, 12, 14), a)
    elif name == 'stein':
        dy.poly([F(-30, 24), F(26, 24), F(26, -18), F(-30, -18)], col, a); dy.poly([F(-30, -18), F(26, -18), F(36, -28), F(-20, -28)], mix(col, (255, 255, 255), .2), a)
    elif name == 'leute':
        for u, k in ((-26, .8), (26, .8), (0, 1)):
            dy.circ(F(u, -18 * k - 8), 11 * s * k, col, a); dy.poly([F(u - 16 * k, 34), F(u - 14 * k, 4), F(u + 14 * k, 4), F(u + 16 * k, 34)], col, a)
    elif name == 'kalender':
        for i in range(12):
            an = i / 12 * 2 * math.pi - math.pi / 2
            dy.line([F(26 * math.cos(an), 26 * math.sin(an)), F(36 * math.cos(an), 36 * math.sin(an))], col, 7 * s, a)
    elif name == 'kalender_teil':
        for i in range(12):
            an = i / 12 * 2 * math.pi - math.pi / 2
            dy.line([F(26 * math.cos(an), 26 * math.sin(an)), F(36 * math.cos(an), 36 * math.sin(an))], col, 7 * s, a if i < 3 else int(a * .22))


def iconreihe(frame, t, items, cy=190, s=1.0, b=None, abstand=330):
    """items: [(icon, LABEL, t_ein)]; alle gehen bei b aus."""
    n = len(items); x0 = W / 2 - abstand * (n - 1) / 2
    for i, (nm, lab, te) in enumerate(items):
        al = fade(t, te, b if b else 1e9, .4, .45)
        if al <= 0: continue
        cx = x0 + i * abstand; up = (1 - ease((t - te) / .5)) * 14
        dy = Dyn(); icon(dy, nm, cx, cy - 18 + up, s * .8, CREME, int(235 * al)); dy.draw(frame)
        put(frame, sprite(((lab, OCKER),), SANS, 26, 4), cy + 52 + up, al, cx=cx)


# ===================== Untertitel =====================
CHUNKS = []


def chunks():
    out = []
    for si in sorted(set(w['satz'] for w in WORDS)):
        g = [w for w in WORDS if w['satz'] == si]; cur = []
        for i, w in enumerate(g):
            cur.append(w); txt = ' '.join(x['word'] for x in cur)
            last = i == len(g) - 1; nxt = g[i + 1]['word'] if not last else ''
            brk = w['word'][-1] in '.,:;?!' or len(cur) == 4 or (len(cur) >= 2 and len(txt) + len(nxt) > 22)
            if last or (brk and len(cur) >= 2) or (w['word'][-1] in '.:?!' and len(cur) >= 1): out.append(cur); cur = []
        if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        a = c[0]['start'] - .06; nxt = out[i + 1][0]['start'] - .06 if i + 1 < len(out) else 1e9
        res.append((a, min(nxt, c[-1]['end'] + .35), c))
    return res


def clean(w): return w.strip('.,:;?!"').upper()


def subtitles(frame, t):
    for a, b, c in CHUNKS:
        if a <= t < b:
            act = 0
            for k, w in enumerate(c):
                if t >= w['start'] - .06: act = k
            parts = tuple((clean(w['word']) + (' ' if k < len(c) - 1 else ''), OCKER if k == act else CREME) for k, w in enumerate(c))
            put(frame, sprite(parts, SANS, 50, 3), 985, min(1, (t - a) / .08, (b - t) / .08))
            return


# ===================== Ebenen-Cache =====================
LAYERS = {}


def layers(name, fn):
    """fn() -> dict name->RGBA. Einmal gerendert, als PNG gecacht (ebenen/)."""
    if name not in LAYERS:
        d = os.path.join(HERE, 'ebenen'); f = os.path.join(d, f'{name}_keys.json')
        if os.path.exists(f):
            LAYERS[name] = {k: Image.open(os.path.join(d, f'{name}_{k}.png')).convert('RGBA') for k in json.load(open(f))}
        else:
            res = fn()
            for k, v in res.items(): v.save(os.path.join(d, f'{name}_{k}.png'))
            json.dump(list(res.keys()), open(f, 'w')); LAYERS[name] = res
    return LAYERS[name]


# ===================== Übergänge und Nachbearbeitung =====================
def transition(old, new, k, kind):
    if kind == 'fade': return Image.blend(old, new, k)
    if kind == 'dunkel':
        return Image.blend(old, Image.new('RGBA', (W, H), (0, 0, 0, 255)), min(1, k * 2)) if k < .5 else Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), new, (k - .5) * 2)
    if kind == 'iris':
        r = k * 1250
        m = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(m).ellipse([(960 - r) / 4, (540 - r) / 4, (960 + r) / 4, (540 + r) / 4], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
        dark = Image.blend(old, Image.new('RGBA', (W, H), (0, 0, 0, 255)), min(1, k * 1.6))
        return Image.composite(new, dark, m)
    if kind == 'wipe':
        x = -300 + k * (W + 600)
        g = np.clip((x - np.arange(W) - 0.3 * (np.arange(H)[:, None] - 540)) / 260 + .5, 0, 1)
        return Image.composite(new, old, Image.fromarray((g * 255).astype(np.uint8)))
    if kind == 'whip':
        z = 1.12; bl = int(22 * math.sin(math.pi * k)) + 1
        def sh(img, dx): return img.transform((W, H), Image.AFFINE, (1 / z, 0, (W - W / z) / 2 + dx, 0, 1 / z, (H - H / z) / 2), Image.BILINEAR)
        out = Image.blend(sh(old, k * 90), sh(new, -(1 - k) * 90), k)
        a = np.asarray(out).astype(np.float32)[::2, ::2]
        if bl > 2:
            kern = np.ones(bl) / bl; a = np.apply_along_axis(lambda r: np.convolve(r, kern, 'same'), 1, a)
        return Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return new


yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .55 * np.clip((((xx_ - 960) / 1250) ** 2 + ((yy_ - 540) / 760) ** 2), 0, 1))[..., None]
GRAIN = [np.random.default_rng(100 + i).normal(0, 2.2, (H, W, 1)).astype(np.float32) for i in range(6)]

SZENEN = []       # [(start_zeit, funktion(t, lt, D) -> RGBA, (übergang, dauer))]


def szene_bei(t):
    for i in range(len(SZENEN) - 1, -1, -1):
        if t >= SZENEN[i][0]: return i
    return 0


def szene_bild(i, t):
    a = SZENEN[i][0]; b = SZENEN[i + 1][0] if i + 1 < len(SZENEN) else DUR
    return SZENEN[i][1](t, t - a, b - a)


def frame(fi, untertitel=True):
    t = fi / FPS; i = szene_bei(t)
    fr = szene_bild(i, t)
    tr = SZENEN[i][2]
    if i and tr and tr[0] and t - SZENEN[i][0] < tr[1]:
        fr = transition(szene_bild(i - 1, t), fr, ease3((t - SZENEN[i][0]) / tr[1]), tr[0])
    a = np.asarray(fr.convert('RGB')).astype(np.float32)
    a = a * VIG + GRAIN[fi % 6]
    a *= max(0, min(1, t / .8, (DUR - t) / 1.5))
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
    if untertitel: subtitles(img, t)
    return img.convert('RGB')


def render_range(args):
    f0, f1, path = args
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait()
    return path


def main(argv, vorbereiten=None):
    """--still t1,t2,...  |  --bereich t0,t1  |  --jobs N"""
    import multiprocessing as mp
    if vorbereiten: vorbereiten()
    nfr = int(round(DUR * FPS))
    if '--still' in argv:
        ts = [float(x) for x in argv[argv.index('--still') + 1].split(',')]
        os.makedirs(os.path.join(HERE, 'check'), exist_ok=True)
        for t in ts: frame(int(t * FPS)).save(os.path.join(HERE, 'check', f'still_{t:06.2f}.jpg'), quality=88)
        print('Standbilder', ts); return
    f0, f1 = 0, nfr
    if '--bereich' in argv:
        a, b = [float(x) for x in argv[argv.index('--bereich') + 1].split(',')]; f0, f1 = int(a * FPS), min(nfr, int(b * FPS))
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 9
    seg = os.path.join(HERE, 'frames'); os.makedirs(seg, exist_ok=True)
    for f in os.listdir(seg): os.remove(os.path.join(seg, f))
    step = max(30, math.ceil((f1 - f0) / (jobs * 4)))
    parts = [(i, min(f1, i + step), os.path.join(seg, f'teil_{i:06d}.mp4')) for i in range(f0, f1, step)]
    with mp.Pool(jobs) as pool:
        for k, _ in enumerate(pool.imap(render_range, parts)): print('fertig', k + 1, '/', len(parts), flush=True)
    with open(os.path.join(seg, 'liste.txt'), 'w') as f:
        for _, _, pth in parts: f.write(f"file '{pth}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(seg, 'liste.txt'), '-c', 'copy',
                    os.path.join(HERE, 'bild.mp4')], check=True)
    print('Bildspur fertig', f1 - f0, 'Frames')
