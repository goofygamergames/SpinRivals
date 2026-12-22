"""Draws the base figure's outline in red over each ruler drawn onto it, in a contact sheet, to check head, arms, crotch and feet by eye.
Usage: python overlay_base.py out.png img... (labels from the file names)."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from measure_base import figure_mask

def outline():
    a = np.asarray(Image.open("Docs/Styleguide/images/avatars/base-world-apose.png").convert("RGB"), dtype=int)
    m = Image.fromarray(figure_mask(a).astype(np.uint8) * 255)
    edge = np.asarray(m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(7))) > 0
    return edge

def sheet(out, files, T=400, cols=6):
    edge = outline(); F = ImageFont.truetype("arialbd.ttf", 22)
    R = (len(files) + cols - 1) // cols; c = Image.new("RGB", (cols * T, R * (T + 34)), (255, 255, 255)); d = ImageDraw.Draw(c)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB").resize((2048, 2048)); a = np.asarray(im).copy(); a[edge] = [230, 0, 0]
        x0, y0 = (i % cols) * T, (i // cols) * (T + 34)
        c.paste(Image.fromarray(a).resize((T, T), Image.LANCZOS), (x0, y0))
        d.text((x0 + 6, y0 + T + 4), os.path.basename(f).split("-")[1], fill=(0, 0, 0), font=F)
    c.save(out)

if __name__ == "__main__": sheet(sys.argv[1], sys.argv[2:])
