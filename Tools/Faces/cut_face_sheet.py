"""Cut a green-screen expression sheet into a transparent 4x4 face atlas.

Spin Rivals face system (Docs/Styleguide/character-style.md, "The face system"): every avatar has
one expression sheet, 4x4 cells on flat #00FF00 green, in the fixed layout. This script

1. scales the sheet to SIZE x SIZE (2048 by default, 512 px cells),
2. keys out the green into alpha and removes the green spill from the edges,
3. clears a thin border inside every cell (nothing may bleed into the next cell when mip-mapped),
4. optionally re-centres every face on the guide (--align): the features of each cell are moved so their
   bounding box centre sits at the same place in every cell (the median of all cells, or the guide),
5. writes the atlas PNG and a JSON report with each cell's feature bounding box.

Usage: python cut_face_sheet.py <sheet.png> <atlas.png> [--size 2048] [--align] [--border 6]
"""
import argparse
import json
import statistics
import sys

from PIL import Image

NAMES = [
    "idle", "happy", "cheer", "smug",
    "gasp", "fury", "sulk", "shrug",
    "blink", "wink", "determined", "worried",
    "crying", "dazed", "sly_smirk", "talk",
]


def key_green(im):
    """RGBA image with the green keyed out: alpha from how much green dominates, spill removed."""
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            m = max(r, b)
            d = g - m  # how much greener than the other channels
            if d <= 30:
                a = 255
            elif d >= 110:
                a = 0
            else:
                a = int(255 * (110 - d) / 80)
            if a < 255:  # despill: pull the green down to the other channels on edge pixels
                g = min(g, m + 8)
            if a == 0:
                r = g = b = 0
            px[x, y] = (r, g, b, a)
    return im


def bbox_alpha(cell, threshold=40):
    a = cell.split()[3].point(lambda v: 255 if v > threshold else 0)
    return a.getbbox()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("atlas")
    ap.add_argument("--size", type=int, default=2048)
    ap.add_argument("--border", type=int, default=6)
    ap.add_argument("--align", action="store_true", help="move every face so its centre matches the median")
    args = ap.parse_args()

    size, n = args.size, 4
    c = size // n
    im = Image.open(args.sheet).convert("RGBA").resize((size, size), Image.LANCZOS)
    im = key_green(im)

    cells, boxes = [], []
    for i in range(n * n):
        x0, y0 = (i % n) * c, (i // n) * c
        cell = im.crop((x0, y0, x0 + c, y0 + c))
        bd = args.border
        clean = Image.new("RGBA", (c, c), (0, 0, 0, 0))
        clean.paste(cell.crop((bd, bd, c - bd, c - bd)), (bd, bd))
        cells.append(clean)
        boxes.append(bbox_alpha(clean))

    found = [b for b in boxes if b]
    cx = statistics.median((b[0] + b[2]) / 2 for b in found)
    cy = statistics.median((b[1] + b[3]) / 2 for b in found)

    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    report = {"size": size, "cell": c, "median_centre": [round(cx / c, 3), round(cy / c, 3)], "cells": []}
    for i, (cell, b) in enumerate(zip(cells, boxes)):
        dx = dy = 0
        if b and args.align:
            dx = round(cx - (b[0] + b[2]) / 2)
            dy = round(cy - (b[1] + b[3]) / 2)
        placed = Image.new("RGBA", (c, c), (0, 0, 0, 0))
        placed.paste(cell, (dx, dy), cell)
        out.paste(placed, ((i % n) * c, (i // n) * c))
        report["cells"].append({
            "index": i, "name": NAMES[i],
            "bbox": [round(v / c, 3) for v in b] if b else None,
            "moved_px": [dx, dy],
            "touches_edge": bool(b and (b[0] <= args.border + 1 or b[1] <= args.border + 1
                                        or b[2] >= c - args.border - 1 or b[3] >= c - args.border - 1)),
        })
    out.save(args.atlas)
    with open(args.atlas.rsplit(".", 1)[0] + ".json", "w") as f:
        json.dump(report, f, indent=1)
    for cdesc in report["cells"]:
        print(cdesc["index"], cdesc["name"], cdesc["bbox"], cdesc["moved_px"], "EDGE" if cdesc["touches_edge"] else "")
    print("median centre", report["median_centre"])


if __name__ == "__main__":
    sys.exit(main())
