"""Vorschaubild 1280x720: Genuesische Galeeren laufen bei Dämmerung in Messina ein; links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
L = K.layers('hafen', R.L_hafen)
cam = K.Cam(1.08, -60, 10)
fr = K.grund(L['sky'], cam, .05); K.place(fr, L['stars'], cam, .05); K.place(fr, L['land'], cam, .6)
dy = K.Dyn()
for k in range(4): R.schiff(dy, 1200 + k * 190, 800 + (k % 2) * 16, .8, 1.0 + k, -1, (16, 14, 16))
R.schiff(dy, 1480, 910, 2.0, 2.0, -1, K.SIL, segel=(60, 50, 44))
dy.draw(fr)
R.NEBEL.draw(fr, 3.0, 1.0, flick=False)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.2 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1150, 0, 1) ** 1.4 * 200
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('SURVIVORS', K.CREME),), K.SERIF, 150, 8), 370, cx=90, links=True)
K.put(img, K.sprite((('GOT', K.CREME),), K.SERIF, 150, 8), 545, cx=90, links=True)
K.put(img, K.sprite((('RICHER?', K.OCKER),), K.SERIF, 190, 8), 730, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
