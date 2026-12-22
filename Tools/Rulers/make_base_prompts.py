"""Writes the world front A-pose prompt for every ruler drawn ONTO the shared base figure (decided 2026-12-21, Jelmer:
"the same head shape and size, the same arm length, leg length and where the groin is"). Attachments, in order: the base
figure (images/avatars/base-world-apose.png: the body to keep), then the ruler's approved battle concept (who).
Writes avatar-<key>-world-03-onbase-v1.txt/.params.json and prints "key battle-concept-path"."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from roster import ROSTER

P = "UnityCliGeneratedAssets/Prompts"; G = "UnityCliGeneratedAssets/Generations/rulers"; A = "Docs/Styleguide/images/avatars"
BATTLE = {k: f"{G}/avatar-{k}-battle-01-concept-v2.png" for k in ROSTER}
BATTLE.update({"kaveh": f"{G}/avatar-kaveh-battle-01-concept-v3.png", "zahra": f"{G}/avatar-zahra-battle-01-concept-v5.png",
               "theron": f"{G}/avatar-theron-battle-01-concept-v3.png", "corvin": f"{G}/avatar-corvin-battle-01-concept-v4.png",
               "tarn": f"{G}/avatar-tarn-battle-01-concept-v2.png", "elara": f"{A}/style-anchor-2d-queen.png"})
for k in ("sakuya", "longwei", "sundi", "rajan", "margaux", "fergus", "sigrun", "ragnvald", "vasilisa"):
    BATTLE[k] = f"{G}/avatar-{k}-battle-01-concept-v5.png"
HELD = {"morwen": "no bow and no arrow", "irenya": "no floating shield", "aldebert": "no lance", "sigrun": "no shield and no axe",
        "hyeon": "no turtle-dragon", "sakuya": "no foxfire", "longwei": "no compass", "altan": "no eagle", "kaveh": "no lion cub",
        "zahra": "no celestial globe", "konrad": "nothing held; the big golem gauntlet is worn on his right hand and stays on, open and flat",
        "xochitl": "no serpent", "sundi": "no kora", "vasilisa": "no firebird", "amaru": "no staff and no condor", "rajan": "no rain cloud",
        "ragnvald": "no oar and no ravens", "fergus": "no sword and no stag", "margaux": "no mirror and no butterflies",
        "rodrigo": "no astrolabe", "isolde": "no kraken and no spyglass", "kallista": "no bronze horse and no scroll",
        "corvin": "no anchor and no lantern", "theron": "no shield and no griffin", "elara": "no fan", "tarn": "no spear"}
HELD_WORDS = {"morwen": ["longbow", "arrow"], "irenya": ["shield"], "aldebert": ["lance"], "sigrun": ["shield", "axe"], "hyeon": ["turtle"],
              "sakuya": ["foxfire"], "longwei": ["compass"], "altan": ["eagle"], "kaveh": ["lion"], "zahra": ["globe"], "xochitl": ["serpent"],
              "sundi": ["kora"], "vasilisa": ["firebird"], "amaru": ["staff"], "rajan": ["rain cloud"], "ragnvald": ["oar", "ravens"],
              "fergus": ["claymore", "stag"], "margaux": ["mirror", "butterflies"], "rodrigo": ["astrolabe"], "isolde": ["kraken", "spyglass"],
              "kallista": ["horse", "scroll"], "corvin": ["anchor", "lantern"], "theron": ["shield", "griffin"]}
EXTRA = {  # rulers outside roster.py, and world-only changes
    "elara": dict(title="Queen Elara", sex="female", colour="deep royal purple with black",
                  details="very long glossy straight black hair falling to her waist; a slim silver tiara with a purple amethyst; a long black gown; a deep royal-purple cape with a high stiff collar; a silver pendant with a purple gem",
                  skin="warm pale peach skin"),
    "tarn": dict(title="King Tarn Wolfmantle", sex="male", colour="chestnut brown",
                 details="a wild black mane of hair in big spiky clumps  a crown-torc of bone and gold with small fang shapes; a huge grey wolf-pelt cloak over his shoulders with the wolf's head pushed back behind his head; a chestnut-brown leather jerkin with gold-studded straps; fur-wrapped leggings and leather boots",
                 skin="deep brown skin, no face paint"),
}
ALTAN_CROWN = ("a small golden crown with two little gilded wings and a turquoise band, no hat and no fur brim; two long black braids with "
               "turquoise beads; a warm-orange quilted coat with turquoise trim; tall red boots with upturned toes")

HEAD = ("Game character concept art, square 1:1, a clean flat 2D cartoon illustration of one cute chibi ruler for the open world of a mobile game. "
        "The first attached image is the base figure, and its body must stay exactly as it is: the same round head, the same head size and "
        "shape in the same place, the two dot eyes on the same line with the same spacing, the same ears, neck and shoulders, the same arm "
        "length and A-pose with the hands in the same place, the same waist, the same crotch height and leg length, and the same feet on the "
        "same line near the bottom edge; the same framing, drawing style, line weight and shading. Redraw that same figure as the ruler from "
        "the second attached image, which only shows who the character is: do not copy its painting style, its level of detail, its "
        "proportions or its pose. Give the base figure this ruler's skin colour, hair, headwear, clothes and shoes, on top of the "
        "unchanged base body.")
RULES = ("Hair, hats, crowns and helmets sit on and around the head and may reach beyond it, but the head itself keeps the "
         "base figure's shape and size. Long robes, gowns and coats: the waist stays at the base figure's waist, the hem ends just above the "
         "base figure's feet so the shoes show on the same line, and a wide skirt adds width but never length. The arms stay the base "
         "figure's length even in wide sleeves, the hands bare or gloved and open, flat and empty with the palms facing down. No facial hair: "
         "no beard, moustache, goatee, stubble or sideburns; the cheeks, jaw and chin are bare skin, even if the battle design has a beard.")
FACE = {"female": "The game's dot face exactly as on the base figure: two small solid glossy black dot eyes with one white shine, short thick dash "
                  "eyebrows, a small line mouth with a calm friendly smile, plus two short lash flicks at the outer corner of each eye and flat "
                  "pink blush ovals.",
        "male": "The game's dot face exactly as on the base figure: two small solid glossy black dot eyes with one white shine, short thick dash "
                "eyebrows, a small line mouth with a calm friendly smile; no lashes, no blush and no face paint."}
TAIL = ("Standing straight and symmetrical in the base figure's A-pose, facing the viewer straight on. Plain flat solid grey background, "
        "exactly #CECECE (RGB 206, 206, 206), edge to edge, with nothing else on it: no other characters, no props, no animals, no ground, "
        "no shadow, no text.")

def skin_of(desc):
    m = re.search(r", ([^,.]*\bskin\b[^,.]*)", desc)
    return m.group(1) if m else ""

def entry(k):
    if k in EXTRA: return EXTRA[k]
    r = ROSTER[k]; d = "; ".join(x for x in r["details"].split("; ") if not any(w in x for w in HELD_WORDS.get(k, [])))
    if k == "altan": d = ALTAN_CROWN
    skin = skin_of(r["desc"])
    if r["sex"] == "male": skin = re.sub(r" (with|and) (rosy cheeks|a little blush|strong blush)", "", skin)
    return dict(title=r["title"], sex=r["sex"], colour=r["colour"], details=d, skin=skin)

# v2 (2026-12-21): a few heads came out smaller than the base inside the outline; one sentence pins the face to the base face
PIN = ("The face is exactly the base figure's face: the same big round head outline, the two dot eyes exactly on the base figure's eyes "
       "and the same distance apart; headwear and hair go around and above that head, never shrinking it.")
FIT = {"margaux": ("Her rose-gold hair is kept low and compact around the base head, no taller than half the head. Her mint gown is a short, round "
                   "bell skirt like a chibi toy: the waist at the base figure's belt, the skirt flaring out and ending just below the base figure's "
                   "knees, so her legs and gold slippers show and stand exactly on the base figure's feet."),
       "hyeon": "His wide-brimmed hat sits on top of the base head, its brim wide but the head under it the base figure's full size.",
       "sakuya": "Her fox ears and blunt-fringed black hair sit on and around the base head, the face under the fringe the base figure's full size."}
SKIN_FIX = {"altan": "warm light-brown skin with rosy cheeks (not yellow)"}
VER = os.environ.get("VER", "v1")

if __name__ == "__main__":
    only = sys.argv[1:]
    for k in list(ROSTER) + ["elara", "tarn"]:
        if only and k not in only: continue
        e = entry(k)
        if VER != "v1": e = {**e, "skin": SKIN_FIX.get(k, e["skin"])}
        who = (f"The ruler: {e['title']}, whose colour is {e['colour']}. Skin: {e['skin']}. Main shapes, simplified for the chibi: "
               f"{e['details']}. Leave out jewellery, trim and anything smaller than a hand. Hands empty: {HELD[k]}.")
        if VER != "v1": who += " " + PIN + ((" " + FIT[k]) if k in FIT else "")
        text = "\n\n".join([HEAD, who, RULES, FACE[e["sex"]], TAIL]) + "\n"
        base = f"{P}/avatar-{k}-world-03-onbase-{VER}"
        open(base + ".txt", "w", encoding="utf-8").write(text)
        json.dump({"prompt": text, "aspect_ratio": "1:1", "resolution": "2K"}, open(base + ".params.json", "w"))
        print(k, BATTLE[k])
