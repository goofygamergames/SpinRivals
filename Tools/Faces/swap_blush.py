"""Put the blush ovals of one face atlas into another.

Each 512-px cell of the target atlas loses its blush blobs (light, reddish blobs in the cheek band) and gets the
blush blobs of the same cell of the source atlas, each centred where the target's own blush was (or, where the target
cell has none, where the source has it). A cell where the blush touches something else (tears) gets its blush pixels
recoloured with the source's blush colour instead. Used for Elara (2026-12-18): the lashes face (#2) with the clean pink
blush of the dot face (#1), whose blush had no green fringe.

Usage: python swap_blush.py <target atlas> <blush source atlas> <out.png>
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swap_mouths import blobs  # noqa: E402

CELL = 512


def blush_blobs(cell):
    """The blush blobs in one RGBA cell: light, reddish, in the cheek band, a fair size. (mask, centre x, centre y)"""
    im = Image.fromarray(cell)
    out = []
    for pts in blobs(im, 0, 0, CELL):
        if len(pts) < 300:
            continue
        xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts])
        # cheeks: in the cheek band and off the centre line (an open mouth is reddish too)
        if not (0.45 < ys.mean() / CELL < 0.8) or abs(xs.mean() / CELL - 0.5) < 0.15:
            continue
        r, g, b = np.median(cell[ys, xs, :3].astype(float) / 255, 0)
        if max(r, g, b) < 0.5 or r < b + 0.08 or r < g + 0.05:  # not dark, reddish (not a tear or a mouth)
            continue
        m = np.zeros((CELL, CELL), bool); m[ys, xs] = True
        out.append((m, xs.mean(), ys.mean()))
    return out


def main():
    tgt = np.array(Image.open(sys.argv[1]).convert("RGBA"))
    src = np.array(Image.open(sys.argv[2]).convert("RGBA"))
    out = tgt.copy()
    found = [blush_blobs(src[0:CELL, 0:CELL])]
    blush_colour = np.median(src[0:CELL, 0:CELL, :3][found[0][0][0]], 0).astype(np.uint8)
    for c in range(16):
        y0, x0 = (c // 4) * CELL, (c % 4) * CELL
        tc = out[y0:y0 + CELL, x0:x0 + CELL]
        sc = src[y0:y0 + CELL, x0:x0 + CELL]
        tb, sb = blush_blobs(tc), blush_blobs(sc)
        for m, _, _ in tb:
            tc[m] = 0
        # pair by side: left of the centre line with left
        for m, sx, sy in sb:
            same = [t for t in tb if (t[1] < CELL / 2) == (sx < CELL / 2)]
            dx, dy = (int(round(same[0][1] - sx)), int(round(same[0][2] - sy))) if same else (0, 0)
            ys, xs = np.nonzero(m)
            ty, tx = ys + dy, xs + dx
            ok = (ty >= 0) & (ty < CELL) & (tx >= 0) & (tx < CELL)
            px = sc[ys[ok], xs[ok]].astype(float)
            dst = tc[ty[ok], tx[ok]].astype(float)
            al = px[:, 3:4] / 255
            # under anything already drawn there (an eye or a tear), keep what is on top
            keep = dst[:, 3:4] / 255
            rgb = dst[:, :3] * keep + px[:, :3] * al * (1 - keep)
            alpha = np.clip(keep + al * (1 - keep), 1e-6, 1)
            tc[ty[ok], tx[ok], :3] = (rgb / alpha).astype(np.uint8)
            tc[ty[ok], tx[ok], 3] = (alpha[:, 0] * 255).astype(np.uint8)
        if not tb and not sb:
            # The blush touches something else (crying: the tears), so no blob is found: recolour the warm, light,
            # not-blue pixels in the cheek zones with the source's blush colour instead.
            ys, xs = np.mgrid[0:CELL, 0:CELL]
            p = tc.astype(int)
            zone = (ys > 0.55 * CELL) & (ys < 0.78 * CELL) & (np.abs(xs - CELL / 2) > 0.15 * CELL)
            warm = (p[..., 3] > 20) & (p[..., :3].max(-1) > 128) & (p[..., 2] < p[..., 0])
            m = zone & warm
            tc[m, :3] = blush_colour
            print(f"cell {c}: recoloured {m.sum()} blush pixels")
            continue
        print(f"cell {c}: removed {len(tb)} blush blob(s), placed {len(sb)}")
    Image.fromarray(out).save(sys.argv[3])


if __name__ == "__main__":
    main()
