---
title: Characters
emoji: 🛡️
order: 40
status: draft
---

## Characters

**Updated:** 2026-12-14

How units and rulers look, and **the fixed set of prompts every character gets**. The look is read
off the units and rulers in [Concept Art](concept-art.md). This is the style we are trying now: run
it, review the results in Asset Review, and tighten the rules from what comes back.

> **Status:** first try. The style blocks below are version 1 and have not been run yet. Log every
> run in *Prompt Library* and Asset Review.

### The look in one sentence

**Chunky, big-headed toy soldiers and larger-than-life rulers, painted with soft volume so they look
like hand-painted vinyl figures: bright, warm, glossy where it's metal, and full of attitude.**

### 1. Style rules

#### Proportions

| Character | Height in heads | Build |
|---|---|---|
| **Unit, rank 1** | about 2.5 | Oversized head or helmet, broad chest, big hands and feet, short sturdy legs |
| **Unit, rank 2–3** | about 2.75–3 | Same base design, bulkier and a little taller: more armour plates, a cape, bigger weapon. Never a new silhouette |
| **Champion** (jackpot hero) | about 3 | The rank-3 look pushed further: heroic stance, flowing cape, the biggest weapon |
| **Ruler** | about 3.5–4 | Caricature: big head, big expressive face, broad torso, big hands, short legs |

- **Hands are big** (about the size of the face) so poses and weapons read on a phone.
- **Heads and helmets are big**; a helmet can be wider than the shoulders.
- Weapons and shields are **chunky and short**, scaled up about 1.5× compared to real life.

#### Faces

- **Units:** simple faces, big eyes, small nose, a clear expression (determined, cheeky). Many units
  hide the face behind a helmet or hood; then the helmet's visor or the glowing eyes carry the
  expression.
- **Rulers:** caricature faces: big nose, thick eyebrows, big mouth that can grin, gasp or snarl,
  strong chin or beard. Every ruler must be readable by face alone at thumbnail size.
- Never realistic skin detail, wrinkles only where they are a feature (an old warlord).

#### Rendering

- **Painted with volume**, almost like a stylised 3D render: smooth gradients, soft round forms, a
  gentle rim light. Not flat cel shading, not a photo.
- **Thin dark warm-brown line** on the silhouette and between big shapes, much thinner than the icon
  outline. Inner details are painted, not drawn.
- **Light from the upper left**, warm. Crisp small highlights only on metal, gold and gems.
- Materials read at a glance: **brushed steel** (cool grey, soft shine), **gold trim**, **cloth**
  (matte, soft folds), **leather**, **wood**, **chain mail** (as a simple scale pattern, not
  individual rings).

#### Colour

- **Crown faction:** steel armour with **royal blue** cloth, plumes and capes and **gold** trim
  (sword and shield units); **purple** robes with a glowing magenta crystal (staff units).
- **Wild faction:** **leaf green** hoods and tunics and warm leather (bow), **brown horse with a
  cream mane** and blue-steel rider (horseshoe), **carved wood, leaf green and teal** (totem).
- The **player's units are always blue-trimmed**; enemy versions swap blue for **red** (red plume,
  red crest on the shield). Design every unit so this one colour swap is all it takes.
- Rulers each own one strong colour that matches their nameplate (see *UI & Feedback*), never blue
  unless it's the player's ruler.

#### Silhouette

- Each class has **one unmistakable shape**: plume and sword, big round shield, pointed hood and
  staff, green hood and bow, horse, carved mask. If two units look alike as black silhouettes, fix
  the design.
- Ranks of one class keep the same silhouette idea and add to it.

#### Never

- Realistic proportions, thin limbs, small hands or tiny weapons.
- Gritty or dirty: no blood, scars, rust or torn cloth.
- Glow, sparkles, magic trails or effects painted into the character (VFX adds those; the staff
  crystal may glow softly as part of the prop).
- Anything that resembles another game's characters, helmets, logos or colour schemes.

---

### 2. The prompt set for every character

**Every time an agent or a person asks for a character, deliver this full set of prompts, in this
order, every one filled in and ready to copy.** Each prompt is run after the one it depends on has
been picked, because later prompts attach the picked image.

