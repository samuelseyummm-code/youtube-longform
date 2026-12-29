"""Vorschaubild 1280x720: offener Wagen hält an der Straßenecke vor Schillers Laden, Princip dahinter; links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image
import numpy as np
L = K.layers('ecke', R.L_ecke)
cam = K.Cam(1.1, 0, 40)
fr = K.grund(L['sky'], cam, .05); K.place(fr, L['land'], cam, .6)
R.glow(fr, 1450, 600, 520, 300, (240, 170, 90), .4, blur=90)
R.dunkel_ueber(fr, 1, 60)
dy = K.Dyn()
R.mann(dy, 1530, 860, 3.6, 'zeig', 0, -1, (10, 10, 12), rim=K.KANTE)
R.auto(dy, 1330, 1010, 2.5, -1, (14, 14, 16))
dy.draw(fr)
a = np.asarray(fr.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.2 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1000, 0, 1) ** 1.4 * 225
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('37 DAYS', K.OCKER),), K.SERIF, 170, 8), 420, cx=90, links=True)
K.put(img, K.sprite((('LATER', K.CREME),), K.SERIF, 170, 8), 620, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vorschaubild.jpg'), quality=92)
print('ok')
