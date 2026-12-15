---
title: Icons
emoji: 🗡️
order: 65
status: draft
---

## Icons

**Updated:** 2026-12-14

Rules for every icon in Spin Rivals: reel symbols, currencies, rewards, navigation and small
badges. They are read off the icons in [Concept Art](concept-art.md) so a new icon made with these
rules sits next to the existing ones without standing out. Frames and buttons that hold icons are
in [UI & Feedback](ui-and-feedback.md).

> **Status:** derived from concept art, not yet run through an image tool. The prompt template at
> the bottom is version 1 and untested; log its first runs in *Prompt Library* and Asset Review.

### The icon style in one sentence

**A chunky, toy-like object, painted in soft 2.5D with a dark outline, lit from the top-left, made of
one main material from a short list, shown alone with nothing behind it.**

### 1. The look

#### Rendering

- **Painted 2.5D, not flat and not a 3D render.** Shapes have volume, but shading is simple: a
  light side and a shadow side split along the object's long axis, plus soft blending between
  them. Think a clean hand-painted sticker, not a photoreal model.
- **Light from the top-left**, always. The top-left edges get a light rim; the bottom-right side is
  the shadow side.
- **One crisp highlight** on glossy materials (metal, gold, gems): a small white streak or dot on the
  top-left. Matte materials (wood, stone, cloth) get no highlight streak.
