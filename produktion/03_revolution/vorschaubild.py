"""Vorschaubild 1280x720: der König als Diener verkleidet vor dem nächtlichen Palast, Kutsche; links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
cam = K.Cam(1.0, -260, 20)
fr, L = R._tuilerien_bild(0, cam, 1.0)
dy = K.Dyn()
(kx, ky), z = cam.scr(1.0, 1650, 960); R.kutsche(dy, kx, ky, 1.7, 0, -1, (14, 13, 15), tempo=0)
(x, y), z = cam.scr(1.0, 1240, 990); R.mensch(dy, x, y, 4.2, 'geh', 1.0, 1, 'diener', K.SIL)
dy.draw(fr); K.place(fr, L['zaun'], cam, 1.0)
dy = K.Dyn(); hc = (x + 6, y - 4.2 * 100); R.krone(dy, x + 30, y - 4.2 * 112, 2.2, K.OCKER, 230); dy.draw(fr)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.2 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1150, 0, 1) ** 1.4 * 190
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('CAUGHT', K.OCKER),), K.SERIF, 190, 8), 360, cx=90, links=True)
K.put(img, K.sprite((('RUNNING', K.CREME),), K.SERIF, 140, 8), 540, cx=90, links=True)
K.put(img, K.sprite((('AWAY', K.CREME),), K.SERIF, 140, 8), 690, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
