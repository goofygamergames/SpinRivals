"""Writes world avatar prompt 1 (2D chibi world concept) for every ruler in roster.py, under the 2D style lock with the
dot face: attach the ruler's approved battle concept (who) and the two world style anchors (how). Prints the keys."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from roster import ROSTER

P = "UnityCliGeneratedAssets/Prompts"
TARN = open(f"{P}/avatar-tarn-world-01-concept-v1.txt", encoding="utf-8").read().split("\n\n")
HEAD_GUIDE = ("Game character concept art, square 1:1. Redraw the first attached image, a plain grey mannequin on a grey background, "
        "as the ruler character from the second attached design: dress and draw over the mannequin so the character's head lands exactly "
        "on the mannequin's head (same size, same place, the dot eyes exactly on the mannequin's two black eyes), the body exactly over "
        "the mannequin's body and the feet on the mannequin's feet. Keep the head and body that size even when a hat, crown or prop makes "
        "the figure taller or wider. The mannequin must not show anywhere in the result. One single small chibi figure for the open world "
        "of a mobile game, full body, seen from the front and slightly above, turned very slightly to the left. The second attached image "
        "only shows who the character is (hair, colours, crown, costume and props): do not copy its painting style, its level of detail "
        "or its proportions. The third and fourth attached images show the look to match, other characters: copy their drawing style, "
        "line weight, shading and dot face exactly, not their characters, colours or costumes. Plain flat solid grey background in exactly "
        "one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.")
HEAD = ("Game character concept art, square 1:1: the ruler character from the first attached design redrawn as one single small chibi "
        "figure for the open world of a mobile game, full body from head to feet, seen from the front and slightly above, turned very "
        "slightly to the left. The first attached image only shows who the character is (hair, colours, crown, costume and props): do not "
        "copy its painting style, its level of detail or its proportions. The second and third attached images show the look to match, "
        "other characters: copy their chibi proportions, drawing style, line weight, shading and dot face exactly, not their characters, "
        "colours or costumes. The fourth attached image is a size guide only, a plain grey mannequin: match its head size, eye line, body size and feet line exactly, but never draw the mannequin itself. Plain flat solid grey "
        "background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.")
style = TARN[1].replace("About two and a half heads tall", "About two heads tall")
FACE = ("A flat, graphic face drawn on the round head like a crisp decal, the game's dot face exactly like the second and third attached "
        "images: two small solid glossy black dot eyes, vertical ovals with no whites, no iris and no colour, each with one round white "
        "shine at the top left, set wide apart; short thick black dash eyebrows; the nose only a tiny soft shadow; a small simple dark line "
        "mouth; {extra} no sculpted or shaded facial features.")
EXTRA = {"female": "two short lash flicks at the outer corner of each eye and flat pink blush ovals;",
         "male": "no lashes and no blush; no face paint unless the description names it;"}
style = re.sub(r"A flat, graphic face drawn.*?no sculpted or shaded facial features\.", "{FACE}", style)
SIZE = ("Fixed proportions, the same for every ruler, exactly like the fourth attached size guide and the two attached chibi "
        "characters: the head itself (the skull and face, not the hair, hat, crown or helmet) is huge, about one third of the image wide "
        "and wider than the shoulders; the body from the chin down to the soles of the feet is no taller than the head itself, so the "
        "whole figure is only two heads tall; the two dot eyes sit a little below the middle of the head, slightly above the centre of "
        "the image, with a gap between them as wide as the face's middle third; the feet stand near the bottom edge with a small margin. "
        "Hats, crowns, hair and props may reach above or beside the head but never make the head or body smaller; keep the head centred "
        "left to right. Never draw the grey mannequin of the size guide.")
TAIL = "No other characters, no scene, no pedestal, no ground, no shadow, no text, no effects."
KEY = ("Key points to get right: exactly one character; a chibi about two heads tall with a very large round head and a tiny "
       "body, the head about one third of the image wide and the body below the chin no taller than the head, exactly as the size guide; simple smooth shapes like a cute vinyl toy, drawn as a clean 2D illustration, not a 3D render; the dot face of the attached "
       "chibi images (solid black dot eyes with one white shine, thick dash brows, a small line mouth{lashes}); no texture and no small "
       "ornaments; instantly recognisable as the first attached battle design: {details}; {expr}; plain flat #CECECE grey background edge to edge.")
V_BATTLE = {k: ("v3" if k == "kaveh" else "v4" if k == "zahra" else "v2") for k in ROSTER}

# world-only fixes: Morwen's glowing arrow was blocked three times on the output (2026-12-21)
# Altan: in five takes her face stayed small inside the tall fur hat, so the world version wears a crown (Jelmer, 2026-12-21)
OVERRIDE_ALTAN = dict(trait="a bright golden crown with two little gilded wings at the sides, sitting on top of her round head, her face fully open",
    details="a small golden crown with two little gilded wings and a turquoise band, no hat and no fur brim; two long black braids with turquoise beads; "
            "a warm-orange quilted coat with turquoise trim; tall red boots with upturned toes; the golden eagle on her arm")
OVERRIDE = {"altan": OVERRIDE_ALTAN, "morwen": dict(pose="standing straight and light on her feet, the tall longbow held upright in one hand, the other hand raised in a friendly wave",
                           details="an enormous carved longbow taller than she is; a long copper-blonde plait with silver rings; a moss-green hooded cloak with silver knotwork; a moonstone circlet")}
REWORD = os.environ.get("REWORD") == "1"   # v4: no "mannequin"/"dress" wording (Morwen and Kaveh were blocked with v3)
GUIDE_FIRST = os.environ.get("GUIDE_FIRST") == "1" or REWORD
VERSION = os.environ.get("VER") or ("v4" if REWORD else "v3" if GUIDE_FIRST else "v2")
HEAD_V4 = ("Game character concept art, square 1:1. The first attached image is a layout template: a simple grey placeholder shape "
        "that marks where the head, the two eyes, the torso and the feet go. Draw the ruler character from the second attached design "
        "in exactly that layout: the character's round head the same size and in the same place as the template's round head, the two "
        "dot eyes exactly on the template's two black dots, the torso over the template's torso and the feet on the template's feet. "
        "Keep the head and torso that size even when a hat, crown or prop makes the figure taller or wider. Nothing of the grey template "
        "remains visible in the result. One single small chibi figure for the open world of a mobile game, full length, seen from the "
        "front and slightly above, turned very slightly to the left. The second attached image only shows who the character is (hair, "
        "colours, crown, costume and props): do not copy its painting style, its level of detail or its proportions. The third and "
        "fourth attached images show the look to match, other characters: copy their drawing style, line weight, shading and dot face "
        "exactly, not their characters, colours or costumes. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, "
        "206, 206), even from edge to edge, with nothing else on it.")
# per-ruler fixes for v4 (flagged in v3, 2026-12-21): tall headwear shrank the head or was cut off; Altan's body came out too tall
FIT = {"vasilisa": "Her tall kokoshnik headdress is kept low and compact, no taller than half her head, so it fits inside the image with a margin above.",
       "xochitl": "Her feather headdress is kept low and compact, the feathers fanning out sideways rather than up, no taller than half her head, so it fits inside the image with a margin above.",
       "aldebert": "The pushed-up helmet and its plume are kept low and compact, the plume curling back rather than straight up, so they fit inside the image with a margin above; his legs are short but reach the template's feet.",
       "altan": "Her fur hat is kept low and compact; her coat and legs are short and stubby so the whole body from chin to boots is no taller than her head, exactly the template's torso and feet.",
       "kaveh": "",
       # v4 round 2: Morwen's output kept getting blocked; say plainly she is a grown-up, fully clothed toy-like figure
       "morwen": "She is a grown-up queen drawn as a cute toy figure, fully clothed in her long hooded cloak and long dress, the bow simply held upright beside her."}
FIT["altan"] = ("Unlike the battle design she wears no hat in this version: only the small winged golden crown on her open round face, "
                "the face as wide as the template's head; her body from chin to boots no taller than her head.")
# v5 (2026-12-21): heads still 3 to 8% small under tall headwear; keep everything above the head within 300 px of the canvas top margin
FIT["rajan"] = ("His turban is small, round and snug, sitting close on his head, with only a short peacock feather at the front; "
                "his round face is big and wide, the face itself as wide as the template's head; his body short and stubby, chin to toes no taller than his head.")
FIT["xochitl"] = ("Her feather headdress is a short, low band with small feathers fanning out sideways, no taller than a quarter of her head; "
                  "her round face is big and wide, the face itself as wide as the template's head; her body chin to sandals no taller than her head.")
FIT["aldebert"] = ("His helmet is a small round cap sitting high on the back of his head with a small curled plume, no taller than a quarter of "
                   "his head, and his lance is shorter than he is; his round face is big and wide, the face itself as wide as the template's head; "
                   "his body short and stubby, chin to boots no taller than his head, the boots on the template's feet.")
FIT["altan_hat"] = ("Her round face is big and wide, filling the whole opening of a small, close-fitting fur hat, the face itself as wide as the "
                "template's head; her coat and legs are short and stubby so the body from chin to boots is no taller than her head.")
FIT["aldebert"] = ("His round face is big and wide, the face itself as wide as the template's head, the helmet only a small cap sitting high "
                   "on top with a short curled plume; his body is short and stubby, chin to boots no taller than his head, the boots on the template's feet.")
# FRONT=1: world avatar prompt 2a, the front view in a pose, drawn from the ruler's approved world concept (2026-12-21)
FRONT = os.environ.get("FRONT") == "1"
if FRONT:
    REWORD = GUIDE_FIRST = True
    VERSION = os.environ.get("VER") or "v1"
    HEAD_V4 = (HEAD_V4.replace("seen from the front and slightly above, turned very slightly to the left",
                               "seen straight from the front at eye level, facing the viewer squarely, head, shoulders, hips and feet square "
                               "to the camera, not turned to either side")
               .replace("The second attached image only shows who the character is (hair, colours, crown, costume and props): do not copy "
                        "its painting style, its level of detail or its proportions.",
                        "The second attached image is this character's own approved world design, drawn from a slight three-quarter angle: "
                        "keep exactly the same character, face, hair, colours, crown, costume, props, drawing style and proportions, only "
                        "turn the whole figure to face straight front."))
# FRONT v2 (Morwen, blocked four times with v1): no body-part wording ("hips", "torso"); she is described by clothes and props
if FRONT and os.environ.get("VER") == "v2":
    HEAD_V4 = (HEAD_V4.replace("head, shoulders, hips and feet square to the camera, not turned to either side", "the whole figure turned to face the viewer")
                      .replace("the torso over the template's torso", "the cloak and dress over the template's middle shape")
                      .replace("Keep the head and torso that size", "Keep the head that size"))
    FIT["morwen"] = ("She is a grown-up queen drawn as a cute toy figure, wearing her long hooded green cloak closed over a long "
                     "checked dress down to her boots, the tall bow held upright at her side, the other hand waving.")
if GUIDE_FIRST:
    HEAD = HEAD_V4 if REWORD else HEAD_GUIDE
    FACE = FACE.replace("second and third attached", "third and fourth attached")
    KEY = KEY.replace("the first attached battle design", "the second attached battle design").replace("exactly as the size guide", "exactly the first attached template's head and torso" if REWORD else "exactly the first attached mannequin's head and body")
    SIZE = SIZE.replace("the fourth attached size guide", "the first attached layout template" if REWORD else "the first attached mannequin").replace("Never draw the grey mannequin of the size guide.", "Nothing of the grey template shows." if REWORD else "Never show the mannequin.")

def world_desc(r):
    return (f"{r['title']}, a {r['arch'][0].lower() + r['arch'][1:]} whose colour is {r['colour']}, as a tiny chibi figure. "
            f"{r['trait'][0].upper() + r['trait'][1:]} as the one exaggerated trait, kept big. The main shapes, simplified: {r['details']}. "
            f"Leave out jewellery, trim and anything smaller than a hand. Pose, simplified for the chibi: {r['pose']}.")

only = sys.argv[1:]
for k, r in ROSTER.items():
    if only and k not in only: continue
    r = {**r, **OVERRIDE.get(k, {})}
    text = "\n\n".join([HEAD, style.format(FACE=FACE.format(extra=EXTRA[r["sex"]])), world_desc(r) + ((' ' + FIT.get(k, '')) if REWORD and FIT.get(k) else ''), SIZE, TAIL,
                        (KEY.replace("instantly recognisable as the second attached battle design", "the same character as the second attached world design, seen straight from the front") if FRONT else KEY).format(lashes=", lash flicks and pink blush" if r["sex"] == "female" else ", no blush",
                                   details=r["details"], expr=r["expr"])]) + "\n"
    base = f"{P}/avatar-{k}-world-02-front-{VERSION}" if FRONT else f"{P}/avatar-{k}-world-01-concept-{VERSION}"
    open(base + ".txt", "w", encoding="utf-8").write(text)
    json.dump({"prompt": text, "aspect_ratio": "1:1", "resolution": "2K"},
              open(base + ".params.json", "w"))
    print(k, f"UnityCliGeneratedAssets/Generations/rulers/avatar-{k}-battle-01-concept-{V_BATTLE[k]}.png")