- **No cast shadow, no glow, no background shape** baked into the icon. Glows, rays and sparkles are
  added by the UI and VFX (the reel's gold rays on a winning line are not part of the sword icon).

#### Outline

- **Every icon has a dark outline** all the way around the silhouette, in a very dark warm brown
  close to `#2E1E16`, never pure black.
- **Thickness:** about 3–4% of the icon's size (roughly 16–20 px on a 512 px master), even all the
  way round.
- **Inner lines** (plank seams, the split on the army shield, the chest lid line) are the same
  colour but about half as thick.
- Parts that touch (a sword's guard and blade) are separated by an inner line, so every part reads
  on its own at small size.

#### Shape language

- **Chunky and short.** Everything is thicker and stubbier than the real object: a sword blade is
  wide with a short point, a horseshoe is fat, a chest is nearly as tall as it is wide.
- **Rounded corners everywhere**, even on stone and metal. No needle-thin points, no hairlines.
- **One clear silhouette.** The icon must be recognisable as a solid dark shape at 48 px. If the
  silhouette alone doesn't say "sword" or "chest", simplify it.
- **Few parts:** three to five readable parts at most (blade, guard, grip, pommel). No small
  ornaments, engravings, text or runes.

#### View and orientation

| Kind | View | Orientation |
|---|---|---|
| Long objects (sword, staff, bow, hammer) | Flat side-on | **Diagonal, handle at bottom-left, tip at top-right, about 45°** |
| Shields, banners, totem, flags | Straight from the front | Upright, centred |
| Boxy objects (chest, castle, tower, wall) | Slight three-quarter from the front and a little above | Front facing the viewer, a little of the top and one side visible |
| Round objects (coin, trophy, crown) | Straight from the front, a touch from above | Upright |
| Horseshoe | Straight from the front | **Open end up** (fix: the concept art shows it both ways) |

#### Framing

- Square canvas. The icon fills **about 80% of the square** in its longest direction, centred on its
  visual weight.
- Diagonal objects run corner to corner inside that 80% box.
- Leave the outer 10% empty on every side so the outline never touches the edge.

### 2. Materials and colour

An icon uses **one main material and at most two accent materials** from this list. Never invent a
new material for one icon.

| Material | Light | Base | Shadow | Notes |
|---|---|---|---|---|
| **Polished steel** | `#E6ECF2` | `#B7C1CC` | `#6E7A88` | Cool grey with a slight blue tint, glossy streak. Blades, rims, horseshoe |
| **Gold** | `#FFE266` | `#FCC824` | `#B87414` | Warm and saturated, glossy. Coins, crowns, trophies, guards, chest bands |
| **Warm wood** | `#C98A55` | `#9C5A37` | `#5A3523` | Matte, a few soft grain lines. Grips, shield faces, chest, totem, bow |
| **Stone** | `#D2D0D2` | `#A8A6A8` | `#716567` | Matte, chunky blocks with rounded corners. Castle, tower, wall |
| **Cloth** | lighter tint | royal blue `#3275B7` or a faction colour | darker shade | Matte, soft folds. Banners, flags, capes |
| **Gem** | near white | purple `#9B3FD0`, blue `#2F8BE0` or red `#D8323C` | dark shade | Faceted, glossy, small. Crown jewels, staff crystal |
| **Leaf green** | `#8BCB4A` | `#4E9A2E` | `#2E5E1E` | Matte. Totem trim, Wild faction accents |

- **Saturated, warm and bright.** No pastel, no muddy browns, no grey-on-grey without a warm accent.
- Faction hint (PROPOSED, from the GDD): **Crown** class icons lean on steel, gold and blue/purple
  gems; **Wild** class icons lean on wood, leaf green and teal.

### 3. Icon families

Every icon belongs to one family. The family decides how detailed it is and where it is used.

| Family | Detail | Where | Examples in the concept art |
|---|---|---|---|
| **A. Reel symbols** | Highest: 3–5 parts, full shading | The reel, the banner slots, card labels | Sword, Shield, Staff, Bow, Horseshoe, Totem, Crown |
| **B. Currency and rewards** | High | HUD, prices, reward panels | Coin, coin pile, trophy (gold, silver), level crown |
| **C. Navigation** | High, a scene in one object | Round nav buttons | Army (split shield), Kingdom (castle), Shop (chest) |
| **D. Kingdom items** | High, three-quarter view | Upgrade cards, rewards | Tower, Wall, Banner |
| **E. Glyphs** | Lowest: one material, two tones, no highlight streak | Badges, states, hints | Check, plus, question mark, star, hammer |

#### A. Reel symbols (the core set)

These must read **at a glance while spinning**, so they are the strictest family.

- One per class. Shape is what tells them apart first, colour second: never two symbols with the
  same silhouette or the same main colour.
- Each sits on the reel's cream background with no frame of its own.

| Symbol | Main material | Accents | Shape notes |
|---|---|---|---|
| **Sword** | Steel blade | Gold guard and pommel, wood grip | Wide, short blade with a flat chisel tip; guard bar with rounded ends; round pommel; diagonal |
| **Shield** | Wood face | Steel rim | Heater shape (flat top, pointed bottom), thick steel rim, face split light/dark down the middle with two plank seams |
| **Staff** | Wood shaft | Purple crystal | Short thick shaft, a big faceted purple crystal at the tip held by a small gold collar; diagonal |
| **Bow** | Wood | Steel arrow tip, string | Recurve bow with one nocked arrow, both diagonal |
| **Horseshoe** | Steel | — | Fat U, open end up, a row of round nail holes on each arm |
| **Totem** | Wood | Leaf green, teal eyes | Carved head with a flat top, round goggle eyes, short wing pieces on the sides, green collar band |
| **Crown** (wild) | Gold | Purple centre gem, blue and red side gems | Five rounded points with ball tips, one big gem on the front; the only symbol allowed to be wider than tall |

The crown is the jackpot symbol: it is the **brightest and most golden** symbol on the reel. No other
symbol may be mostly gold.

#### B. Currency and rewards

- **Coin:** a thick gold disc seen from the front, a raised rim, and an **embossed crown** in the
  middle in a slightly darker gold. The coin's emblem is always the crown (fix: the reward pile in
  the concept art shows stars).
- **Coin pile:** 8–12 coins in a low heap, a few standing on edge, plus 2–3 sparkle glints.
- **Trophy:** a gold two-handled cup on a short stem and a stepped base, a small crown emblem on the
  front. Silver version for second place uses steel colours.
- **Empty trophy slot:** the trophy's silhouette filled with the dark colour of the surface it sits on
  (dark blue in blue panels, the plate's dark shade on nameplates). No outline, no shading.
- **Level:** a gold crown over a round badge; see the level badge in *UI & Feedback*.

#### C. Navigation

- One object that stands for the whole screen: **Army = a shield split down the middle in blue
  (left) and red (right)** with a steel rim; **Kingdom = a grey stone castle** with three towers, a
  wooden gate and a red flag; **Shop = a wooden treasure chest** with gold bands and a keyhole.
- Drawn to sit on a royal-blue disc: keep the icon's own colours away from that blue at its edges
  (the outline separates them).
- The army shield must not look like the Shield reel symbol: it is split in two colours, with no wood.

#### D. Kingdom items

- Shown in the slight three-quarter view, like a toy on a table.
- **Tower:** round stone tower, blue cone roof, small blue flag, one arched window.
- **Wall:** a short chunk of stone wall with battlements and a tuft of grass at the base.
- **Banner:** a royal-blue cloth banner with a gold crown on a wooden crossbar, gold finials.

#### E. Glyphs

- Simple, bold, one material in two tones plus the outline. No gloss streak, no texture.
- **Check:** white tick on a blue disc for "selected"; a big gold tick for "complete".
- **Plus:** a fat gold plus with rounded ends, for "build here".
- **Question mark:** cream, on a shield in the rival's colour, for hidden picks.
- **Star:** a five-point gold star with rounded points, for merge rank and ratings.
- **Hammer:** a short wooden handle with a steel head, diagonal, for "building".

### 4. States

| State | How the icon changes |
|---|---|
| **Normal** | Full colour |
| **Selected / winning** | Unchanged icon; the UI adds glow and rays around it |
| **Disabled** | Desaturated to greys, contrast lowered, outline kept |
| **Locked / not owned** | Silhouette in the surface's dark colour (like empty trophy slots), optional padlock glyph |
| **Rank** | Never changes the icon; rank is shown with stars next to it |

Make states in the engine (material or tint), not as separate painted icons, unless the shape
changes.

### 5. Sizes and export (PROPOSED)

| Use | Display size (1080 × 1920 canvas) |
|---|---|
| Reel symbol | 200–240 px |
| Nav button icon | 160 px |
| Card art / reward | 160–220 px |
| Inline with text (prices, card labels) | Same height as the text's capital letters, up to 1.2× |
| Badge glyph | 48–72 px |

- Master: **512 × 512 PNG**, transparent background after cut-out, sRGB.
- Ship in a sprite atlas at the size closest to the largest use; never scale an icon up.
- Name as `icon_Family_Name` (for example `icon_Symbol_Sword`, `icon_Currency_Coin`,
  `icon_Nav_Shop`), matching the naming table in *Technical Spec*.

### 6. Check before picking an icon

- Recognisable as a solid dark silhouette at 48 px
- Dark warm outline all the way round, even thickness
- Lit from the top-left; one highlight at most, only on glossy material
- One main material plus at most two accents, all from the material table
- Chunky proportions, rounded corners, no thin points or small ornaments
- Correct view and orientation for its kind (diagonals go bottom-left to top-right)
- Fills about 80% of the square, nothing touches the edge
- No background, no shadow, no glow, no text
- Doesn't share a silhouette or main colour with another icon in its family
- Placed next to the existing icons, it doesn't stand out

### 7. Prompt template for icons (v1, not run yet)

Follow the rules in *Prompt Library*: one icon per image, same tool and seed for the whole set,
plain flat grey `#CECECE` background, register every take in Asset Review. Attach two or three
already picked icons of the same family as style references once there are some; until then, attach
the reel crop from the concept art.

**Icon style block (paste word for word):**

```
Mobile game icon in a chunky cartoon style: a single toy-like object painted in soft 2.5D, not a photo
and not a 3D render. Bold simple shapes with rounded corners and thick, short proportions. A dark warm
brown outline of even thickness goes all the way around the object, with thinner lines between its
parts. Simple shading: a light side and a shadow side with soft blending, light coming from the top
left, one small white highlight only on shiny metal, gold or gems. Bright, warm, saturated colours.
No background scene, no frame, no shadow under it, no glow, no text.
```

**Entry template:**

```
Game icon asset, square 1:1: a single [OBJECT], shown on its own, [VIEW AND ORIENTATION], centred
and filling about 80 percent of the image, on a plain flat light-grey background with nothing else
on it.

[ICON STYLE BLOCK]

[SUBJECT: what it is made of and what each part looks like, using the materials from the guide,
for example "a wide short polished steel blade with a flat chisel tip, a gold guard bar with rounded
ends, a brown wrapped wooden grip and a round gold pommel".]

No other objects, no hands, no scene, no frame or badge behind it, no shadow on the background, no
sparkles or glow, no letters or numbers.

Key points to get right: exactly one [OBJECT]; [ORIENTATION]; thick dark outline all the way round;
chunky and short, not realistic; plain flat light-grey background edge to edge.
```

### 8. Fixes the concept art needs

The concept art is not fully consistent. These rules decide which version wins:

- **Horseshoe:** open end **up** (the reel shows it both ways).
- **Coin emblem:** always the **crown** (the reward pile shows stars).
- **Shield symbol vs army icon:** the symbol is wood with a steel rim; the army icon is split
  blue/red. Keep them different.
- **Trophy:** one shape everywhere (two handles, short stem, stepped base, crown emblem); the HUD and
  the victory trophy differ in the concept art.
