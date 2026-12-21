"""Vorschaubild 1280x720: Römisches Reich 117 als leuchtende Karte, links drei Wörter (nicht aus dem Titel)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K, mittelmeer as M
from kit.karte import Ansicht
from PIL import Image
import numpy as np
v = Ansicht(41.0, 2.0, 30)
img = M.karte(v, [(M.REICH_117, K.ROT, 1, None, 1.2)], [(R.WEG_117, K.OCKER, 5, 1, 1, True)], [R.ort('ROME', 1, 'r', K.OCKER, 0)], hinweis=False)
a = np.asarray(img.convert('RGB')).astype(np.float32) * K.VIG; a = a * 1.15 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
g = np.clip(1 - np.arange(1920) / 1150, 0, 1) ** 1.4 * 170
lay = Image.new('RGBA', (1920, 1080), (8, 10, 14, 0)); lay.putalpha(Image.fromarray(np.tile(g.astype(np.uint8), (1080, 1)))); img.alpha_composite(lay)
K.put(img, K.sprite((('HUTS TO', K.CREME),), K.SERIF, 150, 8), 380, cx=90, links=True)
K.put(img, K.sprite((('EMPIRE', K.OCKER),), K.SERIF, 190, 8), 560, cx=90, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save('vorschaubild.jpg', quality=92)
print('ok')
