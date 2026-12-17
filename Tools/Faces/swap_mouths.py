"""Build a face atlas from the eyes, brows and paint of one atlas and the mouths of another.

Both atlases must come from cut_face_sheet.py (same 4x4 layout). In every cell, the mouth is every connected
opaque blob whose centre lies in the lower middle of the cell (x 0.33-0.67, y below 0.58) and is not tear-blue.
The base atlas's mouth blobs are cleared and the mouth atlas's blobs are pasted in their own place.

    python Tools/Faces/swap_mouths.py <base atlas (eyes)> <mouth atlas> <out.png>
"""
import sys
from collections import deque
from PIL import Image

def blobs(im, x0, y0, n):
    px = im.load()
    seen = set()
    out = []
    for y in range(y0, y0 + n):
        for x in range(x0, x0 + n):
            if (x, y) in seen or px[x, y][3] < 20:
                continue
            q = deque([(x, y)]); seen.add((x, y)); pts = []
            while q:
                cx, cy = q.popleft(); pts.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if x0 <= nx < x0 + n and y0 <= ny < y0 + n and (nx, ny) not in seen and px[nx, ny][3] >= 20:
                        seen.add((nx, ny)); q.append((nx, ny))
            out.append(pts)
    return out

def mouth_blobs(im, x0, y0, n):
    px = im.load()
    keep = []
    for pts in blobs(im, x0, y0, n):
        if len(pts) < 30:
            continue
        mx = sum(p[0] for p in pts) / len(pts) - x0
        my = sum(p[1] for p in pts) / len(pts) - y0
        r = sum(px[p][0] for p in pts) / len(pts); b = sum(px[p][2] for p in pts) / len(pts)
        if 0.33 * n < mx < 0.67 * n and my > 0.58 * n and not b > r + 30:
            keep.append(pts)
    return keep

def grow(pts, im, x0, y0, n, r=3):
    """Include the soft edge pixels (alpha < 20) around a blob."""
    s = set(pts)
    for (x, y) in pts:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                nx, ny = x + dx, y + dy
                if x0 <= nx < x0 + n and y0 <= ny < y0 + n:
                    s.add((nx, ny))
    return s

def main():
    base = Image.open(sys.argv[1]).convert("RGBA")
    mouth = Image.open(sys.argv[2]).convert("RGBA")
    n = base.width // 4
    bp, mp = base.load(), mouth.load()
    for c in range(16):
        x0, y0 = (c % 4) * n, (c // 4) * n
        old = mouth_blobs(base, x0, y0, n)
        new = mouth_blobs(mouth, x0, y0, n)
        for pts in old:
            for p in grow(pts, base, x0, y0, n):
                bp[p] = (bp[p][0], bp[p][1], bp[p][2], 0)
        for pts in new:
            for p in grow(pts, mouth, x0, y0, n):
                if mp[p][3] > 0:
                    bp[p] = mp[p]
        print(c, "cleared", len(old), "mouth blob(s), pasted", len(new))
    base.save(sys.argv[3])


if __name__ == "__main__":
    main()
