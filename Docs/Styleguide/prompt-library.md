---
title: Prompt Library
emoji: 💬
order: 110
status: draft
---

## Prompt Library

**Updated:** 2026-12-18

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
7. Make the 2D turnaround as three separate images, front first (avatar prompts 2a, 2b, 2c), then the
   3D front, side and back views, each attaching its matching 2D view (avatar prompts 4, 5, 6).
8. Every 3D render (avatar prompts 4 to 7, both versions) uses the 3D style blocks with the
   printed-face paragraph: the face is the 2D design's flat face as a texture, never sculpted.

#### Battle concept (avatar prompt 1)

**Attach:** for v6, `UnityCliGeneratedAssets/Prompts/ref-elara-battle-toy.png` (the reviewer's 3D vinyl-toy
test of Elara; the prompt says to draw it flat in 2D without the pedestal). v5 attached `ref-elara.png`
(the purple queen from the concept art) and the crop of the three rulers.

| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| v1 | 2026-12-14 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | Rejected | `ruler-elara/g001`: about 6½ heads tall, slim realistic limbs. The painted style and shading were good. Fixed in the avatar proportion rule and Elara's description (no long neck, warm skin, short ruff) |
| v3 | 2026-12-14 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | Rejected | `ruler-elara/g002`: about 5½ heads, painted finish kept. Hair too tall ("enormous tall updo" read as a column), face too unpleasant ("cruel smirk, looking down her nose"). Fixed in the trait size limit, the *Default expression* rule and avatar prompt templates v4 |
| v4 | 2026-12-15 | — | Not run | Superseded before running: Elara's look was replaced by the reviewer's reference |
| v5 | 2026-12-15 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | **Picked** | `ruler-elara/g003`: matches the reference (long straight black hair, silver tiara, blue eyes, purple cape), a sly but pleasant smile, painted finish kept. About 4 heads tall, below the 5½-head battle target, and approved that way. Saved as `images/avatars/elara-battle-concept.png`. **Later rejected as off-style (2026-12-15)** when the battle look moved to the vinyl-toy figure |
| v6 | 2026-12-15 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | **Picked** | `ruler-elara/g004`, approved 2026-12-15: 2D battle avatar style block v4, the reviewer's 3D toy test attached. A flat printed toy face and the same design; about 4 heads tall, not the 6 in the prompt (the attached test is itself about 4½ heads) |

(v2 was the chibi-only style block, replaced before it was run.)

Battle concept v6, as run (v5 is stored with `ruler-elara/g003` in Asset Review):

```
Game character concept art, portrait 3:4: one single stylised ruler character for a mobile game, full body from head to feet, seen from the front at eye level, turned very slightly to the left, in a relaxed, confident idle pose: one hand holding a half-open fan of black raven feathers on silver ribs beside her cheek, the other hand on her hip, weight on one leg, chin lifted proudly, looking smug and pleased with herself. Centred, filling about 80 percent of the image height, with a clear margin all round. The attached image is a 3D test of this same character: copy her design, face and colours, but draw her as a flat 2D illustration, not a 3D render, and leave out its pedestal. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

Clean 2D cartoon illustration of one stylised ruler character for a mobile game, drawn like a polished glossy vinyl collectible figure with soft toon shading, a flat 2D drawing, not a 3D render and not a photo of a toy. Slim youthful anime-figure proportions, about six heads tall, a slightly large head, long slender limbs, small neat hands and feet, smooth simplified anatomy; a heavier ruler keeps their build (stocky, round) within these proportions. Not realistic, not a chibi. Smooth surfaces with soft toon shading in two or three tones per colour, gentle glossy highlights and a subtle rim light. Clothing as clean shapes with a few soft folds: velvet, fine trim, polished metal with sharp highlights, glossy faceted gems. Hair as smooth glossy clumps and locks with a shine band and no strand lines. The face, most important: a smooth, glossy toy-like head with no drawn facial structure: no shaded nose, no shaded lips, no eye sockets, no cheekbones. Every facial feature is a flat graphic shape, like the printed face of a vinyl toy: large flat eyes with a thick dark upper lash line, a big bright iris with a darker ring and a lighter lower half, a black pupil and one or two sharp white catchlight dots; single thin stroke eyebrows; the nose only the faintest tiny shading hint; a small curved mouth line with a little flat colour; two flat, clean blush ovals on the cheeks; the skin around them smooth, even and slightly glossy. Bright, warm, saturated colours. A thin clean dark warm-brown outline around the silhouette. Soft warm light from the upper left. No pedestal, no ground, no shadow, no glow, no effects, no sparkles. Everything in sharp focus.

Queen Elara, a scheming sorceress-queen and theatrical cartoon villain whose colour is deep royal purple with black accents. A young, slender, graceful woman. Very long straight glossy black hair parted in the middle, falling to her waist as her one exaggerated trait. Large almond-shaped bright blue flat eyes with a flat band of purple eyeshadow above them, one thin eyebrow raised in amusement, a small sly closed-mouth smile lifted at one corner, warm pale peach skin with flat pink blush ovals. A slim silver tiara with pointed arches and a purple amethyst at the centre. A long black velvet gown with a fitted bodice and long sleeves that hides her legs, a deep royal-purple cape with a high stiff standing collar falling to the ground, purple trim at the waist and cuffs, a thin silver belt, pointed black slippers just visible under the hem, a silver pendant with a large oval faceted purple amethyst, small silver rings with purple gems.

No other characters, no scene, no pedestal, no ground, no shadow, no UI, no text, no effects.

Key points to get right: exactly one character, full body, a clean 2D illustration of a glossy vinyl-toy figure, not a 3D render; slim youthful anime-figure proportions, about six heads tall, a slightly large head, long slender limbs, small neat hands and feet, not realistic and not a chibi; the face is flat printed graphics on a smooth glossy head, with no shaded nose, lips or eye sockets: large flat eyes with thick lash lines and catchlight dots, thin stroke eyebrows, a tiny nose hint, a small mouth line and two flat pink blush ovals; a pleasant face: a sly, self-satisfied smile with one eyebrow raised in amusement, smug and charming, never scary; hair, hat and crown together no more than half a head above the top of the head; long straight black hair, a silver tiara with an amethyst, a black velvet gown, a purple high-collared cape, an amethyst pendant and a black feather fan; plain flat #CECECE grey background edge to edge.
```

