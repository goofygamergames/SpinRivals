"""Puts a 2D world concept on the World proportion standard (style guide, World avatar prompt 1): scales it so the dot
eyes are 330 px apart (centre to centre) and moves it so their midpoint lands on (1024, 800) of the 2048 canvas, on the
flat #CECECE background. Reports the feet line after the move and flags images to regenerate: feet outside 1880 +/- 70
(body the wrong size for the head) or figure pixels pushed off the canvas.
Usage: python normalize_world.py in.png out.png [--json]"""
import sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, __import__("os").path.dirname(__file__))
from measure_world import measure

S, GAP, EYE = 2048, 330, (1024, 800)
FEET, FEET_TOL = 1880, 70
HEAD_TOL = 0.08   # the head may be up to 8% smaller than standard so a tall hat fits
BG = (206, 206, 206)

def normalize(src, dst):
    m = measure(src)
    if "eye_spacing" not in m: return dict(file=src, ok=False, reason="no eyes found")
    im = Image.open(src).convert("RGB")
    k = S / im.width
    ex, ey, gap = m["eye_x"] * k, m["eye_y"] * k, m["eye_spacing"] * k
    im = im.resize((S, S), Image.LANCZOS)
    s = GAP / gap
    # a tall hat or hairdo may stick out at the top: shrink by up to HEAD_TOL so it fits, the eye line staying at 800
    a0 = np.asarray(im, dtype=int); ys0 = np.nonzero((np.abs(a0 - BG).max(2) >= 14).any(1))[0]
    top_after = EYE[1] - (ey - ys0[0]) * s
    if top_after < 8:
        s = max(s * (1 - HEAD_TOL), (EYE[1] - 8) / (ey - ys0[0]))
    big = im.resize((round(S * s), round(S * s)), Image.LANCZOS)
    ox, oy = round(EYE[0] - ex * s), round(EYE[1] - ey * s)
    out = Image.new("RGB", (S, S), BG); out.paste(big, (ox, oy))
    # figure pixels cut off at the canvas edge?
    a = np.asarray(big, dtype=int); fig = np.abs(a - BG).max(2) >= 14
    ys, xs = np.nonzero(fig)
    cut = [side for side, bad in (("top", ys.min() + oy < 0), ("bottom", ys.max() + oy >= S),
                                  ("left", xs.min() + ox < 0), ("right", xs.max() + ox >= S)) if bad]
    feet = round(m["feet"] * k * s + oy)
    out.save(dst)
    ok = abs(feet - FEET) <= FEET_TOL and not cut
    return dict(file=src, out=dst, scale=round(s, 3), head=round(s * gap / GAP, 3), feet=feet, cut=cut, ok=ok,
                reason="" if ok else ("body %+d px from the feet line" % (feet - FEET)) + (f"; cut {cut}" if cut else ""))

if __name__ == "__main__":
    r = normalize(sys.argv[1], sys.argv[2]); print(json.dumps(r) if "--json" in sys.argv else r)
