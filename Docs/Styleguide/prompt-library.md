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

### 2D character style block (EXAMPLE)

> EXAMPLE: format only. Not approved.

```
Bold flat 2D cartoon illustration for a mobile game set in a warm, classic fantasy kingdom, a little more grown-up than cute, not a 3D render and not a photo: chunky readable shapes, bright saturated colours, faces with attitude, one thick dark outline around the whole character and every shape, simple cel shading with one darker tone for shadows and one lighter tone for highlights, soft light from the upper left, no glow, no shiny highlights and no shadow of any kind under the character. Everything in sharp focus.
```

### 3D model sheet style block

Not written yet. Written once the 2D look is locked: a 3D sheet is always made from a picked 2D
render, never from text alone.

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

Every unit gets the same set of prompts, run in order, each one built on the picked result of the one
before:

| Prompt | What it makes | Run after |
|---|---|---|
| 1. 2D turnaround | Front, side and back in an A-pose, plus the weapon on its own | First |
| 2. Key poses | Idle, attack, hit and defeat poses, one pose per generation | Prompt 1 is picked |
| 3. 2D-to-3D turnaround | The picked turnaround rebuilt as a 3D render, same views | Prompt 1 is picked |
| 4. 3D key pose sheet | The picked poses rebuilt in 3D on one sheet | Prompts 2 and 3 are picked |

Write **one description** per unit (body, colours, face, outfit, weapon) and paste it word for word
into Prompts 1 and 3, so the 2D and 3D versions match. Ranks of one class share the same base
design; a higher rank adds armour and detail, never a new silhouette.

### Footman: Prompt 1, 2D turnaround (EXAMPLE)

> EXAMPLE: shows a complete unit entry. Rank 1 of the Sword class (Crown faction) from the GDD.
> Version 1, not run yet. Uses the 2D character style block.

**Attach:** none yet (later: a picked unit as the style reference).

```
Game character turnaround sheet, landscape 16:9: one single cartoon soldier character for a mobile game, drawn three times in one row, plus his sword on its own, laid out on an invisible row of four equal cells across the full width of the image. Left to right: the front view, facing the viewer squarely; the right side view in profile, facing the right edge of the image; the back view, facing away from the viewer; and in the fourth cell the sword on its own, standing upright. Each view is centred in its own cell with a clear margin all round. All three views are the same character at exactly the same scale, standing on one shared ground line. Flat views with no perspective, seen at eye level. Plain flat solid grey background in exactly one colour, #CECECE (RGB 206, 206, 206), even from edge to edge with no gradient or vignette, and nothing else on it: no ground, shadow, grid lines, frames, labels or text.

Bold flat 2D cartoon illustration for a mobile game set in a warm, classic fantasy kingdom, a little more grown-up than cute, not a 3D render and not a photo: chunky readable shapes, bright saturated colours, faces with attitude, one thick dark outline around the whole character and every shape, simple cel shading with one darker tone for shadows and one lighter tone for highlights, soft light from the upper left, no glow, no shiny highlights and no shadow of any kind under the character. Everything in sharp focus.

The character: [DESCRIPTION: a stocky young foot soldier with a big head and short sturdy legs, a confident grin and one raised eyebrow, a round steel helmet, a royal-blue tunic with a gold crown emblem over simple grey mail, brown boots and belt]. Every view is in a clean A-pose for 3D modelling: standing straight and symmetrical, feet about shoulder-width apart, arms straight out and down at about 45 degrees, clear of the body, hands open and empty. In the side view: [SIDE VIEW]. In the back view: [BACK VIEW]. The sword in the fourth cell: [PROP: a short, broad, chunky sword with a gold cross-guard and a brown leather grip].

Key points to get right: one character in three flat views (front, right side facing right, back) plus the sword on its own, all at the same scale on one ground line, in the same A-pose with empty open hands. [The 3–5 details that matter most.] Thick dark outline and simple cel shading. No shadow, no labels or text. Plain flat #CECECE grey background, even from edge to edge.
```

| Version | Date | Tool | Result | Notes |
|---|---|---|---|---|
| v1 | | | Not run | Fill the brackets before running |

---

## 4. Rulers and the table

Not written yet.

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

Nothing yet. When an approach is tried and dropped, add one line here saying what it was and why it
was dropped, so nobody tries it again.
