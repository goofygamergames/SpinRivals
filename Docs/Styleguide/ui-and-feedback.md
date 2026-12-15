---
title: UI & Feedback
emoji: 🎰
order: 60
status: draft
---

## UI & Feedback

**Updated:** 2026-12-14

Fonts, frames, panels and buttons for Spin Rivals. Every rule here is read off the ten screens in
[Concept Art](concept-art.md); colour values were sampled from those images, so they are close but
not final. Icons have their own page: [Icons](icons.md).

> **Status:** derived from concept art, not yet tested in the game. Values marked **PROPOSED** are
> sensible defaults to confirm in the first UI pass on a real phone.

### The UI in one sentence

Chunky, glossy, hand-made UI that looks like it was built from the same things as the town square:
**royal-blue enamel with gold corners, warm wooden planks, cream parchment, grey stone and one big
orange button.** Everything is thick, rounded and pressable; nothing is thin, flat or sharp.

### 1. Typography

#### The fonts

| Role | Font | License | Where it is used in the concept art |
|---|---|---|---|
| **Main UI font** | **Lilita One** (Juan Montoreano) | SIL Open Font License 1.1 | Buttons (PLAY, READY, CONTINUE, HOME), ROUND 3, BATTLE, rival nameplates, unit card labels (Sword, Shield…), numbers (15,240, Lv. 7, 400), panel headers (REWARDS, TROPHIES) |
| **Celebration font** | **Luckiest Guy** (Astigmatic) | Apache License 2.0 | Only the big event banners: JACKPOT!, ROUND WON!, VICTORY!, SO CLOSE! |

Both are free on Google Fonts, allowed in commercial games and can be embedded in the build.

**Why these two.** The concept lettering is a very heavy, rounded, slightly soft sans with short
ascenders, wide letters and flat terminals that look carved rather than drawn: that is Lilita One,
which also has a real lowercase for card labels like "Sword". The celebration banners are bouncier,
all-caps and a little uneven, like hand-cut letters: that is Luckiest Guy. Keep it to these two;
a third font always shows.

> **Not checked side by side yet.** The match was made from the shape of the letters; the font
> sites could not be opened from this machine. Before locking it, set "PLAY", "READY", "Sword" and
> "15,240" in both fonts next to the concept crops. Close alternatives if one feels off: **Titan One**
> (OFL, rounder and blobbier) for the main font, **Bowlby One** (OFL) for banners.

**Other scripts (PROPOSED).** Lilita One and Luckiest Guy cover Latin only. Fallbacks for
localisation, in TextMeshPro fallback order: **Rubik Black** (Cyrillic, Hebrew), **M PLUS Rounded 1c
ExtraBold** (Japanese), **Noto Sans SC / TC / KR Black** (Chinese, Korean). All OFL. Give them the
same outline and shadow treatment so they sit in the same style.

#### Text treatment

All game text is **filled, outlined and shadowed**. Plain, outline-free text never appears on a
game screen.

| Style | Fill | Outline | Shadow | Used for |
|---|---|---|---|---|
| **Cream on anything** (default) | Warm cream `#FBD7AB` to `#FFF1DC` at the top | Dark red-brown `#6C2509`, about 10% of the letter height | Same brown, offset straight down about 6% of the letter height | Button labels, titles on wood, nameplates, labels on cards |
| **Gold headline** | Gold gradient: `#FFE266` top to `#FCC824` middle to `#E39A14` bottom | Dark brown `#763521`, about 12% | Thick, offset straight down about 10%, plus a soft dark glow | Event banners, "+3" coin gains, big rewards |
| **Cream on blue** | Cream `#FFF1DC` | Navy `#1E3E6E`, about 8% | Short, straight down | Headers inside blue panels (REWARDS, TROPHIES), HUD numbers |
| **Disabled** | Grey `#9A989E` | None | A thin lighter edge below, as if pressed into the surface | Text on disabled buttons (SPIN during battle) |

- **Case:** ALL CAPS for buttons, titles, banners, nameplates and panel headers. **Title Case** only
  for item and unit names under a card ("Sword", "Horseshoe").
- **Numbers:** thousands separator always (`15,240`); level as `Lv. 7` in text, `LV` inside badges.
- **Never** thin or light weights, italics, letter-spacing wider than normal, or more than two
  lines on a button.
- **Unity (TextMeshPro, PROPOSED):** one SDF font asset per font with a shared material preset per
  text style above (Face, Outline thickness, Underlay for the shadow). Never hand-tune outline on a
  single label: add a preset instead.

#### Type scale (PROPOSED)

Sizes in points on a 1080 × 1920 portrait reference canvas.

| Level | Font | Size | Example |
|---|---|---|---|
| Event banner | Luckiest Guy | 120–150 | VICTORY! |
| Primary button | Lilita One | 80–96 | PLAY, READY |
| Screen title | Lilita One | 64–72 | YOUR BANNER, ROUND 3 |
| HUD number | Lilita One | 48–56 | 15,240 |
| Nav label, panel header | Lilita One | 40–44 | KINGDOM, REWARDS |
| Nameplate, card label | Lilita One | 32–36 | QUEEN ELARA, Sword |
| Badge | Lilita One | 24–28 | Lv.5, 12 |

