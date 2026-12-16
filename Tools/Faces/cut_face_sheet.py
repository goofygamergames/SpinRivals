"""Cut a green-screen expression sheet into a transparent 4x4 face atlas.

Spin Rivals face system (Docs/Styleguide/character-style.md, "The face system"): every avatar has
one expression sheet, 4x4 cells on flat #00FF00 green, in the fixed layout. This script

1. scales the sheet to SIZE x SIZE (2048 by default, 512 px cells),
2. keys out the green into alpha and removes the green spill from the edges,
3. clears a thin border inside every cell (nothing may bleed into the next cell when mip-mapped),
4. optionally re-centres every face on the guide (--align): the features of each cell are moved so their
   bounding box centre sits at the same place in every cell (the median of all cells, or the guide),
5. bleeds colour into the soft and transparent edge pixels (each takes the colour of the nearest solid
   pixel, alpha unchanged), so texture filtering never pulls black or leftover green into the face edges,
6. writes the atlas PNG and a JSON report with each cell's feature bounding box.

Usage: python cut_face_sheet.py <sheet.png> <atlas.png> [--size 2048] [--align] [--border 6] [--eye-pull 0.035]

--eye-pull moves the side features of every face (eyes, brows, cheek stripes) towards the centre line by that
fraction of the cell; nose and mouth stay. Use it when the eyes sit too far apart on the model.
"""
import argparse
import json
import statistics
import sys

import numpy as np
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


def bleed_edges(im, solid=250, steps=24):
    """Give every pixel with alpha < SOLID the colour of the nearest solid pixel (alpha is kept).

    Soft key edges keep a trace of green and fully transparent pixels are black; bilinear and mip filtering
    mixes both into the visible edge as a dark or green rim on the character. Grows the solid colour outwards
    STEPS pixels, averaging the known neighbours each step."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb, alpha = a[..., :3].copy(), a[..., 3]
    known = alpha >= solid
    # The outer ring of "solid" pixels still carries spill: take colour only from pixels 2 px further in,
    # and clamp green to max(red, blue) near the edge (face features have no real green).
    for _ in range(2):
        k = known.copy()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            k &= np.roll(np.roll(known, dy, 0), dx, 1)
        known = k
    edge = ~known
    for _ in range(3):
        edge = edge | np.roll(edge, 1, 0) | np.roll(edge, -1, 0) | np.roll(edge, 1, 1) | np.roll(edge, -1, 1)
    rgb[..., 1] = np.where(edge, np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2])), rgb[..., 1])
    rgb[~known] = 0
    for _ in range(steps):
        acc = np.zeros_like(rgb)
        cnt = np.zeros(known.shape, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                k = np.roll(np.roll(known, dy, 0), dx, 1)
                acc += np.roll(np.roll(rgb, dy, 0), dx, 1) * k[..., None]
                cnt += k
        new = (~known) & (cnt > 0)
        if not new.any():
            break
        rgb[new] = acc[new] / cnt[new][:, None]
        known = known | new
    out = np.dstack([rgb, alpha]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def components(alpha, threshold=1):
    """Label 8-connected shapes where alpha >= THRESHOLD. Returns a label image (0 = empty) and the count."""
    from collections import deque
    mask = alpha >= threshold
    lab = np.zeros(mask.shape, np.int32)
    h, w = mask.shape
    count = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        count += 1
        lab[y0, x0] = count
        q = deque([(y0, x0)])
        while q:
            y, x = q.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = count
                        q.append((ny, nx))
    return lab, count


def pull_in(cell, frac):
    """Move the side features of one face towards the centre line by FRAC of the cell width.

    Each connected shape centred left of 40 % of the cell (eye, brow, cheek stripes, tears on that side)
    moves right, each centred right of 60 % moves left; nose and mouth stay. Image models keep their own
    eye spacing whatever the prompt or guide says, so the spacing is set here instead."""
    a = np.asarray(cell).copy()
    c = a.shape[1]
    lab, count = components(a[..., 3])
    out = np.zeros_like(a)
    d = round(frac * c)
    for k in range(1, count + 1):
        ys, xs = np.nonzero(lab == k)
        mx = xs.mean() / c
        shift = d if mx < 0.40 else (-d if mx > 0.60 else 0)
        nx = np.clip(xs + shift, 0, c - 1)
        out[ys, nx] = a[ys, xs]
    return Image.fromarray(out, "RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("atlas")
    ap.add_argument("--size", type=int, default=2048)
    ap.add_argument("--border", type=int, default=6)
    ap.add_argument("--align", action="store_true", help="move every face so its centre matches the median")
    ap.add_argument("--eye-pull", type=float, default=0.0,
                    help="move the eyes, brows and cheek features of every face this fraction of the cell towards the centre")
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
        if args.eye_pull:
            clean = pull_in(clean, args.eye_pull)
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
    out = bleed_edges(out)
    out.save(args.atlas)
    with open(args.atlas.rsplit(".", 1)[0] + ".json", "w") as f:
        json.dump(report, f, indent=1)
    for cdesc in report["cells"]:
        print(cdesc["index"], cdesc["name"], cdesc["bbox"], cdesc["moved_px"], "EDGE" if cdesc["touches_edge"] else "")
    print("median centre", report["median_centre"])


if __name__ == "__main__":
    sys.exit(main())
