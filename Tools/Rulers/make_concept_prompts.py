"""Writes avatar prompt 1 (2D battle concept) for every ruler in roster.py, under the 2D style lock in
Docs/Styleguide/character-style.md: both style anchors attached, the anchors' style paragraph word for word, the same
view and framing. Prints the ruler keys it wrote."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from roster import ROSTER

P = "UnityCliGeneratedAssets/Prompts"
STYLE = open(f"{P}/avatar-tarn-battle-01-concept-v1.txt", encoding="utf-8").read().split("\n\n")[1]
HEAD = ("Game character concept art, portrait 3:4: one single cartoon ruler character for a mobile game, full body from head to feet, "
        "in a three-quarter view turned slightly to the left, in an expressive idle-action pose: {pose}. The two attached images only show "
        "the look to match, other characters: copy their drawing style, line weight, finish, shading and face style exactly, not their "
        "characters, colours or costumes. Centred, filling about 80 percent of the image height, with a clear margin all round. The face is "
        "clearly visible and large enough to read every detail. Plain flat solid grey background in exactly one colour, #CECECE "
        "(RGB 206, 206, 206), even from edge to edge, with nothing else on it.")
TAIL = "No other characters, no table, no throne, no scene, no ground, no shadow, no effects or sparkles, no text."
KEY = ("Key points to get right: exactly one character, full body, three-quarter view, the face detailed, expressive and pleasant: {expr}; "
       "slim youthful anime-figure proportions, about six heads tall, a slightly large head, long slender limbs, small neat hands and feet, "
       "not realistic and not a chibi{build}; hair, hat and crown together no more than half a head above the top of the head{tall}; {details}; "
       "the same flat printed face style as the attached images (flat eyes with a thick upper lash line, blush ovals, no shaded nose or lips); "
       "higher detail than a simple cartoon but still chunky; plain flat #CECECE grey background edge to edge.")
VERSION = {"kaveh": "v2"}  # per ruler; v1 if not listed

only = sys.argv[1:]
for key, r in ROSTER.items():
    if only and key not in only: continue
    tall = " (the exaggerated headwear may rise higher, as its one trait)" if any(w in r["trait"] for w in ("crown", "hat", "headdress", "turban", "helm")) else ""
    text = "\n\n".join([HEAD.format(pose=r["pose"]), STYLE, r["desc"], TAIL,
                        KEY.format(expr=r["expr"], build=r["build"], tall=tall, details=r["details"])]) + "\n"
    base = f"{P}/avatar-{key}-battle-01-concept-{VERSION.get(key, 'v1')}"
    open(base + ".txt", "w", encoding="utf-8").write(text)
    json.dump({"prompt": text, "aspect_ratio": "3:4", "resolution": "2K"}, open(base + ".params.json", "w"))
    print(key)
