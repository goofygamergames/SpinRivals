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

### 1. Rig (Mixamo)

Mixamo gives the standard 65-bone skeleton (fingers included) that every Mixamo and Humanoid clip fits.
(The Uthana auto-rig was tried first and dropped on 2026-12-15 in favour of Mixamo.)

1. **Upload file** (Blender): import the approved faceless `.glb`, remove the empty parent, apply all
   transforms, move it so it is centred with the feet at z 0, name the mesh and material `<Name>_Body`, export
   `SourceAssets/Characters/<Ruler>/Mixamo/<name>-for-mixamo.fbx` (forward −Z, up Y) and zip it with the albedo
   PNG, so Mixamo shows the colours. Tarn: 1 m tall, A-pose, facing front.
2. **Jelmer rigs it in Mixamo:** Upload Character, place the markers (chin, wrists, elbows, knees, groin),
   Standard Skeleton (65), download *FBX for Unity*, T-pose, With Skin, saved next to the zip as
   `<name>-for-unity.fbx`.
3. **Check** in Blender: 65 `mixamorig:` bones, the mesh unchanged (same face count, smooth shading, `UVMap`).

### 2. Face UV island and material slot (Blender, through the Blender MCP)

Done on the Mixamo FBX, so the rig is never touched. The body's own UV map stays as it is.

1. Import the FBX into the open scene (never `read_factory_settings`: it also stops the MCP server).
2. **Find the face polygons** in world space (the model faces −Y in Blender): polygons above the shoulders,
   facing forward (world normal Y below −0.15), within 0.2 m of the centre line, whose albedo at the polygon
   centre is skin. Keep the largest connected piece (drops ears and neck), then fill holes.
3. **Place the face from the faced 3D front** (avatar prompt 4, `g007` for Tarn): the faceless front (#8) has
   the same framing and the model was built from it, so measure the eye centres and the mouth in the faced
   front against the bare-skin face area of #8, and carry the same fractions to the model's face area. The
   cell square `S` follows from the eye spacing (eyes at 32 % and 68 % of the cell), and the cell centre sits
   `0.06 S` below the eye line (eyes at 44 % from the top). Tarn (1 m tall): eyes at z 0.810, `S = 0.225`,
   centre `(−0.002, 0.797)`. The first try was placed by eye and sat too low and too small (Jelmer,
   2026-12-15).
4. **Second UV map `FaceUV`** on every loop: an orthographic projection from the front,
   `u = (x − cx) / S + 0.5`, `v = (z − cz) / S + 0.5`.
5. **Material slot `<Name>_Face`** for the face polygons; the rest keep `<Name>_Body`.
6. **Grow the island** three polygon rings into anything facing forward or sideways (world normal Y below
   0.25) whose projected UV lies in the cell: the features reach the cell edges, and with the bare-skin island
   alone the far eye and cheek stripes were cut off in a three-quarter view. Where there is no feature the face
   material shows the body albedo, so the bigger island is invisible. Tarn: 128 → 213 polygons.
7. **Preview in Blender** with the same roughness as the body material (a different roughness shows as a
   line round the face). Check idle and crying from the front and both three-quarter sides.
8. **Export** `Assets/Art/Characters/Rulers/<Ruler>/<Name>.fbx` (selected armature and mesh, FBX scale all,
   forward −Z, up Y, no leaf bones, no animation, smoothing off so the file's normals are used), save the
   albedo next to it as `<Name>_Albedo.png`, and save the scene as `SourceAssets/Characters/<Ruler>/<name>.blend`.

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

| Run | Rig | Face island | Atlas | Unity | Notes |
|---|---|---|---|---|---|
| Tarn battle, 1 | Uthana, 22 bones, 18 credits | 166 polygons, placed by eye (`S` 0.19) | matte sheet `g015` | prefab built (`g020`) | Jelmer: a line between face and body, face too low, flat sticker look; wants Mixamo |
| Tarn battle, 2 | Mixamo, 65 bones | 213 polygons, placed from `g007` (`S` 0.225) | 3D-look sheet `g021` (prompt 9 v4) | prefab rebuilt on Unity 6000.7.0f1, avatar valid (`g022`) | No seam in Unity or Blender; whole faces from three-quarter view |
