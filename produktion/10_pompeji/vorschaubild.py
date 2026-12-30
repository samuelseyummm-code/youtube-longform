"""Vorschaubild 1280x720: Pompeji mit dem Vesuv und der Pinienwolke, eine Gestalt schaut hinauf; links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
cam = K.Cam(1.05, 110, 60)
fr = R.stadt_bild(0, cam, .35)
x, y, z = R.gipfel(cam)
R.pinienwolke(fr, x, y, 1.0, 230 * z, 420 * z, col=(62, 54, 52), hell=(170, 150, 130))
R.glow(fr, x, y + 20, 260, 120, (240, 140, 60), .55, blur=60)
R.BIMSREGEN.draw(fr, 3.0, .8, flick=False)
dy = K.Dyn()
(fx, fy), zz = cam.scr(1.0, 1640, 930)
R.roemer(dy, fx, fy, 3.4 * zz, 'zeig', 0, 1, (10, 10, 12), rim=K.KANTE)
R.frau(dy, fx - 120 * zz, fy, 3.2 * zz, 'steh', 0, 1, (10, 10, 12), kind=True)
dy.draw(fr)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.2 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1000, 0, 1) ** 1.4 * 225
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('RUN', K.OCKER),), K.SERIF, 190, 10), 380, cx=90, links=True)
K.put(img, K.sprite((('OR STAY?', K.CREME),), K.SERIF, 170, 8), 600, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
