# Agent Instructions: Asset Review
**Updated:** 2026-12-15

Rules for any AI agent (or subagent) that generates, registers, reviews or feeds back art for Spin Rivals.
Read `README.md` in this folder for the loop and the commands; run every command from this folder.

## When you generate art

1. **Follow the style guide** (`../Styleguide/`): start from the matching prompt in `prompt-library.md` and
   keep its style blocks word for word.
2. **Register every take, kept or not,** in the same task, right after it is made. Each take is an image plus
   a markdown file with the same name in `assets/<asset>/` (`g003.png` + `g003.md`), and the page loads it
   automatically.
   - New asset: `python review.py new <id> --name "<Name>" --type <type> --section <styleguide-file> --by "<who asked>"`.
     The id is lowercase kebab-case (`footman-2d-turnaround`, `spin-button`). Reuse the existing asset when
     the art is another take of the same thing: check `python review.py status` first.
     Types: `ui`, `unit`, `ruler`, `environment`, `prop`, `vfx`, `screen`, `other`.
   - Each take: `python review.py add <id> <file> --stage <stage> --kind <kind> --prompt-version <vN>
     --tool "<tool and model>" --creator-type agent --creator-name "<your agent name>"
     --agent-model <your model id> --requested-by "<the person who asked>" --prompt-file <file>`.
   - **Pick the stage and kind** (README.md → Pipeline stages): the character prompt set
     (`character-style.md` section 2): Prompt 1 → `--stage design --kind concept`, Prompts 2a/2b/2c (2D front,
     side, back, one take each) → `design turnaround --view front|side|back`, Prompt 3 (prop sheet) →
     `design other --part <prop>`, Prompts 4/5/6 (3D front, side, back) → `3d 3d-turnaround --view …`,
     Prompt 7 (3D prop views) → `3d 3d-turnaround --part <prop> --view …`, avatar Prompt 8 (faceless 3D front) →
     `3d 3d-turnaround --part faceless --view front`, Prompt 9 (expression sheet) → `3d other --part expressions`,
     Prompt 10 (3D model) → `3d model`, Prompt 10b (prop 3D model) → `3d model --part <prop>`. Every view and every prop is its own
     approval slot, so always pass `--view` (and `--part` for a prop); key poses → `design key-poses` / `3d 3d-key-poses`; a UI element is
     `design element`; rigs and clips go in `rig`; captures from Unity in `unity in-game`.
   - **Say what it was made from** with `--based-on <gen>` (a 3D view from its picked 2D view, and so on).
     Only build on an **approved** take: never start the 3D stage from a design that is rejected or still
     awaiting review, unless the user asks.
     A subagent registers its own takes under its own name, with the parent's requester.
   - Always pass the exact prompt, and `--attachments` for the reference images you attached, so a
     reviewer can see why it came out that way.
   - Writing the files by hand instead: copy `templates/asset.md` and `templates/generation.md`, fill every
     field above the review fields, and leave the review fields empty.
3. **Don't approve your own art.** Takes stay *Awaiting review* until a person reviews them. Tell the
   user how many takes are waiting and give them the link (http://localhost:8042/#/asset/<id>).
4. **A new prompt version** is registered with a new `--prompt-version`; never reuse a version number
   for a changed prompt.
5. Run `python review.py selfcheck` before you finish.

## When asked to review

Only when a person asks you to review, and say that your verdicts are suggestions:
`python review.py review <id> <gen> approve|reject|fail --issues <tags> | --failure <reasons> --notes "..." --reviewer "agent (suggested)"`.
- **reject** = the generation worked but the design is wrong; needs an issue tag (`--issues`) or a note.
- **fail** = the generation broke (blank, cut off, glitches, ignored the references, broken rig or import);
  needs a failure reason (`--failure`) or a note.
- **approve** replaces the previously approved take of the same stage and kind.
- **A whole stage** (Design, 3D, Rig, Unity) can be approved at once with the **✓ Approve** button on the page or
  `review.py approve-stage`. That is a person's sign-off: never run it yourself unless the user tells you to.
You may mark an obviously broken output as failed yourself right after generating it (a blank image, a cut-off
sheet), with the reason, and then try again.

## The feedback loop (`/asset-feedback`)

When the user asks to feed the reviews back into the style guide:

1. `python review.py feedback` writes `feedback/<report>.md` and links every open lesson to it.
   Read the report. If it says there is no open feedback, stop and say so.
2. For each style guide section in the report, find **why** the rule or prompt let the problem through,
   and fix the cause, not the symptom:
   - A model kept ignoring an instruction → reword it as something visible, and repeat it in the
     prompt's **Key points**.
   - A rule was vague ("round", "bright") → make it concrete and checkable ("a perfectly round disc",
     a hex value).
   - The same mistake on several assets → a general rule in the section, not a patch in one prompt.
   - "What worked" notes → turn into a rule where they apply beyond one asset.
   - A prompt that was changed gets a new version and a results log row; old versions stay.
3. Keep the style guide's own rules (`../Styleguide/AGENTS.md`): plain wording, no reference game names,
   `status: draft` removed only when a section is complete. Add one line to *History* in
   `prompt-library.md` when an approach is dropped.
4. Fill in **Changes made to the style guide** in the report (file, what changed, which lessons it
   answers), then run `python review.py applied <report> --summary "<change one>; <change two>"`.
5. Run `python review.py selfcheck` and tell the user which sections changed and why.

Never edit the review fields (`verdict`, `reviewer`, `reviewed`, `issues`, `feedback`, **## Review notes**)
or `approved` / `stage_approved` in `asset.md` by hand: use the review page or `review.py review`, so approvals, the Google Sheet
and feedback stay consistent.

## The Google Sheet

Reviews are copied to the Spin Rivals Asset Review Sheet (`google-sheet/README.md`). Read it with the Google
Sheets connector when you need reviews across many assets; never write review rows into it by hand. Use only
this Sheet: never send Spin Rivals reviews to another project's sheet.
