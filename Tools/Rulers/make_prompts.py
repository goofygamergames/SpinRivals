"""Writes the battle and world faceless 3D front prompts for every ruler in roster.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from roster import ROSTER
P = "UnityCliGeneratedAssets/Prompts"
BG = ("Soft neutral studio lighting from the front left with a gentle fill light, no strong cast shadows. Orthographic camera at the "
      "character's chest height, no perspective distortion. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), "
      "even from edge to edge, with nothing else on it: no pedestal, no ground, no shadow on the background, no text.")
POSE = ("Pose: a symmetrical A-pose for rigging, both arms held straight down and out at about 40 degrees from the body with a clear gap between "
        "the arms and the body, hands open with the palms facing the legs, empty hands holding nothing, legs straight and slightly apart, feet flat, "
        "facing straight ahead. Hair, beard and cape hang behind or beside the arms, never over the hands.")
def battle(k, r):
    pron = "her" if r["sex"] == "female" else "his"
    return (f"3D character model render, portrait 3:4: {r['title']}, the battle version of a ruler for a cartoon strategy game, made in exactly the same "
     f"style, proportions, sculpting, materials, framing and lighting as the attached 3D render, which is another ruler (copy only its style, proportions, "
     f"blank face with the small sculpted nose, pose, framing and background; do not copy its character, hair, crown, costume or colours). Full body from "
     f"head to feet, centred, filling about 85 percent of the image height, seen straight from the front.\n\n"
     f"The character: {r['look']}. No prop, no weapon, nothing in {pron} hands.\n\n"
     f"Proportions and style as the attached render: a slim stylised collectible figure about six heads tall, a big round head, chunky simplified shapes, "
     f"smooth glossy hand-painted toy surfaces with soft shading, no fine texture.\n\n{POSE}\n\n"
     f"The face, most important: the whole front of the head from the hairline down to the chin is one perfectly smooth, evenly curved surface of plain "
     f"skin colour with only a small, soft, rounded sculpted button nose in the same skin colour about two thirds of the way down, exactly like the attached "
     f"render: no eyes, no brows, no eyelashes, no mouth, no lips, no nostrils, no blush, no face paint, no eye sockets and no shading that hints at features. "
     f"Nothing covers the face: no hair, fringe, crown, hat brim, spectacles or beard over it (a beard starts below the chin). The ears may show.\n\n{BG}\n")
def world(k, r):
    return (f"3D character model render, portrait 3:4: the small chibi world version of the character in the first attached 3D render, made in exactly the "
     f"same style, proportions, framing and lighting as the second attached render, which is another ruler's world version (copy only its style, proportions, "
     f"blank face, pose, framing and background; do not copy its character, hair, crown, fur, wolf or costume). Full body from head to feet, centred, filling "
     f"about 80 percent of the image height, seen straight from the front.\n\n"
     f"The character, from the first attached render: {r['title']}, {r['look']}. Keep every costume colour, the crown and the hair of the first render, "
     f"simplified into big chunky shapes. No prop, nothing in the hands.\n\n"
     f"Proportions and style as the second attached render: a small chibi collectible figure, about two and a half heads tall, a very large round head almost "
     f"half of the height and wider than the shoulders, a small soft body, short stubby arms and legs, small rounded mitten-like hands, simple chunky shapes "
     f"with no anatomy detail, smooth vinyl-toy surfaces with soft toon shading, two or three flat tones per colour, no material texture.\n\n{POSE}\n\n"
     f"The face, most important: the whole front of the head from the hairline down to the chin is one perfectly smooth, featureless, egg-shaped surface of "
     f"plain skin colour, exactly like the blank head of the second attached render: no eyes, no brows, no mouth, no nose, no nostrils, no blush, no face paint, "
     f"no eye sockets and no shading that hints at features, lit like a smooth ball with one soft highlight at the upper left. Nothing covers the face: no "
     f"hair, crown, spectacles or beard over it (a beard starts below the chin). The ears may show at the sides.\n\n{BG}\n")
for k, r in ROSTER.items():
    for kind, fn in (("battle-08-3d-front-faceless-nose-v1", battle), ("world-08-3d-front-faceless-v1", world)):
        t = fn(k, r); base = f"{P}/avatar-{k}-{kind}"
        open(base + ".txt", "w", encoding="utf-8").write(t)
        json.dump({"prompt": t, "aspect_ratio": "3:4", "resolution": "2K"}, open(base + ".params.json", "w"))
print("written", len(ROSTER) * 2)
