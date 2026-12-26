"""Vorschaubild 1280x720: Galeere wird von Ochsen über den Hügel gezogen (22. April 1453); links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
L = K.layers('huegel', R.L_huegel)
cam = K.Cam(1.25, 320, -10)
fr = K.grund(L['sky'], cam, .05); K.place(fr, L['stars'], cam, .05); K.place(fr, L['land'], cam, .6)
hang = lambda u: 900 - (u - 100) * .16
R.glow(fr, 1250, 600, 420, 220, (240, 150, 70), .35, blur=90)
dy = K.Dyn()
for i in range(22):
    u = 100 + i * 80; (x, y), z = cam.scr(.9, u, hang(u) + 6); dy.circ((x, y), 9 * z, (110, 86, 60))
u0 = 1320
(x, y), z = cam.scr(.9, u0, hang(u0) - 4); R.galeere(dy, x, y, 1.6 * z, 0, 1, (10, 9, 10), segel=(150, 120, 86), ruder=False)
(rx, ry), _ = cam.scr(.9, u0 + 260, hang(u0 + 260) - 50); (lx, ly), _ = cam.scr(.9, u0 + 900, hang(u0 + 900) - 60)
dy.line([(rx, ry), (lx, ly)], (120, 98, 70), 3)
for j in range(3):
    uu = u0 + 300 + j * 140; (ox, oy), oz = cam.scr(.9, uu, hang(uu)); R.ochse(dy, ox, oy, 1.1 * oz, 1.0 + j, 1, (16, 14, 16))
dy.draw(fr)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.25 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1100, 0, 1) ** 1.4 * 210
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('SHIPS', K.CREME),), K.SERIF, 170, 8), 330, cx=90, links=True)
K.put(img, K.sprite((('OVER', K.CREME),), K.SERIF, 170, 8), 520, cx=90, links=True)
K.put(img, K.sprite((('LAND?', K.OCKER),), K.SERIF, 200, 8), 720, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
