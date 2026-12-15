---
generation: g001
asset: spin-button
asset_type: ui
stage: design
kind: element
part:
view:
based_on:
image: g001.png
created: 2026-12-14
creator_type: agent
creator_name: Claude Code
agent_model: claude-opus-5-5
requested_by: Jelmer
tool: Nano Banana (gemini-3.1-flash)
prompt_version: v1
attachments: Styleguide/images/ui-style-ref.png
verdict: pending
reviewer:
reviewed:
issues:
failure:
feedback:
---
# g001

<!--
One file per generation, next to its image, same name: assets/<asset>/g001.md + g001.png.
review.py add writes this file for you; write it by hand only when you add an image by hand.
Who made it:
  creator_type  agent | human
  creator_name  the person's name, or the agent's name (Claude Code, a subagent's name...)
  agent_model   agents only: the model id (claude-opus-5-5); empty for a human
  requested_by  the person the art was made for
Where it sits in the pipeline:
  stage         design | 3d | rig | unity  (only the stages of the asset's type)
  kind          design: concept, turnaround, key-poses, element; 3d: 3d-turnaround, model, 3d-key-poses;
                rig: rig, animation; unity: in-game; any stage: other
  part          a prop the take shows on its own (sword, great-helm), or empty for the character itself
  view          front | side | back | three-quarter | top | other; required for turnaround and 3d-turnaround.
                Each stage + kind + part + view has its own approved take
  based_on      the generation it was made from (a 3D take: the 2D turnaround it converts), or empty
How it was made:
  asset_type    same as the asset's type
  tool          tool and model (image generator, 3D generator, rigging tool, Unity version)
  prompt_version  the style guide prompt version (v1, v2...); a changed prompt is a new version
  attachments   reference images attached to the prompt, comma-separated
Review fields (verdict, reviewer, reviewed, issues, failure, feedback) and "Review notes" are filled in by the
review page or review.py review: leave them as they are.
-->

## Prompt

```text
The exact prompt that made this image, pasted in full.
```

## Creator notes

Anything the reviewer should know: what you changed since the last take, what you were testing.

## Review notes

