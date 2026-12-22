---
title: Character Pipeline
emoji: 🧩
order: 132
status: draft
---

## Character Pipeline

**Updated:** 2026-12-18

How an approved avatar gets from its faceless 3D model and expression sheet to a prefab in Unity: rig,
face mask, face atlas, import and set-up. Written from the first run on Chief Tarn Wolfmantle's battle
version (`ruler-tarn`); the other avatars follow once Jelmer has approved the pilot. The prompts that make
the inputs are in *Characters* (avatar prompts 8–10).

### What goes in

| Input | Where it comes from | Tarn battle |
|---|---|---|
| Faceless 3D model, approved | Avatar prompt 10 (or the multi-view route) | `ruler-tarn/g017` |
| Expression sheet, approved | Avatar prompt 9 | `ruler-tarn/g015` |

**Same material on every model (2026-12-16).** Tripo 3.1 Multi-View writes its own roughness map, often glossy
(`ruler-base/g008`: median 0.41), while Tripo P2 gave Tarn a flat roughness 0.9. Before the Mixamo or Unity step,
give every model Tarn's material: roughness 0.9, metallic 0, ORM map removed, normal map kept (free, Blender in
background mode; `ruler-base/g009`). In Unity the `SpinRivals/Character` shader uses one smoothness for every
character anyway; this keeps the review viewer and Mixamo previews consistent too.

### 1. Rig (Mixamo)

**One Mixamo rig for every battle ruler (2026-12-16, Jelmer).** Long cloth and hair confuse Mixamo's
auto-skinning, so the Mixamo step is done once, on a neutral **base ruler** (`ruler-base`): battle
proportions, A-pose, arms clear of the body, legs apart, fitted tunic and trousers, short hair, no cape, gown
or long hair. The base is Tarn simplified (same body and proportions; no beard, cloak, fur, long mane or jewellery), so it matches the approved roster exactly. Upload: `SourceAssets/Characters/Base/Mixamo/base-battle-for-mixamo.zip` (model `ruler-base/g024`, with the sculpted nose every battle ruler now has).
Every other battle ruler then gets the base skeleton in Blender instead of its own Mixamo run: fit the base
skeleton to the ruler (scale to its height, move the shoulder, elbow, wrist, hip, knee and ankle joints onto it),
copy the skin weights from the base mesh onto the ruler's mesh, and fix long cloth with `<Name>_Skin.json`
(section 2b). The bones keep their `mixamorig:` names, so every Mixamo clip and the Unity Humanoid set-up work
the same for all rulers. The very short or very heavy rulers (Matilde, Barnabus) need the most joint fitting.
The per-ruler steps below stay as the reference for the base itself.

