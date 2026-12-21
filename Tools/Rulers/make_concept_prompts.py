"""Writes avatar prompt 1 (2D battle concept) for the roster rulers that had none, from the template in
Docs/Styleguide/character-style.md and the description blocks in Docs/GameDesign/ruler-avatars.md.
The style paragraph is the one of Tarn's approved concept (ruler-tarn/g001)."""
import json, re

P = "UnityCliGeneratedAssets/Prompts"
TARN = open(f"{P}/avatar-tarn-battle-01-concept-v1.txt", encoding="utf-8").read().split("\n\n")
STYLE = TARN[1]
HEAD = ("Game character concept art, portrait 3:4: one single cartoon ruler character for a mobile game, full body from head to feet, "
        "in a three-quarter view turned slightly to the left, in an expressive idle-action pose: {pose}. The attached image only shows the "
        "look to match, a different character: copy its drawing style, finish and face style, not its character, colours or costume. "
        "Centred, filling about 80 percent of the image height, with a clear margin all round. The face is clearly visible and large enough "
        "to read every detail. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, "
        "with nothing else on it.")
TAIL = "No other characters, no table, no throne, no scene, no ground, no shadow, no effects or sparkles, no text."
KEY = ("Key points to get right: exactly one character, full body, three-quarter view, the face detailed, expressive and pleasant: {expr}; "
       "slim youthful anime-figure proportions, about six heads tall, a slightly large head, long slender limbs, small neat hands and feet, "
       "not realistic and not a chibi{build}; hair, hat and crown together no more than half a head above the top of the head; {details}; "
       "higher detail than a simple cartoon but still chunky; plain flat #CECECE grey background edge to edge.")

# Pose, expression, build note and the details that matter most, from each ruler's archetype and personality.
RULERS = {
 "gunna": (2, "standing with her feet planted wide, the curled war horn held up in one big hand as if about to blow it, the other fist pounding her barrel chest, laughing loudly",
           "a loud, cheerful gap-toothed grin", ", her build stocky and powerful within these proportions",
           "a huge barrel chest; two enormous strawberry-blonde braids reaching her knees, bound with iron rings; a thick brown bear-fur mantle; a deep green-teal tunic (clearly green-teal, never blue); the big curled war horn with bronze bands"),
 "matilde": (3, "leaning forward on her cane-scepter with both knobbly hands, tiny and slightly bent, peering up sweetly through her spectacles",
           "a sweet, closed, grandmotherly smile", ", but she is the smallest ruler: tiny and slightly bent, her huge bun and crown the biggest shapes",
           "a tiny body under an enormous round white bun and a slightly too-big gold crown; small round gold spectacles (the eyes clearly visible through them); a rose-pink gown with white lace frills and a cream knitted shawl; the dark wooden cane-scepter with a round pink gem knob"),
 "fenna": (4, "up on her toes as if about to dance, clapping her hands together above the owl totem staff tucked in the crook of her arm",
           "a wide, mischievous open grin", "",
           "an enormous cloud of auburn curls with leaves and twigs; a crown of two small branching antlers with gold leaves and berries; a layered emerald-green robe with leaf-shaped hems; the tall twisted wooden staff with a carved owl on top"),
 "penny": (5, "one hand on her hip, the other holding up a fat red-velvet coin purse overflowing with gold coins, counting them with a shrewd look",
           "a wide, shrewd grin showing one gold tooth", ", her build round and plump within these proportions",
           "huge gold hoop earrings and chunky gold rings on every finger; a tall mustard-and-red patterned headwrap with a small gold crown pinned to the front; a long mustard-gold brocade coat; a belt of dangling gold coins; the red-velvet coin purse"),
 "aldric": (6, "standing tall with his chest puffed out, one fist pumped in the air, the other arm hugging a large golden two-handled trophy",
           "a wide, confident, cheerful grin", "",
           "a simple gold crown with five rounded points and a blue gem; a royal-blue long tunic with gold piping and big gold buttons; white fur epaulettes; thick wavy brown hair; the golden two-handled trophy"),
 "rorik": (7, "standing with his chin jutting forward and one huge armoured fist slamming into his other palm, the jagged greatsword planted point-down beside him",
           "a cocky, confident one-sided grin, smug but not cruel or snarling", ", his build huge and broad within these proportions",
           "an enormous square jaw with a short pointed black-and-grey beard; round spiked pauldrons wider than his head; a jagged gold-and-black crown with a ruby; a long crimson cape with a zigzag hem; the jagged two-handed greatsword with wing-shaped gold guard"),
 "barnabus": (8, "leaning back to show off his enormous belly, a big roasted turkey leg raised in one chubby hand and a gold goblet in the other, laughing",
           "a huge, jolly, open-mouthed belly laugh", ", his build big and round with an enormous belly within these proportions",
           "an enormous round belly in an orange velvet robe straining at its gold buttons; a bald shiny head with a gold crown tilted to one side; a big bushy ginger beard and curled moustache; a white napkin tucked into the collar; the turkey leg and the gold goblet"),
 "mortimer": (9, "hunched forward, rubbing his long bony hands together, the tall serpent staff leaning against his shoulder",
           "a sly, mischievous toothy grin, scheming but not cruel or sneering", ", hunched and wiry within these proportions",
           "a deeply hunched back; a long grey beard tapering to a point at his knees with a small gold ring near the tip; enormous upswept grey eyebrows; a tall crooked crown-hat of lime-green cloth with a gold crown band, its tip bent over; a long lime-green robe with gold zigzag runes (clearly yellower and brighter than an emerald green); the twisted staff with a gold serpent holding a green gem"),
}

doc = open("Docs/GameDesign/ruler-avatars.md", encoding="utf-8").read()
for key, (num, pose, expr, build, details) in RULERS.items():
    m = re.search(rf"\*\*{num}\. [^\n]*\*\*.*?```\n(.*?)\n```", doc, re.S)
    desc = m.group(1).strip()
    # A name that could belong to a real person blocks the image filter (Matilde, 2026-12-18): describe instead.
    desc = desc.replace("Queen Mother Matilde, a tiny ancient queen", "A tiny ancient grandmother queen, an original cartoon character,")
    text = "\n\n".join([HEAD.format(pose=pose), STYLE, desc, TAIL, KEY.format(expr=expr, build=build, details=details)]) + "\n"
    base = f"{P}/avatar-{key}-battle-01-concept-v1"
    open(base + ".txt", "w", encoding="utf-8").write(text)
    json.dump({"prompt": text, "aspect_ratio": "3:4", "resolution": "2K"}, open(base + ".params.json", "w"))
    print(base)
