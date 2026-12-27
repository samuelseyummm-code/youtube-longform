"""Vorschaubild 1280x720: Mose mit Stab am Schilfmeer, Wasser weicht zurück (so erzählt es die Bibel); links drei Wörter (nicht aus dem Titel)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
L = K.layers('meer', R.L_meer)
cam = K.Cam(1.15, 260, 0)
fr = K.grund(L['sky'], cam, .05); K.place(fr, L['stars'], cam, .05); K.place(fr, L['land'], cam, .6)
R.glow(fr, 1580, 500, 460, 260, (240, 170, 90), .35, blur=90)
dy = K.Dyn()
# zwei Wasserwände mit einem Weg dazwischen (Wellenkante oben)
for x0, x1, sgn in ((1320, 1530, 1), (1690, 1960, -1)):
    top = [(x0 + (x1 - x0) * u, 560 + 26 * math.sin(u * 9) + 30 * u * sgn) for u in np.linspace(0, 1, 30)]
    dy.poly([(x0 - 40 * sgn if sgn > 0 else x0, 920)] + top + [(x1 + 40 if sgn < 0 else x1, 920)], (40, 62, 84))
    for k in range(7): dy.line([(x0 + 10, 880 - k * 46), (x1 - 10, 872 - k * 46)], (90, 120, 140), 2, 120)
    dy.line(top, (170, 200, 215), 4, 200)
dy.poly([(1530, 920), (1690, 920), (1640, 640), (1580, 640)], (74, 60, 44))
R.mensch(dy, 1130, 960, 3.3, 'zeig', 0, 1, (10, 10, 12), kleid='stab', rim=K.KANTE)
for k in range(6):
    R.mensch(dy, 1575 + k * 10, 860 - k * 34, 1.1 - k * .12, 'geh', k * 1.3, 1, (14, 14, 16), kleid='mantel')
dy.draw(fr)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.25 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1000, 0, 1) ** 1.4 * 215
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('LEGEND', K.CREME),), K.SERIF, 150, 8), 340, cx=90, links=True)
K.put(img, K.sprite((('OR', K.CREME),), K.SERIF, 150, 8), 520, cx=90, links=True)
K.put(img, K.sprite((('HISTORY?', K.OCKER),), K.SERIF, 150, 8), 700, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
