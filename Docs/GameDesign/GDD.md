# Spin Rivals: Game Design Document

*Working title: Spin Rivals (locked 2026-12-14). Version 0.1, drafted 2026-12-14 from the "complete pitch" deck and the spin draft and theme slides of the hero and creature kingdoms deck.*

> **Status:** concept, pre-prototype. All numbers (costs, timings, odds) are first guesses to tune in the prototype. Unit and faction names are original drafts.

---

## 1. Elevator pitch

**Sit at a live table, spin up an army, merge it into legends, and beat the rulers around you.**

Spin Rivals is a free mobile game set in a classic fantasy kingdom. Everyone at the table plays at once, so nobody waits. Each spin is one tap with a payoff. Every win grows the kingdom your ruler sits on.

**Tagline:** Spin an army. Beat the table. Grow your kingdom.

## 2. Overview

| | |
|---|---|
| **Genre** | Casual PvP auto-battler with a spin draft (spin, merge, battle) plus kingdom meta |
| **Platform** | Mobile (iOS and Android), Unity |
| **Business model** | Free to play (monetization is a proposal, see section 11) |
| **Audience** | Mass market: non-gamers and gamers alike, players of Monopoly Go / Coin Master style games |
| **Session** | A match takes a few minutes; the next one is one tap away |
| **Players per table** | 4 rulers (you plus three others) |
| **v1 multiplayer** | Simulated: the other seats are bots that feel like real players |

## 3. Why now

The spin, merge and battle loop has just been proven on PC:

- **Slotbound** (Steam, November 2026): about $1.33M gross in week one, 200K+ copies in 6 days at $9.99, from a first-time solo developer.
- Peak of 32.8K players online (SteamDB, Nov 18); players average about 20 hours.
- *Sources: developer post via GamesRadar+ and PALAI case study; SteamDB peak; Gamalytic playtime estimate.*

**The gap:** Slotbound is PC, single-player and paid. Nobody has this loop on mobile, free, with live players at a table. Copycats are already appearing, so speed matters.

**What we take from Slotbound and what we don't:** we share its *theme* (a classic fantasy army whose classes evolve, with two factions), which is generic. We do **not** use its pixel art style, unit names, faction names, paylines menu or any other specific design. Spin Rivals keeps its own chunky cartoon art, its own names, simultaneous PvP and the live table. The game must stay original.

## 4. Design pillars (Jelmer's rules)

| Rule | How Spin Rivals meets it |
|---|---|
| Join or leave any time | Tables are drop-in; a bot takes your seat if you leave |
| Never wait for others | Everyone spins at the same time; no turns |
| Few taps to satisfaction | One tap spins; merging happens on its own |
| Constant input satisfaction | Every spin has suspense, a payoff and a haptic |
| Risk vs reward | Rising spin cost, hold, bank coins, crown jackpot |
| Clear strategy and meta | Banner of 4, factions, Saver / Roller / Holder plans |
| Endlessly repeatable | Matches of a few minutes; next one is one tap away |
| Ruler avatar at the table | Your ruler sits visibly at the table and reacts to every spin and win |
| Mass-appeal theme | Classic fantasy army and a kingdom you grow |

## 5. Core loop

**Sit, spin, risk, merge, battle, win. Repeat.**

Steps 2 to 5 repeat every round. A round is about 20 seconds of spinning plus a short battle, so a match lasts a few minutes.

```
Sit at table ─► [ Spin ─► Bank or spin again ─► Auto-merge ─► Battle show ] x rounds ─► First to 3 wins ─► Kingdom grows ─► Sit again
```

### Step 1: Sit down at a live table
- Tap a table in the town square; your ruler takes a seat next to three others.
- Join or leave any time. No lobby, no waiting for a full room.
- Feels like pulling up a chair at a busy card table. Your ruler avatar is always visible and reacts to everything you do.
- **v1:** the other three seats are bots that feel like real players, so a table is always full. Real multiplayer comes later.