| # | Prompt | Makes | Attach | Run after |
|---|---|---|---|---|
| **1** | **2D concept** | The character in an idle-action pose, three-quarter view | Style references only | First |
| **2** | **2D turnaround** | Front, side and back views on one sheet, neutral pose, hands empty | Picked #1 | #1 picked |
| **3** | **2D prop sheet**, one per prop | Each weapon, helmet, shield or other removable item on its own, front, side and back | Picked #1 and #2 | #2 picked |
| **4** | **3D front view** | The character rebuilt as a 3D model render, from the front | Picked #2 and #1 | #2 picked |
| **5** | **3D side view** | The same 3D model, from the right side | Picked #4 and #2 | #4 picked |
| **6** | **3D back view** | The same 3D model, from the back | Picked #4, #5 and #2 | #4 picked |
| **7** | **3D prop views**, per prop: front, side, back as three prompts | Each prop as a 3D render | Picked #3 and #4 | #3 and #4 picked |

#### Rules for the set

- **One character description, pasted everywhere.** Write the description block (below) once and
  paste it word for word into every prompt of the set. Never reword it between prompts.
- **What counts as a prop:** anything that could be a separate 3D part: hand-held weapons, shields,
  helmets, hats and crowns, staffs, bows and quivers, capes if they come off, the horse's saddle. A
  character with a sword, shield and helmet gets **three** prop sheets (#3) and **nine** 3D prop
  prompts (#7).
- **The turnaround is for modelling:** worn items (helmet, armour, cape) are **on**, hand-held items
  are **off** (hands empty and relaxed). Every prop still gets its own sheet.
- **Mounts** (the horse) are part of the character, not a prop: show rider and horse together in
  every view.
- **Background:** plain flat `#CECECE` grey, edge to edge, in every prompt (see *Prompt Library*).
- **Same tool, same seed** for the whole set; log the tool with each run.
- **3D comes from 2D, never from text alone.** Prompts 4–7 always attach the picked 2D images.
- **File names** (in `images/characters/`): `[name]-01-concept.png`, `[name]-02-turnaround.png`,
  `[name]-03-prop-[prop].png`, `[name]-04-3d-front.png`, `[name]-05-3d-side.png`,
  `[name]-06-3d-back.png`, `[name]-07-3d-[prop]-[view].png`.
- **Every take goes to Asset Review** (`review.py add`), kept or not.

#### How to answer a character request

Reply with, in this order:

1. The **character description block**, filled in.
2. The **prop list** (every item that gets prompt #3 and #7).
3. **Prompts 1–7** in code blocks, every bracket filled, with the **Attach** line above each.

If the request doesn't say enough to fill the description (faction, rank, colours, props), fill it
from the GDD's class table and these rules, and say which choices you made.

---

### 3. Style blocks (version 1)

Paste word for word into paragraph 2 of the matching prompts.

**2D character style block v1** (prompts 1, 2, 3):

```
Polished stylised cartoon character art for a mobile game set in a warm, sunny fantasy market town, painted with soft volume so it looks like a hand-painted vinyl toy figure, but still a 2D painting, not a photo and not a 3D render. Chunky rounded shapes, an oversized head and big hands on a short sturdy body, short legs, chunky oversized gear. Bright, warm, saturated colours. Big expressive eyes and a face with attitude. A thin dark warm-brown line around the silhouette and the main shapes. Soft shading with smooth gradients, warm light from the upper left and a gentle rim light, small crisp highlights only on steel, gold and gems. Brushed steel, gold trim, matte cloth, leather and wood all read clearly. No glow, no magic effects, no sparkles, no shadow on the ground. Everything in sharp focus.
```

**3D character style block v1** (prompts 4, 5, 6, 7):

```
Stylised 3D game character model render for a mobile game, a faithful 3D rebuild of the attached 2D design with the same proportions, colours and details. Smooth sculpted chunky shapes with soft rounded edges, simple clean forms that a low-poly mobile game model could match, hand-painted-look colour textures with soft painted shading. No fine surface noise, no realistic pores, scratches or wear. Soft neutral studio lighting from the front left with a gentle fill light, no strong cast shadows, no rim glow. Orthographic camera at the character's chest height, no perspective distortion. Matte cloth and leather, softly shiny steel and gold. No effects, no glow, no ground, no shadow on the background.
```

### 4. The character description block

Fill once per character; paste into every prompt where `[DESCRIPTION]` appears.

```
[NAME], a [rank / role] of the [Crown / Wild] faction. [Body: build, height in heads, posture.] [Face: eyes, brows, mouth, hair or beard, expression; or the helmet / hood that hides it.] [Outfit from head to feet: helmet or hat, torso, arms, belt, legs, boots, cape, with colours and materials.] [Team colour: where the blue trim sits (plume, cape, tabard, shield crest).] Props: [list of props with one line each].
```

Example (Footman, rank 1 Sword):

```
The Footman, a rank-1 front-line soldier of the Crown faction. A stocky little soldier about two and a half heads tall, broad chest, big gauntleted hands, short sturdy legs, standing firm. His face is hidden by a big round-topped steel great helm with a dark T-shaped visor slit and a tall royal-blue feather plume curling backwards. Brushed steel breastplate with round gold rivets at the shoulders, steel pauldrons and gauntlets, a brown leather belt with a big gold buckle, a short skirt of blue-steel scale mail, steel greaves and dark steel boots. Team colour: the blue plume. Props: a short, broad steel sword with a gold cross-guard, brown leather grip and round gold pommel; a round wooden shield with a steel rim and a steel boss in the middle; the great helm with its blue plume.
```

---

### 5. Prompt templates

Fill every `[bracket]`. `[DESCRIPTION]` is the full description block, `[2D STYLE]` and
`[3D STYLE]` are the style blocks above.

#### Prompt 1: 2D concept (idle-action pose)

**Attach:** the style references in *Reference Images* (until there are some: the unit cards crop of
`images/concept/Player_selects_units_for_battle_32639c6f_2K.jpg`).

```
Game character concept art, portrait 3:4: one single cartoon character for a mobile game, full body from head to feet, in a three-quarter view turned slightly to the left, standing in an idle-action pose: [POSE: ready for action but at rest, e.g. "feet planted wide, sword held low and forward in the right hand, shield raised on the left arm, leaning slightly into the next step"]. Centred, filling about 80 percent of the image height, with a clear margin all round. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

[2D STYLE]

[DESCRIPTION]

No other characters, no scene, no ground, no shadow, no base or disc under the feet, no effects or sparkles, no text.

Key points to get right: exactly one character, full body, three-quarter view, idle-action pose; [the 3–5 details that matter most, e.g. "blue plume, big round shield, short broad sword, about two and a half heads tall"]; plain flat #CECECE grey background edge to edge.
```

#### Prompt 2: 2D turnaround (front, side, back)

**Attach:** picked `[name]-01-concept.png`.

```
Game character turnaround sheet, landscape 16:9: the attached character drawn three times in one row, in three equal cells across the full width of the image. Left to right: the front view, facing the viewer squarely; the right side view in profile, facing the right edge of the image; the back view, facing away from the viewer. All three views are the same character at exactly the same scale, standing on one shared ground line, flat views with no perspective, seen at eye level. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, and nothing else on it: no ground, shadow, grid lines, frames, labels or text.

[2D STYLE]

[DESCRIPTION]

Every view is in a relaxed neutral pose for 3D modelling: standing straight and symmetrical, feet about shoulder-width apart, arms down and slightly away from the body so there is a gap under the arms, hands open, relaxed and empty. Worn items stay on: [WORN ITEMS, e.g. "the great helm with its plume, the armour, the belt"]. Hand-held items are left out: [HELD ITEMS, e.g. "no sword and no shield"]. In the side view: [SIDE DETAILS]. In the back view: [BACK DETAILS].

Key points to get right: the same character as the attached concept, in three flat views (front, right side facing right, back), same scale on one ground line, empty open hands, [held items] not shown; [2–3 details]; no labels or text; plain flat #CECECE grey background edge to edge.
```

#### Prompt 3: 2D prop sheet (one per prop)

**Attach:** picked `[name]-01-concept.png` and `[name]-02-turnaround.png`.

```
Game prop turnaround sheet, landscape 16:9: one single [PROP] from the attached character, on its own, drawn three times in one row in three equal cells across the full width of the image. Left to right: the front view, the right side view, the back view. All three views at exactly the same scale, centred in their cells on one shared centre line, flat views with no perspective. [ORIENTATION: e.g. "the sword stands upright, point up" / "the helmet sits upright as if worn" / "the shield stands upright, front facing the viewer"]. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, and nothing else on it: no hands, no character, no stand, no shadow, no labels or text.

[2D STYLE]

The prop: [PROP DESCRIPTION, copied from the props line of the description block and expanded: shape, size compared to the character, materials, colours, every part]. It must match the attached character exactly. In the side view: [SIDE DETAILS, e.g. "the blade's thickness, the guard seen end-on"]. In the back view: [BACK DETAILS, e.g. "the shield's wooden back with two leather straps"].

Key points to get right: exactly one [PROP] in three flat views, same scale, nobody holding it; chunky and oversized like the character's gear; matches the attached character; plain flat #CECECE grey background edge to edge.
```

#### Prompt 4: 3D front view

**Attach:** picked `[name]-02-turnaround.png` and `[name]-01-concept.png`.

```
3D character model render, portrait 3:4: the attached character rebuilt as a 3D game model, shown from the front, facing the viewer squarely, full body from head to feet, centred, filling about 80 percent of the image height. Same relaxed neutral pose as the front view of the attached turnaround: standing straight and symmetrical, arms down and slightly away from the body, hands open and empty. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

[3D STYLE]

[DESCRIPTION]

Hand-held items are left out: [HELD ITEMS]. No ground, no shadow, no base, no effects, no text.

Key points to get right: the same character as the attached 2D turnaround, now in 3D, front view only; same proportions (about [N] heads tall) and colours; empty hands; orthographic, no perspective; plain flat #CECECE grey background edge to edge.
```

#### Prompt 5: 3D side view

**Attach:** picked `[name]-04-3d-front.png` and `[name]-02-turnaround.png`.

```
3D character model render, portrait 3:4: the exact same 3D character model as the attached front render, now shown from its right side in profile, facing the right edge of the image, full body from head to feet, centred, filling about 80 percent of the image height, at the same scale and in the same pose as the front render. Use the side view of the attached 2D turnaround for the profile shapes. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

[3D STYLE]

[DESCRIPTION]

Hand-held items are left out: [HELD ITEMS]. In profile: [SIDE DETAILS]. No ground, no shadow, no base, no effects, no text.

Key points to get right: the same model, materials and lighting as the attached front render; a true side profile facing right; same scale and pose; orthographic, no perspective; plain flat #CECECE grey background edge to edge.
```

#### Prompt 6: 3D back view

**Attach:** picked `[name]-04-3d-front.png`, `[name]-05-3d-side.png` and `[name]-02-turnaround.png`.

```
3D character model render, portrait 3:4: the exact same 3D character model as the attached front and side renders, now shown from directly behind, facing away from the viewer, full body from head to feet, centred, filling about 80 percent of the image height, at the same scale and in the same pose. Use the back view of the attached 2D turnaround for the back details. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

[3D STYLE]

[DESCRIPTION]

Hand-held items are left out: [HELD ITEMS]. From the back: [BACK DETAILS]. No ground, no shadow, no base, no effects, no text.

Key points to get right: the same model, materials and lighting as the attached renders; a true back view, no face visible; same scale and pose; orthographic, no perspective; plain flat #CECECE grey background edge to edge.
```

#### Prompt 7: 3D prop views (three prompts per prop)

Run once each for `front`, `right side` and `back`. **Attach:** picked `[name]-03-prop-[prop].png`,
`[name]-04-3d-front.png`, and for side and back also the picked 3D front view of this prop.

```
3D game prop model render, square 1:1: the [PROP] from the attached prop sheet rebuilt as a 3D game model, on its own, shown from the [VIEW: front / right side / back], [ORIENTATION], centred, filling about 80 percent of the image. Its materials and finish match the attached 3D character render exactly. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge, with nothing else on it.

[3D STYLE]

The prop: [PROP DESCRIPTION, same as prompt 3].

No hands, no character, no stand, no ground, no shadow, no effects, no text.

Key points to get right: exactly one [PROP], [VIEW] view only, matching the attached 2D prop sheet and the 3D character's materials; chunky and oversized; orthographic, no perspective; plain flat #CECECE grey background edge to edge.
```

---

### 6. Check before picking

- **Proportions:** count the heads; matches the table in section 1.
- **Same character:** put every image of the set side by side. Same colours, same parts, same
  number of rivets and plates, same plume. Anything that drifted is rerun, not picked.
- **Turnaround and 3D views:** hands empty, held props absent, gap under the arms, side view is a
  true profile, back view shows no face.
- **3D views:** same scale and pose in front, side and back; orthographic (no foreshortened feet or
  big hands from a close camera).
- **Readable small:** shrink the concept to card size; the class still reads from the silhouette.
- **Team colour:** swapping the blue parts to red would make a clear enemy version.
- **Background** exactly `#CECECE`, edge to edge.
- Plus the general checks in *Prompt Library* → *Check before picking*.
