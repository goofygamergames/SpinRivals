"""Recolour green-tinted pixels in a cut face atlas to a skin tone at the same brightness.

Image models sometimes paint eyelid or cheek shading in a dark olive green on the #00FF00 sheet; the keyer keeps it
half-opaque and it shows as green eyeshadow on the model. No feature is green, so every pixel whose green clearly
leads red becomes the skin colour, scaled to the pixel's brightness; alpha is kept.

    python Tools/Faces/reskin_green.py <atlas.png> <out.png> [--skin 178,104,82]
"""
import argparse
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--skin", default="178,104,82", help="skin RGB, e.g. Tarn 178,104,82")
a = ap.parse_args()
sr, sg, sb = (int(v) for v in a.skin.split(","))
sl = 0.299 * sr + 0.587 * sg + 0.114 * sb
im = Image.open(a.src).convert("RGBA")
px = im.load()
n = 0
for y in range(im.height):
    for x in range(im.width):
        r, g, b, al = px[x, y]
        if al == 0 or g <= r + 6 or g <= b:
            continue
        k = (0.299 * r + 0.587 * g + 0.114 * b) / sl
        px[x, y] = (min(255, int(sr * k)), min(255, int(sg * k)), min(255, int(sb * k)), al)
        n += 1
im.save(a.dst)
print(a.src, "recoloured", n, "pixels")
