"""Vorschaubild 1280x720: Rampe mit Ziehtrupp (Szene Einstieg), drei Wörter, kein Wort aus dem Titel."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from kit import bild as K
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
R.vorbereiten()
fr = R.s_hook(3.0, 3.0, 400.0)                      # ohne Einblendungen (vor dem Zähler)
img = fr.convert('RGB')
a = np.asarray(img).astype(np.float32) * K.VIG; a = a * 1.12 + 6
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
# Text links oben, große Serife, ein Wort Ocker
K.put(img, K.sprite((('NO', K.CREME),), K.SERIF, 210, 10), 230, cx=110, links=True)
K.put(img, K.sprite((('MACHINES', K.OCKER),), K.SERIF, 210, 10), 430, cx=110, links=True)
img.convert('RGB').resize((1280, 720), Image.LANCZOS).save('vorschaubild.jpg', quality=92)
print('vorschaubild.jpg')
