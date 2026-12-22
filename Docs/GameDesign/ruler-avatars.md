---
title: Ruler Avatars
emoji: 👸
order: 75
status: draft
---

## Ruler Avatars

*Reference for [Rulers](rulers.md). Version 2, 2026-12-21: the civilization roster.*

> **Status:** draft. Jelmer, 2026-12-21: keep Queen Elara and Tarn (now King Tarn), and build the other rulers around
> them from different civilizations mixed with fantasy (Britons, Byzantines, Franks, Vikings, Koreans and so
> on). The ten-ruler roster of version 1 is kept on the branch `archive/rulers-roster-v1`.
> The data behind this page is `Tools/Rulers/roster.py`; edit it there first and keep this page in step.

Twenty-six rulers players pick from: 12 queens and 14 kings. Four are fantasy-only, all white, added 2026-12-21: pirates (Isolde, Corvin) and Greeks (Kallista, Theron). Elara and Tarn are the two originals; each of
the other twenty comes from one historical civilization with **one fantasy element** (a creature, a magic
prop or a spirit trait). Every ruler has **two versions**, the same character at two sizes: a taller
**battle version** for matches and a small chibi **world version** for the open world (see
[Rulers](rulers.md)). Each has one exaggerated trait, one signature colour and a faction lean (Crown or
Wild, see [Units & Factions](units-and-factions.md)). The signature prop is what they hold in the concept
pose; the "personality" line drives their reaction poses. Each block is the `[DESCRIPTION]` for both
versions' prompts in the style guide (it gives no height: the version sets it).

### Civilizations, respectfully

- The civilization shows in **clothes, crowns, patterns, colours and setting**, drawn as warm, admiring,
  toy-like fantasy, never as a joke about a people. No real historical person's name or likeness, no
  religious symbols (crosses, deities, sacred texts), no caricatured features.
- Faces follow the shared male and female face sets; skin tones and hair follow the people the
  civilization comes from.
- The fantasy element is one friendly thing per ruler, so the silhouette stays readable.

### Villains

Two rulers (Elara and Konrad) are the world's bad guys, the rivals players love to beat. Their
villainy is **theatrical, never dark**: it comes from sly, confident expressions (a raised eyebrow, a
knowing grin), posture, spikier silhouettes and darker accent colours, while the rendering stays warm,
bright and chunky like every other ruler. No gore, skulls, damage, grime or horror. Their default faces stay
pleasant and likeable, like every ruler's: sneers and snarls are kept for reaction poses (see the style
guide's *Default expression* rule). Villains are never picked by civilization stereotype.

### Stereotype review (2026-12-21)

Every ruler was checked against the rules above with one question: does the design lean on a cliché outsiders use for
that culture, or on a real person? The fix keeps the ruler's ethnicity and cultural roots (skin, face, hair, dress and
craft traditions) and replaces the cliché with a **legend hook**: a fleet, a craft, a spirit or a piece of elemental magic,
the way big fantasy films give their human kingdoms and pirate lords a heritage plus a myth of their own. Only humans:
no dwarves, elves or other folk, which would break the chibi ruler style.

