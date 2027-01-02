"""Vorschaubild 1280x720: Übergang Bornholmer Straße bei Nacht, Menge vor dem Schlagbaum, Grenzer; links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
cam = K.Cam(1.08, 150, 40)
fr = R.grenze_bild(cam)
dy = K.Dyn()
(x0, y0), z = cam.scr(1.0, 420, 900)
R.menge(dy, x0, x0 + 900 * z, y0, 2.5 * z, 60, 0, 3, (10, 10, 12), arme=.55, tiefe=1, spread=90)
(bx, by), zb = cam.scr(1.0, 1380, 770); R.schlagbaum(dy, bx, by, 540 * zb, 0)
(xx, yy), zz = cam.scr(1.0, 1560, 900); R.mensch(dy, xx, yy, 3.4 * zz, 'steh', 0, -1, (10, 10, 12), art='muetze', rim=K.KANTE)
dy.draw(fr)
R.glow(fr, 1500, 560, 420, 200, (250, 230, 190), .25, blur=60)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.25 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1000, 0, 1) ** 1.4 * 225
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('OPEN', K.OCKER),), K.SERIF, 200, 10), 250, cx=90, links=True)
K.put(img, K.sprite((('THE GATE!', K.CREME),), K.SERIF, 150, 8), 450, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