### Step 2: Spin to summon your army
- Pull the lever on a **3×3 reel of unit symbols**. This replaces the earlier design where a dealer showed 3 cards for 3 picks.
- Every line of three matching symbols (row, column or diagonal) summons that unit to your bench.
- All rulers spin at the same time during a ~20-second build phase.
- Feels like one tap, a second of spinning suspense, then a thump and a haptic as the new unit lands.

### Step 3: Spin again, or bank your coins?
- The **first spin each round is free**.
- Extra spins cost **1, then 2, then 4 coins** (in-match coins).
- Unspent coins carry over to the next round.
- **Hold a reel:** one tap holds a column before the next pull, so you can chase the line you want and luck never feels unfair. (This answers the main complaint about Slotbound: runs feel too random.)
- **Crown jackpot:** the crown symbol is wild. Three crowns summon your ruler's champion, already at rank 2. The big, rare, screen-shaking moment.
- The choice: chase a big haul now, or save up for a monster round later. This is the Lucky Pond risk vs reward in one tiny rule.

### Step 4: Duplicates merge and evolve
- Summon a unit you already own and the two merge on the spot.
- Each class climbs **three ranks**, and every rank looks new (Footman → Knight → Lionguard).
- No merge menus or drag and drop. Fewer taps, same satisfaction.
- Feels like a flash, a haptic thump and a bigger, cooler unit. The best moment in the game, and it happens on its own.

### Step 5: Watch the battle show
- When the build timer ends, your army **auto-battles** a rival from the table.
- Short, loud and full of suspense: slow-motion finishes, haptics on big hits.
- Placement and what you built decide the fight, so a win always feels earned.
- The battle is a show, not a skill test. It runs while the next build phase gets ready, so nobody waits on anyone.

### Step 6: First to 3 wins, your kingdom grows
- Win three rounds to take the match.
- Rewards go straight into your kingdom: a new tower, a banner, a bigger castle.
- The next match starts and you sit right back down.
- Kingdom building happens **between** matches, never during one.

## 6. Spin draft rules (summary)

| # | Rule | Detail |
|---|---|---|
| 1 | First spin is free | Every round starts with one free pull. Extra pulls cost 1, 2, then 4 coins |
| 2 | Lines summon | Three in a row, column or diagonal summons that unit; an owned unit merges and evolves |
| 3 | Hold a reel | One tap holds a column before the next pull |
| 4 | Crown is wild | Crowns complete any line; three crowns = champion at rank 2 |

**Coins are earned inside the match only, never bought.** The reel is a game mechanic, not a slot machine you pay into.

Open tuning questions: coin income per round, coin cap, how many columns can be held, crown frequency, reel strip composition.

## 7. Units and factions

Theme: a classic fantasy army in our own cartoon art. Two factions:

- **Crown:** holds the line. Sturdy and slow.
- **Wild:** strikes fast. Fast and fragile.
- Three units of one faction on your board unlock a faction bonus.

### Starting roster: six classes, three ranks each

| Reel symbol | Rank 1 | Rank 2 (merge 2) | Rank 3 (merge 3) | Role | Faction |
|---|---|---|---|---|---|
| Sword | Footman | Knight | Lionguard | Front-line damage | Crown |
| Shield | Guard | Shieldwall | Bastion | Tank, protects allies | Crown |
| Staff | Apprentice | Mage | Archmage | Area damage | Crown |
| Bow | Archer | Ranger | Stormbow | Back-line damage | Wild |
| Horseshoe | Scout Rider | Lancer | Griffin Knight | Dives the enemy back line | Wild |
| Totem | Shaman | Druid | Beastcaller | Heals, summons a beast | Wild |
| Crown (wild) | Three crowns: your ruler's champion joins at rank 2 | | | Jackpot hero | Both |

All names are original drafts. More classes can arrive with seasons.

