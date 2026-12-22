"""Side-by-side sheets of the Tripo multi-view world models.

python Tools/Rulers/multiview_sheet.py [--out Logs/CharacterChecks]
Renders each <key>-world-multiview.glb with `unity ai preview --png --views turntable --ground off`
(cached in Logs/CharacterChecks/multiview_tt/) and writes two sheets: the front of every model,
and every model at 0, 90, 180 and 270 degrees.
"""
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
M = os.path.join(ROOT, "UnityCliGeneratedAssets/Generations/rulers/multiview")
OUT = os.path.join(ROOT, "Logs/CharacterChecks")
TT = os.path.join(OUT, "multiview_tt")
TILE = {0: (0, 0), 90: (640, 0), 180: (0, 240), 270: (640, 240)}  # turntable grid: 320x240 tiles, 4 columns

def turntable(key):
    dst = os.path.join(TT, key + ".png")
    glb = os.path.join(M, key + "-world-multiview.glb")
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(glb):
        return dst
    r = subprocess.run(["unity", "ai", "preview", glb, "--png", "--views", "turntable", "--ground", "off", "--format", "json"],
                       capture_output=True, text=True, shell=(os.name == "nt"))
    import re
    found = re.findall(r'"([^"]*turntable\.png)"', r.stdout)
    if not found:
        raise RuntimeError(f"no turntable for {key}: {r.stdout[-400:]} {r.stderr[-400:]}")
    src = found[-1].replace("\\\\", "\\")
    shutil.copy(src, dst)
    return dst

def tile(img, ang, size=300):
    x, y = TILE[ang]
    return img.crop((x + 60, y + 22, x + 260, y + 222)).resize((size, size), Image.LANCZOS)

def label(im, text):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype("arial.ttf", 22)
    except OSError: f = None
    d.rectangle((0, im.height - 30, im.width, im.height), fill=(28, 28, 32))
    d.text((8, im.height - 27), text, fill=(235, 235, 235), font=f)

def main():
    os.makedirs(TT, exist_ok=True)
    keys = sorted(f[:-len("-world-multiview.glb")] for f in os.listdir(M) if f.endswith("-world-multiview.glb"))
    keys = [k for k in keys if k != "base"] + (["base"] if "base" in keys else [])
    tts = {k: Image.open(turntable(k)).convert("RGB") for k in keys}
    cols = 9; rows = (len(keys) + cols - 1) // cols
    s = Image.new("RGB", (cols * 300, rows * 300), (28, 28, 32))
    for i, k in enumerate(keys):
        t = tile(tts[k], 0); label(t, k.capitalize()); s.paste(t, ((i % cols) * 300, (i // cols) * 300))
    s.save(os.path.join(OUT, "multiview_models_front.png"))
    s = Image.new("RGB", (8 * 220, ((len(keys) + 1) // 2) * 220), (28, 28, 32))
    for i, k in enumerate(keys):
        for j, a in enumerate((0, 90, 180, 270)):
            t = tile(tts[k], a, 220)
            if j == 0: label(t, k.capitalize())
            s.paste(t, (((i % 2) * 4 + j) * 220, (i // 2) * 220))
    s.save(os.path.join(OUT, "multiview_models_turnaround.png"))
    for k in keys:  # one strip per model, for Asset Review
        st = Image.new("RGB", (4 * 300, 300), (28, 28, 32))
        for j, a in enumerate((0, 90, 180, 270)):
            st.paste(tile(tts[k], a), (j * 300, 0))
        st.save(os.path.join(TT, k + "_strip.png"))
    print(len(keys), "models")

if __name__ == "__main__":
    main()