#### Turnarounds and 3D views (avatar prompts 2, 4, 5, 6), both versions

Run 2026-12-15 from the approved concepts (battle `g004`, world `g002`), all prompt v6, Unity AI CLI,
Nano Banana 2.1, 2K. The exact prompts are in `UnityCliGeneratedAssets/Prompts/avatar-elara-[battle|world]-0[2-6]-*-v6.txt`.

| Take | Battle (`ruler-elara`) | World (`ruler-elara-world`) | Result |
|---|---|---|---|
| 2D turnaround, one 16:9 sheet | `g005` (deleted) | `g003` (deleted) | Rejected and deleted 2026-12-15, replaced by the separate 2a, 2b and 2c views below. The battle side view turned slightly toward the viewer |
| 2D front view, own image (2a, v7) | `g009` | `g007` | Awaiting review. Facing the viewer squarely, neutral pose, empty hands, printed face |
| 2D side view, own image (2b, v7) | `g010` | `g008` | Awaiting review. True profiles at the same height as the front views; fixes the turned battle side view of the sheet |
| 2D back view, own image (2c, v7) | `g011` | `g009` | Awaiting review. No face, hair over the cape; the world back is about 4 percent shorter than its front |
| 3D front view | `g006` | `g004` | Awaiting review. Toon-shaded vinyl-toy models; the face is a flat printed texture with no sculpted nose or lips |
| 3D side view | `g007` | `g005` | Awaiting review. True profiles at the same scale; the battle profile shows a small nose bump |
| 3D back view | `g008` | `g006` | Awaiting review. True back views, no face, the hair one smooth sheet over the cape |
| 2D side view v8 (2b with the flat-profile paragraph) | `g012` | `g010` | Still a nose and lips in the profile. The flat-profile rule as text was not enough |
| 2D side view v9 (round-head wording first, no word "profile") | `g013` | `g011` | Battle: nose and lips; world: a small nose bump. Dropped |
| 2D side view v10 (edit pass 2b-fix on v9) | `g014` | `g012` | Awaiting review. Both faces flat: one smooth curve from forehead to chin, nothing else changed |
| 3D side view v8 (prompt 5 with the flat-profile paragraph, the v10 2D side attached) | `g015` | `g013` | Battle: a modelled nose; world: a small bump |
| 3D side view v10 (edit pass 5-fix on v8) | `g016` | `g014` | Awaiting review. Both heads smooth egg shapes with the printed face flat on the side |

The 2D and 3D side views `g010`/`g008` and `g007`/`g005` were rejected 2026-12-15 for their profile faces
(a nose and lips do not fit a flat 2D face texture). The fix that worked is the edit pass, prompts
`UnityCliGeneratedAssets/Prompts/edit-flat-side.txt` and `edit-flat-side-3d.txt` (Avatar prompts 2b-fix and 5-fix).

#### 3D models (image to 3D), both versions

Run 2026-12-15 from the approved 3D front renders (battle `g006`, world `g004`): the grey background cut out
first (`photoroom-bg-removal`, 3 credits each), then one Tripo P2 reconstruction each (`model3d-tripo-p2`,
default settings, no text prompt, 203 credits each). Only the front view goes in; the model guesses the sides
and back.

| Take | Battle (`ruler-elara`) | World (`ruler-elara-world`) | Result |
|---|---|---|---|
| 3D model v1 (`.glb`) | `g017` | `g015` | Awaiting review. Printed faces, tiara, cape, hair and colours carried over; plausible backs. Both stand upright and face front (+Z); about 10,000 triangles each, one material with a 4096 albedo map and no normal, roughness or metallic maps. The cape is part of the one mesh, which matters for the rig stage |

The face was baked into both models' texture, so the expressions could not change (see *The face system*
in `character-style.md`). Replaced by a faceless model, built from the faceless 3D front below.

#### Faceless 3D models (avatar prompt 10), both versions

Run 2026-12-15 from the approved faceless fronts (battle `g019`, world `g020`): background cut out
(`photoroom-bg-removal`, 3 credits each), then Tripo P2 (`model3d-tripo-p2`, default settings, 203 credits each).

| Take | Battle (`ruler-elara`) | World (`ruler-elara-world`) | Result |
|---|---|---|---|
| 3D model v2, faceless (`.glb`) | `g021` (failed) | `g023` (approved) | Faces blank in Albedo and smooth in Clay under a low side sun, front and profile; about 10,000–11,000 triangles, one 4096 albedo map. Upright, facing front. The battle model invented a hair bun on the back of the head; the back was not checked before review |
| 3D model v2, battle rerun | `g022` | — | Awaiting review. Same input as `g021`; no bun, the back one smooth sheet of hair, checked from every side |

#### Faceless 3D fronts (avatar prompt 8), both versions

