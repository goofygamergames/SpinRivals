# Spin Rivals Asset Review

Every piece of generated art for Spin Rivals is filed, reviewed and tracked here. Lessons from the reviews
are then fed back into the [style guide](../Styleguide/), so each round of art needs fewer retakes.

## The loop

```
   ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
   │ 1. Generate  │ ──▶ │ 2. Register  │ ──▶ │ 3. Review    │ ──▶ │ 4. Feed back │
   │ from the     │     │ every take   │     │ approve one, │     │ into the     │
   │ style guide  │     │ review.py add│     │ explain rest │     │ style guide  │
   └──────────────┘     └──────────────┘     └──────────────┘     └──────┬───────┘
          ▲                                                              │
          └──────────────────── clearer rules and prompts ◀──────────────┘
```

1. **Generate.** An engineer or an agent follows the style guide (usually a prompt in
   `prompt-library.md`) to make new art.
2. **Register.** Every take goes in here, kept or not, with the prompt version and tool that made it.
   An asset is one thing the game needs (the SPIN button, the Footman turnaround); its takes are
   *generations*.
3. **Review.** On the review page, a person approves the keeper and rejects the rest. A rejection always says
   what went wrong: one or more **issue tags** and a note. Notes on an approved take record what worked.
4. **Feed back.** On command (`/asset-feedback`), the open notes are grouped by the style guide section each
   issue tag points at, written into a report in `feedback/`, and the agent makes those sections and prompts
   clearer. The report records what changed.

## Viewing and reviewing

Double-click `serve.bat` (or run `python serve.py` here). It opens http://localhost:8042. The page needs this
server: it saves reviews into the asset files. Run the style guide (`../Styleguide/serve.bat`, port 8041)
alongside it to follow the links into the guide.

On an asset, click a generation to review it. Keys: **A** approve, **R** reject, **U** undecided, **← →** previous and
next, **Ctrl+Enter** save and jump to the next take awaiting review, **Esc** close.

## Commands

Run from this folder:

| Command | What it does |
|---|---|
| `python review.py new <id> --name "…" --type ui --section prompt-library.md --by NAME` | Register a new asset |
| `python review.py add <id> <image> --prompt-version v1 --tool "…" --by NAME --prompt-file p.txt` | File a generation (copied in as `g001`, `g002`, …) |
| `python review.py review <id> g002 approve\|reject\|pending --issues palette,text --notes "…"` | Review from the command line |
| `python review.py status [<id>]` | Overview, or every take of one asset |
| `python review.py feedback [--dry-run]` | Collect open lessons into `feedback/<date>-<n>.md` |
| `python review.py applied <report> --summary "change one; change two"` | Mark a report as applied |
| `python review.py selfcheck` | Validate every asset file and issue tag |

Asset types: `ui`, `unit`, `ruler`, `environment`, `prop`, `vfx`, `screen`, `other`.

## Issue tags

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

## Files

| Path | Purpose |
|---|---|
| `assets/<id>/asset.json` | One asset: its details, every generation, verdicts, notes, issue tags |
| `assets/<id>/generations/` | The generation images (`g001.png`, …). PNGs go through Git LFS |
| `feedback/<date>-<n>.md` | Feedback reports and what was changed in the style guide |
| `index.html` | The review page: self-contained, no build step |
| `serve.py` / `serve.bat` | Local server and review API |
| `review.py` | The data model and command line |
| `AGENTS.md` | Rules for agents that generate, register or review art |

`assets/example-spin-button/` is an example with placeholder images. Delete it once real art arrives.
