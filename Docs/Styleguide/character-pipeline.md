---
title: Character Pipeline
emoji: 🧩
order: 132
status: draft
---

## Character Pipeline

**Updated:** 2026-12-15

How an approved avatar gets from its faceless 3D model and expression sheet to a prefab in Unity: rig,
face UV island, face atlas, import and set-up. Written from the first run on Chief Tarn Wolfmantle's battle
version (`ruler-tarn`); the other avatars follow once Jelmer has approved the pilot. The prompts that make
the inputs are in *Characters* (avatar prompts 8–10).

### What goes in

| Input | Where it comes from | Tarn battle |
|---|---|---|
| Faceless 3D model, approved | Avatar prompt 10 (or the multi-view route) | `ruler-tarn/g017` |
| Expression sheet, approved | Avatar prompt 9 | `ruler-tarn/g015` |

### 1. Rig (Uthana)

Rig the approved `.glb` with Uthana: it is the only rig that can later take generated motions
(text-to-motion, video-to-motion) straight onto the character, and it is cheap (18 credits).

```
unity ai generate --model uthana-character-rig --in <model.glb> --in-param reference_model \
  --param name=<name> --param include_fingers=false --param output_format=fbx \
  --out UnityCliGeneratedAssets/Generations/rulers/avatar-<name>-11-rig-v1.fbx --format ndjson --yes --billed-to <org>
```

- `include_fingers=false`: our hands are big mitten shapes; finger joints only lower the rig quality.
- `output_format=fbx`: Blender and Unity read it with no extra package.
- Keep the `partnerResultId` from the log: it is the Uthana character id that generated motions target.
- **Check** in Blender (x-ray, front and side): 22 bones with Mixamo names (`mixamorig:Hips` …
  `mixamorig:Head`), every joint inside the mesh at the hips, knees, elbows and neck. The rig comes back in
  a T-pose.

### 2. Face UV island and material slot (Blender, through the Blender MCP)

Done on the rigged FBX, so the rig is never touched. The body's own UV map stays as it is.

1. Import the FBX into the open scene (never `read_factory_settings`: it also stops the MCP server).
2. **Find the face polygons:** polygons weighted at least 0.3 to `mixamorig:Head`, facing forward (world
   normal Y below −0.15; the model faces −Y in Blender), whose albedo at the polygon centre is skin. Keep the
   largest connected piece (drops ears and neck), then fill holes. Tarn: 166 polygons.
3. **Second UV map `FaceUV`** on every loop: an orthographic projection from the front,
   `u = (x − cx) / S + 0.5`, `v = (z − cz) / S + 0.5`, where `S` is the side of the cell square in metres and
   `(cx, cz)` its centre. Tarn: `cx = 0.01`, `cz = 0.42`, `S = 0.19`, which puts the guide's eye line on the
   eyes of the original 3D front.
4. **Material slot `<Name>_Face`** for the face polygons; the rest keep `<Name>_Body`.
5. **Preview in Blender** with the idle cell and the crying cell (the largest face): the features sit inside
   the island and nothing is cut off except tears at the jaw line, which is fine.
6. **Export** `Assets/Art/Characters/Rulers/<Ruler>/<Name>.fbx` (selected armature and mesh, FBX scale
   all, forward −Z, up Y, no leaf bones, no animation, deform bones only), save the albedo next to it as
   `<Name>_Albedo.png`, and save the scene as `SourceAssets/Characters/<Ruler>/<name>.blend`.

### 3. Face atlas (local script, free)

```
python Tools/Faces/cut_face_sheet.py <approved sheet.png> UnityCliGeneratedAssets/Generations/rulers/faces/<name>-faces.png
```

Scales the sheet to 2048 px, keys the #00FF00 green to transparency, removes the green fringe, clears a thin
border in each cell, and writes a JSON with every cell's feature box (`--align` re-centres faces that drifted).
**Check:** every face in the same place, two nostril dots in every cell, no green edge. Copy it to the
character folder as `<Name>_Faces.png`.

### 4. Unity set-up (Editor builder)

Add the character to `CharacterPrefabBuilder.Characters` (`Assets/Scripts/Editor/`), then run
**Spin Rivals ▸ Characters ▸ Build All Character Prefabs**, or in batch mode:

```
unity run . -- -executeMethod SpinRivals.EditorTools.CharacterPrefabBuilder.BuildAllBatch
```

It does, for each character:

- **Textures:** albedo and face atlas at 2048 max, mip maps, high-quality compression; the atlas keeps its
  alpha (alpha is transparency) and clamps.
- **Materials** next to the FBX: `<Name>_Body` (URP Lit, albedo, smoothness 0.25) and `<Name>_Face`
  (`SpinRivals/Character Face`: the same albedo through UV0, the face atlas through UV1, the same smoothness,
  so face and body light the same and meet with no seam). The FBX's two material slots are remapped to them.
- **Rig:** Humanoid, avatar from this model, no animation imported. The log says `valid=True human=True`.
- **Prefab** `Assets/Prefabs/Characters/<Name>.prefab` (a variant of the FBX) with an `Animator` (no root
  motion) and a `FaceController` pointing at the skinned mesh and the face slot.
- **Check images** (Spin Rivals ▸ Characters ▸ Capture Check Images, or the batch run): front,
  three-quarter, side and back, plus all sixteen faces, in `Logs/CharacterChecks/<Name>/`. Register a
  contact sheet in Asset Review as `--stage unity --kind in-game`.

### 5. Faces in the game

- `FaceController.SetExpression(FaceExpression.Fury, holdSeconds)` from code; `SetExpressionByName("Fury")`
  from an animation event; a `FaceStateBehaviour` on an Animator state shows a face while the state plays.
- **Blink** runs on its own (every 2.5–5.5 s, 0.12 s), but only over the faces listed in *Blink over*
  (Idle by default): the blink cell carries its own mouth (the idle smile), so blinking over an open-mouthed
  face would show the wrong mouth.
- **Talk:** set `Talking = true` and the mouth alternates between the talk cell and the current face, eight
  times a second.
- Animator face states entered by a trigger need **Can Transition To Self** on, or firing the same trigger
  again does not restart the face.
- The cell is set with a `MaterialPropertyBlock` (`_FaceCell`), so all characters share their materials.

### Checks before review

- The rig: joints inside the mesh; Humanoid avatar valid.
- Every face sits inside the face island and lines up with where the eyes and mouth belong.
- No seam or colour step between the face and the skin around it, in Unity's light.
- All sixteen faces swap in the check images; the body has no pink (missing shader) material.

### Pilot results

| Character | Rig | Face island | Atlas | Unity | Notes |
|---|---|---|---|---|---|
| Tarn battle | Uthana, 22 bones, 18 credits | 166 polygons, `S` 0.19 | from `g015` | prefab built, avatar valid | Built with Unity 6000.3.16f1 in batch mode (the project moved from 6000.3.10f1, which isn't installed) |
