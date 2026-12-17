"""Kontaktbogen aus Standbildern: python kontakt.py ausgabe.jpg bild1 bild2 ... (3 Spalten, 640x360, Zeit als Beschriftung)."""
import sys, os
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
cols = 3; rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 640, rows * 360), (0, 0, 0)); d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = Image.open(f).convert('RGB').resize((640, 360)); x, y = (i % cols) * 640, (i // cols) * 360
    sheet.paste(im, (x, y)); d.rectangle([x, y, x + 90, y + 22], fill=(0, 0, 0)); d.text((x + 4, y + 4), os.path.basename(f)[6:-4], fill=(255, 255, 0))
sheet.save(out, quality=85)