| Ruler | Problem | Change |
|---|---|---|
| Long Wei (Chinese) | The long thin moustache curling past the chin is the old "Fu Manchu" caricature; "dragon emperor in yellow" was generic | Admiral-emperor of a cloud-sailing junk fleet: sail-shaped crown, navigator's coat, a short beard and no moustache, a jade compass with a living dragon needle |
| Zahra (Arabs, was "Saracens") | Lamp with a djinn, coin belt, bangles and curled slippers are the "Arabian Nights" orientalist set; "Saracens" is a medieval European outsider's name | Star-navigator queen who captains sand ships: navigator's coat and boots, a celestial globe (a real tradition of that world's astronomy) |
| Rajan (Indians) | Maharaja with jewelled turban, peacock plume, elephant, curled slippers and a bow is the "exotic India" postcard | Rain-calling king of the monsoon: lotus-petal crown, clean-shaven, a small friendly rain cloud |
| Sundi (Malians) | "Fabulously rich", the towering gold headdress and tossing gold coins point at one real historical king and the "rich African king throws gold" trope | Storyteller king whose kingdom keeps its history in songs: a golden lion-mane collar, mudcloth-pattern robe, a kora that plays itself |
| Margaux (French) | The powdered pompadour with a ship on top and the cake are one real queen's likeness and the joke attached to her | Enchantress of a glass garden: rose-gold hair woven with roses, the mirror, glass butterflies |
| Sakuya (Japanese) | Hiding a giggle behind a fan with one foot raised is the coy, demure "geisha" trope | Trickster fox-spirit empress playing with blue foxfire, a sly grin |

Checked and kept: Morwen, Irenya, Aldebert, Hyeon, Altan, Kaveh, Konrad, Xochitl, Amaru, Rodrigo (rooted in their
cultures' own art and myth, no caricature). Changed in a second pass (Jelmer: "change all four"):

| Ruler | Problem | Change |
|---|---|---|
| Fergus (Scots) | Blue woad paint is Pictish, not Scottish, a film cliché | Silver thistle-knot bands on his forearms; the kilt and claymore stay (asked for) |
| Sigrun and Ragnvald (Vikings) | Winged and horned helmets are a 19th-century stage myth | No helmets: Sigrun a silver circlet with a storm-blue gem and lightning-blue beads; Ragnvald a bronze crown shaped like a longship's dragon prow |
| Vasilisa (Slavs) | In Slavic folklore Vasilisa is the wise heroine; a cold Slavic villain echoes the "cold evil Russian" trope | Now a hero: Tsaritsa Vasilisa the Wise, a kind winter queen who keeps a firebird of warm golden flame. The villains are Elara and Konrad |
| Tarn (original) | Ochre face stripes, feathers on the spear and "Chief" read as a generic "tribal" look | King Tarn Wolfmantle, wolf-king of the deep forest: no face paint, a wolf-head and fang charm on the spear. His Unity model and the shared male face sheet still have the stripes until the 3D stage is redone |

### Roster

| # | Ruler | Civilization | Archetype | Colour | Faction | Trait | Prop | Personality |
|---|---|---|---|---|---|---|---|---|
| 1 | Queen Elara (villain) | (original) Sorceress realm | Scheming sorceress-queen | Purple with black | Crown | Very long straight black hair, silver tiara | Raven-feather fan | Sly smile, taps her fan |
| 2 | King Tarn Wolfmantle | (original) Deep forest | Wolf-king of the deep forest | Chestnut brown | Wild | Massive shoulders, wolf-pelt cloak | Bone spear | Howls, bares teeth |
| 3 | Queen Morwen of the Misty Isles | Britons | Archer-queen of the misty isles | Moss green with silver | Wild | An enormous longbow taller than she is | The fey longbow and a glowing arrow | Calm, then a sudden bright laugh; twirls an arrow |
| 4 | Empress Irenya of the Golden Dome | Byzantines | Empress of the golden city | Crimson with gold | Crown | A towering jewelled crown with hanging pearl strings | A floating golden mosaic shield | Gracious nod, then a regal wave; never hurries |
| 5 | King Aldebert the Paladin | Franks | Paladin knight-king | Royal blue with gold lilies | Crown | An enormous plumed great helm worn pushed up like a crown | A glowing paladin lance | Salutes, laughs heartily, charges forward |
| 6 | Jarl Sigrun Stormbraid | Vikings | Storm sea-raider queen | Storm grey with red | Wild | A huge round shield painted with a storm | A rune axe crackling with lightning | Bangs her shield, whoops at the sky |
| 7 | King Hyeon of the Turtle Fleet | Koreans | Inventor admiral-king | Jade teal with gold | Crown | A wide black brimmed royal hat | A small armoured turtle-dragon that rides on his arm | Thinks, then a sudden clever grin; strokes his beard |
| 8 | Empress Sakuya of the Moonlit Court | Japanese | Fox-spirit empress | Cherry-blossom pink with white | Wild | Three fluffy white fox tails | Blue foxfire flames that dance on her palm | Juggles a ball of blue foxfire, flicks her tails, a sly laugh |
| 9 | Emperor Long Wei of the Sky Junks | Chinese | Admiral-emperor of the cloud fleets | Imperial yellow with red | Crown | A tall crown shaped like a fanned, ribbed junk sail | A jade compass whose needle is a tiny living dragon | Checks his dragon-compass, points the fleet onward with a proud laugh |
| 10 | Khatun Altan Skyrider | Mongols | Horse-archer queen | Warm orange with turquoise | Wild | A tall fur-trimmed winged hat | A great golden eagle on her arm | Whistles to her eagle, rides off laughing |
| 11 | Shah Kaveh the Sunlion | Persians | Sun-lion king | Turquoise with gold | Crown | A huge curled black beard | A friendly winged lion cub | Booming laugh, opens his arms wide in welcome |
| 12 | Sultana Zahra of the Star Dunes | Arabs | Star-navigator queen of the sand ships | Midnight indigo with gold | Crown | A long star-embroidered cape that floats on the air | A brass celestial globe with glowing constellations turning inside | Spins her star-globe, points the way across the dunes |
| 13 | Grand Master Konrad Ironhelm (villain) | Teutons | Iron knight-lord | Black iron with silver | Crown | Massive square iron armour and a bucket helm with horn-like crests | A living iron golem gauntlet | Stomps, clanks his gauntlets, booming laugh |
| 14 | Queen Xochitl Sunfeather | Aztecs | Feathered-serpent queen | Vermilion with jade green | Wild | A huge fan crown of long green and red feathers | A small feathered serpent | Dances a few steps, her feathered serpent loops around her |
| 15 | Mansa Sundi of the Singing River | Malians | Storyteller king of the golden river | Rich gold with deep green | Crown | An enormous golden lion-mane collar that fans out like sun rays | A kora harp-lute that plays itself with glowing golden strings | Plucks a note, his kora sings back, he laughs and sings along |
| 16 | Tsaritsa Vasilisa Frostfire (villain) | Slavs | Winter sorceress-queen | Frost white with ice blue | Crown | A huge halo-shaped jewelled headdress | A firebird of blue cold flame | Arches an eyebrow, a tinkling icy laugh |
| 17 | Sapa Amaru Condorcrown | Incas | Mountain condor king | Terracotta red with gold | Wild | Huge gold ear disks and a gold sun mask-crown | A great condor perched on his staff | Raises his staff to the sun, a deep chuckle |
| 19 | Jarl Ragnvald Ironbeard | Vikings | Sea-king of the dragon ships | Bronze with ice blue | Wild | An enormous braided red beard tucked into his belt | A dragon-prow oar and two ravens | Roars with laughter, thumps his chest, his ravens cackle |
| 20 | King Fergus of the High Glens | Scots | Highland warrior-king | Tartan green and blue with silver | Wild | An enormous two-handed claymore taller than he is | The claymore and a ghostly white stag | Raises his sword with a rallying roar, then a warm laugh |
| 21 | Queen Margaux of the Glass Garden | French | Rose-and-mirror enchantress queen | Pastel mint with white and gold | Crown | A towering curled rose-gold hairdo woven with living pink roses | An enchanted hand mirror and tiny glass butterflies | Admires her mirror, her glass butterflies flutter up, a bright laugh |
| 22 | King Rodrigo the Navigator | Iberians | Navigator king of the sunlit coast | Wine red with brass | Crown | An enormous wide-brimmed hat with a sweeping white plume | A brass astrolabe that projects a glowing star map | Twirls his moustache, points at the horizon |
| 23 | Captain-Queen Isolde Saltgale | Pirates (fantasy) | Storm-captain queen of the lantern fleet | Sea green with coral | Wild | An enormous sea-green captain's coat with huge turned-back gold cuffs | A small friendly kraken that rides on her shoulder | Snaps open her spyglass, her kraken waves a tentacle, a bold laugh |
| 24 | Queen Kallista of the Hundred Isles | Greeks (fantasy) | Inventor queen of the bronze isles | Aegean sky blue with bronze | Crown | An enormous golden laurel crown with long golden leaves | A small friendly winged bronze horse automaton | Taps a scroll of plans, her bronze horse whirs and flies a loop, a clever smile |
| 25 | Captain-King Corvin Blackwake | Pirates (fantasy) | Ghost-light pirate king of the drowned reefs | Weathered brown leather and faded red with tarnished gold | Wild | An enormous ship's anchor he carries over his shoulder like a staff | A brass lantern holding a friendly ghost-light | Swings his anchor onto his shoulder, his ghost-light bobs and giggles, a hearty laugh |
| 26 | King Theron of the Marble City | Greeks (fantasy) | Griffin-rider king of the marble city | Olive green with bronze | Crown | An enormous crested bronze helmet worn pushed back like a crown, with a tall red horsehair crest | A small friendly griffin | Raises his round shield, his griffin cub screeches happily, a proud laugh |
| 18 | Raja Rajan of the Monsoon | Indians | Rain-calling king of the lotus lakes | Saffron with peacock blue | Wild | A tall gold crown of open lotus petals | A small friendly rain cloud that follows his hand | Raises his hand, his little cloud rumbles and rains, he laughs |

### Open decision: colour

> The style guide reserves blue for the player's ruler, but players now pick their ruler. Proposal: every
> avatar keeps their own colour, and the player's seat is marked in blue by the nameplate, seat frame and
> HUD portrait ring instead of the costume. Until that is decided, Aldebert's royal blue and Zahra's
> midnight indigo must stay clearly apart, and Hyeon's jade teal and Kaveh's turquoise must read green
> and blue-green, never plain blue.

### Description blocks

**1. Queen Elara (villain)**

```
Queen Elara, a scheming sorceress-queen, a theatrical cartoon villain and a rival ruler whose colour is deep royal purple with black accents. A young, slender, graceful woman, very long glossy straight black hair falling to her waist as her one exaggerated trait, slender graceful hands with neat pointed nails, her legs hidden under her gown, standing upright with her chin lifted proudly. A soft heart-shaped face with a small pointed chin, very large dark brown eyes with long dark lashes, a strong catchlight and soft purple eyeshadow, thin elegantly arched black eyebrows with one raised in amusement, a small neat nose, a sly, self-satisfied closed-mouth smile with rosy pink lips, warm pale peach skin with rosy blush on the cheeks, glossy jet-black hair parted in the middle and falling straight past her shoulders and down her back in big smooth clumps with a few strand lines and a soft shine. A slim silver tiara with pointed arches and a large purple amethyst at the centre, sitting on top of her head. A long black velvet gown with a fitted bodice and long black sleeves, a deep royal-purple cape with a high stiff standing collar falling from her shoulders to the floor, purple trim at the waist and cuffs, a thin silver belt, and pointed black slippers under the hem. A silver pendant with a large oval purple amethyst at her chest, small silver rings with purple gems. Props: a large folding fan of glossy black raven feathers on silver ribs with a purple gem at the pivot; the silver tiara.
```

**2. King Tarn Wolfmantle**

```
King Tarn Wolfmantle, a fierce, big-hearted wolf-king of the deep forest who runs with a wolf pack and a rival ruler whose colour is chestnut brown. A massive, muscular man, enormous shoulders under a huge wolf-pelt cloak as his one exaggerated trait, very big hands, short powerful legs, standing in a low crouch as if ready to spring. A broad face with high cheekbones, large fierce yellow-brown eyes with a strong catchlight, thick black eyebrows, a wide flat nose, a wide fierce grin showing big white teeth, deep brown skin, a wild black mane of hair in big spiky clumps falling past his shoulders, a short black beard. A crown-torc of bone and gold with small fang shapes standing up around his head. A huge grey wolf-pelt cloak over his shoulders, the wolf's head pushed back behind his head (never over the face), a chestnut-brown leather jerkin with gold-studded straps, a chestnut sash across the chest, leather arm wraps, a wide belt with a bone buckle, fur-wrapped leggings and leather boots. A gold-and-fang necklace, gold arm rings. Props: a big spear with a bone handle, a broad leaf-shaped bronze head and a carved wolf-head charm with a wolf fang tied below it; the bone-and-gold torc crown.
```

**3. Queen Morwen of the Misty Isles**

```
Queen Morwen of the Misty Isles, a calm, sharp-eyed archer-queen from misty islands of moors and standing stones, and a rival ruler whose colour is moss green with silver. A slim, wiry young woman, an enormous longbow taller than she is as her one exaggerated trait, long slender hands, standing straight and light on her feet. A narrow oval face, large calm grey-green eyes with a strong catchlight, thin straight light-brown eyebrows, a small straight nose with a few freckles, a small confident closed smile, fair skin with light freckles, long straight copper-blonde hair in one thick plait over her shoulder, bound with silver rings. A thin silver circlet with a single round moonstone on her forehead. A moss-green hooded cloak with a silver-thread knotwork hem thrown back over her shoulders, a fitted green-and-grey checked wool dress to mid-calf, a brown leather bracer on her bow arm, a leather quiver on her back, soft brown boots. A silver brooch shaped like a crescent holding the cloak. Props: a tall dark-wood longbow carved with spirals and a silver tip at each end; an arrow whose head glows soft pale green; the silver circlet.
```

**4. Empress Irenya of the Golden Dome**

```
Empress Irenya of the Golden Dome, a gracious, clever empress of a glittering city of domes and mosaics, and a rival ruler whose colour is deep crimson with gold. A tall, poised woman, a towering jewelled crown with long strings of pearls hanging beside her cheeks as her one exaggerated trait, elegant hands, standing very upright and still. An oval face, large dark brown eyes with a strong catchlight and a little gold eyeshadow, thin arched dark eyebrows, a small straight nose, a gracious closed smile with deep red lips, warm olive skin, dark brown hair in smooth coils under the crown. A tall gold crown set with red and green gems, pearl strings hanging down each side. A long deep-crimson robe stiff with gold embroidery in square patterns, a wide jewelled gold collar over her shoulders, a gold sash with gem panels down the front, wide sleeves with gold cuffs, small gold slippers. Pearl and gem rings. Props: a round golden shield made of shining mosaic tiles that floats beside her hand; the jewelled crown.
```

**5. King Aldebert the Paladin**

```
King Aldebert the Paladin, a brave, good-hearted knight-king, and a rival ruler whose colour is royal blue with gold. A broad, sturdy man, a big round helmet with a tall white plume pushed up on top of his head like a crown as his one exaggerated trait, very big gauntleted hands, standing with his chest out. A square friendly face, dark brown eyes with a strong catchlight, thick blond eyebrows, a rounded nose with a little blush, a wide hearty grin, fair skin, a thick golden moustache and short golden hair under the helmet. A gold crown ring around the rim of the pushed-up steel helmet, with a tall white feather plume. Polished steel plate armour with gold edges, a royal-blue surcoat with a pattern of small gold lilies, a long blue cape, a wide brown belt with a gold buckle, steel greaves and boots. Props: a long knight's lance with a blue-and-gold pennant and a softly glowing golden tip; the plumed crown-helmet.
```

**6. Jarl Sigrun Stormbraid**

```
Jarl Sigrun Stormbraid, a bold, cheerful sea-raider queen who sails with the storm, and a rival ruler whose colour is storm grey with red. A tall, strong young woman, a huge round wooden shield painted with a swirling storm as her one exaggerated trait, big strong hands, standing with her feet apart as if on a rolling deck. A strong square-jawed face, bright ice-blue eyes with a strong catchlight, straight pale eyebrows, a straight nose with freckles and a little blush, a wide fearless grin, fair skin with freckles, a mane of white-blonde hair with many thin braids and one thick braid bound with a red cord. No helmet: a silver circlet set with a round storm-blue gem on her brow, and small lightning-blue beads woven into her braids. A grey wool tunic with a red woven border, a dark grey fur collar, a chain-mail shirt under it, a wide leather belt with a round bronze buckle, grey trousers wrapped with red leg bindings, fur-topped boots. Silver arm rings. Props: a bearded axe with glowing blue runes on the blade and small sparks of lightning; the round storm shield.
```

**7. King Hyeon of the Turtle Fleet**

```
King Hyeon of the Turtle Fleet, a wise, inventive admiral-king of a land of mountains and sea, and a rival ruler whose colour is jade teal with gold. A lean, upright man, a very wide round-brimmed black royal hat with jade beads on its strap as his one exaggerated trait, long elegant hands, standing calmly with his hands behind his back. A long calm face, narrow kind dark eyes with a strong catchlight, thin dark eyebrows, a small straight nose, a clever closed smile under a thin black moustache and a small pointed goatee, warm light skin, black hair in a neat top-knot under the hat. A small gold crown band with a jade gem around the crown of the hat. A long jade-teal silk robe with wide sleeves and a round gold dragon-wave emblem on the chest, a white inner collar, a red-and-gold belt sash, black boots with upturned toes. Props: a small friendly turtle-dragon with a spiked bronze shell and a dragon head, perched on his forearm; the wide hat.
```

**8. Empress Sakuya of the Moonlit Court**

```
Empress Sakuya of the Moonlit Court, a mischievous, quick-witted fox-spirit empress and trickster of moon gardens and cherry trees, and a rival ruler whose colour is cherry-blossom pink with white. A slim, graceful young woman, three big fluffy white fox tails behind her as her one exaggerated trait, small white fox ears among her hair, slender hands, standing lightly with her feet apart. A soft oval face, large amber eyes with a strong catchlight and a red eye flick at the corners, thin soft eyebrows, a tiny nose, a sly mischievous grin, pale skin with pink blush, long straight black hair with a blunt fringe, tied low with a big white ribbon. A small gold crown shaped like a crescent moon with dangling gold blossoms. A layered robe in pink and white with a cherry-blossom pattern and long swinging sleeves, a wide red sash tied in a big bow at the back, white socks and wooden sandals. Props: a small ball of blue foxfire dancing on her open palm; the crescent-moon crown.
```

**9. Emperor Long Wei of the Sky Junks**

```
Emperor Long Wei of the Sky Junks, a proud, generous admiral-emperor whose fleet of junks sails the clouds above a vast river kingdom, and a rival ruler whose colour is imperial yellow with red. A tall, stately man, a tall crown shaped like a fanned, ribbed red-and-gold junk sail as his one exaggerated trait, big hands, standing proudly with his feet apart. A broad dignified face, kind dark eyes with a strong catchlight, thick black eyebrows, a broad nose, a proud warm smile, a short neat black beard along the jaw and no moustache, warm light skin, black hair in a neat top-knot under the crown. The sail crown is framed in gold with red panels and small jade beads at the tips. A long imperial-yellow navigator's coat embroidered with gold swirling clouds, wide red cuffs, a red silk sash with a jade buckle, dark trousers tucked into black boots, a short red cape that flutters like a pennant. Props: a round jade compass held up in one hand whose needle is a tiny living jade-green dragon; the sail crown.
```

**10. Khatun Altan Skyrider**

```
Khatun Altan Skyrider, a free-spirited horse-archer queen of the endless grass plains, and a rival ruler whose colour is warm orange with turquoise. A lithe, energetic young woman, a tall pointed hat with a thick fur brim and two small gilded wings as her one exaggerated trait, strong hands in riding gloves, standing in a wide easy stance. A round face with high cheekbones, bright dark eyes with a strong catchlight, straight black eyebrows, a small nose with rosy cheeks, a wide sunny grin, warm golden-tan skin with strong blush, two long black braids hanging in front with turquoise and coral beads. A gold crown band set with turquoise stones around the base of the hat. A warm-orange quilted coat closing diagonally across the chest with turquoise trim, a wide orange-and-gold sash, a short recurve bow and quiver at her hip, dark trousers and tall red riding boots with upturned toes. Turquoise and coral earrings. Props: a big golden eagle perched on her gloved arm; the winged fur hat.
```

**11. Shah Kaveh the Sunlion**

```
Shah Kaveh the Sunlion, a warm, generous king of gardens, poets and sunlit palaces, and a rival ruler whose colour is turquoise with gold. A big, broad man, a huge black beard in neat tight curls down to his chest as his one exaggerated trait, very big hands with gold rings, standing with his arms open wide. A broad friendly face, warm dark eyes with a strong catchlight, thick black eyebrows, a strong nose, a big welcoming smile, warm medium-brown skin, black hair in curls under the crown. A tall gold crown with stepped battlements and a turquoise sun disc at the front. A long turquoise robe with a gold pattern of vines and garden flowers (no stars), a gold-and-red sash, a short gold-trimmed cape, wide trousers and soft red slippers with curled toes. Gold arm bands with turquoise stones. Props: a friendly winged lion cub with a golden mane and small feathered wings, sitting at his feet or in his arms; the stepped sun crown.
```

**12. Sultana Zahra of the Star Dunes**

```
Sultana Zahra of the Star Dunes, a brilliant, adventurous star-navigator queen who captains sand ships across the desert by the light of the constellations, and a rival ruler whose colour is midnight indigo with gold. A slender, energetic woman, a long star-embroidered indigo cape that floats and curls on the air behind her as her one exaggerated trait, quick, capable hands, standing upright and poised. A heart-shaped face, large amber eyes with a strong catchlight, thick arched black eyebrows, a small nose, a clever confident smile, warm brown skin, long wavy black hair tied back loosely. A gold crown of crescent and star shapes on her hair. A long midnight-indigo navigator's coat with gold trim and a high collar, a wide gold sash, loose dark trousers tucked into tall brown travelling boots, leather gloves. Props: a brass celestial globe held up in one hand, with small glowing constellations turning inside it; the star crown.
```

**13. Grand Master Konrad Ironhelm (villain)**

```
Grand Master Konrad Ironhelm, a loud, stubborn iron knight-lord who thinks he should rule everyone, a theatrical cartoon villain and a rival ruler whose colour is black iron with silver. A huge, blocky man, massive square black iron armour with shoulder plates like boxes as his one exaggerated trait, enormous iron gauntlets, short thick legs, standing planted like a wall. A big square face under a bucket helm pushed back on his head, small steely grey eyes with a strong catchlight, very thick grey eyebrows pulled into a scowl that is more funny than scary, a big round nose with a little blush, a smug toothy grin, ruddy fair skin, a short square grey beard. A bucket helm with two tall curved silver crests like stag horns and a silver crown ring. Black iron plate armour with silver rivets and a black eagle emblem, a long white cape with a black border, a black belt with a big silver buckle, iron boots. Props: one gauntlet is a huge living iron golem fist with a glowing blue gem on the back; the crested bucket helm.
```

**14. Queen Xochitl Sunfeather**

```
Queen Xochitl Sunfeather, a lively, sunny queen of a city of lakes, flowers and stepped temples, and a rival ruler whose colour is vermilion with jade green. A small, energetic woman, a huge fan-shaped crown of long green, red and gold feathers rising behind her head as her one exaggerated trait, quick slender hands, standing mid-dance step. A round face, large bright dark eyes with a strong catchlight, thick dark eyebrows, a small nose, a wide sunny smile, warm brown skin, glossy black hair in two thick coils at the sides with red ribbon. A gold-and-jade headband at the base of the feather crown with a round sun disc at the front. A vermilion tunic dress with a stepped zigzag border in jade and gold, a short jade-green feather cape on the shoulders, a gold belt, sandals with leather straps up the calves. Large jade ear spools, a jade bead necklace. Props: a small friendly feathered serpent with green feathers and a red crest looping in the air around her; the feather crown.
```

**15. Mansa Sundi of the Singing River**

```
Mansa Sundi of the Singing River, a joyful, wise storyteller king whose river kingdom of libraries and golden fields keeps its history in songs, and a rival ruler whose colour is rich gold with deep green. A big, tall man, an enormous golden lion-mane collar that fans out around his shoulders like sun rays as his one exaggerated trait, big gentle hands, standing grandly with his chest out. A broad cheerful face, warm dark eyes with a strong catchlight, thick black eyebrows, a broad nose, a big joyful grin, deep brown skin, close-cropped black hair and a short neat black beard. A small gold crown band set with green gems. A long flowing robe in gold and deep green with a bold mudcloth-style geometric pattern, a wide green sash, soft leather sandals. Props: a tall kora harp-lute with a round gourd body and glowing golden strings that play by themselves; the lion-mane collar.
```

**16. Tsaritsa Vasilisa Frostfire (villain)**

```
Tsaritsa Vasilisa the Wise, a wise, kind winter queen of snowy birch forests and painted wooden palaces, who keeps the firebird and its warmth through the long winter, and a rival ruler whose colour is frost white with ice blue. A tall, graceful woman, a huge halo-shaped headdress jewelled with pearls and blue gems as her one exaggerated trait, long elegant hands, standing tall and graceful. A heart-shaped face, large pale-blue eyes with long lashes and a strong catchlight, thin arched silver-blond eyebrows, a small nose, a wise, warm, gentle smile with pale pink lips, pale skin with rosy cheeks, a very long silver-blond braid over her shoulder. The tall halo-shaped headdress, white with pearl strings and ice-blue gems. A long white brocade gown with ice-blue folk-pattern embroidery of snowflakes and flowers, a short white fur cape, long hanging sleeves, small white boots. Props: a small firebird of warm golden-red flame perched on her raised hand; the halo headdress.
```

**17. Sapa Amaru Condorcrown**

```
Sapa Amaru Condorcrown, a steady, warm-hearted king of high mountain cities and terraced fields, and a rival ruler whose colour is terracotta red with gold. A sturdy, broad-chested man, huge round gold ear disks and a wide gold sun crown as his one exaggerated trait, strong hands, standing firmly with his feet apart. A broad calm face, warm dark eyes with a strong catchlight, straight black eyebrows, a strong nose, a calm warm smile, warm copper-brown skin, black hair cut straight at the shoulders with a fringe. A woven multicoloured headband with a wide gold sun disc crown at the front and a few tall feathers. A knee-length terracotta-red tunic covered in small colourful square patterns in a checkered band, a short woven cape in red and gold, a gold sun pectoral on the chest, sandals. Props: a tall gold-topped staff with a great black-and-white condor perched on top; the gold sun crown.
```

**18. Raja Rajan of the Monsoon**

```
Raja Rajan of the Monsoon, a charming, generous young rain-calling king of lotus lakes and green river terraces, and a rival ruler whose colour is saffron with peacock blue. A slim, elegant young man, a tall gold crown shaped like open lotus petals as his one exaggerated trait, graceful hands, standing tall and cheerful. A handsome oval face, large warm dark eyes with a strong catchlight, thick black eyebrows, a straight nose, a charming grin, clean-shaven, warm brown skin, short wavy black hair under the crown. The lotus crown is gold with a large peacock-blue gem at the front. A long saffron coat with gold embroidery and a row of small gold buttons, a peacock-blue sash, slim white trousers and soft brown boots. Props: a small friendly grey-blue rain cloud that floats above his raised hand with soft rain falling from it; the lotus crown.
```

**19. Jarl Ragnvald Ironbeard**

```
Jarl Ragnvald Ironbeard, a huge, jolly sea-king who sails dragon-headed longships through icy fjords, and a rival ruler whose colour is bronze with ice blue. A huge, barrel-chested man, an enormous braided red beard so long it is tucked into his belt as his one exaggerated trait, very big hands, short thick legs, standing with his feet wide as if on a rolling deck. A broad ruddy face, small twinkling blue eyes with a strong catchlight, bushy red eyebrows, a big round nose with a little blush, a huge hearty grin, fair ruddy skin, long red hair with a few thin braids. No helmet: a bronze crown shaped like a longship's dragon prow curling up over his brow, with small ice-blue runes on its band. A thick brown bear-fur cloak over his shoulders, a bronze scale shirt over a long ice-blue wool tunic with a bronze knotwork border, a wide leather belt with a big round bronze buckle, brown trousers wrapped with leather bindings, fur boots. Bronze arm rings. Props: a big ship's oar whose blade is carved like a dragon's head; two friendly black ravens perched on his shoulders; the dragon-prow crown.
```

**20. King Fergus of the High Glens**

```
King Fergus of the High Glens, a fearless, big-hearted highland warrior-king of misty mountains, lochs and thistle moors, and a rival ruler whose colour is tartan green and blue with silver. A tall, rugged, broad-shouldered man, an enormous two-handed claymore taller than he is as his one exaggerated trait, big strong hands, standing with his feet planted on a rock. A strong rugged face, fierce dark brown eyes with a strong catchlight, thick auburn eyebrows, a straight nose, a bold rallying grin, fair weathered skin, long wild auburn hair past his shoulders with two thin braids at the temples, a short auburn beard. A simple iron circlet with a silver thistle at the front. A great kilt of green-and-blue tartan belted at the waist with its end thrown over one shoulder and pinned with a big round silver brooch, a loose cream linen shirt with rolled sleeves, a leather sporran with silver tassels, thick wool hose and laced leather brogues, silver thistle-knot bands on his forearms. A small round wooden shield with silver studs on his back. Props: the huge claymore with a silver basket of knotwork at the hilt; a friendly ghostly white stag spirit at his side, glowing softly; the thistle circlet.
```

**21. Queen Margaux of the Glass Garden**

```
Queen Margaux of the Glass Garden, a glamorous, playful enchantress queen of a palace of mirrors and a garden of glass roses, and a rival ruler whose colour is pastel mint with white and gold. A slim, elegant young woman, a towering curled rose-gold hairdo woven with living pink roses as her one exaggerated trait, dainty gloved hands, standing with her wide skirt spread. A heart-shaped face, large bright eyes with a strong catchlight, thin arched eyebrows, a tiny nose, a bright playful smile, fair skin with rosy cheeks. A small gold crown with pearls set into the front of the hairdo. A pastel-mint silk gown with an enormously wide skirt, white ruffles at the elbows and neckline, gold roses embroidered on the skirt, small gold slippers. Props: an enchanted gold hand mirror whose glass glows softly; a few tiny glass butterflies fluttering from her open hand; the rose hairdo.
```

**22. King Rodrigo the Navigator**

```
King Rodrigo the Navigator, a bold, romantic sailor-king of a sunlit coast of castles and orange groves, and a rival ruler whose colour is wine red with brass. A lean, elegant man, an enormous wide-brimmed wine-red hat with a long sweeping white plume as his one exaggerated trait, long expressive hands, standing with one foot forward as if on a ship's bow. A narrow handsome face, warm brown eyes with a strong catchlight, thick arched black eyebrows, a straight nose, a bold romantic smile under a curled black moustache and a small pointed beard, warm olive skin, wavy black hair to his collar. A slim gold crown band with red gems around the hat. A wine-red velvet doublet with slashed sleeves showing gold silk, a big white ruff collar, a short black cape with a gold anchor clasp, a brass-buckled belt with a sea map tucked in, dark breeches and tall black boots. A brass compass on a chain. Props: a brass astrolabe in his hand that projects a small glowing star map into the air above it; the plumed hat.
```

**23. Captain-Queen Isolde Saltgale**

```
Captain-Queen Isolde Saltgale, a bold, laughing storm-captain queen whose lantern-lit fleet sails through sea fog and storms, and a rival ruler whose colour is sea green with coral. A lean, energetic young woman, an enormous sea-green captain's coat with huge turned-back gold cuffs and big brass buttons as her one exaggerated trait, quick capable hands, standing with one boot forward as if on a rolling deck. A heart-shaped face, large bright grey-green eyes with a strong catchlight, straight auburn eyebrows, a small nose with a few freckles, a bold confident grin, fair skin with freckles and rosy cheeks, long wavy auburn hair blown back by the wind with a few coral beads in it. A small coral-red tricorn hat with a gold crown band around it. A cream linen shirt with a loose collar, a coral-red sash at the waist, a wide leather belt with a big brass buckle, dark breeches, tall brown boots with folded tops. Props: a small friendly coral-pink kraken with big round eyes curled on her shoulder, one tentacle waving; a brass spyglass in her hand; the crowned tricorn.
```

**24. Queen Kallista of the Hundred Isles**

```
Queen Kallista of the Hundred Isles, a clever, curious inventor queen of white island cities, olive groves and bronze workshops, and a rival ruler whose colour is Aegean sky blue with bronze. A tall, graceful young woman, an enormous golden laurel crown with long golden leaves fanning around her head as her one exaggerated trait, deft inventor's hands, standing straight and calm. An oval face, large warm hazel eyes with a strong catchlight, straight light-brown eyebrows, a straight nose, a clever, curious smile, fair skin with a little blush, long golden-brown hair in soft waves with one thin braid around her head. A long sky-blue gown draped and pinned at both shoulders with round bronze brooches, a wide bronze belt with a key pattern, a short white cape, bronze sandals laced up the ankle, a bronze arm band. Props: a small friendly winged horse made of polished bronze with gears showing at its joints, flying beside her; a rolled scroll of plans in her hand; the laurel crown.
```

**25. Captain-King Corvin Blackwake**

```
Captain-King Corvin Blackwake, a big-hearted, swaggering pirate king whose ships find their way past drowned reefs by the glow of friendly ghost-lights, and a rival ruler whose colour is weathered brown leather and faded red with tarnished gold. A broad, strong man, an enormous iron ship's anchor carried over one shoulder like a staff as his one exaggerated trait, big rough hands, standing with his feet apart and his chest out. A square, friendly face, dark brown eyes with a strong catchlight, thick black eyebrows, a broad nose, a big hearty grin, fair weathered skin with a little sunburn on the nose, a short black beard and long black hair tied back in a low ponytail. A weathered brown leather bicorne hat worn side to side with a tarnished-gold crown band and a small dark feather. A long, weathered dark-brown coat with tarnished-gold buttons and faded red cuffs, a cream shirt with a loose open collar, a faded red sash wound around the waist, a wide brown leather belt with a big tarnished-gold buckle, dark breeches and tall worn brown leather boots. A gold ring in one ear. Props: the huge iron anchor over his shoulder; a brass lantern in his other hand holding a small, round, friendly pale-green ghost-light with tiny dot eyes; the crowned leather bicorne.
```

**26. King Theron of the Marble City**

```
King Theron of the Marble City, a brave, proud and good-humoured griffin-rider king of a white marble city on the sea, and a rival ruler whose colour is olive green with bronze. A tall, athletic man, an enormous crested bronze helmet worn pushed back on top of his head like a crown, with a tall curved red horsehair crest, as his one exaggerated trait, strong hands, standing straight and proud. A strong, friendly face, warm brown eyes with a strong catchlight, thick dark-brown eyebrows, a straight nose, a proud confident smile, fair, pale skin with rosy cheeks, short curly dark-brown hair and a short curly dark-brown beard. A thin gold laurel band around the rim of the pushed-back helmet. A short olive-green tunic belted at the waist with a bronze belt, a bronze chest plate with a simple sun pattern, a short olive-green cape pinned at one shoulder with a round bronze brooch, bronze shin guards and leather sandals laced up the calf. Props: a round bronze shield with a winged griffin emblem; a small friendly griffin cub with a golden eagle head and a lion body perched on his shoulder; the crested helmet.
```


