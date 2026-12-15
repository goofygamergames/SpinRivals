---
title: Prompt Library
emoji: 💬
order: 110
status: draft
---

## Prompt Library

**Updated:** 2026-12-14

Ready-to-use image-generation prompts for Spin Rivals. Copy a prompt, change only what is specific to
your asset, and keep the style wording word for word. This page is the source: the prompts and the
results of every run live here.

> **The style is not locked yet.** The style blocks and prompts below are
> **examples of the format**, not approved Spin Rivals art direction. They show how a good entry is built. Replace each
> example with the real prompt once it has been run and picked, and remove its EXAMPLE label.

### How this page is organised

A good prompt library has the same parts in the same order, so anyone (or any AI agent) can find a
prompt and extend it:

| Part | What goes in it |
|---|---|
| **Rules for every prompt** | The habits that keep results consistent between runs and between people |
| **Anatomy of a prompt** | The fixed order of paragraphs every prompt follows |
| **1. Style blocks** | Shared paragraphs pasted word for word into every prompt of one art type |
| **2. UI elements** | One entry per button, panel, icon and HUD piece |
| **3. Units** | The character set for each unit: turnaround, poses, 3D |
| **4. Rulers and the table** | Avatars, the live table, the town square |
| **5. Full screens** | Whole-screen mock-ups assembled from the shared blocks |
| **Check before picking** | What a render must pass before it is picked |
| **History** | Approaches that were tried and dropped, and why |

### Rules for every prompt

- **One tool per art type.** Run every prompt of one art type in the same image tool and model, and
  log which one made each render. Mixing tools mixes styles.
- **Complete and self-contained.** Every prompt describes the whole asset. Most image tools have no
  negative prompt, so every constraint is written into the prompt and repeated in the closing
  **Key points** paragraph.
- **Style blocks are pasted, never reworded.** Changing one word in a style block changes every
  asset made from it. If a style block needs to change, change it here, give it a new version, and
  rerun the assets that depend on it.
- **One element per image.** Render each button, icon or character on its own, on a plain flat
  background, then cut it out and assemble. Never iterate on a full screen: changing one sentence
  breaks parts that were already right.
- **One background colour for every sheet.** Every character sheet is rendered on the same plain flat
  grey, `#CECECE` (RGB 206, 206, 206), even from edge to edge, so renders line up, cut out cleanly and
  compare fairly.
- **Attached images beat words.** Each entry lists which images to attach. Never attach an image that
  shows the thing you are trying to get rid of: the model copies it back in.
- **Describe shape by what is visible,** not by numbers alone: models ignore "70 degrees" but follow
  "about one and a half times as wide as it is tall".
- **Same seed and same attachments** for every run of a prompt, so only the wording changes the result.
- **Fill every `[bracket]`.** A prompt with a bracket left in it is not ready to run.
- **Register every take in Asset Review** (`Docs/AssetReview`, `review.py add`), kept or not. The
  review verdicts and notes there are where results logs get their rows, and `/asset-feedback` turns
  them into changes on this page.
- **Originality.** Never name another game, studio or artist in a prompt, and never attach another
  game's art as a style reference. See *What to Avoid*.

### Anatomy of a prompt

Every prompt is written as these paragraphs, in this order. The first and last carry the most
weight with image models, so the type of asset goes first and the must-haves go last.

| # | Paragraph | Example opening |
|---|---|---|
| 1 | **Asset and framing:** what it is, aspect ratio, view, background | "Game UI asset, landscape 16:9: a single round SPIN button, seen straight from the front…" |
| 2 | **Style block:** pasted word for word from section 1 | "Bold flat 2D cartoon game UI, not a 3D render and not a photo…" |
| 3 | **The subject:** shape, colours, parts, text, written as what you see | "A big chunky round button, a deep royal blue face…" |
| 4 | **Exclusions:** what must not be in the image | "No scene, no other UI, no glow, no shadow on the background." |
| 5 | **Key points to get right:** the 3–6 things renders keep getting wrong | "Key points: exactly one button, the word SPIN in white…" |

### Entry format

Every entry in sections 2 to 5 has the same parts:

