# Spin Rivals Asset Review

Every piece of generated art for Spin Rivals is filed, reviewed and tracked here. Lessons from the reviews
are fed back into the [style guide](../Styleguide/), so each round of art needs fewer retakes. Reviews are
also collected in a [Google Sheet](https://docs.google.com/spreadsheets/d/13QULo86ZB-51JE3ED2XsNdIyEMkTaE2tCrlBypp8v1E/edit)
for the team (setup: [`google-sheet/README.md`](google-sheet/README.md)).

## The loop

```
   ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
   │ 1. Generate  │ ──▶ │ 2. Register  │ ──▶ │ 3. Review    │ ──▶ │ 4. Feed back │
   │ from the     │     │ image + .md  │     │ approve one, │     │ into the     │
   │ style guide  │     │ per take     │     │ explain rest │     │ style guide  │
   └──────────────┘     └──────────────┘     └──────┬───────┘     └──────┬───────┘
          ▲                                         │ Google Sheet       │
          └──────────────────── clearer rules and prompts ◀──────────────┘
```

1. **Generate.** An engineer or an agent follows the style guide (usually a prompt in `prompt-library.md`).
2. **Register.** Every take goes in here, kept or not, as an image plus a markdown file that says who made it
   and how.
3. **Review.** Stage by stage (Design, 3D, Rig, Unity), a person approves the keeper, **rejects** a design that
   is wrong (with issue tags), or marks a generation that broke as **failed** (with a failure reason). The review
   is written into the take's markdown file and sent to the Google Sheet.
4. **Feed back.** On command (`/asset-feedback`), the open notes are grouped by the style guide section each
   issue tag points at, written into a report in `feedback/`, and the agent makes those sections clearer.

## Files: one folder per asset, one .md per generation

```
assets/
  spin-button/                 one folder per asset: lowercase-kebab-case
    asset.md                   what the asset is: name, type, style guide section
    g001.png  g001.md          generation 1: the image and its record (stage, kind, creator, prompt, review)
    g002.png  g002.md          generation 2 ...
```

**Rules for every generation:**

- **Every take gets a `.md` next to its image, with the same name** (`g003.png` + `g003.md`), kept or not.
  `review.py add` writes both; by hand, copy [`templates/generation.md`](templates/generation.md).
- The `.md` says **who made it**: `creator_type` (`agent` or `human`), `creator_name` (the person, or the
  agent's name) and, for an agent, `agent_model`; plus `requested_by`.
- It says **where it sits in the pipeline**: `stage`, `kind`, and `based_on` when it was made from another take.
- It says **what it is and how it was made**: `asset_type`, `tool`, `prompt_version`, `attachments`, and the
  full prompt under **## Prompt**.
- The review fields (`verdict`, `reviewer`, `reviewed`, `issues`, `failure`, `feedback`) and **## Review notes** belong to
  the review page and `review.py review`. Leave them alone when writing the file.
- A new asset needs `asset.md` first ([`templates/asset.md`](templates/asset.md), or `review.py new`).
- Files are picked up automatically: refresh the page and a new folder or `.md` is there. Run
  `python review.py selfcheck` to catch a missing field, an image without a `.md`, or a type mismatch.

## Pipeline stages

Every asset goes through stages, in order. The asset page has one section per stage, with the takes grouped
by kind. A take can also name its **view** (`view:` front, side, back, ...) and the **part** it shows (`part:`
empty for the character itself, or a prop such as `sword`). Each stage + kind + part + view is a slot with at
most one approved take (approving a new one marks the old one *superseded*), so a turnaround's front, side and
back views, and each prop's views, are approved one by one. On the page they sit side by side, one column each.
Turnaround and 3D turnaround takes always need a view.

| Stage | Kinds (`kind:`) | What goes in it |
|---|---|---|
| **Design** (`design`) | `concept`, `turnaround`, `key-poses`, `element`, `other` | 2D concepts, the 2D turnaround, 2D key poses; a UI element's design |
| **3D** (`3d`) | `3d-turnaround`, `model`, `3d-key-poses`, `other` | The 2D design rebuilt in 3D, the model, the 3D pose sheet |
| **Rig** (`rig`) | `rig`, `animation`, `other` | Rig tests and animation clips (`.mp4`/`.webm`/`.gif` play on the page) |
| **Unity** (`unity`) | `in-game`, `other` | Captures from the Editor or a build: how it looks in game |

Which stages an asset goes through depends on its type: **unit, ruler, other**: Design, 3D, Rig, Unity;
**environment, prop**: Design, 3D, Unity; **ui, vfx, screen**: Design, Unity.

A take made from another one says so with `based_on` (a 3D turnaround from the approved 2D turnaround). If that
source is later rejected or failed, every take built on it shows a warning.

The style guide's character prompt set (`character-style.md` section 2) maps onto the stages: Prompt 1 (2D
concept) → Design / `concept`; Prompts 2a, 2b, 2c (the 2D front, side and back views, one take each) → Design /
`turnaround` with `--view front|side|back`; Prompt 3 (prop sheet) → Design / `other` with `--part <prop>`;
Prompts 4, 5, 6 (3D front, side, back) → 3D / `3d-turnaround` with `--view`; Prompt 7 (3D prop views) → 3D /
`3d-turnaround` with `--part <prop> --view front|side|back`; key pose sheets → Design / `key-poses` and 3D / `3d-key-poses`.

## Verdicts

| Verdict | When | Needs |
|---|---|---|
| **Approved** | The keeper for its stage and kind | Optional note on what worked |
| **Design rejected** | The generation worked, but the design is wrong | An issue tag or a note: these become style guide lessons |
| **Failed** | The generation broke, whatever the design: blank, cut off, glitches, ignored the references, broken rig or import | A failure reason or a note: these become prompt and pipeline fixes |
| **Undecided** | Not reviewed yet (*Awaiting review*) | |
| **Superseded** | Was approved, then another take in the same slot was approved | Set automatically |

Failure reasons: `blank`, `cut-off`, `artifacts`, `wrong-subject`, `ignored-references`, `wrong-format`,
`import-error`, `tool-error`, `other`.

## Asset types

Each type has a colour, used on the cards, the legend (click it to filter) and the Google Sheet.

| Type | Colour | For |
|---|---|---|
| `ui` | blue `#0071e3` | Buttons, panels, icons, HUD pieces |
| `unit` | red `#e5484d` | Army units: turnarounds, poses, 3D sheets |
| `ruler` | purple `#8e4ec6` | Ruler avatars at the table |
| `environment` | green `#30a46c` | The table, the town square, the kingdom |
| `prop` | orange `#c2702a` | Scenery props |
| `vfx` | pink `#d6409f` | Effects |
| `screen` | teal `#0d9488` | Full-screen mock-ups |
| `other` | grey `#8b8d98` | Anything else |

Creators show as 🤖 **Agent** or 👤 **Human** on every take.

## Viewing and reviewing

Double-click `serve.bat` (or run `python serve.py` here). It opens http://localhost:8042. The page needs this
server: it reads the markdown files and saves reviews into them. Run the style guide (`../Styleguide/serve.bat`,
port 8041) alongside it to follow the links into the guide.

On an asset, click a take to review it. Keys: **A** approve, **R** reject design, **F** failed, **U** undecided, **← →** previous and
next, **Ctrl+Enter** save and jump to the next take awaiting review, **Esc** close. The footer says whether
reviews are reaching the Google Sheet.

## Commands

Run from this folder:

| Command | What it does |
|---|---|
| `python review.py new <id> --name "…" --type ui --section prompt-library.md --by NAME` | Register an asset (`asset.md`) |
| `python review.py add <id> <file> --stage design --kind turnaround --prompt-version v1 --tool "…" --creator-type agent --creator-name "Claude Code" --agent-model claude-opus-5-5 --prompt-file p.txt [--based-on g001]` | File a take: copies the file as `g00N` and writes `g00N.md` |
| `python review.py review <id> g002 approve\|reject\|fail\|pending [--issues palette,text] [--failure cut-off] --notes "…"` | Review from the command line (also updates the Sheet) |
| (review page) | A `.glb` take opens in a 3D viewer: Shaded, Clay, Albedo and the model's other texture maps (normal, roughness, metallic, AO, greyed out when missing), a Wireframe overlay, Studio light or a Sun with direction, height, strength and fill sliders, Front/Side/Back cameras, triangle and texture stats. It loads three.js from a CDN (`viewer3d.js`) |
| `python review.py approve-stage <id> design\|3d\|rig\|unity --reviewer "<name>" [--undo]` | Approve a whole stage (the **✓ Approve** button next to each stage on the page): the stage turns green while every take keeps its own verdict. Stored as `stage_approved` in `asset.md` |
| `python review.py status [<id>]` | Overview, or every take of one asset |
| `python review.py feedback [--dry-run]` | Collect open lessons into `feedback/<date>-<n>.md` |
| `python review.py applied <report> --summary "change one; change two"` | Mark a report as applied |
| `python review.py sheet-test` / `sheet-sync` | Check the Google Sheet connection / send every take to it |
| `python review.py selfcheck` | Validate every asset and generation file |

## Issue tags (why a design is rejected)

Each tag points at the style guide section that should get clearer when the tag keeps coming back. The list
lives in `review.py` (`ISSUES`).

| Tag | Meaning | Feeds back into |
|---|---|---|
| `off-style` | Doesn't look like it belongs in the game | `core-visual-rules.md` |
| `proportions` | Proportions or silhouette wrong | `character-style.md` |
| `face` | Face or expression wrong | `character-style.md` |
| `palette` | Colours wrong | `materials-and-color.md` |
| `outline-shading` | Outline or shading wrong | `core-visual-rules.md` |
| `readability` | Doesn't read at phone size | `core-visual-rules.md` |
| `composition` | Framing or layout wrong | `prompt-library.md` |
| `background` | Wrong background | `prompt-library.md` |
| `text` | Text or lettering wrong | `ui-and-feedback.md` |
| `environment` | Environment look wrong | `environment-style.md` |
| `vfx` | Effects baked in, or effects wrong | `vfx-and-motion.md` |
| `originality` | Too close to another game | `what-to-avoid.md` |
| `technical` | Breaks the technical spec | `technical-spec.md` |
| `prompt-ignored` | The model ignored part of the prompt | `prompt-library.md` |

## Everything in this folder

| Path | Purpose |
|---|---|
| `assets/<asset>/` | `asset.md`, and an image + `.md` per generation |
| `templates/` | `asset.md` and `generation.md` to copy when writing files by hand |
| `feedback/<date>-<n>.md` | Feedback reports and what was changed in the style guide |
| `google-sheet/` | The Apps Script for the Google Sheet and its setup |
| `sheet.example.json` | Copy to `sheet.json` (not committed) with the Sheet's URL and token |
| `index.html` | The review page: self-contained, no build step |
| `serve.py` / `serve.bat` | Local server and review API |
| `review.py` | The data model and command line |
| `AGENTS.md` | Rules for agents that generate, register or review art |