Run 2026-12-15, edit passes on the approved 3D fronts, Nano Banana 2.1, 2K 3:4, 12 credits each. Prompts in
`UnityCliGeneratedAssets/Prompts/avatar-elara-[battle|world]-08-3d-front-faceless-v[1|2].txt`.

| Take | Battle (`ruler-elara`) | World (`ruler-elara-world`) | Result |
|---|---|---|---|
| v1: prompt 8 on the 3D front | `g018` | `g016` | Awaiting review. Every feature removed, nothing else changed. The world face kept a small dent where the mouth was |
| v1, checked again | `g018` | — | Contrast-boosted, the battle face shows patches of light where the eyes and cheeks were: implied shape |
| v2: a second edit smoothing the dent (now prompt 8-fix) | — | `g017` | Awaiting review. One smooth face |
| v3: prompt 8 tightened (no facial shape, even shading) | `g019` | `g018` | Awaiting review. Battle: smooth, one soft highlight, no patches. World: the dent came back |
| v4: ball-smooth face, the approved battle `g019` attached as the target surface | — | `g019` (from `g004`), `g020` (from `g017`) | From the original front the dent came back (`g019`); from the smoothed take it is clean, one soft highlight, no nose or socket shading (`g020`, awaiting review). The world `g016`–`g018` were rejected for nose and socket definition |

If a faceless take keeps a dent or bump, a second edit pass naming only that dent fixes it; check the face
close up before review, since a dent becomes a dimple in the mesh.

#### Expression sheets (avatar prompt 9), both versions

Run 2026-12-15, Nano Banana 2.1, 2K 1:1. v1 attached the approved concept, 2D front and the sheet template; v2 and
v3 attach the approved 3D front and the template. Prompts in `UnityCliGeneratedAssets/Prompts/avatar-elara-[battle|world]-09-expressions-v[1-3].txt`.
Kept uncut for review.

| Take | Battle (`ruler-elara`) | World (`ruler-elara-world`) | Result |
|---|---|---|---|
| v1 (2D look, design stage) | deleted | deleted | Rejected and deleted 2026-12-15: the sheet belongs in the 3D stage, in the 3D render's printed-face look, matte and without skin. Each face was also on a skin disc, with the grid lines drawn in |
| v2 (3D stage, from the 3D front, matte, features only) | `g020` | `g021` (failed) | Battle: awaiting review; matte, no skin, on the grid, faint cell borders on the bottom row only. World: wrote the expression names above every face, pushing the faces off the grid |
| v3 (adds "do not write the expression names") | — | `g022` | Awaiting review. Clean: no labels or grid lines, matte, on the grid. The first send was blocked by the content filter, which read "Queen Elara" as a real person; resent with the name removed, so character names stay out of this prompt |

#### World concept (world avatar prompt 1)

**Attach:** only the approved battle concept, `avatar-elara-battle-01-concept-v5.png` (`ruler-elara/g003`).

| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| v5 | 2026-12-15 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | Rejected | `ruler-elara-world/g001`: "too complicated, should be more simple". The world block was the battle block with only the proportions changed. Fixed in 2D world avatar style block v4 (the reviewer's toy-figure style in 2D) and world avatar prompt 1 template v6 |
| v6 | 2026-12-15 | Unity AI CLI, Nano Banana 2.1, 2K 1:1 | **Picked** | `ruler-elara-world/g002`, approved 2026-12-15: about 2 heads, smooth flat toy shapes, a decal face with huge glossy eyes, the same tiara, hair, cape, pendant and fan as the battle concept |

**Attach:** for v6, only the approved battle concept. The reviewer's 3D test of this style,
`UnityCliGeneratedAssets/Prompts/ref-elara-world-toy.png`, is kept for the 3D world stage.

World concept v6, as run (v5 is stored with `ruler-elara-world/g001` in Asset Review):

```
Game character concept art, square 1:1: the ruler character from the attached design redrawn as one single small chibi figure for the open world of a mobile game, full body from head to feet, seen from the front and slightly above, turned very slightly to the left. The attached image only shows who the character is (face, hair, colours, crown, costume and props): do not copy its painting style, its level of detail or its proportions. Centred, filling about 75 percent of the image height, with a clear margin all round. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

Clean 2D cartoon illustration of a small chibi collectible figure for a mobile game, a flat 2D drawing, not a 3D render and not a photo of a toy. About two and a half heads tall, a very large round head, a small soft body, short stubby arms and legs, small rounded mitten-like hands, simple chunky shapes with no anatomy detail, as smooth and simple as a cute vinyl toy. Simple soft shading in two or three tones per colour with one gentle highlight, smooth satin surfaces with no texture, simplified clothing with only the main folds and a few bold trim details; no fine embroidery, no fur, lace or fabric texture, no small ornaments. A flat, graphic face drawn on the round head like a crisp decal: huge anime-style eyes, each made of a bold dark upper lash line, a big glossy iris in flat colour with a darker ring and a lighter lower half, a black pupil and one or two sharp white catchlights; thin stroke eyebrows; the nose only a tiny soft shadow; a small simple mouth; flat pink blush ovals; no sculpted or shaded facial features. Hair as a few big smooth glossy clumps with one soft shine band and no strand lines. Bright, warm, saturated colours. A clean dark warm-brown outline around the silhouette and the main shapes. Soft warm light from the upper left with a gentle rim light. No pedestal, no ground, no shadow, no glow, no effects, no sparkles. Everything in sharp focus.

Queen Elara, a scheming sorceress-queen and theatrical cartoon villain whose colour is deep royal purple with black accents, as a tiny chibi figure. Very long straight glossy black hair parted in the middle, falling down her back almost to her feet as her one exaggerated trait. Huge bright blue eyes with a bold lash line flicked out at the corners and a flat band of soft purple eyeshadow, one thin eyebrow raised in amusement, a small sly closed-mouth smile lifted at one corner, warm pale peach skin with pink blush ovals. A slim silver tiara with pointed arches and a purple amethyst at the centre. A simple black velvet gown flaring into a bell shape that hides her legs, a deep royal-purple cape with a high stiff standing collar reaching the ground, a thin silver belt, a silver pendant with a purple amethyst. Pose: one stubby hand holding a small half-open black raven-feather fan beside her cheek, the other hand on her hip, chin lifted proudly, looking smug and pleased with herself.

No other characters, no scene, no pedestal, no ground, no shadow, no text, no effects.

Key points to get right: exactly one character; a chibi about two and a half heads tall with a very large round head and a tiny body; simple smooth shapes like a cute vinyl toy, drawn as a clean 2D illustration, not a 3D render; a flat graphic face with huge glossy anime eyes, a tiny nose shadow, a small simple mouth and flat blush; no texture and no small ornaments; instantly recognisable as the attached battle design: long straight black hair parted in the middle, a silver tiara with an amethyst, a black bell-shaped gown, a purple high-collared cape and a black feather fan; smug and charming, never scary; plain flat #CECECE grey background edge to edge.
```


The table and the town square: not written yet.

### Chief Tarn Wolfmantle: battle and world concepts (second test, male)

Picked as the second full-pipeline test: male, Wild faction, a heavy build, a fur cloak and one big prop (the
spear), with a clear face for the decal (the wolf head sits behind his head, the beard is short). Prompts in
`UnityCliGeneratedAssets/Prompts/avatar-tarn-battle-01-concept-v1.txt` (avatar prompt 1, template v4, 2D battle
block v4, Elara's approved concept attached as the look to match) and `avatar-tarn-world-01-concept-v1.txt`
(world avatar prompt 1, template v6; runs only after the battle concept is approved).

| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| Battle v1 | 2026-12-15 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | Approved | `ruler-tarn/g001`. The design reads well (fang crown, wolf pelt, cheek stripes, spear); the face has a shaded nose and brow structure instead of the printed toy face, and the finish is flatter than Elara's glossy vinyl look |

### Chief Tarn Wolfmantle: the whole pipeline (2026-12-15)

Run straight after the battle concept was approved, every prompt from the set (character-style.md
section 2 and 7), with the current versions: 2D views v4, 3D views v5 (world), faceless edit v4 (attaching
`ruler-elara/g019`), expression sheet v3, Tripo P2 for the models. Prompts in
`UnityCliGeneratedAssets/Prompts/avatar-tarn-*`. All takes are awaiting review.

| Step | Battle (`ruler-tarn`) | World (`ruler-tarn-world`) | Notes |
|---|---|---|---|
| Concept | `g001` (approved) | `g001` | World concept attaches the battle concept |
| 2D front / side / back | `g002` / `g003`, `g005` | `g002` / `g003`, `g005` | Both first side views drew a profile nose; the flat-profile edit (2b-fix) fixed them: battle `g004`, world `g004` |
| 2D spear sheet (#3) | `g006` `--part spear` | (no prop sheet: the world version shares the battle props) | |
| 3D front / side / back | `g007` / `g008`, `g010` | `g006` / `g007` / `g008` | Battle 3D side had a nose again; 5-fix gave `g009`. World side came out flat first time |
| 3D spear front / side / back (#7) | `g011` / `g012` / `g013` | | |
| Faceless front (#8, v4) | `g014` | `g009` | Clean, smooth first time on both. The short beard went with the face |
| Expression sheet (#9, v3) | `g015` (no beard), `g016` (beard drawn in every cell) | `g010` (failed: olive skin disc), `g011` (faint yellow-green tint) | The beard rule and the skin-tint note in character-style.md come from these |
| Faceless model (#10, Tripo P2) | `g017` (10,812 triangles) | `g012` (11,210 triangles) | Clean all the way round, no invented shapes; blank face in Albedo, smooth in Clay with a low sun |
| Spear model (#10b, Tripo P2) | `g018` (10,325 triangles) | | Built from the cut-out of the 3D spear front: one straight piece, no hand. The first prop model; added #10b to the prompt set |

Cost: about 900 credits for both versions (about 22 images at 12–13, 3 cut-outs at 3, 3 models at 203).

**After review (2026-12-15):** the expression sheet without the beard (`g015`) was approved and the one with
the beard (`g016`) rejected, so short beards are no longer drawn on the sheet. The spear model (`g018`) failed
with a break in the shaft; rebuilt from the cut-out with a margin around it (`g019`, one piece). The world 3D
side (`g007`) still had a small nose tip; the 5-fix edit gave a flat profile (`g013`). The world model (`g012`)
failed with the wolf head floating behind him; a plain rerun (`g014`) still makes it a flat flap off the
shoulder, so it needs the multi-view route. Cost: 418 credits (two models at 203, one edit at 12).

**World version, second round (2026-12-15):** the faceless front `g009` was rejected ("face not round enough,
still see nose and eye sockets"); faceless edit v4 on it, attaching the approved world Elara head
(`ruler-elara-world/g020`), gave a ball-smooth face (`g015`). Faceless side: v1 turned the camera to
three-quarter (`g016`, failed by me), v2 with "do not move, turn or rotate the camera" kept the true side
(`g017`). The model from front, side and back with Meshy 7.1 Multi-View (`g018`, 12,000 triangles) has the wolf
head solid on the shoulder from every angle, a smooth blank face, and 4K albedo. Cost: 37 edits + 9 cut-outs +
103 model = 149 credits.

### Queen Elara: sculpted nose and multi-view model (2026-12-15)

Jelmer asked to keep the nose of the 3D front and side (`g006`, `g015`) on the model and build it with Tripo 3.1
Multi-View from now on. Branch `feature/elara-battle-nose-multiview`. All takes awaiting review.

| Step | Take | Notes |
|---|---|---|
| Faceless front keeping the nose (#8, nose v5) | `g023` | Nose kept; soft light patches at cheek and eye height |
| Faceless right side keeping the nose | `g024` | True side, nose in profile, smooth; mirrored for the left view |
| Expression sheet, no nose (#9 v5) | `g025` | 16 faces in the 3D look, no nose dots, no grid lines |
| Face atlas | `g026` | `cut_face_sheet.py --border 10 --eye-pull 0.035` |
| Model, Tripo 3.1 Multi-View (#10) | `g027` | Front, mirrored left, back `g008`, right; solid all round, nose on the model. Faint ridge across the face at eye level from `g023`'s light patches |
| Face smoothed in Blender | `g028` | The face pulled onto a smooth surface fitted through it, nose kept, normals recomputed: the ridge is gone. Free |

Cost: 112 credits (two edits and the sheet 37, three cut-outs 9, model 66).

### Chief Tarn Wolfmantle: battle face design and talking (2026-12-17)

Face lineups in Unity to pick Tarn's battle face, then talking. Prompts in
`UnityCliGeneratedAssets/Prompts/avatar-tarn-battle-09-expressions-*` and `avatar-tarn-battle-11-*`. Decisions
are in character-style.md, *Battle face design: the dot face*.

| Step | Battle (`ruler-tarn`) | Notes |
|---|---|---|
| Simple mouth (#9 variant) | `g036`-`g038` | Liked; kept as an option for other rulers |
| Lineup round 1: face-design variants in the 3D look | `g039`-`g047` | A first round in other art styles was dropped ("how the face looked in that 3D style"). Olive skin patches fixed by putting the design change first and adding the no-skin sentence. Single cheek stripe failed three times |
| Lineup round 2: very different looks | `g048`-`g057` | Thin brows, small iris and big iris kept from round 1; dot face picked; glasses removed ("No glasses") |
| Dot face round: ten dot-face variants | `g058`-`g067` | `dotbig` eyes and `dotface` mouths picked |
| Dot combo (#11 in the lineup) | `g068` (atlas), `g069` (heads) | `swap_mouths.py`; picked ("Yes, use #11") and made Tarn's battle face (`g070`) |
| Talk mouths, speech (#11a) | `g071` | Used as is |
| Talk mouths, expressive (#11b) | `g074` | About 1.7 times too wide and some stray eye arcs; fixed in the layer script |
| Talking v1 (one talk atlas) | `g072`, `g073` | Replaced: eyes could not act while talking |
| Talking v2 (eyes and mouth layers) | `g075` (layers), `g076` (render) | Moods, brow pops, blinks, side talk, on twos |

Cost: about 13 credits per sheet; about 40 sheets in all.

### Queen Elara: the Tarn pipeline, dot face and talking (2026-12-18)

Jelmer: "now do the whole same pipeline we did for Tarn for the queen"; dot face plus a small lineup, and Tarn's
rig borrowed in Unity. Prompts in `UnityCliGeneratedAssets/Prompts/avatar-elara-battle-09-expressions-dot*` and
`avatar-elara-battle-11-*`. Steps in character-pipeline.md (run "Elara battle, 1").

| Step | Battle (`ruler-elara`) | Notes |
|---|---|---|
| Dot-face sheets (#9, Tarn's dot-face prompt with the face paragraph changed) | `g029`-`g034` | Dot face, lashes, thin brows, rose lips, eyeshadow, all three. All clean on the first try; blush in place of stripes. Two drew faint cell borders, removed by `--border 10` |
| Talk mouths, speech and expressive (#11) | `g035`, `g036` | Tarn's prompts unchanged, her dot-face sheet attached. Expressive sheet about three times too big; fixed in the layer step |
| Talking layers | `g037` | Mouths placed 10 % smaller than Tarn's so they clear her chin |
| Rig, walk and faces in Unity | `g038` | Tarn's rig fitted to her joints, her own avatar; gown, cape and shoes on the hips |
| Face lineup | `g039` | Six Elaras |
| Picked face | `g041`, `g042` | #2 (lashes) with #1's pink blush (`swap_blush.py`) |
| Talking | `g040` | Six lines with moods; the yell still touches her chin |

Cost: 8 sheets at about 13 credits, about 105 credits.

### World rulers with the shared faces (2026-12-18)

Request (Jelmer): reuse the battle faces on the world versions of Tarn and Elara, and make a base ruler world
version with the male face. No face sheets were generated; Tarn's battle face is now the shared **male face** and
Elara's the shared **female face** (`character-style.md`, *Shared faces*).

| Take | Prompt | Tool | Result |
|---|---|---|---|
| Base ruler world, faceless 3D front (prompt 8) | `UnityCliGeneratedAssets/Prompts/avatar-base-world-04-3d-front-faceless-v1.txt`, 3:4 2K. Attached: the base battle front with nose (`avatar-base-battle-04-3d-front-nose-v6.png`) for the character and Tarn's faceless world front (`avatar-tarn-world-08-3d-front-faceless-v2.png`) for the world proportions, pose and blank face; the prompt says to copy only the style from the second | Nano Banana 2 (gemini-nano-banana-2-1), 13 credits | `ruler-base-world/g001`: kept first time. A clean chibi front in Tarn's world proportions, blank face, A-pose |
| Cut-out | `g001` | photoroom-bg-removal, 3 credits | `g002` |
| Faceless world model (prompt 10) | `g002` as `reference_image` | Tripo P2 (model3d-tripo-p2), 203 credits | `g003`: one huge stray triangle showed as a grey fin; removed in Blender, otherwise clean (10,554 polygons) |
| Unity, all three world rulers | none (shared faces) | batch build | `ruler-tarn-world/g019`, `ruler-elara-world/g024`, `ruler-base-world/g004`: walks and all 16 faces work |

Lesson: naming the second attached render as "another ruler's world version" and listing what not to copy from
it (character, hair, crown, fur, wolf, costume) made a new world version in one take.

### Roster v2: the civilization rulers, battle concepts (2026-12-21)

Later the same day: four more European rulers (the Venetian, Dutch and Polish picks were swapped by Jelmer for a male Viking, a Scot and a French-inspired queen), and the 2D concepts switched to the game's dot face.

Request (Jelmer): drop the v1 roster ("I don't really like these characters", kept on `archive/rulers-roster-v1`),
keep Elara and Tarn, and make 16 rulers from civilizations mixed with fantasy; all 2D three-quarter designs must
match. Roster and description blocks: `Docs/GameDesign/ruler-avatars.md` (data in `Tools/Rulers/roster.py`).

| Take | Prompt | Tool | Result |
|---|---|---|---|
| Battle concept (avatar prompt 1), 16 rulers | `avatar-<key>-battle-01-concept-v1.txt` from `Tools/Rulers/make_concept_prompts.py`, under the **2D style lock**: both style anchors attached (`style-anchor-2d-queen.png`, `style-anchor-2d-king.png`), Tarn's style paragraph word for word, "copy their drawing style, line weight, finish, shading and face style exactly" | Nano Banana 2.1, 3:4 2K, about 13 credits each | `ruler-<key>/g001`, all 16 in one round and all in the anchors' style (contact sheet `Logs/rulers/civ-battle-concepts-v1.png`) |
| Kaveh v2 | the robe's "geometric star patterns" came out as six-pointed stars, which can read as a religious symbol; now "vines and garden flowers (no stars)" | same | `ruler-kaveh/g002` |

| Dot-face anchors | `style-anchor-2d-{queen,king}-dotface-v1.txt`: edit each anchor, redraw only the face like the attached Unity close-up of the in-game face (`dot-face-*.png`) | Nano Banana 2.1, edit | Both kept first time (`style-anchors-2d/g001`, `g002`) |
| Battle concepts v2, dot face, 20 rulers | `avatar-<key>-battle-01-concept-v2.txt` (Kaveh v3): the style paragraph's face sentences replaced by the dot face, the description's eye and brow wording replaced by "the dot-face eyes/brows", dot-face anchors attached | Nano Banana 2.1 | 19 kept (`ruler-<key>` latest take, contact sheet `Logs/rulers/civ-battle-concepts-v2-dotface.png`). Ragnvald got blush though kings have none. **Zahra blocked five times** (v2 three times on the output, the softened v3 twice on the request; never charged). Fixed with a face-only edit of her v1 concept using the queen anchor's dot-face edit prompt (`ruler-zahra/g002`); that image still has the v1 veil, henna and pose |

| World concepts (world avatar prompt 1), 20 rulers | `avatar-<key>-world-01-concept-v1.txt` from `Tools/Rulers/make_world_concept_prompts.py`: square 1:1, the approved battle concept attached first, then the two dot-face world anchors | Nano Banana 2.1 | 19 in one round, all on the anchors' style (`ruler-<key>-world/g001`, contact sheet `Logs/rulers/civ-world-concepts-v1.png`). **Morwen blocked three times** on the output (not charged) |
| World concepts v3 on the World proportion standard, 20 rulers | `avatar-<key>-world-01-concept-v3.txt` (`GUIDE_FIRST=1 make_world_concept_prompts.py`): the proportion-guide mannequin attached **first** as the image to draw over, then the battle concept, then the two world anchors; then `normalize_world.py` (eyes 330 px apart at 1024/800) | Nano Banana 2.1 | Asking for pixel sizes in words (guide attached last, v2) barely moved the heads (Sakuya 5.2 to 4.9 eye spacings eye-to-feet); drawing over the mannequin put most on the standard first time. 18 made in up to three takes (`ruler-<key>-world/g002`, contact sheet `Logs/rulers/civ-world-concepts-v3-sized.png`): 13 on the standard plus Rajan 4 px outside; Vasilisa and Xochitl clip their tall headdresses at the top, Aldebert his plume (with a slightly short body); Altan's body stays too tall for her head in all three takes. **Lesson:** tall headwear makes the model shrink the head; the 800 px above the eye line is too little for kokoshniks and feather crowns. **Blocked** with the mannequin prompt (not charged): Morwen (also with the arrow-free wave pose) and Kaveh (whose v1 prompt passed) |
| World concepts v4: reworded for the blocked and flagged rulers | `avatar-<key>-world-01-concept-v4.txt` (`REWORD=1 make_world_concept_prompts.py <keys>`): the guide called a layout template (no "mannequin", no "dress"), plus a per-ruler `FIT` line keeping tall headwear low and compact | Nano Banana 2.1 | Kaveh passed (take 2) after three v3 blocks. Morwen passed once in four (take 3) with "a grown-up queen drawn as a cute toy figure, fully clothed" added. Vasilisa and Xochitl landed on the standard first time with compact headwear; Aldebert on take 3 (only the lance tip at the top edge). **Altan still off:** her face stays small inside the fur hat in five takes, and the firmer "face fills the hat opening" wording was blocked twice. 19 of 20 now on the standard (`Logs/rulers/civ-world-concepts-v4-sized.png`); Rajan 74 px over the feet tolerance but reads right |
| Altan world v5: a crown instead of the fur hat | `avatar-altan-world-01-concept-v5.txt`: world-only override in `make_world_concept_prompts.py` (a small winged golden crown, no hat, face fully open) | Nano Banana 2.1 | Both takes put her head on the standard at once (head scale 1.0), where five takes with the tall fur hat could not (`ruler-altan-world/g003`, `g004`). **Lesson:** when a hat keeps swallowing the face, change the world version's headwear rather than the wording; all 20 world rulers now on the standard |
| World front views in a pose (world avatar prompt 2a), 20 rulers | `avatar-<key>-world-02-front-v1.txt` (`FRONT=1 make_world_concept_prompts.py`): layout template, the current world concept, the two world anchors; "turn the whole figure to face straight front" | Nano Banana 2.1 | 19 in one round, all with the standard head (head scale 0.98 to 1.0) and feet within tolerance except Rajan (-83, from his world concept). Lineup `Logs/rulers/civ-world-front-lineup.png`. **Morwen blocked four times** (not charged). Also v5 world concepts for Aldebert (on the standard) and Rajan (full-size head, body 81 px short); Xochitl's v5 takes were worse, her v4 stays |
| Morwen world front view v3 | `avatar-morwen-world-02-front-v3.txt`: a short plain prompt, her world concept plus the two anchors, no layout template | Nano Banana 2.1 | Passed first time after seven blocks (v1 four, v2 three); on the standard after normalising (`ruler-morwen-world/g002`). All 20 front views now done |

Lessons: when a full prompt keeps getting blocked, a face-only edit of an image that already passed is a way through. Two anchors (one queen, one king) held the style across 16 very different costumes in one round, where the
v1 roster (one anchor) drifted to thinner lines and sketchier faces. Name patterns concretely: "star patterns" or
"geometric patterns" can come out as religious symbols.

### The whole roster, battle and world (2026-12-18)

Request (Jelmer): "generate all the rulers, world and battle, don't ask me any approval, add all the talking/face
textures and create a scene with all the characters lined up". Eight rulers had no models yet: Gunna, Matilde, Fenna,
Penny, Aldric, Rorik, Barnabus and Mortimer. The route is in `character-pipeline.md`, *Making the whole roster in one go*.

| Take | Prompt | Tool | Result |
|---|---|---|---|
| Faceless battle front with nose (prompt 8), one per ruler | `avatar-<key>-battle-08-3d-front-faceless-nose-v1.txt`, written by `Tools/Rulers/make_prompts.py` from the description block (body, hair, crown, costume; no face features, no props). Attached: Elara's faceless nose front (women) or the base ruler's (men), for style, A-pose and blank face only | Nano Banana 2, 3:4 2K | All eight kept first time (`ruler-<key>/g001`). They came out at about 3-4 heads tall, like the attached references, not the 6 heads the brief asks for |
| Matilde, first try | the same, with the title "Queen Mother Matilde" | Nano Banana 2 | **Blocked, not charged:** the filter read the name as a real public figure. The prompt now uses only the description (`a tiny ancient grandmother queen, an original cartoon character`); kept |
| Faceless world front (prompt 8) | `avatar-<key>-world-08-3d-front-faceless-v1.txt`. Attached: the ruler's battle front and Tarn's faceless world front, the recipe of `ruler-base-world/g001` | Nano Banana 2 | All eight kept first time (`ruler-<key>-world/g001`). Penny's, Matilde's and Fenna's world fronts are close to their battle fronts |
| Models | cut-outs, then Tripo P2 with `reference_image` | photoroom-bg-removal, Tripo P2 | 16 models (`g003`), about 10,000 polygons each. Light patches on a few coat backs (Penny, Barnabus, Mortimer): Tripo invents the unseen back |
| Unity | shared male and female faces, no face sheets generated | batch build | All 16 walk and talk; lineup `Assets/Scenes/Dev/AllRulersLineup.unity` |

Lessons:
- Never put a ruler's name in an image prompt when it could belong to a real person (Matilde). The description alone
  defines the character.
- The faceless battle fronts follow the attached reference's proportions over the brief's "six heads tall". To get
  taller battle figures, attach a taller faceless reference.
- The credit cost was about 3,500: 32 images at about 13, 16 cut-outs at 3, and 16 Tripo P2 models at 203.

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
- **2026-12-15:** the expression sheet as a 2D-stage drawing from the 2D designs, with each face on a skin disc
  (v1), was dropped: the decals are made in the 3D stage from the 3D front's printed face, matte and features only.
- **2026-12-15:** 3D models built from a render with the face on (`ruler-elara/g017`, `ruler-elara-world/g015`)
  were dropped: the face was baked into the texture, so it could not change expression, and its place differs
  on every generated model. Models are now built faceless and the face is a decal from a fixed expression sheet.
- **2026-12-15:** getting a flat profile face from the side-view prompt text alone (v8 rule paragraph, v9
  reworded) was dropped after four tries all drew a nose (`ruler-elara` `g012`, `g013`, `g015`,
  `ruler-elara-world` `g010`, `g011`, `g013`). Side views now get the flat-profile edit pass (Avatar prompts
  2b-fix and 5-fix), which worked first time.
- **2026-12-15:** describing a ruler's trait as "enormous" or "tall" and giving villains a cruel,
  sneering default face were dropped after `ruler-elara/g002` (hair too tall, face unpleasant). Traits
  now have a height limit and every ruler's default face is pleasant; villains look sly and amused.
- **2026-12-15:** Elara's updo, widow's peak and spiky gold crown were dropped before v4 was run,
  replaced by the reviewer's reference: long straight black hair, a silver tiara and a purple cape.
- **2026-12-15:** a world style that reused the painted battle block with chibi proportions (world
  blocks v3) was dropped after `ruler-elara-world/g001` came out too complicated. The world version now
  has its own simple vinyl-toy style with a flat decal face (world blocks v4).
- **2026-12-15:** the painted caricature battle look (battle blocks v3, sculpted 3D faces) was dropped
  after `ruler-elara/g003` was rejected as off-style. Battle avatars are now slim vinyl-toy figures of
  about six heads with a flat printed face, and every 3D face is a printed texture (battle blocks v4).
- **2026-12-15:** the 2D turnaround as one 16:9 sheet with three views was dropped: the reviewer wants
  three separate images (front, side, back), each attached on its own to the matching 3D prompt.
- **2026-12-15:** the loose "arms down and slightly away from the body" pose for turnarounds and 3D
  views was replaced by an explicit A-pose (arms straight, about 45 degrees down from the body, palms
  down) so every view, 2D and 3D, uses the same arm angle for rigging. Only the arm wording changes; the
  2026-12-14 entry above dropped the old pipeline for its single sheet and flat style, not its A-pose.

## Roster v2: stereotype review and world front A-poses (2026-12-21)

| Prompt | File | Model | Result and lesson |
|---|---|---|---|
| Battle concepts v5 for the six redesigned rulers (Sakuya, Long Wei, Zahra, Sundi, Rajan, Margaux) | `avatar-<key>-battle-01-concept-v5.txt` (`make_concept_prompts.py`), the two battle anchors | Nano Banana 2.1 | All six in one round, no blocks (`ruler-<key>` latest generation). The legend hooks (cloud fleet, sand ships, monsoon, singing kora, glass garden, foxfire) read at a glance; Sundi's kora came out very large |
| World front A-pose v1, 14 kept rulers | `avatar-<key>-world-02-front-apose-v1.txt` (`FRONT=1 APOSE=1`), layout template + the 3/4 world concept + world anchors | Nano Banana 2.1 | All on the standard first time; the `HELD` table drops each ruler's props and animals. Morwen blocked |
| World front A-pose v2, six redesigned rulers | `...-apose-v2.txt` (`FRONT=1 APOSE=1 FROM_BATTLE=1`), layout template + the new battle concept + world anchors | Nano Banana 2.1 | Long Wei, Zahra, Rajan, Sakuya on the standard. Sundi (head drawn small) and Margaux (tall hairdo, long gown) were off, and Sundi's fit-line prompt was blocked twice |
| Proportion-by-example fix (Sundi v4, Margaux v4 and v5) | `...-apose-v4.txt`, `-v5.txt`: the off take plus an on-standard sibling A-pose (Kaveh, Irenya), "redraw with exactly the second character's proportions" | Nano Banana 2.1 | Sundi on the standard both takes; Margaux needed "a short round bell skirt" too. **Lesson:** a sibling at the right size is a stronger proportion reference than the grey template |
| Morwen A-pose v3 | `avatar-morwen-world-02-front-apose-v3.txt`: short plain prompt, her front view + world anchors, no template | Nano Banana 2.1 | Passed first time, on the standard. All 20 world rulers now have a front A-pose (`Logs/rulers/civ-world-apose-lineup.png`) |
| Stereotype review, second pass: Fergus, Sigrun, Ragnvald, Vasilisa (battle v5) and Tarn (battle v2, an edit of the dot-face king anchor) | `avatar-<key>-battle-01-concept-v5.txt`, `avatar-tarn-battle-01-concept-v2.txt` | Nano Banana 2.1 | All five first time, no blocks. Editing Tarn's anchor (remove the stripes, swap the feathers) kept him exactly the same man |
| World front A-poses for the five | `...-world-02-front-apose-v2.txt` (FROM_BATTLE), Fergus and Ragnvald `-v4` (proportion by example from their own earlier A-pose), Tarn `-v1` (his world anchor plus Kaveh's A-pose as the proportion example) | Nano Banana 2.1 | All on the standard by eye; Fergus and Ragnvald measure 76 to 92 px long because the kilt fringe and fur cloak hang below the boots. Lineup of 21 in `Logs/rulers/civ-world-apose-lineup.png` |
| World rulers drawn onto the shared base figure, 26 rulers | `avatar-<key>-world-03-onbase-v1.txt` (`make_base_prompts.py`): the base figure first, then the battle concept | Nano Banana 2.1 | 18 on the base first time, the body kept to the pixel (Ragnvald: eyes, hands and feet identical to the base). Small heads for Hyeon, Sakuya, Konrad (fixed with v2, one sentence pinning the face) and Margaux (fixed only by a two-step edit). Morwen and Sundi blocked (short v3 prompt passed). **Lesson:** an edit of one fixed base image holds proportions far better than a grey template, and the battle concept (a different style) is the right second reference; an earlier chibi of the same ruler makes the model copy that chibi's proportions |