1. **Heading** with the asset name.
2. **One line of context:** what it is for, the current version, and which style block it uses.
3. **Attach:** the images to attach, by file name in `images/`.
4. **The prompt** in a code block, so it copies cleanly.
5. **Results log:** one row per run. Never delete a row or overwrite a version that was run; add the
   new version below the old one.

```
| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| v1 | 2026-12-14 | [tool] | Rejected | Button came out square; added "perfectly round" |
| v2 | 2026-12-15 | [tool] | **Picked** | Saved as images/ui-spin-button.png |
```

---

## 1. Style blocks

One block per art type. Each is pasted word for word into paragraph 2 of every prompt of that type.

### 2D UI style block (EXAMPLE)

> EXAMPLE: format only, written from the GDD's art direction (chunky cartoon, bold shapes, bright
> colours). Not approved.

```
Bold, chunky, friendly 2D cartoon mobile game UI, not a 3D render and not a photo: crisp clean shapes, solid bright saturated colours, one thick dark outline around every shape and every letter, simple two-tone shading (a slightly lighter band along the top of each shape and a deeper-coloured bottom lip so it looks raised and pressable), no gradients beyond that, no glow, no bloom, no glare, no lens effects and no shadow on the background. Everything in sharp focus.
```

### 2D and 3D character style blocks

Version 1 of both lives in *Characters* (`character-style.md`, section 3), next to the prompt set
that uses them. Paste them from there word for word.

### 3D world style block

Not written yet.

---

## 2. UI elements

### SPIN button (EXAMPLE)

> EXAMPLE: shows a complete UI entry. Version 1, not run yet. Uses the 2D UI style block.

**Attach:** none yet (later: the picked UI style reference from `images/`).

```
Game UI asset, square 1:1: a single big round SPIN button from a mobile game, shown on its own, seen straight from the front and centred, filling about the middle 70 percent of the image, on a plain flat light-grey background with nothing else on it: no scene, no panel or backing behind it and no other UI.

Bold, chunky, friendly 2D cartoon mobile game UI, not a 3D render and not a photo: crisp clean shapes, solid bright saturated colours, one thick dark outline around every shape and every letter, simple two-tone shading (a slightly lighter band along the top of each shape and a deeper-coloured bottom lip so it looks raised and pressable), no gradients beyond that, no glow, no bloom, no glare, no lens effects and no shadow on the background. Everything in sharp focus.

The button is a perfectly round, chunky disc with a deep royal-blue face, a lighter blue band across the top and a thick darker-blue bottom lip, framed by a thick gold rim. In the middle, the word "SPIN" in a chunky, bold, rounded display font, all capitals, white with a thick dark outline, centred and filling about half the button's width.

Key points to get right: exactly one perfectly round button and nothing else. Blue face, gold rim, lighter top band, thick bottom lip. The word "SPIN", spelled exactly like that, white with a dark outline, centred. Plain flat light-grey background with nothing behind or around the button.
```

| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| v1 | | | Not run | |

---

## 3. Units

Every character (units, champions, rulers) gets the same **seven-step prompt set**, defined in
*Characters* (`character-style.md`, sections 2 to 5): 2D concept, 2D turnaround, a 2D sheet per
prop, then 3D front, side and back as separate prompts, and 3D views of each prop. Templates and the
character description block are there; this section holds the filled-in entries and their results
logs, one heading per character, in the entry format above.

Nothing run yet.

---

## 4. Rulers and the table

**Ruler avatars** get the same seven-step prompt set as units, at a higher level of detail, with
their own style blocks and templates in *Characters* (`character-style.md`, section 7). Filled-in
avatar entries and their results logs go here, one heading per avatar.

### Queen Elara: battle and world concepts (the worked example)

The pilot of the ten-ruler batch, and the pattern every other ruler follows (rulers are listed in
`Docs/GameDesign/ruler-avatars.md`). Each ruler gets two concept prompts, written together from one
description block: the **battle concept** (avatar prompt 1, battle style block) and the **world
concept** (world avatar prompt 1, world style block). The exact prompt of every take is stored with
it in Asset Review (`ruler-elara`, `ruler-elara-world`).

**How the next ruler is made, step by step:**

