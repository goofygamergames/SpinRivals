"""Build a talk atlas: one face's eyes, brows and paint in all 16 cells, each with a different mouth.

The base cell (default 0, Idle) of a cut face atlas gives the eyes, brows and paint; its mouth is removed. A cut
mouth sheet (16 mouths only, same 4x4 layout) gives one mouth per cell. Every mouth is scaled by the same factor,
so the mouth sheet's first mouth (rest) is as wide as the base face's mouth, centred on the base mouth, with its
top edge on the base mouth's top edge: the upper lip stays put and open mouths drop the jaw.

    python Tools/Faces/make_talk_atlas.py <face atlas> <mouth atlas> <out.png> [--base-cell 0]
"""
import argparse
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swap_mouths import mouth_blobs, grow  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("face"); ap.add_argument("mouths"); ap.add_argument("out")
ap.add_argument("--base-cell", type=int, default=0)
a = ap.parse_args()

face = Image.open(a.face).convert("RGBA")
mouths = Image.open(a.mouths).convert("RGBA")
n = face.width // 4
bx, by = (a.base_cell % 4) * n, (a.base_cell // 4) * n
base = face.crop((bx, by, bx + n, by + n))
blobs = mouth_blobs(base, 0, 0, n)
if not blobs:
    sys.exit("no mouth found in the base cell")
pts = [p for b in blobs for p in b]
mx0, mx1 = min(p[0] for p in pts), max(p[0] for p in pts)
my0 = min(p[1] for p in pts)
bp = base.load()
for b in blobs:
    for p in grow(b, base, 0, 0, n):
        bp[p] = (bp[p][0], bp[p][1], bp[p][2], 0)
cx, top, width = (mx0 + mx1) / 2, my0, mx1 - mx0 + 1

def mouth_crop(i):
    x0, y0 = (i % 4) * n, (i // 4) * n
    cell = mouths.crop((x0, y0, x0 + n, y0 + n))
    alpha = cell.split()[3].point(lambda v: 255 if v >= 20 else 0)
    box = alpha.getbbox()
    return cell.crop(box) if box else None

rest = mouth_crop(0)
scale = width / rest.width
print(f"base mouth: centre x {cx:.0f}, top {top}, width {width}; mouth scale {scale:.3f}")
out = Image.new("RGBA", face.size, (0, 0, 0, 0))
for i in range(16):
    cell = base.copy()
    m = mouth_crop(i)
    if m is not None:
        m = m.resize((max(1, round(m.width * scale)), max(1, round(m.height * scale))), Image.LANCZOS)
        cell.alpha_composite(m, (round(cx - m.width / 2), top))
    out.paste(cell, ((i % 4) * n, (i // 4) * n))
out.save(a.out)
print("wrote", a.out)
