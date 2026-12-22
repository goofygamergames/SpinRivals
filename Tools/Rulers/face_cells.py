"""Face cells for the world rulers on the base figure, from the base instead of each model's face island.

Every world ruler is drawn on the same base body (Docs/Styleguide/character-style.md, the base world figure), so the
face sits at the same height above the feet and has the same size for all of them, in pixels of the 2D front. Only
the total height differs (hats, crowns, hair), and the 3D model is scaled to height 1 from feet to top. So:
    cy = BASE_CY * base_height / height,   size = BASE_S * base_height / height
with the heights measured on the cut-outs Tripo was given (alpha), and BASE_CY / BASE_S the base model's own cell
(WorldBase_World_Face.json, checked by eye in Unity). Writes Tools/Rulers/world_face_cells.json.
Usage: python Tools/Rulers/face_cells.py
"""
import json, glob, os
import numpy as np
from PIL import Image

G = "UnityCliGeneratedAssets/Generations/rulers/faceless"
BASE = json.load(open("Assets/Art/Characters/Rulers/WorldBase/WorldBase_World_Face.json"))

def height(path):
    a = np.array(Image.open(path))[..., 3] > 128
    ys = np.nonzero(a.any(1))[0]
    return int(ys[-1] - ys[0]), int(ys[-1]), int(ys[0])

hb, fb, tb = height(f"{G}/base-world-faceless-3d-cut.png")
out = {"comment": __doc__.strip().splitlines()[0], "base": dict(height=hb, feet=fb, top=tb, cy=BASE["centreY"], size=BASE["size"])}
for p in sorted(glob.glob(f"{G}/*-world-faceless-3d-cut.png")):
    k = os.path.basename(p).split("-")[0]
    if k == "base": continue
    h, f, t = height(p)
    out[k] = dict(height=h, feet=f, top=t, cy=round(BASE["centreY"] * hb / h, 3), size=round(BASE["size"] * hb / h, 3))
    # The skin colour at the face centre of the faceless render: prep_model.py seeds the face mask on it.
    im = np.array(Image.open(p).convert("RGB"), dtype=np.float32) / 255
    a = np.array(Image.open(p))[..., 3] > 128
    xs = np.nonzero(a[f - int(0.5 * hb)])[0]
    cx, cyp = int((xs[0] + xs[-1]) / 2), int(f - BASE["centreY"] * hb)
    out[k]["skin"] = [round(float(x), 3) for x in np.median(im[cyp - 12:cyp + 13, cx - 12:cx + 13].reshape(-1, 3), axis=0)]
json.dump(out, open("Tools/Rulers/world_face_cells.json", "w"), indent=1)
for k, v in out.items():
    if k not in ("comment",): print(k, v)