## 8. Meta and strategy

### Banner (pre-match loadout)
- Before a match you choose a **banner of 4 of the 6 classes**, plus the crown.
- Only those symbols appear on your reels, so your collection shapes every spin.
- Fewer symbols means more lines but less variety: a tight banner is consistent, a wide one gives counters.
- Crown-heavy banners are sturdy and slow; Wild-heavy ones are fast and fragile.

### Long-term progression
- Leveling a class in your kingdom **adds another copy of its symbol to your reels**, improving its odds. This is the long-term goal.
- Match wins grow your kingdom (towers, banners, castle upgrades).

### Three clear plans (rock, paper, scissors)

| Plan | Style | Beats | Loses to |
|---|---|---|---|
| **Saver** | Bank coins, spin big late | Holder (outscales a single star) | Roller |
| **Roller** | Spin hard early | Saver (rushes before late spins pay off) | Holder |
| **Holder** | Hold reels for one evolved star unit | Roller (one star beats many weak units) | Saver |

## 9. Ruler avatar and the table

- The player is a ruler. Their avatar **sits visibly at the table** during play and reacts to every spin, merge and win.
- Other rulers (bots in v1) sit around the same table and react too.
- The table lives in a town square; a table is always full in v1.
- Cosmetics on the ruler and table are seen by everyone at the table (see section 11).

## 10. Art direction

- Our own **chunky cartoon style**: bold shapes, bright colors, faces with attitude, readable on a small phone screen and in ads.
- A bit more grown-up than cute: warm and cartoony, not dark.
- Not Slotbound's pixel art. Never borrow characters, names, silhouettes, color schemes or logos from any existing game.
- **Seasonal refresh (idea):** every few weeks the kingdom gets a new coat (frost, harvest, star festival) to keep ads fresh and CPI low.

## 11. Monetization (PROPOSAL, not decided)

> This section is a first proposal to react to, not a decision.

1. **Looks for your ruler:** outfits, victory emotes and table flair. Everyone at the table sees them; they never add power.
2. **Kingdom makeovers:** castle styles, banners and seasonal themes for the kingdom your wins build.
3. **Season pass:** a monthly track of rewards, new classes and a fresh kingdom look, earned by playing.

**Never sold:** spins, coins inside a match, or power. Keeping paid spins out avoids gambling rules in many countries and keeps PvP fair.

## 12. v1 scope

**In:**
- Town square with one table type
- 4 seats: player plus 3 bots that feel real
- 3×3 spin draft with free first spin, 1/2/4 coin extra spins, hold, crown wild
- 6 classes × 3 ranks, auto-merge
- Auto-battle show with haptics and suspense
- First to 3 wins, simple kingdom rewards
- Banner of 4 selection
- Ruler avatar at the table

**Out (later):**
- Real-time multiplayer
- Payments and store
- Seasons and new classes

## 13. Next step: prototype

Build a tiny playable: **one table, three bots, spin, merge, battle.** A phone prototype answers the big questions fast:

- Does the spin feel great?
- Do the 1/2/4 coin costs create real choices?
- Is a match the right length?

No servers or payments needed. Tune numbers before committing to art. In parallel, mock up a few ads and run a small paid test to check what players would cost us (CPI).

## 14. Open questions

- Exact round timer, battle length and match length
- Coin income per round and spin cost curve
- Hold rules (how many columns, any cost)
- Faction bonus effects
- Battle placement: automatic or player-placed?
- Bot behavior and difficulty
- Kingdom reward structure and class leveling costs
- Final monetization model

## References

- Complete pitch deck: https://claude.ai/artifact/4SLEXdTNB5KHwJjXAXz88A
- Hero and creature kingdoms deck (spin draft and theme slides): https://claude.ai/artifact/SBqswTwm6Z539yDz9azpNT
- Slotbound research: https://claude.ai/artifact/RawSUEzckmf275meyFcDAr
