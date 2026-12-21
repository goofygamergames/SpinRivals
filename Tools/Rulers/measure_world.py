"""Measures a 2D world (chibi) concept on the flat #CECECE background: the dot eyes (two solid black blobs with a white
shine, side by side in the upper part of the figure), the feet line (lowest figure pixel) and the figure's width.
Usage: python measure_world.py img... [--json]. Prints eye spacing, eye line and feet line in pixels of a 2048 canvas."""
import sys, json
import numpy as np
from PIL import Image
from collections import deque

def blobs(mask):
    h, w = mask.shape; seen = np.zeros_like(mask, bool); out = []
    ys, xs = np.nonzero(mask)
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]: continue
        q = deque([(y0, x0)]); seen[y0, x0] = True; pts = []
        while q:
            y, x = q.popleft(); pts.append((y, x))
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                yy, xx = y+dy, x+dx
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True; q.append((yy, xx))
        p = np.array(pts); out.append(dict(n=len(p), y=p[:,0].mean(), x=p[:,1].mean(), h=np.ptp(p[:,0])+1, w=np.ptp(p[:,1])+1))
    return out

def measure(path, S=512):
    im = Image.open(path).convert("RGB"); W0 = im.width
    a = np.asarray(im.resize((S, S)), dtype=int)
    bg = np.abs(a - [206, 206, 206]).max(2) < 14
    fig = ~bg; ys = np.nonzero(fig.any(1))[0]; top, feet = ys[0], ys[-1]
    dark = (a @ [0.3, 0.59, 0.11]) < 50   # glossy black or very dark brown dot eyes
    # eyes: dark blobs, roughly as tall as wide or taller, not too big, in the upper 65% of the figure
    cand = [b for b in blobs(dark) if 6 <= b["n"] <= 900 and b["h"] >= 0.02*S and b["n"] >= 0.45*b["h"]*b["w"] and b["h"] >= 0.8*b["w"] and b["h"] <= 3.2*b["w"] and b["y"] < top + 0.65*(feet-top)]
    best = None
    for i in range(len(cand)):
        for j in range(i+1, len(cand)):
            p, q = cand[i], cand[j]
            if abs(p["y"]-q["y"]) > 0.35*max(p["h"], q["h"]): continue
            if abs(p["n"]-q["n"]) > 0.6*max(p["n"], q["n"]): continue
            d = abs(p["x"]-q["x"])
            if not (2.5*max(p["w"], q["w"]) < d < 0.45*S): continue
            mx = (p["x"]+q["x"])/2
            if abs(mx - S/2) > 0.25*S: continue   # the face is drawn near the centre; skips a pet's or a prop's eye
            score = -abs(p["n"]-q["n"]) - 3*abs(p["y"]-q["y"]) + 0.2*min(p["n"], q["n"]) - 0.5*abs(mx - S/2)
            if best is None or score > best[0]: best = (score, p, q)
    k = W0 / S
    r = dict(file=path, feet=round(feet*k), top=round(top*k))
    if best:
        _, p, q = best
        r.update(eye_spacing=round(abs(p["x"]-q["x"])*k), eye_y=round((p["y"]+q["y"])/2*k), eye_x=round((p["x"]+q["x"])/2*k),
                 eye_h=round(max(p["h"], q["h"])*k))
        r["body"] = round((feet*k - r["eye_y"]) / r["eye_spacing"], 2)   # eye line to feet, in eye spacings
    return {k: (v.item() if hasattr(v, "item") else v) for k, v in r.items()}

if __name__ == "__main__":
    for f in sys.argv[1:]:
        if f.startswith("--"): continue
        r = measure(f); print(json.dumps(r) if "--json" in sys.argv else r)