**Borrowing a rig inside Unity (2026-12-16, Tarn's nose model first).** A plain model of a ruler that already has a
Mixamo rig can take that rig at the Unity import, with no Blender re-export of the skeleton: give its `Spec` a
`RigDonor` (`CharacterPrefabBuilder`). `CharacterRigTransfer` matches the two models by their bounds, gives every new
vertex the weights of the four nearest donor vertices facing the same way (so the donor's `_Skin.json` cloak fix comes
along), moves the mesh into the donor's mesh space, and the prefab reuses the donor's bones, bind poses and avatar.
The plain FBX comes from Blender with the transform applied (`bake_space_transform=True`), or its rotation stays on
the FBX root and the model comes in on its side; it is named `<Name>.fbx` with the usual `_Albedo`, `_Faces`,
`_Face.json` and `_FaceMask.png` (face polygons found across UV seams by vertex position: Tripo splits the mesh
there). The skinned renderer keeps the donor's bounds (they are measured from the root bone). **Check** the walk from
the side: where the new model's cloth hangs lower than the donor's, the hem picks up some leg weight (Tarn's nose
model, `ruler-tarn/g034`). A `<Name>_Skin.json` next to the plain model runs after the transfer (same rules as 2b);
Tarn's nose model needed three things (`g035`): the donor's cloak rule, a rule for the front fur flap (it hung
between the legs on both thighs and stretched into a spike), and `"smoothFur": 4`, which blends the weights of
fur-coloured points below the hips with their neighbours: where a rule moved one vertex and not the one next to it,
the cloak tore open at the shins. Starting the cloak rule at the hips' own depth (`behindHips` 0) caught the grey
boot trim and was worse. To find what stretches, bake the walk frames and list the edges that grow most.

**Fitting a borrowed rig to another body (2026-12-18, Elara first).** A ruler whose body differs from the donor's
(Elara: narrower shoulders, shorter arms hanging closer to the body, the body 5 cm further forward) cannot take the
donor's weights as they are: her arms would bend around Tarn's shoulders and elbows. Put `<Name>_Joints.json` next to
the plain model with where her joints are (Blender space of a model 1 tall: x = the character's left, y = to the back,
z = up; left side only, the right is mirrored), measured from front and side renders with a 5 cm grid:
`Hips`, `LeftShoulder`, `LeftArm`, `LeftForeArm`, `LeftHand`, `LeftHandMiddle1` (with `"scaleSubtree": true`, which
scales the whole hand), `LeftUpLeg`, `LeftLeg`, `LeftFoot`, `LeftToeBase`. `donorCheck` lists two donor joints in the
same space; the log shows how far off the conversion is (Tarn: under 1 mm). `CharacterJointFit` then, in the prefab
build:

1. moves a joint whose parent is the spine or hips, and reaches every other joint by **turning its parent bone and
   lengthening it**, so no bone changes its own direction (the donor's Humanoid T-pose stays valid);
2. poses the donor mesh onto the fitted skeleton, so the weight copy finds Tarn's arm where Elara's arm is, and
   writes new bind poses;
3. builds the ruler's **own Humanoid avatar** (`<Name>_Avatar.asset`): the donor's description with the new bone
   lengths. Humanoid retargeting writes bone positions from the avatar: with Tarn's avatar her forearms were stretched
   back to his length and the skin tore at the wrists.

Two traps found on the way: setting an Animator's avatar or controller puts the bones back in the pose it first saw,
so the fitted pose is restored just before the prefab is saved (the log line *fitted bind pose kept* checks it); and
a camera rendered by hand shows a skinned mesh unskinned, so judge only the baked check images (walk, Humanoid pose).
**Check:** in the walk the arm bones point where the donor's do (only the lengths differ), the hands stay on the
sleeves, nothing stretches between the elbow and the wrist.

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

### 2. Face mask and placement (Blender reads, Unity writes)

**The Mixamo FBX goes into Unity exactly as downloaded.** Re-exporting it from Blender changes the bone
orientations, and the Humanoid avatar then retargets badly (tipped head, twisted limbs: Jelmer's "why is
the rig so weird", 2026-12-15). Blender is only used to *read* the model; the face is added at import.

1. Import the FBX into the open Blender scene (never `read_factory_settings`: it also stops the MCP server).
2. **Find the face polygons** in world space (the model faces −Y in Blender): polygons above the shoulders,
   facing forward (world normal Y below −0.15), within 0.2 m of the centre line, whose albedo at the polygon
   centre is skin. Keep the largest connected piece (drops ears and neck), fill holes, then **grow three
   polygon rings** into anything facing forward or sideways (world normal Y below 0.25) that projects into the
   face cell: the features reach the cell edges, and without the extra rings the far eye and the cheek stripes
   were cut off in a three-quarter view. Tarn: 128 → 213 polygons.
3. **Export the face polygons' UV0 outlines** as JSON (`SourceAssets/Characters/<Ruler>/<name>-face-polys-uv0.json`)
   and turn them into the face mask:

   ```
   python Tools/Faces/face_mask_from_uv.py <polys.json> Assets/Art/Characters/Rulers/<Ruler>/<Name>_FaceMask.png --size 1024 --grow 2
   ```
4. **Place the face from the faced 3D front** (avatar prompt 4, `g007` for Tarn): the faceless front (#8) has
   the same framing and the model was built from it, so measure the eye centres and the mouth in the faced
   front against the bare-skin face area of #8, and carry the same fractions to the model. The cell square `S`
   follows from the eye spacing (eyes at 32 % and 68 % of the cell), and the cell centre sits `0.06 S` below
   the eye line. Write it, as fractions of the model's height, to `<Name>_Face.json` next to the FBX:
   `{"centreX": 0.0, "centreY": 0.7971, "size": 0.2251}` for Tarn. The first try was placed by eye and sat too
   low and too small (Jelmer, 2026-12-15).
5. **Import script** `CharacterFacePostprocessor` (`Assets/Scripts/Editor/`) runs whenever the FBX, the JSON
   or the mask changes: it projects every vertex from the front into the cell and writes UV1 =
   (u, v, face mask), where the mask is read at each triangle's UV0 centre. The log line says how many face
   triangles it found and where the cell sits. Where a face triangle shows no feature, the skin from the
   albedo shows, so the grown island is invisible.

### 2b. Skin weight fixes (Unity import)

Mixamo's auto-skinning ties long cloth to the legs: Tarn's wolf-pelt cloak was weighted to the thighs and
stretched out behind every stride (Jelmer, 2026-12-15). The FBX is not touched; `CharacterSkinPostprocessor`
(`Assets/Scripts/Editor/`) fixes the weights at import from `<Name>_Skin.json` next to the FBX. Each rule picks
vertices by colour in the albedo (at the vertex's UV0) and by sitting behind the hips, and moves their weight
from `fromBones` to `toBone`: all of it above `fullAbove` (fraction of the height), with up to `keepAtHem`
left on the legs towards the hem. Tarn: grey fur (saturation ≤ 0.08, value 0.12–0.85), 5 % of the height
behind the hips, thighs and shins → Hips, full above 0.40, 10 % kept at the hem: 715 vertices. The darker fur
tips at the hem fell under a first value floor of 0.25 and kept swinging as a spike. **Check:** the walk from
the side and the back: the cloak hangs from the hips, no legs through it. Rule options added for Tarn's nose model: `frontOfHips` (pick
vertices in front of the hips instead of behind), `maxHalfWidth` and `minAbove` (limit a rule sideways and in height),
and `smoothFur` / `smoothMaxSaturation` at the top level (see *Borrowing a rig inside Unity* above). `minHalfWidth` leaves vertices near the centre line alone. **Floor-length gowns (Elara):** one rule moves every colour off all
leg and foot bones onto the hips (`behindHips` -1 picks front and back, `minAbove` 0 takes the shoes too), keeping 12 %
of the leg swing at the hem: she glides. Leaving the shoes on the feet made the hem tear into spikes around them in the
walk. Long hair and a cape that hang behind the arms pick up arm weight in the copy: a second rule moves anything more
than 4 % of the height behind the hips off the arm bones onto `Spine2`. Smoothing (`smoothFur` 3,
`smoothMaxSaturation` 1) evens out the gown.

### 3. Face atlas (local script, free)

```
python Tools/Faces/cut_face_sheet.py <approved sheet.png> UnityCliGeneratedAssets/Generations/rulers/faces/<name>-faces.png
```

Scales the sheet to 2048 px, keys the #00FF00 green to transparency, removes the green fringe, clears a thin
border in each cell, **bleeds colour into the soft and transparent edge pixels** (from two pixels inside the
solid area, green clamped near edges), and writes a JSON with every cell's feature box (`--align` re-centres
faces that drifted; `--eye-pull 0.035` moves every face's eyes, brows and cheek stripes that fraction of the
cell towards the centre line, keeping nose and mouth). Without the bleed, texture filtering pulled black and leftover green into the edges and
the eyes and stripes had a thin green rim in Unity. **Check:** every face in the same place, two nostril dots
in every cell, no green edge on a skin-coloured background.

**Eye spacing is set here, not in the prompt.** On Tarn the eyes read too far apart on the model (Jelmer,
2026-12-15). A regenerated sheet with a guide whose eye crosses sat closer (`expression-sheet-template-v2.png`,
35 % and 65 %) and a prompt asking for a gap of three quarters of an eye came out *wider* (`g024`): the image
model keeps its own spacing. `--eye-pull` moves the features exactly and costs nothing (Tarn: 0.035, `g025`). Copy it to the character folder as `<Name>_Faces.png`.

**Comparing face sheets in Unity (2026-12-17).** A `Spec` with `FaceVariantOf = "<built character>"` copies that
character's prefab (mesh, rig, animations, FaceController) with only its own `<Name>_Faces.png`, so a new sheet needs no
model. **Spin Rivals ▸ Characters ▸ Build Tarn Face Lineup Scene** (`TarnFaceLineupBuilder`; batch: `...TarnFaceLineupBuilder.BuildBatch`)
builds `Assets/Scenes/Dev/TarnFaceLineup.unity` with ten Tarn face variants and a `FaceLineupCycler` that steps them all through
the sixteen expressions together (Walk toggle and Next/Previous on the component), and renders head close-ups to
`Logs/CharacterChecks/TarnFaceLineup/heads`. Design variants are written as the current sheet's prompt with only the face
description changed; a change the image model resists goes first in the prompt. Variant sheets tend to paint olive skin shading
around the features, which keys as green-brown patches: add *paint nothing between or around the features ... the skin of the
attached render must not appear*. A single cheek stripe instead of two failed three times (`ruler-tarn` g039-g047). Green eyeshadow or tint left in a cut atlas: `python Tools/Faces/reskin_green.py <atlas> <out>` turns greenish pixels into the skin tone at the same brightness (round 2, g048-g057; the lineup now takes any number of Tarns, front row first).

**Talking layers (2026-12-17).** Generate the two mouth sheets (*Character Style*, "Talking"), cut them with
`cut_face_sheet.py --border 10` (no `--eye-pull`), then:

```
python Tools/Faces/make_layer_atlases.py <face atlas> <Name>_Eyes.png --mouths <speech mouths> <Name>_Mouths.png --width 0:1.0 --keep-x 0 --mouths <expressive mouths> <Name>_Mouths2.png --width 1:1.6 --keep-x 1
```

It removes every mouth from the face atlas (the eyes layer) and places each mouth of a sheet on the face's Idle
mouth: top edges aligned, scaled so the given cell is the given multiple of the Idle mouth's width, centred or
(`--keep-x 1`) keeping its own sideways offset; blobs above 42 % of a cell (stray eye arcs) are dropped. Save the
three files next to the model; the prefab builder gives them to the FaceController. The shader draws the eyes cell
and one mouth cell over it (`_MouthAtlas`, `_MouthCell`, `_MouthXform` offset and stretch around `_MouthPivot`, the
mouth's top centre); `FaceController.SetTalkFace(eyes, atlas, cell, offset, scale)` sets them through the property
block. `TalkPerformer` (runtime) plays lines of text with a mood each. **Spin Rivals ▸ Characters ▸ Build Tarn Talk
Scene** (`TarnTalkSceneBuilder`; batch `BuildBatch`, or `BuildSceneBatch` without the prefabs) builds
`Assets/Scenes/Dev/TarnTalk.unity` and renders the script and all 32 mouths to `Logs/CharacterChecks/TarnTalk`.
(The first version, one talk atlas of the idle face with 16 mouths, `g072`, was replaced the same day: the eyes
could not act while talking.)

### 4. Unity set-up (Editor builder)

Add the character to `CharacterPrefabBuilder.Characters` (`Assets/Scripts/Editor/`), then run
**Spin Rivals ▸ Characters ▸ Build All Character Prefabs**, or in batch mode (with the project closed in the
Editor; delete the old log first, its lines can look like a pass):

```
unity run --editor-version 6000.7.0f1 --log-file Logs/character-build.log --no-tail . -- -executeMethod SpinRivals.EditorTools.CharacterPrefabBuilder.BuildAllBatch
```

It does, for each character:

- **Textures:** albedo and face atlas at 2048 max, mip maps, high-quality compression; the atlas keeps its
  alpha (alpha is transparency) and clamps.
- **One material** `<Name>_Body` with shader `SpinRivals/Character` on the whole mesh: albedo through UV0, the
  face atlas through UV1 where the mask is on, one lighting model, smoothness 0.25. A separate face material
  with its own lighting code showed as a clear line round the face (Jelmer, 2026-12-15); with one material
  there is no boundary to see.
- **Rig:** the avatar is rebuilt on every build: the human description is cleared, then Humanoid with the
  avatar from this model, so Unity maps the bones itself (52 for a Mixamo rig) and straightens the pose into
  its T-pose. A meta left from an earlier FBX otherwise keeps the old bone positions (`Avatar Rig
  Configuration mis-match`), and writing the A-pose bind into the description by hand made every clip's arms
  sit 45° too high. The log must say `valid=True human=True` and contain no `Rig Error`.
- **Animations:** `Spec.AnimationSet` names a folder under `Assets/Art/Characters/Animations/` (Tarn:
  `RulerBattle`). Its Mixamo clips (downloaded without skin from the same rig, raw files kept in
  `SourceAssets/Characters/Mixamo/<Set>/`) import as Humanoid with the character's avatar, loop, and play in
  place (root rotation and height baked; forward movement dropped, since root motion is off). The builder
  writes `<Set>.controller` with a `Walk` state as the default and puts it on the prefab, so pressing Play shows
  the walk loop.
- **Shared face set:** a spec with `FaceSet` (the path prefix of a face set, `MaleFace` or `FemaleFace`) takes
  its `_Faces`, `_Eyes` and `_Mouths*` textures from that set instead of `<Folder>/<Name>_*`. The face mask and
  `<Name>_Face.json` stay the character's own. Every ruler uses a shared set (`character-style.md`, *Shared
  faces*); the world rulers are built with `CharacterPrefabBuilder.BuildWorldBatch`.
- **Prefab** `Assets/Prefabs/Characters/<Name>.prefab` with an `Animator` (no root motion) and a
  `FaceController` (material index 0).
- **Check images** in `Logs/CharacterChecks/<Name>/`: front, three-quarter, side and back; all sixteen faces;
  close-ups from both three-quarter sides; and the **Humanoid default pose** (every muscle at zero, front and
  side), which is where every retargeted animation starts; and the **walk loop**, nine frames from the side
(the first and last must match) and eight each from the front and the back. Posed frames are baked to a plain mesh before
rendering: a camera rendered by hand in the Editor doesn't re-skin, so they would show the bind pose, and the
walk is sampled straight onto the bones for the same reason. Register a contact sheet in Asset Review as
  `--stage unity --kind in-game`.

### 5. Faces in the game

- `FaceController.SetExpression(FaceExpression.Fury, holdSeconds)` from code; `SetExpressionByName("Fury")`
  from an animation event; a `FaceStateBehaviour` on an Animator state shows a face while the state plays.
- **Blink** runs on its own (every 2.5–5.5 s, 0.12 s), but only over the faces listed in *Blink over*
  (Idle by default): the blink cell carries its own mouth (the idle smile), so blinking over an open-mouthed
  face would show the wrong mouth.
- **Talk (characters with talking layers):** add a `TalkPerformer` next to the `FaceController` and give it
  lines, each a text and a `Mood` (Neutral, Happy, Smug, Angry, Surprised, Worried, Sad). It works out a mouth
  per sound from the letters, picks the eyes and brows from the mood (stressed words pop the brows), blinks
  mid-line, slides and stretches the mouth, and steps on twos (12 fps). It only calls
  `FaceController.SetTalkFace(...)` and `ClearTalk()`; the rig and the Animator are untouched, so the body keeps
  whatever it is playing. `Evaluate(t)` is deterministic, so a cutscene can scrub it. Auto-blink pauses while
  talking. Without talking layers (`HasTalkLayers` false) the old `Talking = true` still alternates the talk cell
  with the current face, eight times a second.
- Animator face states entered by a trigger need **Can Transition To Self** on, or firing the same trigger
  again does not restart the face.
- The cell is set with a `MaterialPropertyBlock` (`_FaceCell`), so all characters share their materials.

### Making the whole roster in one go (Tools/Rulers)

Used 2026-12-18 for the eight rulers that had no models yet (Jelmer: "generate all the rulers, world and battle,
don't ask me any approval"). Faster than the per-character route above: no 2D concept or turnaround, one faceless
front per version, and every measurement taken from the mesh by a script.

1. **Roster:** `Tools/Rulers/roster.py` holds each ruler's look from `Docs/GameDesign/ruler-avatars.md`, reduced to
   body, hair, crown and costume (no face features, no props) and the ruler's sex, which picks the shared face.
2. **Prompts:** `Tools/Rulers/make_prompts.py` writes two prompts per ruler into `UnityCliGeneratedAssets/Prompts/`:
   the faceless battle front with a small sculpted nose (attached: Elara's faceless nose front for women, the base
   ruler's for men, for style, A-pose and blank face only) and the faceless world front (attached: that battle front
   for the character, Tarn's faceless world front for the chibi style).
3. **Generate:** `Tools/Rulers/generate.sh <key> <female|male>` makes both fronts and their cut-outs; with a third
   argument `models` it also runs Tripo P2 on both cut-outs. Run every ruler in parallel. Look at all the fronts
   before running `models` (203 credits each).
4. **Blender:** `Tools/Rulers/prep_model.py` (exec in Blender with `PREP = dict(glb, name, folder, source, version,
   face)`, each run in its own namespace). It turns the model to face -Y (Tripo P2 GLBs import facing +X), drops
   loose bits, scales to height 1, sets the matte material and writes the albedo and FBX. Then:
   - **Face cell:** the face is the largest skin-coloured, forward-facing island on the head's centre line. Size is
     0.95 × chin-to-hairline for world, 1.07 × for battle, capped by the lower-face width (ears and a bald scalp
     would make it too big). The centre is 0.46 × the size above the chin. These numbers reproduce the hand-measured
     Elara, Tarn and base ruler cells within about 1 cm.
   - **Joints:** hips and shoulders scale with the chin height; the arm runs along the line to the farthest hand
     tip; the feet come from the soles. World bodies also get the spine chain.
   - **Check every face by eye:** render the fronts and draw the cell on them. Where the island is wrong (Penny: her
     cream blouse won over her face, and the headwrap and neck stretched the battle cell), pass `chin` and `top`,
     or a higher `zmin_head`, and run that model again.
5. **Masks and skin:** `face_mask_from_uv.py` for each face JSON, then `Tools/Rulers/make_skin.py`. It writes generic
   skin rules: hair, capes and beards behind the body follow Spine2; long gowns (Matilde, Fenna, Penny, Mortimer)
   hang from the hips with the feet; tunic hems keep a little of the leg swing; capes come off the legs.
6. **Unity:** every roster ruler is a spec with `RigDonor = "Tarn_Battle"` and `FaceSet` set to the male or female
   face. `CharacterPrefabBuilder.BuildRulersBatch` builds and captures them all (set `RULERS_ONLY=Name1,Name2` to rebuild only
   those), then
   `AllRulersLineupBuilder` saves `Assets/Scenes/Dev/AllRulersLineup.unity`: the battle versions on a riser and the
   world versions in front at 0.6 scale, all cycling through the sixteen expressions together.

### World rulers on the base figure: faceless models and the Mixamo dummy (2026-12-21)

Jelmer: "create the 3d models without faces, give me the dummy body to rig in Mixamo ... retarget each body using that
templated one moving forward", and "get the facial texture working without the rig". Every world ruler is drawn on the
same base figure (character-style.md, the base world figure), so one dummy is rigged once and its rig is fitted to all.

1. **Faceless 2D front:** edit each approved on-base front (`Tools/Rulers/world_onbase_final.json`) with
   `faceless-onbase-edit-v1` (removes eyes, brows, mouth, nose, blush; keeps beards and moustaches). Corvin passed on a
   retry; Elara and Sundi were blocked three times and still need a reworded prompt.
2. **3D render:** `faceless-onbase-3d-render-v1` turns the flat drawing into a vinyl render in the style of Tarn's 3D
   world front (second attachment). It keeps the framing within a few pixels, so the 2D measurements still hold.
3. **Model:** photoroom cut-out, then Tripo P2. Sigrun's first two Tripo jobs failed and the third passed (transient).
4. **Face cell and size from the base, not the face island** (`Tools/Rulers/face_cells.py`): hats, fringes, beards and
   moustaches made the skin-island measurement miss on half the rulers (Altan, Longwei, Rodrigo, Tarn got cells under
   0.1). Every ruler instead gets the base's cell and body size: the model is scaled to `its cut-out height / the base's`
   (a ruler with a tall hat is taller than 1, not a smaller body), and the cell is the base's own (0.691, 0.47 of the
   base's height). The face mask is grown from the skin at the cell centre, inside the cell's circle.
   `Tools/Rulers/prep_world_batch.py` runs `prep_model.py` for all of them in Blender with these settings.
5. **Unity without a rig:** specs with `Static = true` (`CharacterPrefabBuilder.BuildStatic`): the FBX imported with
   `bakeAxisConversion = false` (with `true` the model faced -Z and the projected face came out mirrored), a MeshRenderer
   with the shared body material and a `FaceController`. `CharacterFacePostprocessor` only needs `_Face.json` and
   `_FaceMask.png`, so every expression and the talking layers work with no rig. `BuildStaticBatch` builds and captures
   them and `WorldRulersLineupBuilder` saves `Assets/Scenes/Dev/WorldRulersLineup.unity`.
6. **Shared male face without stripes:** `Assets/Art/Characters/Rulers/Faces/MaleFace_*` is Tarn's dot face with the
   ochre cheek stripes removed (`Tools/Faces/destripe_male_face.py`), since King Tarn and the other kings have none.
   `CharacterPrefabBuilder.MaleFace` points at it, which also changes the older Tarn_World and Base_World prefabs on
   their next build.
7. **The dummy:** `WorldBase_World` (`ruler-base-world/g008`), upload
   `SourceAssets/Characters/WorldBase/Mixamo/worldbase-world-for-mixamo.zip`. Once it comes back as
   `worldbase-world-for-unity.fbx`, it becomes the rig donor for every world ruler (`RigDonor` plus the joints from
   prep, replacing `Static`). Tarn's and Elara's new models are `<Name>_World2` so the older rigged ones stay.
8. **No facial hair (2026-12-22):** beards and moustaches on the model hid the projected mouth (Aldebert, Kaveh), so
   rulers now have none (character-style.md, *Shared faces*). The 11 bearded kings (Aldebert, Corvin, Fergus, Hyeon, Kaveh,
   Konrad, Longwei, Ragnvald, Rodrigo, Tarn, Theron) were shaved with `faceless-onbase-shave-v1` on their faceless fronts.
9. **Multi-view models (2026-12-22):** from the faceless 3D render (front), `faceless-onbase-view-{left,right,back}-v1`
   draws the other three views, each is cut out, and Tripo 3.1 Multi-View (`model3d-tripo3-1-multiview`, face_limit
   30000, about 41 credits) builds the model from all four: `Generations/rulers/multiview/<key>-world-multiview.glb`.
   Scripts: `Tools/Rulers/gen_faceless_render.sh <keys>` (3D render, cut-out, then views and model) and
   `Tools/Rulers/gen_multiview.sh <keys>` (views and model only); the left view shows the character's own left side.
   Review sheet: `python Tools/Rulers/multiview_sheet.py` (needs `unity ai preview`).
10. **Multi-view models in Unity (2026-12-22):** `prep_world_batch.py` now takes the multi-view GLB when there is one
    (headless: `blender -b -P Tools/Rulers/prep_world_batch.py -- <keys> --force`). Three fixes in `prep_model.py`:
    - Tripo 3.1 GLBs turn the mesh in a parent node; the prep keeps that transform when it unparents (dropping it left
      every model sideways with the face projected onto the side of the head). They then face -Y (P2: +X).
    - The face in a known cell is what a ray from the front hits inside the cell's circle, not skin grown by colour:
      colour growing missed on hat brims (Isolde), visors (Konrad) and lit-vs-albedo colour, and failed on 7 rulers.
    - `face_cells.py` also records the skin colour at the face centre of each render (`skin`), for reference.
    Then `Tools/Faces/face_mask_from_uv.py` per ruler and `CharacterPrefabBuilder.BuildStaticBatch`. The lineup's head
    shots hide the other characters (the back row's cameras stood inside the front row). The base dummy
    `WorldBase_World` keeps its P2 model, since that is the one sent to Mixamo. Known: a few tiny white flecks by the
    mouth on Amaru, Kaveh, Sundi and Theron.

### Checks before review

- The rig: Humanoid avatar valid, no `Rig Error` in the log, and the Humanoid default pose looks like the
  bind pose (head upright, shoulders level, arms and legs untwisted); in the walk the arms hang and swing.
- Every face sits inside the face island and lines up with where the eyes and mouth belong.
- No seam or colour step between the face and the skin around it in the close-ups, and no dark or green rim
  round the eyes, brows, mouth or paint.
- All sixteen faces swap in the check images; the body has no pink (missing shader) material.

### Pilot results

| Run | Rig | Face island | Atlas | Unity | Notes |
|---|---|---|---|---|---|
| Tarn battle, 1 | Uthana, 22 bones, 18 credits | 166 polygons, placed by eye (`S` 0.19) | matte sheet `g015` | prefab built (`g020`) | Jelmer: a line between face and body, face too low, flat sticker look; wants Mixamo |
| Tarn battle, 2 | Mixamo, 65 bones | 213 polygons, placed from `g007` (`S` 0.225) | 3D-look sheet `g021` (prompt 9 v4) | prefab rebuilt on Unity 6000.7.0f1, avatar valid (`g022`) | No seam in Unity or Blender; whole faces from three-quarter view |
| Tarn battle, 3 | Mixamo FBX untouched, avatar skeleton rebuilt from its bind pose | mask from 213 polygons, UV1 written at import | `g021`, edge colour bled | one material `SpinRivals/Character` (`g023`) | Jelmer on run 2: rig weird, line still visible. Causes: Blender re-export of the rig plus a stale avatar skeleton in the meta; two materials with different lighting |
| Tarn battle, 4 | Mixamo FBX, avatar auto-mapped by Unity | as run 3 | `g021` with `--eye-pull 0.035` (`g025`); regenerated sheet `g024` failed | Mixamo walk loops on the prefab (`g026`) | Jelmer on run 3: "very close", eyes too far apart. Cloak hem stretches with the legs in the walk (Mixamo auto-skin) |
| Tarn battle, 5 | as run 4 | as run 4 | as run 4 | cloak re-weighted to the hips at import (`g027`) | Jelmer: fix the cloak stretching in the walk |
| Tarn battle, 6 (nose) | borrowed from Tarn battle in Unity (`CharacterRigTransfer`), nearest donor vertex 2.4 cm mean | 239 polygons, same placement as run 2 | no-nose sheet `g032`, cut `g033` | prefab `Tarn_Battle_Nose` next to `Tarn_Battle` (`g034`) | Sculpted nose model `g031`; faces and walk work; cloak hem follows the trailing leg a little |
| Tarn battle, 7 (nose) | as run 6 | as run 6 | as run 6 | `Tarn_Battle_Nose_Skin.json`: cloak rule, front-flap rule, fur weights smoothed (`g035`) | Jelmer: fix the cloak hem; the spikes between and behind the legs are gone |
| Tarn battle, 8 (dot face) | as run 6 | as run 6 | dot face picked from the lineups: `dotbig` eyes with `dotface` mouths via `swap_mouths.py` (`g068`) | `Tarn_Battle_Nose_Faces.png` replaced (`g070`) | Jelmer: use #11; Tarn's battle face is the dot face |
| Tarn battle, 9 (talking) | as run 6 | as run 6 | eyes layer plus 32 mouths from two prompt 11 sheets (`g071`, `g074`), layers `g075` | `TarnTalk.unity`, face-only talking with moods (`g076`) | Jelmer: face only, no rig animation; v2 after "the lego movie does it a bit better": eyes act while the mouth talks |
| Elara battle, 1 | Tarn's rig fitted to her joints (`Elara_Battle_Joints.json`), her own avatar | 582 polygons; cell 0.24 at 0.792, raised from the faced front's eye line so the open mouths clear her chin | dot-face sheets `g029`-`g034` (`--eye-pull 0.035`), talking layers `g037` | prefab `Elara_Battle` and five face variants, `ElaraFaceLineup.unity` (`g039`), `ElaraTalk.unity` (`g040`), walk `g038` | Jelmer: "do the whole same pipeline we did for Tarn for the queen"; dot face plus a small lineup, rig borrowed in Unity. Gown, cape and shoes on the hips |
| Elara battle, 2 (picked face) | as run 1 | as run 1 | lashes face `g030` with the dot face's blush via `swap_blush.py` (`g041`); layers rebuilt, mouths at the same size (`--width 0:0.8`, `1:1.24`) | `Elara_Battle_Faces.png` replaced; lineup #7 (`g042`) | Jelmer: "2 but the pink cheeks from 1" |
| World rulers, 1 (Tarn, Elara, base) | Tarn's rig fitted to each chibi body, spine chain moved down under the big head (`<Name>_World_Joints.json`), own avatars | Tarn 623, Elara 664, base 568 polygons; cells 0.34 at 0.611, 0.38 at 0.671, 0.36 at 0.618, from the faced world fronts' eye and mouth lines | none generated: shared male face (Tarn, base) and female face (Elara) | prefabs `Tarn_World`, `Elara_World`, `Base_World` (`ruler-tarn-world/g019`, `ruler-elara-world/g024`, `ruler-base-world/g004`) | Jelmer: "reuse the face for each battle version for the world version"; new base world model `ruler-base-world/g003` (one stray triangle removed in Blender). Cloak, gown and hair on the hips and Spine2; the base ruler gets Tarn's cheek stripes |
| Roster, 1 (Gunna, Matilde, Fenna, Penny, Aldric, Rorik, Barnabus, Mortimer; battle and world) | Tarn's rig fitted with joints estimated from each mesh (`Tools/Rulers/prep_model.py`) | face cells from the face island, Penny's set by hand | none generated: shared male and female faces | 16 prefabs, `AllRulersLineup.unity` with all 21 rulers | Jelmer: "generate all the rulers, world and battle, don't ask me any approval". Barnabus's beard dragged with his arms in the walk; a rule now moves beards and braids hanging in front of the chest from the arms to the chest, and a colour rule moves his wide ginger beard; strands of his side hair still trail in the world walk. Light patches on a few coat backs (Tripo) |
