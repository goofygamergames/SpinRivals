"""Writes avatar prompt 1 (2D battle concept) for every ruler in roster.py, under the 2D style lock in
Docs/Styleguide/character-style.md: both style anchors attached, the anchors' style paragraph word for word, the same
view and framing. Prints the ruler keys it wrote."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from roster import ROSTER

P = "UnityCliGeneratedAssets/Prompts"
_TARN = open(f"{P}/avatar-tarn-battle-01-concept-v1.txt", encoding="utf-8").read().split("\n\n")[1]
# The anchors' style paragraph with its face sentences replaced by the game's dot face (2026-12-21, Jelmer: "use the dot
# face design for the 2d characters"): the 2D concept shows the face the ruler wears in the game.
STYLE = _TARN[:_TARN.index("The face, most important:")] + (
    "The face, most important: the game's dot face, exactly like the attached images: a smooth, glossy toy-like head with "
    "no drawn facial structure (no shaded nose, no shaded lips, no eye sockets, no cheekbones); the eyes two small solid glossy "
    "black dots, vertical ovals, with no eye whites, no iris and no colour, each with one round white shine at the top left, set "
    "wide apart at mid-face; the eyebrows short, thick, gently curved black dashes well above the eyes; the mouth a small simple "
    "dark curved line, low on the face (a small dark open shape with a tongue when the pose calls for laughing); the nose only "
    "the faintest tiny hint. {FACE_EXTRA} " ) + _TARN[_TARN.index("Bright, warm, saturated colours."):]
FACE_EXTRA = {
    "female": "Two short curved black lash flicks at the outer top corner of each eye, and two soft flat pink blush ovals on the cheeks.",
    "male": "No lashes and no blush; no face paint unless the description names it.",
}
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
       "the dot face of the attached images: solid black dot eyes with one white shine, thick dash brows, a small line mouth{lashes}; "
       "higher detail than a simple cartoon but still chunky; plain flat #CECECE grey background edge to edge.")
VERSION = {k: "v2" for k in ROSTER}; VERSION["kaveh"] = "v3"; VERSION["zahra"] = "v3"
for _k in ("sakuya", "longwei", "zahra", "sundi", "rajan", "margaux", "fergus", "sigrun", "ragnvald", "vasilisa"): VERSION[_k] = "v5"   # stereotype redesign, 2026-12-21
VERSION["theron"] = "v3"   # v3: fair skin (v2 came out tan)
VERSION["corvin"] = "v3"   # v3: black hair and beard, weathered brown and faded red palette (Jelmer)
# v3: softened after three blocks  # v2: the dot face

import re
def face_desc(d):
    """The description blocks describe painted eyes, brows and lips; in a dot-face concept those become the dot face."""
    d = re.sub(r"(large |big |small |narrow |bright |warm |kind |fierce |calm |twinkling )*[^,.;]*?\beyes\b[^,.;]*", " the dot-face eyes", d, count=1)
    d = re.sub(r"(thin |thick |straight |bushy |arched |light |pale |soft )+[^,.;]*?\beyebrows\b[^,.;]*", " the dot-face brows", d, count=1)
    return re.sub(r"  +", " ", d)

only = sys.argv[1:]
for key, r in ROSTER.items():
    if only and key not in only: continue
    tall = " (the exaggerated headwear may rise higher, as its one trait)" if any(w in r["trait"] for w in ("crown", "hat", "headdress", "turban", "helm")) else ""
    text = "\n\n".join([HEAD.format(pose=r["pose"]), STYLE.format(FACE_EXTRA=FACE_EXTRA[r["sex"]]), face_desc(r["desc"]), TAIL,
                        KEY.format(lashes=", lash flicks and pink blush ovals" if r["sex"] == "female" else ", no blush", expr=r["expr"], build=r["build"], tall=tall, details=r["details"])]) + "\n"
    base = f"{P}/avatar-{key}-battle-01-concept-{VERSION.get(key, 'v1')}"
    open(base + ".txt", "w", encoding="utf-8").write(text)
    json.dump({"prompt": text, "aspect_ratio": "3:4", "resolution": "2K"}, open(base + ".params.json", "w"))
    print(key)
