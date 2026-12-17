"""Split a face into layers for talking: an eyes atlas (the face atlas with every mouth removed) and mouth
atlases (mouth sheets placed where the face's mouth sits), so any expression's eyes and brows can play with any
mouth (FaceController.SetTalkFace, shader mouth layer).

    python Tools/Faces/make_layer_atlases.py <face atlas> <eyes out> --mouths <cut mouth sheet> <out> [--mouths ...]
        [--anchor-cell 0] [--widths rest:1.0] [--keep-x]

Each mouth sheet is a cut 4x4 sheet of mouths only. Per sheet, --width CELL:FACTOR scales the sheet so that the
mouth in CELL is FACTOR times as wide as the anchor face's mouth (default 0:1.0, the rest mouth matches). In each
cell the mouth is every blob whose centre lies below 42 % of the cell (stray eye arcs above are dropped); it is
placed with its top on the anchor mouth's top and centred on the anchor mouth, or, with --keep-x, keeping its own
sideways offset from the cell centre (for lopsided, side-of-the-face mouths).
"""
import argparse
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swap_mouths import blobs, mouth_blobs, grow  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("face"); ap.add_argument("eyes_out")
ap.add_argument("--mouths", nargs=2, action="append", metavar=("SHEET", "OUT"), required=True)
ap.add_argument("--width", action="append", default=[], help="per --mouths, in order: CELL:FACTOR")
ap.add_argument("--keep-x", action="append", default=[], help="per --mouths, in order: 1 to keep sideways offsets")
ap.add_argument("--anchor-cell", type=int, default=0)
a = ap.parse_args()

face = Image.open(a.face).convert("RGBA")
n = face.width // 4

# eyes atlas: every cell's mouth removed
eyes = face.copy()
ep = eyes.load()
anchor = None
for c in range(16):
    x0, y0 = (c % 4) * n, (c // 4) * n
    found = mouth_blobs(eyes, x0, y0, n)
    if c == a.anchor_cell:
        pts = [p for b in found for p in b]
        mx0, mx1 = min(p[0] for p in pts) - x0, max(p[0] for p in pts) - x0
        anchor = ((mx0 + mx1) / 2, min(p[1] for p in pts) - y0, mx1 - mx0 + 1)
    for b in found:
        for p in grow(b, eyes, x0, y0, n):
            ep[p] = (ep[p][0], ep[p][1], ep[p][2], 0)
    print(f"eyes: cell {c} removed {len(found)} mouth blob(s)")
eyes.save(a.eyes_out)
cx, top, width = anchor
print(f"anchor mouth: centre x {cx:.0f}, top {top}, width {width}")

def cell_mouth(sheet, i):
    x0, y0 = (i % 4) * n, (i // 4) * n
    keep = [b for b in blobs(sheet, x0, y0, n) if len(b) >= 20 and sum(p[1] for p in b) / len(b) - y0 > 0.42 * n]
    if not keep:
        return None, 0
    pts = [p for b in keep for p in b]
    bx0, bx1 = min(p[0] for p in pts), max(p[0] for p in pts)
    by0, by1 = min(p[1] for p in pts), max(p[1] for p in pts)
    mask = Image.new("L", sheet.size, 0)
    mp = mask.load()
    for b in keep:
        for p in grow(b, sheet, x0, y0, n, r=2):
            mp[p] = 255
    out = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    out.paste(sheet, (0, 0), mask)
    crop = out.crop((bx0 - 2, by0 - 2, bx1 + 3, by1 + 3))
    return crop, (bx0 + bx1) / 2 - x0 - n / 2

for k, (sheet_path, out_path) in enumerate(a.mouths):
    sheet = Image.open(sheet_path).convert("RGBA")
    ref_cell, factor = (a.width[k] if k < len(a.width) else "0:1.0").split(":")
    keep_x = k < len(a.keep_x) and a.keep_x[k] == "1"
    ref, _ = cell_mouth(sheet, int(ref_cell))
    scale = width * float(factor) / (ref.width - 5)
    print(f"{os.path.basename(sheet_path)}: scale {scale:.3f} (cell {ref_cell} = {factor} x anchor width), keep x {keep_x}")
    atlas = Image.new("RGBA", face.size, (0, 0, 0, 0))
    for i in range(16):
        m, dx = cell_mouth(sheet, i)
        if m is None:
            print(f"  cell {i}: no mouth"); continue
        m = m.resize((max(1, round(m.width * scale)), max(1, round(m.height * scale))), Image.LANCZOS)
        px = cx + (dx * scale if keep_x else 0) - m.width / 2
        atlas.alpha_composite(m, ((i % 4) * n + round(px), (i // 4) * n + top))
    atlas.save(out_path)
    print("wrote", out_path)
