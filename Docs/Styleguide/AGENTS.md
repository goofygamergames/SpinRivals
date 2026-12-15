---
title: Agent Instructions
hidden: true
---

# Agent Instructions: Style Guide
**Updated:** 2026-12-14

Rules for any AI agent that reads this style guide.

- The `.md` files in this folder are the source of truth. Read them; don't invent style wording.
- Most sections are still drafts (`status: draft`). Where a section is empty, say so and ask
  instead of guessing the style.
- **Originality:** never borrow characters, names, silhouettes, colour schemes or logos from any
  existing game (see `Docs/GameDesign/art-direction.md`). Never name a reference game in an
  image prompt.
- When a decision is made in conversation, write it into the matching section and remove its
  `status: draft` line once the section is complete.
- **Character requests:** whenever someone asks for a character (unit, champion or ruler), answer
  with the full prompt set in `character-style.md` → *The prompt set for every character*: 2D
  concept, the 2D turnaround as three separate images (front, side, back), one 2D sheet per prop (weapon, helmet, shield…), then 3D front, side and
  back as separate prompts, and 3D views of every prop; avatars add the faceless 3D front, the expression
  sheet and the faceless 3D model (prompts 8–10: the face is a texture, never part of the model). After
  that, rigging, the face UV island and the Unity set-up follow `character-pipeline.md`. Fill every bracket. Units use the unit
  style blocks and templates (sections 3–5); ruler avatars use the higher-detail ones in section 7.
- Tested prompts go in `prompt-library.md` with a results log; picked images go in `images/` and
  are registered in `reference-images.md`.
- **Every generated image goes to Asset Review** (`../AssetReview/`), kept or not: register it with
  `review.py add` in the same task, with its prompt version, tool and exact prompt, and leave it for a
  person to review. Follow `../AssetReview/AGENTS.md`.
- **Review lessons come back here.** When asked to run `/asset-feedback`, the open review notes are
  grouped by section of this guide; fix the rule or prompt that let each problem through.
