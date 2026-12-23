"""Vorschaubild 1280x720: der Hirtenjunge vor dem Riesen im Tal Ela bei Abendlicht; links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
L = K.layers('talabend', R.L_tal_abend)
cam = K.Cam(1.05, -200, 10)
fr = K.grund(L['sky'], cam, .05); K.place(fr, L['land'], cam, .6)
dy = K.Dyn()
(x, y), z = cam.scr(1.0, 1120, 1000); R.david(dy, x, y, 3.2, 'steh', 0, 1, schleuder=2.4)
(gx, gy), z = cam.scr(1.0, 1470, 1000); R.goliat(dy, gx, gy, 6.2, 'steh', 0, -1, traeger=False, speer=False)
dy.draw(fr)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.2 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1150, 0, 1) ** 1.4 * 190
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('GIANT', K.OCKER),), K.SERIF, 200, 8), 360, cx=90, links=True)
K.put(img, K.sprite((('OR', K.CREME),), K.SERIF, 120, 8), 540, cx=90, links=True)
K.put(img, K.sprite((('LEGEND?', K.CREME),), K.SERIF, 150, 8), 700, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
