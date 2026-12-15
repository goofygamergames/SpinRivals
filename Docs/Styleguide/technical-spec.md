---
title: Technical Spec
emoji: 🔧
order: 130
---

## Technical Spec

**Updated:** 2026-12-14

The style rules say what assets look like; this page says what they must be *made of* to ship on
mobile. Items marked **PROPOSED** are sensible defaults for a stylised low-poly URP mobile game and
need a tech-art sign-off before they become hard limits. The rest is how the project is set up
today: Unity 6 (6000.3), URP, Android and iOS.

### Poly budgets (triangles): PROPOSED

| Asset class | Examples | Budget (tris) |
|---|---|---|
| Unit | Footman, Archer, Griffin Knight | 3,000–6,000 |
| Ruler avatar, battle version | your ruler and rivals in a match | 5,000–10,000 |
| Ruler avatar, world version | rulers in the open world (many on screen) | 2,000–4,000 |
| Table and boards | the live table, reels, battle boards | 3,000–8,000 per board |
| Scenery prop | stalls, banners, towers, barrels | 200–2,000 |
| Whole visible scene | table, rulers, units, scenery | ≤ 150,000 |

Many units can be on screen at once, so unit budgets matter most. Spend triangles on the chunky
silhouette, never on surface detail.

### Textures & materials

- **Compression: PROPOSED.** ASTC 6x6, max size 1024 on Android and iOS. Author at 2048 max, but
  know the device ships 1024.
- **Palette-first texturing: PROPOSED.** Prefer a shared colour atlas for boards and scenery over
  unique per-prop textures. Unique textures are for units and rulers only.
- **No normal or detail maps** on boards and props. Units may use one if genuinely needed.
- **Materials:** URP **Simple Lit** for boards and props, PROPOSED. Enable GPU instancing on
  repeated pieces. No custom shaders without tech-art sign-off.

### UVs: PROPOSED

- Atlas-mapped pieces: tiny UV islands parked on their atlas swatch; overlapping is fine (flat
  colour).
- Units and rulers: single UV set, no overlaps, 4–8 px padding at 1024.
- No lightmap UV requirement for now: lighting is real-time.

### Units, pivot, orientation: PROPOSED

- **Scale:** 1 Unity unit = 1 metre. All units of one rank share a body height (top of the head to
  the soles of the feet, not counting hats, weapons or effects); scale on import, never by eye.
- **Effects are not in the mesh:** fire, smoke, sparks and glows are VFX; strip any that came baked
  into a model before import.
- **Pivot:** at the ground-contact centre (between the feet for units, bottom centre for props).
- **Orientation:** Y up, **+Z is the asset's front**. Import with rotation (0,0,0) and scale 1;
  fix axis conversions in the DCC export.
- **Transforms applied / frozen** before export; no stray animation takes, cameras or lights in
  prop FBX files.

### Naming: PROPOSED

| Asset | Pattern | Example |
|---|---|---|
| Prefab | `p_PascalCase` | `p_UnitFootman` |
| Model | `m_PascalCase.fbx` | `m_TableReel.fbx` |
| Texture | `t_Name_Suffix` (`_D` diffuse, `_N` normal, `_E` emissive) | `t_Footman_D.png` |
| Material | `mat_PascalCase` | `mat_BoardAtlas` |
| Animation clip | `C@ClipName.fbx` | `C@Idle.fbx` |
| Variants | `_A/_B/_C` suffix | `m_Barrel_A.fbx` |

Where assets go is in `Docs/Architecture/FolderStructure.md`.

### Import settings checklist (props)

- Rig: **None** (static props) · Blend shapes off · Cameras/lights off
- Mesh compression: Medium (PROPOSED) · Read/Write **disabled** · Weld vertices on
- Normals: Import (or Calculate at ~60° for hard-surface) · Tangents: None (no normal maps)

### Performance guardrails: PROPOSED

- Target: 60 fps on mid-range devices; keep SetPass calls in the battle view **< 100** (atlasing
  and instancing are how you get there).
- Transparency is expensive on mobile: no large overlapping alpha; use cutout where possible.
