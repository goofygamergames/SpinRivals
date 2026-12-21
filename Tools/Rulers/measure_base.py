"""Measures the base world figure (or a ruler drawn onto it): the figure mask is everything not reached by a flood fill of
the flat #CECECE background from the image border, so light grey clothes are not mistaken for background.
Writes Tools/Rulers/base_world_spec.json with --write and redraws the guide image."""
import sys, json
import numpy as np
from collections import deque
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, __import__("os").path.dirname(__file__))
from measure_world import measure

def figure_mask(a, tol=10):
    bg = np.abs(a - [206, 206, 206]).max(2) < tol
    H, W = bg.shape; seen = np.zeros_like(bg); q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if bg[y, x] and not seen[y, x]: seen[y, x] = 1; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if bg[y, x] and not seen[y, x]: seen[y, x] = 1; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and bg[yy, xx] and not seen[yy, xx]: seen[yy, xx] = 1; q.append((yy, xx))
    return ~seen.astype(bool)

def measure_base(path):
    a = np.asarray(Image.open(path).convert("RGB").resize((2048, 2048)), dtype=int); fig = figure_mask(a)
    ys, xs = np.nonzero(fig); m = measure(path)
    col = fig[:, 1024]; crotch = next((y for y in range(1300, 1950) if not col[y]), None)
    L, R = int(xs.min()), int(xs.max())
    return dict(skull_top=int(ys.min()), eye_line=m.get("eye_y"), eye_gap=m.get("eye_spacing"), crotch=crotch, feet=int(ys.max()),
                hand_left=[L, int(np.nonzero(fig[:, L])[0].mean())], hand_right=[R, int(np.nonzero(fig[:, R])[0].mean())])

if __name__ == "__main__":
    r = measure_base(sys.argv[1]); print(json.dumps(r))
    if "--write" in sys.argv:
        r.update(version=2, head_scale_vs_v1=1.12, chin=1108)
        json.dump(r, open("Tools/Rulers/base_world_spec.json", "w"), indent=1)
        g = Image.open(sys.argv[1]).convert("RGB"); d = ImageDraw.Draw(g); F = ImageFont.truetype("arial.ttf", 34)
        for y, lab, c in [(r["skull_top"], "skull top", (200, 0, 0)), (r["eye_line"], "eye line", (0, 150, 0)), (1108, "chin", (200, 0, 0)),
                          (r["crotch"], "crotch", (200, 0, 200)), (r["feet"], "feet", (0, 90, 255))]:
            d.line([(0, y), (2048, y)], fill=c, width=4); d.text((10, y - 40), f"{lab} {y}", fill=c, font=F)
        for x, y in (r["hand_left"], r["hand_right"]): d.ellipse([x - 30, y - 30, x + 30, y + 30], outline=(255, 120, 0), width=6)
        d.line([(1024, 0), (1024, 2048)], fill=(120, 120, 120), width=2)
        g.save("Docs/Styleguide/images/avatars/base-world-apose-guide.png")