Nothing smaller than 24 pt: it stops being readable once the outline is on.

### 2. Colour for UI

The UI uses a small, fixed set of surfaces. Faction and rival colours are only used on rival
nameplates and the rivals' hidden shields.

| Surface | Base | Light (top / bevel) | Dark (edge / well) | Use |
|---|---|---|---|---|
| Royal blue enamel | `#3275B7` | `#4495CC` | `#235288` | HUD bars, reward panels, the player's colour |
| Gold trim | `#FCC824` | `#FFE266` | `#B87414` | Corners, rims, ribbon edges, reel housing |
| Warm wood | `#9C5A37` | `#B8774A` | `#5A3523` | Title signs, tray panels, secondary buttons |
| Parchment | `#E9CD9E` | `#F6E6C6` | `#C9A273` | Cards and item tiles inside wood panels |
| Stone | `#A8A6A8` | `#C9C7C9` | `#716567` | Bezels, nav button rings, side blocks of trays |
| Primary orange | `#F3912E` | `#FDCA3C` | `#FA7C01` lip, `#9C3D05` edge | Primary buttons only |
| Selected cyan | `#1DF1FD` glow | | `#2ABFF7` | Selected cards, unit base rings, player health |
| Enemy red | `#F45148` | | `#B93531` | Enemy base rings, enemy health |
| Disabled grey | `#6B6A6F` | `#8A898E` | `#525053` | Disabled buttons |

Rival nameplate colours in the concept art: red `#B93531`, purple `#9941B2`, orange `#D37327`. They
are placeholders for whatever the rulers end up being; the rule is that each rival owns **one
saturated colour**, never blue (blue is always *you*).

### 3. Frames and panels

All frames share the same build: **a thick rounded body, a lighter bevel along the top edge, a
darker lip along the bottom edge, and a thin darker outline around everything.** Corners are
rounded, about 8–12% of the frame's short side. Light always comes from the top.

#### 3.1 Blue enamel panel (the player's panel)

The HUD bar, the reward panel on Victory, the trophies panel on Defeat.

- Royal-blue face `#3275B7` with a soft lighter band along the top.
- A narrow steel-grey or darker-blue inner rim, then a **gold outer trim**.
- **Gold L-shaped corner brackets** on all four corners, each with **one round rivet**. These are the
  signature of the blue panel: never leave them off, never put them on other frames except the
  wooden tray.
- Content sits in **wells**: rounded rectangles sunk into the face in the dark blue `#235288`, with
  a soft inner shadow at the top. A well holds one thing: a number, a row of trophies, a reward.
- The HUD bar variant hangs from the top of the screen: square top edge, rounded bottom corners,
  with the player's round avatar breaking out over the bottom edge.

#### 3.2 Wooden sign and tray (the game's panel)

The ROUND 3 and BATTLE title signs, YOUR BANNER, the unit picker, the upgrade tray, the SO CLOSE!
plank.

- Horizontal planks of warm wood `#9C5A37` with visible, soft grain and slightly darker seams.
- **Title signs:** a single plank, either hanging from two short iron chains (YOUR BANNER) or
  floating with small ribbon tails (SO CLOSE!). Cream text.
- **Trays** (picker, upgrade shop, reel housing): wood back with **grey stone blocks down both
  sides** and **gold corner caps**. They feel like furniture from the square, not a menu.
- Wood never gets a gloss highlight; it is matte. Gold and enamel are glossy.

#### 3.3 Parchment card

Unit cards and upgrade tiles, always set inside a wooden tray.

- Cream parchment `#E9CD9E`, lighter in the middle, darker toward the edges, with a thin brown edge.
- Rounded corners, a little rounder than the tray.
- Layout top to bottom: optional title (TOWER), **the item or unit large in the middle on a small
  blue base disc**, then label or price at the bottom. A level badge (`Lv.5`, a small orange-gold
  disc) sits on the bottom-right corner of the art area.
- **Selected:** a thick cyan glow border `#1DF1FD` around the card and a **blue round check badge**
  (white tick) on the top-right corner, overlapping the edge.
- **Empty slot** (banner slots): a darker inset circle in the parent surface's dark colour; the next
  slot to fill gets a soft gold glowing ring.

#### 3.4 Rival nameplates

- One saturated colour per rival, rounded rectangle, lighter top bevel, darker bottom lip, thin
  dark outline.
- Name in cream, all caps, on the top half; three trophy slots below.
- Trophy slots: gold trophy = won, silver = second, dark silhouette in the plate's own dark colour =
  not yet won.

#### 3.5 Ribbon banners (events)

- A **ribbon with folded tails** on both ends, text in the gold headline style.
- **Blue ribbon with gold trim** for good news (ROUND WON!, VICTORY!), with a small gold crest and a
  blue gem on top.
- **All-gold ribbon** for the jackpot, with three gold stars on top (the middle one largest).
- **Wooden plank with ribbon tails** for soft defeat (SO CLOSE!). Never red, never broken or sad:
  losing is a shrug, not a punishment.
