"""Vorschaubild 1280x720: Napoleon vor dem brennenden Moskau, Kolonne im Schnee; links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
L = K.layers('moskaufeuer', R.L_moskau_feuer)
cam = K.Cam(1.0, -110, 20)
fr = K.grund(L['sky'], cam, .05); K.place(fr, L['land'], cam, .6)
dy = K.Dyn()
for k in range(14): R.soldat(dy, 760 + k * 85, 930 + (k % 2) * 6, 1.3, 'geh', k * 1.3, -1, (14, 12, 14), mantel=True, muskete=k % 3 == 0)
R.kaiser(dy, 1450, 1060, 6.0, 'steh', 0, -1, K.SIL, rim=K.KANTE)
dy.draw(fr)
R.SCHNEE_STARK.draw(fr, 3.0, 1.0, flick=False)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.15 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1150, 0, 1) ** 1.4 * 200
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('GONE', K.OCKER),), K.SERIF, 210, 8), 360, cx=90, links=True)
K.put(img, K.sprite((('BEFORE', K.CREME),), K.SERIF, 130, 8), 545, cx=90, links=True)
K.put(img, K.sprite((('SNOW?', K.CREME),), K.SERIF, 170, 8), 710, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
