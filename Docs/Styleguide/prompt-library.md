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

### Queen Elara: 2D concept (avatar prompt 1)

The pilot of the ten-ruler batch (rulers are listed in `Docs/GameDesign/ruler-avatars.md`). Uses the
2D avatar style block and avatar prompt 1 from *Characters*, with Elara's description block.
**Attach:** a crop of the three rulers from `images/concept/Fantasy_spin_and_battle_game_ada944c6_2K.jpg`.
The exact prompts are stored with each take in Asset Review (`ruler-elara`).

| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| v1 | 2026-12-14 | Unity AI CLI, Nano Banana 2.1, 2K 3:4 | Rejected | `ruler-elara/g001`: about 6½ heads tall, slim realistic limbs. Reviewer wants chibi proportions; the painted style and shading were good. Fixed in 2D avatar style block v2, the avatar proportion rule and Elara's description (no long neck, warm skin, short ruff) |

> **Update 2026-12-14:** rulers now have two versions (see *Characters → Avatars → Two versions*). The chibi
> target that `g001` was rejected against now applies to the **world** version only; its height is
> close to the new **battle** version (about five and a half heads). The next battle take uses the 2D
> battle avatar style block v3, saved as `avatar-elara-battle-01-concept.png`.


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
