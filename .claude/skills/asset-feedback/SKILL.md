---
name: asset-feedback
description: Feed Spin Rivals asset review notes back into the style guide. Use when the user runs /asset-feedback or asks to turn art review feedback, rejected generations or review lessons into style guide or prompt library changes.
---

# Asset feedback

Closes the art loop: the notes reviewers left on generated art (`Docs/AssetReview`) become clearer rules and
prompts in the style guide (`Docs/Styleguide`).

Follow **The feedback loop** in `Docs/AssetReview/AGENTS.md` exactly. In short, from `Docs/AssetReview`:

1. `python review.py feedback` → read the new `feedback/<report>.md` (stop if there is no open feedback).
2. For each style guide section listed, fix the cause of each problem in that section or its prompt in
   `Docs/Styleguide/prompt-library.md` (new prompt version + results log row when a prompt changes).
   Follow `Docs/Styleguide/AGENTS.md`.
3. Fill in *Changes made to the style guide* in the report, then
   `python review.py applied <report> --summary "<change one>; <change two>"`.
4. `python review.py selfcheck`, then tell the user what changed in which section, and which lessons
   each change answers.

If the user adds `--dry-run` or asks only to see the feedback, run `python review.py feedback --dry-run`,
show the grouped lessons and change nothing.
