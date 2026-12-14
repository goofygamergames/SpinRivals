# Agent Instructions: Asset Review
**Updated:** 2026-12-14

Rules for any AI agent (or subagent) that generates, registers, reviews or feeds back art for Spin Rivals.
Read `README.md` in this folder for the loop and the commands; run every command from this folder.

## When you generate art

1. **Follow the style guide** (`../Styleguide/`): start from the matching prompt in `prompt-library.md` and
   keep its style blocks word for word.
2. **Register every take, kept or not,** in the same task, right after it is made:
   - New asset: `python review.py new <id> --name "<Name>" --type <type> --section <styleguide-file> --by "<who asked>"`.
     The id is lowercase kebab-case (`footman-2d-turnaround`, `spin-button`). Reuse the existing asset when
     the art is another take of the same thing: check `python review.py status` first.
   - Each take: `python review.py add <id> <image> --prompt-version <vN> --tool "<tool and model>" --by "<agent or person>" --prompt-file <file>`.
     Always pass the exact prompt that made it, so a reviewer can see why it came out that way.
3. **Don't approve your own art.** Takes stay *Awaiting review* until a person reviews them. Tell the
   user how many takes are waiting and give them the link (http://localhost:8042/#/asset/<id>).
4. **A new prompt version** is registered with a new `--prompt-version`; never reuse a version number
   for a changed prompt.

## When asked to review

Only when a person asks you to review, and say that your verdicts are suggestions:
`python review.py review <id> <gen> approve|reject --issues <tags> --notes "..." --reviewer "agent (suggested)"`.
A rejection must have at least one issue tag or a note saying what went wrong. Approving a take replaces
the asset's previously approved one.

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

Never edit `asset.json` files by hand; use `review.py` so verdicts, approvals and feedback stay consistent.