- Banners always come with light rays, sparkles and confetti behind them (see *VFX & Motion*).

#### 3.6 Round frames

- **Avatar:** portrait in a circle, thick gold ring, thin blue inner ring.
- **Round timer:** a small round steel disc with the number, a cyan/blue progress ring around it,
  docked on the right end of the title sign.
- **Level badge:** round blue disc with `LV`, a small gold crown on top and a purple ribbon below.

### 4. Buttons

Every button is a **physical, chunky object you could press with a thumb**: thick, glossy or carved,
with a visible lip underneath that the face sinks into when pressed.

#### 4.1 Primary button (orange)

PLAY, READY, CONTINUE, PLAY AGAIN, SPIN. **One per screen, always the main action.**

- **Face:** glossy candy orange, vertical gradient `#FDCA3C` at the top to `#F3912E` in the middle to
  `#FA7C01` at the bottom.
- **Gloss:** a soft white highlight blob in the top-left of the face and a thin bright line along the
  top edge.
- **Lip:** a darker orange-brown band `#9C3D05` along the bottom, about 12% of the button height.
- **Bezel:** a thick light-grey stone/steel rim around the whole button with its own darker outline.
  On trays the bezel is joined to stone blocks and gold corner caps (READY).
- **Shapes:** wide rounded rectangle (PLAY, READY, CONTINUE), roughly square rounded rectangle
  (PLAY AGAIN), or a **round dome** half-tucked under the reel or tray (SPIN, PLAY on the kingdom
  screen).
- **Label:** cream-on-anything style, all caps, filling about 60% of the face width.
- **Cost:** when an action costs coins, a coin icon and the amount sit under the label (`SPIN` with
  coin `2`), or under the button (PLAY AGAIN).

#### 4.2 Secondary button (wood)

HOME and other "leave" or "back" actions.

- A single carved wooden plank, same wood as the signs, rounded corners, thin dark outline, matte.
- Cream label, same text style as the primary button.
- Always smaller than the primary button next to it and placed on its **left**.

#### 4.3 Navigation button (round)

ARMY, KINGDOM, SHOP on the home screen.

- A round royal-blue face with a soft radial highlight, holding **one large icon** (see *Icons*).
- A thick grey **stone ring** around it with a small gold cap on top.
- The label in cream-on-anything style sits **on a grey stone base bar below**, overlapping the
  bottom of the ring.
- Always in a row of three, equal size, on a shared stone base.

#### 4.4 Badge buttons

Check badge (blue disc, white tick), plus (gold `+` on an empty build spot), hammer (build in
progress). These are small, round and always sit on the corner or the middle of what they act on.

#### 4.5 States

| State | Look |
|---|---|
| **Normal** | As above |
| **Pressed** (PROPOSED) | Face moves down into the lip (lip shrinks to about a third), gloss dims slightly, scale 95%, 60–80 ms |
| **Disabled** | The whole button turns to flat grey stone `#6B6A6F`, no gloss, label in the disabled text style. Shape and size stay the same (SPIN during battle) |
| **Selected** (cards, toggles) | Cyan glow border and blue check badge |
| **Locked** (PROPOSED) | Disabled look plus a small gold padlock badge on the top-right |
| **Attention** (PROPOSED) | Slow gentle pulse (scale 100–104%) and a sparkle; never flashing colours |

#### 4.6 Sizing and placement (PROPOSED)

On the 1080 × 1920 reference canvas:

- Primary wide button: about 70% of screen width, 200–240 px tall. Never less than 140 px tall.
- Round SPIN dome: about 300 px wide.
- Nav buttons: about 230 px across including the ring.
- Every tappable thing is at least 120 × 120 px.
- Primary actions live in the **bottom third**, in thumb reach. The top of the screen is
  information only (HUD, round, rivals).

### 5. Screen layout patterns

Read off the concept screens; the same skeleton on every screen.

| Zone | Contents |
|---|---|
| **Top bar** | Left: coins in a well (or the player's blue HUD panel on meta screens). Middle: the wooden title sign with the round timer. Right: the player's trophy plate in blue |
| **Under the top bar** | Rival nameplates, one per rival, above their ruler |
| **Middle** | The live table: the 3D scene. No UI over it except shields, banners and effects |
| **Bottom** | The reel in its stone-and-gold housing with the lever on the right and SPIN below; or a wooden tray with cards; or the primary button |

### 6. Feedback

What each moment does in the UI. Timings and particles belong in *VFX & Motion*.

| Moment | UI response in the concept art |
|---|---|
| Coins gained | Coins fly to the coin well, the number briefly becomes a gold "+3" |
| Line on the reel | Matching symbols glow gold with light rays behind them |
| Merge | Two gold stars appear above the merged unit |
| Jackpot | Gold JACKPOT! ribbon, three crowns on the reel blazing, coin shower across the screen |
| Round won | Blue ROUND WON! ribbon, trophy flies to the winner's nameplate |
| Match end | Full-screen banner, ruler pose, blue reward panel, single primary button |