1. Write or update the ruler's description block in `ruler-avatars.md`. If there is a reference
   image of the ruler (a crop of the concept art, a reviewer's sketch), describe what it shows.
2. Write the battle and world concept prompts together from the templates, filling the pose,
   expression, proportions and key points; save both as `avatar-[name]-battle-01-concept-vN` and
   `avatar-[name]-world-01-concept-vN` (`.txt` plus `.params.json`) in `UnityCliGeneratedAssets/Prompts/`.
3. Run the battle concept with the ruler's reference image (if any) and the picked avatars in
   *Reference Images* attached. Register it as `ruler-[name]` and wait for the review.
4. Feed every rejection back (`/asset-feedback`) and give the changed prompt a new version.
5. Once a battle concept is approved, run the world concept with **only that approved image**
   attached. Register it as a new asset, `ruler-[name]-world`, and name the approved battle take in
   its notes.
6. Copy the approved battle concept to `images/avatars/` and register it in *Reference Images*.

#### Battle concept (avatar prompt 1)

**Attach:** `UnityCliGeneratedAssets/Prompts/ref-elara.png` (the reviewer's reference: the purple
queen from the concept art) and the crop of the three rulers from
`images/concept/Fantasy_spin_and_battle_game_ada944c6_2K.jpg`.

| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| v1 | 2026-12-14 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | Rejected | `ruler-elara/g001`: about 6½ heads tall, slim realistic limbs. The painted style and shading were good. Fixed in the avatar proportion rule and Elara's description (no long neck, warm skin, short ruff) |
| v3 | 2026-12-14 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | Rejected | `ruler-elara/g002`: about 5½ heads, painted finish kept. Hair too tall ("enormous tall updo" read as a column), face too unpleasant ("cruel smirk, looking down her nose"). Fixed in the trait size limit, the *Default expression* rule and avatar prompt templates v4 |
| v4 | 2026-12-15 | — | Not run | Superseded before running: Elara's look was replaced by the reviewer's reference |
| v5 | 2026-12-15 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | **Picked** | `ruler-elara/g003`: matches the reference (long straight black hair, silver tiara, blue eyes, purple cape), a sly but pleasant smile, painted finish kept. About 4 heads tall, below the 5½-head battle target, and approved that way. Saved as `images/avatars/elara-battle-concept.png` |

(v2 was the chibi-only style block, replaced before it was run.)

Battle concept v5, as run:

```
Game character concept art, portrait 3:4: one single cartoon ruler character for a mobile game, full body from head to feet, in a three-quarter view turned slightly to the left, in an expressive idle-action pose: standing very upright with her chin lifted proudly and a sly, amused smile, holding the half-open black raven-feather fan up beside her cheek in one hand, the other hand resting on her hip with her gold-tipped fingers spread, as if she has just thought of a clever plan to beat a rival. Centred, filling about 80 percent of the image height, with a clear margin all round. The face is clearly visible and large enough to read every detail. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

Highly detailed polished stylised cartoon character art for a mobile game set in a warm, sunny fantasy market town, painted with rich soft volume so it looks like a premium hand-painted collectible figure, but still a 2D painting, not a photo and not a 3D render. Stylised battle proportions: about five and a half heads tall, a slightly large head with big expressive eyes, big expressive hands, clear bold shapes and simplified rounded anatomy with no muscle or bone detail; the character's build (stocky, slender, round) reads at a glance. Not realistic, not a chibi. A detailed, highly expressive face: large eyes with clear irises and a bright catchlight, thick expressive eyebrows, a big nose, a wide mouth, warm soft skin with a little blush on the cheeks and nose. Hair, beards and fur painted as big soft clumps with a few fine strand lines in each. Cloth with soft folds, seams and simple embroidered trim; fur trim, velvet, leather grain and hammered steel all read clearly; gold jewellery and gems with crisp small highlights. Bright, warm, saturated colours. A thin dark warm-brown line around the silhouette, inner detail painted. Warm light from the upper left with a gentle rim light. No glow, no magic effects, no sparkles, no shadow on the ground. Everything in sharp focus.

Queen Elara, a scheming sorceress-queen, a theatrical cartoon villain and a rival ruler whose colour is deep royal purple with black accents. A young, slender, graceful woman, very long glossy straight black hair falling to her waist as her one exaggerated trait, big graceful hands with neat pointed nails, her legs hidden under her gown, standing upright with her chin lifted proudly. A soft heart-shaped face with a small pointed chin, very large bright blue eyes with long dark lashes, a strong catchlight and soft purple eyeshadow, thin elegantly arched black eyebrows with one raised in amusement, a small neat nose, a sly, self-satisfied closed-mouth smile with rosy pink lips, warm pale peach skin with rosy blush on the cheeks, glossy jet-black hair parted in the middle and falling straight past her shoulders and down her back in big smooth clumps with a few strand lines and a soft shine. A slim silver tiara with pointed arches and a large purple amethyst at the centre, sitting on top of her head. A long black velvet gown with a fitted bodice and long black sleeves, a deep royal-purple cape with a high stiff standing collar falling from her shoulders to the floor, purple trim at the waist and cuffs, a thin silver belt, and pointed black slippers under the hem. A silver pendant with a large oval purple amethyst at her chest, small silver rings with purple gems. Props: a large folding fan of glossy black raven feathers on silver ribs with a purple gem at the pivot; the silver tiara.

No other characters, no table, no throne, no scene, no ground, no shadow, no effects or sparkles, no text.

Key points to get right: exactly one character, full body, three-quarter view, the face detailed, expressive and pleasant: a sly, self-satisfied closed-mouth smile with one eyebrow raised in amusement, bright open eyes, charming and likeable, not cruel or sneering; stylised battle proportions, about five and a half heads tall, a slightly large head, simplified rounded anatomy, not realistic and not a chibi; hair, hat and crown together no more than half a head above the top of the head; a young slender queen, very long straight glossy black hair parted in the middle, a slim silver tiara with a purple amethyst, very large bright blue eyes with long lashes, warm peach skin (not grey, green or lilac), a black gown with a deep purple floor-length cape with a high standing collar, a purple amethyst pendant and a black raven-feather fan; she matches the attached reference of her face and costume; a theatrical cartoon villain, smug and scheming, never scary; higher detail than a simple cartoon but still chunky; plain flat #CECECE grey background edge to edge.
```

#### World concept (world avatar prompt 1)

**Attach:** only the approved battle concept, `avatar-elara-battle-01-concept-v5.png` (`ruler-elara/g003`).

| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| v5 | 2026-12-15 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | Awaiting review | `ruler-elara-world/g001`: about 2½ heads, the same face, tiara, hair, cape, pendant and fan as the battle concept, strolling with the closed fan |

World concept v5, as run:

```
Game character concept art, portrait 3:4: the attached ruler character redrawn as a small chibi figure for the open world of a mobile game, one single character, full body from head to feet, in a three-quarter view turned slightly to the left, in a relaxed travelling pose: strolling forward with small elegant steps, chin lifted, the closed black raven-feather fan tapping the palm of her other hand, with a sly, amused smile, as if she is walking into town to find a rival to beat. The same person as the attached design: the same face, hairstyle, colours, crown, costume and props, simplified for a small size. Centred, filling about 80 percent of the image height, with a clear margin all round. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

Highly detailed polished stylised cartoon character art for a mobile game set in a warm, sunny fantasy market town, painted with rich soft volume so it looks like a premium hand-painted collectible figure, but still a 2D painting, not a photo and not a 3D render. Chibi proportions for the open world: about two and a half heads tall, the head almost half of the whole height and wider than the shoulders, a small rounded body, short stubby arms and legs, big hands, chunky rounded shapes; simplified detail that keeps only the shapes that identify the character, so it reads when small on screen; never slim, long-limbed or realistically proportioned. A detailed, highly expressive face: large eyes with clear irises and a bright catchlight, thick expressive eyebrows, a big nose, a wide mouth, warm soft skin with a little blush on the cheeks and nose. Hair, beards and fur painted as big soft clumps with a few fine strand lines in each. Cloth with soft folds, seams and simple embroidered trim; fur trim, velvet, leather grain and hammered steel all read clearly; gold jewellery and gems with crisp small highlights. Bright, warm, saturated colours. A thin dark warm-brown line around the silhouette, inner detail painted. Warm light from the upper left with a gentle rim light. No glow, no magic effects, no sparkles, no shadow on the ground. Everything in sharp focus.

Queen Elara, a scheming sorceress-queen, a theatrical cartoon villain and a rival ruler whose colour is deep royal purple with black accents. A young, slender, graceful woman, very long glossy straight black hair falling to her waist as her one exaggerated trait, big graceful hands with neat pointed nails, her legs hidden under her gown, standing upright with her chin lifted proudly. A soft heart-shaped face with a small pointed chin, very large bright blue eyes with long dark lashes, a strong catchlight and soft purple eyeshadow, thin elegantly arched black eyebrows with one raised in amusement, a small neat nose, a sly, self-satisfied closed-mouth smile with rosy pink lips, warm pale peach skin with rosy blush on the cheeks, glossy jet-black hair parted in the middle and falling straight past her shoulders and down her back in big smooth clumps with a few strand lines and a soft shine. A slim silver tiara with pointed arches and a large purple amethyst at the centre, sitting on top of her head. A long black velvet gown with a fitted bodice and long black sleeves, a deep royal-purple cape with a high stiff standing collar falling from her shoulders to the floor, purple trim at the waist and cuffs, a thin silver belt, and pointed black slippers under the hem. A silver pendant with a large oval purple amethyst at her chest, small silver rings with purple gems. Props: a large folding fan of glossy black raven feathers on silver ribs with a purple gem at the pivot; the silver tiara.

Simplify for the small size: keep the silver tiara with the purple amethyst, the very long straight black hair parted in the middle, the very large blue eyes, the black gown, the purple cape with its high collar, the amethyst pendant and the black raven-feather fan; merge or leave out the purple trim, the silver belt, the rings and the gem on the fan's pivot. No other characters, no scene, no ground, no shadow, no effects or sparkles, no text.

Key points to get right: exactly one character, full body, three-quarter view; instantly recognisable as the attached battle design (same face, hair, colours, crown and costume shapes); chibi proportions, about two and a half heads tall, the head almost half of the height, short stubby limbs and big hands; the same pleasant expression as the battle design: a sly, self-satisfied closed-mouth smile with one eyebrow raised in amusement, bright open eyes, charming and likeable, not cruel or sneering; the exaggerated trait still clear but no bigger than in the battle design: the very long straight black hair; hair, hat and crown together no more than a third of the head's height above the head; plain flat #CECECE grey background edge to edge.
```


The table and the town square: not written yet.

## 5. Full screens

Not written yet. Full screens are assembled from the shared style blocks and the picked element
renders, never written from scratch.

---

### Check before picking

- **Background:** the exact background colour asked for, even from edge to edge (check with an
  eyedropper). A render on another grey is rerun, not picked.
- **Same world:** put the new render next to the picked ones. Same outline weight, same proportions,
  same light. If it looks like it is from another game, it is.
- **Readable small:** shrink it to phone size. The silhouette and colours still read.
- **Every key point** in the prompt is met.
- **Original:** nothing in it resembles another game's characters, logos or colour schemes.
- **Log it:** add the row to the results log, save the picked image to `images/` with a descriptive
  name (`ui-spin-button.png`, `footman-2d-turnaround.png`) and register it in *Reference Images*.

## History

When an approach is tried and dropped, add one line here saying what it was and why it was dropped,
so nobody tries it again.

- **2026-12-14:** the first character pipeline (one turnaround with the weapon in a fourth cell, in
  an A-pose, flat cel-shaded style with a thick outline) was replaced before it was run by the
  seven-step set in *Characters*: props get their own sheets, 3D views are separate prompts, and
  the style follows the painted look of the concept art.
- **2026-12-14:** ruler avatars as 3.5–4-head "larger-than-life caricatures" (2D and 3D avatar style
  blocks v1) were dropped after the first take (`ruler-elara/g001`) came out about 6½ heads tall and
  realistic. Rulers are now chibi, about three heads tall (style blocks v2).
- **2026-12-14:** chibi-only rulers (style blocks v2) were replaced the same day by two versions per
  ruler, a battle version (about five and a half heads) and a chibi world version (about two and a
  half), with a battle and a world style block pair (v3).
- **2026-12-15:** describing a ruler's trait as "enormous" or "tall" and giving villains a cruel,
  sneering default face were dropped after `ruler-elara/g002` (hair too tall, face unpleasant). Traits
  now have a height limit and every ruler's default face is pleasant; villains look sly and amused.
- **2026-12-15:** Elara's updo, widow's peak and spiky gold crown were dropped before v4 was run,
  replaced by the reviewer's reference: long straight black hair, a silver tiara and a purple cape.
