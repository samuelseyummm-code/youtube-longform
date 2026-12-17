"""Baukasten Karten: vereinfachte, geografisch richtige Vektorkarte (Breite/Länge), pro Bild gezeichnet.
Ägypten/Nil mit Delta, Mittelmeer, Rotes Meer, Sinai. Koordinaten gerundet, Karte ist bewusst schematisch
(Hinweis 'SIMPLIFIED MAP' wird eingeblendet)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import bild as K

LAND, LAND2, MEER, KUESTE = (50, 43, 40), (58, 48, 42), (24, 30, 40), (78, 88, 102)
TAL, FLUSS = (50, 60, 42), (96, 120, 140)

MITTELMEER = [(31.0, 24.0), (30.95, 29.3), (31.2, 29.9), (31.33, 30.2), (31.45, 30.4), (31.55, 31.0), (31.5, 31.5), (31.42, 31.82),
              (31.26, 32.3), (31.1, 32.8), (31.15, 33.4), (31.3, 34.2), (31.6, 34.5), (33.5, 34.8), (33.5, 24.0)]
ROTES_MEER = [(29.97, 32.55), (29.6, 32.35), (29.11, 32.65), (28.35, 33.08), (27.25, 33.81), (26.73, 33.94), (26.1, 34.28), (25.07, 34.89),
              (23.95, 35.47), (22.0, 36.6), (20.0, 37.3), (20.0, 40.0), (24.5, 37.6), (26.0, 36.6), (27.3, 35.5), (28.1, 34.8), (29.35, 34.97),
              (28.9, 34.65), (28.1, 34.45), (27.73, 34.25), (28.2, 33.6), (29.0, 33.1), (29.6, 32.72), (29.95, 32.58)]
NIL = [(20.0, 30.5), (21.8, 31.3), (22.5, 31.6), (23.5, 32.85), (24.09, 32.90), (24.47, 32.95), (24.98, 32.87), (25.29, 32.55), (25.69, 32.64),
       (26.16, 32.72), (26.05, 32.24), (26.56, 31.69), (27.18, 31.18), (28.10, 30.75), (28.6, 30.85), (29.07, 31.10), (29.30, 31.27),
       (29.50, 31.29), (29.65, 31.30), (29.80, 31.29), (29.90, 31.27), (30.00, 31.235), (30.06, 31.23), (30.20, 31.20)]
ROSETTE = [(30.20, 31.20), (30.6, 30.9), (31.0, 30.6), (31.45, 30.37)]
DAMIETTE = [(30.20, 31.20), (30.6, 31.3), (31.0, 31.55), (31.42, 31.82)]
ORTE = {'GIZA': (29.979, 31.134), 'TURA': (29.93, 31.29), 'ASWAN': (24.09, 32.90), 'WADI AL-JARF': (29.04, 32.62), 'CAIRO': (30.04, 31.24),
        'ABUSIR': (29.896, 31.203), 'SAQQARA': (29.871, 31.216), 'DAHSHUR': (29.790, 31.209), 'LISHT': (29.573, 31.231), 'MEIDUM': (29.388, 31.157)}
# Ahramat-Arm (Ghoneim u. a. 2024), schematisch: zwischen Wüstenrand mit Pyramiden und heutigem Nil
AHRAMAT = [(29.30, 31.17), (29.39, 31.178), (29.50, 31.215), (29.573, 31.248), (29.68, 31.235), (29.79, 31.228), (29.871, 31.232),
           (29.93, 31.19), (29.979, 31.152), (30.03, 31.16)]

SS = 2


class Ansicht:
    def __init__(s, lat, lon, ppd): s.lat, s.lon, s.ppd = lat, lon, ppd; s.c = math.cos(math.radians(lat))

    def xy(s, lat, lon): return (K.W / 2 + (lon - s.lon) * s.ppd * s.c, K.H / 2 - (lat - s.lat) * s.ppd)


def ansicht_zw(a, b, k):
    """Weiche Fahrt zwischen zwei Ansichten (Zoom logarithmisch)."""
    k = K.ease3(k)
    return Ansicht(a.lat + (b.lat - a.lat) * k, a.lon + (b.lon - a.lon) * k, math.exp(math.log(a.ppd) + (math.log(b.ppd) - math.log(a.ppd)) * k))


_NOISE = None


def _noise():
    global _NOISE
    if _NOISE is None:
        r = np.random.default_rng(7); n = r.normal(0, 1, (K.H // 8, K.W // 8)).astype(np.float32)
        img = Image.fromarray(((n * 18) + 128).clip(0, 255).astype(np.uint8)).resize((K.W, K.H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
        _NOISE = (np.asarray(img).astype(np.float32) - 128) / 128
    return _NOISE


def teil(pts, k):
    """Anfangsstück einer Linie (k=0..1 der Länge)."""
    if k >= 1: return pts
    if k <= 0 or len(pts) < 2: return pts[:1]
    d = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; L = sum(d) * k; out = [pts[0]]
    for i, di in enumerate(d):
        if L <= di:
            f = L / di if di else 0; out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)); break
        out.append(pts[i + 1]); L -= di
    return out


def karte(v, linien=(), punkte=(), satellit=0.0, nil_breite_km=1.2, tal_km=14, hinweis=True):
    """Zeichnet die Karte in Ansicht v.
    linien: [(liste (lat,lon), farbe, breite_px, anteil 0..1, alpha, glow)]
    punkte: [(name, (lat,lon), alpha, seite 'r'|'l'|'o'|'u', farbe, puls_t)]"""
    img = Image.new('RGBA', (K.W * SS, K.H * SS), LAND + (255,)); d = ImageDraw.Draw(img)
    P = lambda pts: [tuple(c * SS for c in v.xy(*q)) for q in pts]
    kmpx = v.ppd / 111.0
    # Niltal und Delta
    d.polygon(P(ROSETTE[::-1] + [(31.5, 31.2)] + DAMIETTE[1:]), fill=TAL + (255,))
    d.line(P(NIL + [(30.2, 31.2)]), fill=TAL + (255,), width=max(6, int(tal_km * kmpx * SS)), joint='curve')
    for L in (MITTELMEER, ROTES_MEER):
        d.polygon(P(L), fill=MEER + (255,)); d.line(P(L + L[:1]), fill=KUESTE + (255,), width=max(2, int(1.5 * SS)))
    fw = max(2, int(nil_breite_km * kmpx * SS))
    for L in (NIL, ROSETTE, DAMIETTE): d.line(P(L), fill=FLUSS + (255,), width=fw, joint='curve')
    img = img.resize((K.W, K.H), Image.LANCZOS)
    a = np.asarray(img).astype(np.float32)
    a[..., :3] += _noise()[..., None] * (10 + 22 * satellit)
    if satellit > 0:   # Satellitenbild-Anmutung: grüne Felder im Tal, warmer Sand
        g = (a[..., 1] > a[..., 0]).astype(np.float32)[..., None]
        a[..., :3] = a[..., :3] * (1 - .25 * satellit) + (np.array([64, 82, 48]) * g + np.array([96, 78, 58]) * (1 - g)) * .25 * satellit
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    # Linien (z. B. Routen, verlorener Nilarm)
    for pts, col, wpx, anteil, al, glow in linien:
        q = teil([v.xy(*p) for p in pts], anteil)
        if len(q) < 2 or al <= 0: continue
        if glow:
            gl = Image.new('L', (K.W // 2, K.H // 2), 0); ImageDraw.Draw(gl).line([(x / 2, y / 2) for x, y in q], fill=int(200 * al), width=int(wpx * 2), joint='curve')
            gl = gl.filter(ImageFilter.GaussianBlur(8)).resize((K.W, K.H), Image.BILINEAR)
            lay = Image.new('RGBA', (K.W, K.H), col + (0,)); lay.putalpha(gl); img.alpha_composite(lay)
        dy = K.Dyn(); dy.line(q, col, wpx, int(255 * al)); dy.draw(img)
    # Punkte mit Beschriftung
    for name, ll, al, seite, col, puls in punkte:
        if al <= 0: continue
        x, y = v.xy(*ll); dy = K.Dyn()
        if puls is not None and puls >= 0:
            k = (puls % 1.6) / 1.6; dy.circ((x, y), 10 + 26 * k, col, int(120 * (1 - k) * al))
        dy.circ((x, y), 11, (14, 12, 12), int(255 * al)); dy.circ((x, y), 7.5, col, int(255 * al)); dy.draw(img)
        if name:
            spr = K.sprite(((name, K.CREME),), K.SANS, 30, 4)
            if seite == 'r': K.put(img, spr, y, al, cx=x + 26, links=True)
            elif seite == 'l': K.put(img, spr, y, al, cx=x - 26 - (spr.width - 80) - 0, links=True)
            elif seite == 'o': K.put(img, spr, y - 40, al, cx=x)
            else: K.put(img, spr, y + 42, al, cx=x)
    if hinweis:
        spr = K.sprite((('SIMPLIFIED MAP', (150, 140, 124)),), K.SANS, 18, 4, shadow=False)
        K.put(img, spr, 60, .8, cx=K.W - 110 - (spr.width - 80), links=True)
    return img
