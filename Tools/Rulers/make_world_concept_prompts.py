"""Writes world avatar prompt 1 (2D chibi world concept) for every ruler in roster.py, under the 2D style lock with the
dot face: attach the ruler's approved battle concept (who) and the two world style anchors (how). Prints the keys."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from roster import ROSTER

P = "UnityCliGeneratedAssets/Prompts"
TARN = open(f"{P}/avatar-tarn-world-01-concept-v1.txt", encoding="utf-8").read().split("\n\n")
HEAD = ("Game character concept art, square 1:1: the ruler character from the first attached design redrawn as one single small chibi "
        "figure for the open world of a mobile game, full body from head to feet, seen from the front and slightly above, turned very "
        "slightly to the left. The first attached image only shows who the character is (hair, colours, crown, costume and props): do not "
        "copy its painting style, its level of detail or its proportions. The second and third attached images show the look to match, "
        "other characters: copy their chibi proportions, drawing style, line weight, shading and dot face exactly, not their characters, "
        "colours or costumes. Centred, filling about 75 percent of the image height, with a clear margin all round. Plain flat solid grey "
        "background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.")
style = TARN[1]
FACE = ("A flat, graphic face drawn on the round head like a crisp decal, the game's dot face exactly like the second and third attached "
        "images: two small solid glossy black dot eyes, vertical ovals with no whites, no iris and no colour, each with one round white "
        "shine at the top left, set wide apart; short thick black dash eyebrows; the nose only a tiny soft shadow; a small simple dark line "
        "mouth; {extra} no sculpted or shaded facial features.")
EXTRA = {"female": "two short lash flicks at the outer corner of each eye and flat pink blush ovals;",
         "male": "no lashes and no blush; no face paint unless the description names it;"}
style = re.sub(r"A flat, graphic face drawn.*?no sculpted or shaded facial features\.", "{FACE}", style)
TAIL = "No other characters, no scene, no pedestal, no ground, no shadow, no text, no effects."
KEY = ("Key points to get right: exactly one character; a chibi about two and a half heads tall with a very large round head and a tiny "
       "body; simple smooth shapes like a cute vinyl toy, drawn as a clean 2D illustration, not a 3D render; the dot face of the attached "
       "chibi images (solid black dot eyes with one white shine, thick dash brows, a small line mouth{lashes}); no texture and no small "
       "ornaments; instantly recognisable as the first attached battle design: {details}; {expr}; plain flat #CECECE grey background edge to edge.")
V_BATTLE = {k: ("v3" if k == "kaveh" else "v4" if k == "zahra" else "v2") for k in ROSTER}

def world_desc(r):
    return (f"{r['title']}, a {r['arch'][0].lower() + r['arch'][1:]} whose colour is {r['colour']}, as a tiny chibi figure. "
            f"{r['trait'][0].upper() + r['trait'][1:]} as the one exaggerated trait, kept big. The main shapes, simplified: {r['details']}. "
            f"Leave out jewellery, trim and anything smaller than a hand. Pose, simplified for the chibi: {r['pose']}.")

only = sys.argv[1:]
for k, r in ROSTER.items():
    if only and k not in only: continue
    text = "\n\n".join([HEAD, style.format(FACE=FACE.format(extra=EXTRA[r["sex"]])), world_desc(r), TAIL,
                        KEY.format(lashes=", lash flicks and pink blush" if r["sex"] == "female" else ", no blush",
                                   details=r["details"], expr=r["expr"])]) + "\n"
    base = f"{P}/avatar-{k}-world-01-concept-v1"
    open(base + ".txt", "w", encoding="utf-8").write(text)
    json.dump({"prompt": text, "aspect_ratio": "1:1", "resolution": "2K"},
              open(base + ".params.json", "w"))
    print(k, f"UnityCliGeneratedAssets/Generations/rulers/avatar-{k}-battle-01-concept-{V_BATTLE[k]}.png")
