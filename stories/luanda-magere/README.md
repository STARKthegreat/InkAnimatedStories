# He Couldn't Be Killed Until He Got Married

A 68-second vertical short of the Luo legend of **Luanda Magere**: the warrior whose flesh was stone. Spears bounce off him and the Nandi lose battle after battle, until their elders send him a bride. He marries her against his own elders' warning, falls sick, and whispers his secret: treat my shadow, not my body. She cuts his shadow, it bleeds, and she runs home and tells. At the next battle a Nandi spear finds his shadow on the grass, and the stone warrior falls and becomes stone: a rock that, they say, still lies by the river.

- **v8 (current), new faces:** [`video/luanda-magere_v8_faces_share.mp4`](video/luanda-magere_v8_faces_share.mp4), 67.9 s, 38 shots, v7 with every face redrawn and new expressions; same narration, sound, captions and cuts. Code and notes in [`inked/`](inked)
- **v7, inked look:** [`video/luanda-magere_v7_inked_share.mp4`](video/luanda-magere_v7_inked_share.mp4), 67.9 s, 38 shots, every shot redrawn from posed 3D bodies with ink outlines and stronger faces; same narration, sound, captions and cuts as v6. Code and notes in [`inked/`](inked)
- **v6:** [`video/luanda-magere_v6_share.mp4`](video/luanda-magere_v6_share.mp4), 67.9 s, 38 shots, true side-view figures and redrawn movement; same narration, sound and cuts as v5
- **v5:** [`video/luanda-magere_v5_share.mp4`](video/luanda-magere_v5_share.mp4), 67.9 s, 38 shots, full-figure acting, repainted sets, corrected facts
- **v4:** [`video/luanda-magere_v4_share.mp4`](video/luanda-magere_v4_share.mp4), 67.8 s, 34 shots. Says the stone is "at Sondu", which is wrong (see [Fact check](#fact-check)); so do v1-v3
- **v3:** [`video/luanda-magere_v3_share.mp4`](video/luanda-magere_v3_share.mp4), 31.2 s
- **v2:** [`video/luanda-magere_v2_share.mp4`](video/luanda-magere_v2_share.mp4), 31.2 s
- **v1:** [`video/luanda-magere_share.mp4`](video/luanda-magere_share.mp4), 34.8 s
- **Script and fact check, shot list, design sheet, contact sheet:** [`docs/`](docs)

1080x1920, 30 fps, H.264, AAC audio. The share copies are CRF 23 encodes. The CRF 17 master is over GitHub's 100 MB file limit, so it is not committed; `./build.sh` rebuilds it from source.

Everything on screen is drawn in code: Python writes SVG ink polygons, `rsvg-convert` rasterises them, Pillow and numpy composite the multiplane camera and the cel finish, ffmpeg encodes. No image or video generators, no stock art, no photos. The characters are original designs; no real person is drawn.

![Contact sheet: one finished, captioned still per shot](docs/contact_sheet.jpg)

## What changed in v6

The feedback on v5 was that the movement "doesn't look good": faces looked at the camera while bodies ran sideways, and the figures moved like jointed puppets. Sound, narration, costume and sources were approved and are untouched.

| v5 problem | v6 fix |
|---|---|
| Heads turned about 30 degrees, so a running body had a front-facing face | True profile heads for all four characters (`src/side.py`), with the same expressions, a jaw that opens, and a look back over the shoulder |
| The chest faced the camera above side-on legs, arms akimbo | A side-view body: a spine that bends, a chest and back with their own outline, one arm in front of the body and one behind. 22 of the 38 shots use it, wherever someone moves or faces somebody |
| Limbs were even capsules with a seam at each joint | Limbs have a different front and back edge (thigh, kneecap, calf, biceps, forearm), no ink across the joints, and heavier line on the shadow side. The front-facing shots use them too |
| Walk and run were two sine waves | Cycles built from key poses: contact, down, passing, push-off, and a moment in the air for the run. Arms counter-swing. Ground speed comes from the planted foot in the walks, so feet grip |
| Poses blended at an even speed | Actions wind up, overshoot and settle. The warrior skids to a stop with his weight thrown back, then turns; spearmen cock back and throw; Luanda arches, staggers and drops |
| Cloth, plumes and mane were stiff | Hems, the shuka knot, plumes, mane, goatee and earrings trail behind the motion, and the ink line breathes slightly between drawings |

## Earlier versions

<details><summary>v5 (67.9 s)</summary>

v4 shipped with a list of known gaps. v5 was asked for as "fix the gaps":

| v4 gap | v5 fix |
|---|---|
| Cel-shaded characters were only busts; full figures were silhouettes | A full-body rig (`src/body.py`) with jointed arms and legs, hands, feet and costume for all four characters. 25 of the 38 shots now stage full or three-quarter figures: Luanda walks into the spears and drops to his knees, the elder sings with a fly-whisk, the bride walks, cooks, cuts and runs, the Nandi charge, flee, turn and throw |
| Backgrounds were flat shapes with painterly lighting | Every set layer is repainted in brush strokes, large to small, following the picture underneath (`src/paint.py`), over cloud-noise skies. It is still code, not a painter's hand |
| Cattle were simple shapes with walking legs | Redrawn as shoulder-humped, lyre-horned cattle with dewlap, muzzle, jointed legs, hooves and five coats; separate walk, graze and gallop (`src/cattle.py`) |
| Reused shots were time-stretched, the bride's entrance to 0.68x | Nothing is stretched. Actions inside a shot are anchored to words, and figures are posed on twos (15 drawings a second) under a 30 fps camera |
| The mix was measured only as a whole | Measuring each clip found a real fault: raw effects differed by about 40 dB, so several cues in v1-v4 could barely be heard. Clips are now normalised first, and every cue is measured in the result: [`docs/mix_report.md`](docs/mix_report.md) |
| Facts came from general knowledge | Checked against published tellings. This found an error narrated in v1-v4: the stone is by the **Nyando**, not at Sondu. The words are cut from the narration |

Also fixed: the battlefield, with enemy warriors in it, stood behind the bride's arrival and the wedding. Those scenes now have their own Luo homestead.
</details>

<details><summary>v4 (67.8 s)</summary>

| v3 problem | v4 fix |
|---|---|
| At 31 s the story was a summary: we were told Luanda was invincible, never shown | The narrative is expanded to 68 s (228 words). New beats: the cattle-raiding feud, Luanda walking alone into the Nandi spears, his people singing and his enemies whispering, the Nandi elders plotting, the bride cooking and watching, the fever, "Now she knows", and the Nandi aiming at the ground instead of at him. Every v3 line is kept |
| Bodies were bust-only; nobody had a full figure | Full figures: Luanda walking backlit into the Nandi line (shield, spear, plume crown), the raiders chasing a stampeding herd, the Nandi council around a night fire |
| No sense of the world the feud is about | Long-horned cattle (new prop) grazing on the plains, then stampeding in a raid; dropped Nandi shields and broken spears after a lost battle |
| The bride had no inner life between "beautiful bride" and the knife | Three new bride beats: cooking and singing by the pot, an extreme close-up as her eyes slide sideways ("And she watches"), and a push-in as she looks straight at us ("Now she knows") |
| The sickness was one sideways shot | A fever close-up: glowing cracks pulse across his stone skin, sweat, a heartbeat on the soundtrack |
| The final strike came out of nowhere | Set up first: Luanda looks around confused as spears fly past him, then four spear points close in on his shadow before one strikes |
| The blood in the top-down strike read as a red cape | An irregular splatter with thrown droplets |
| Cattle horns and the cooking pot read badly at first draft | Horns redrawn with an ink outline and tapered points; the pot sits on hearth stones |
</details>

<details><summary>v3 (31.2 s)</summary>

| v2 problem | v3 fix |
|---|---|
| Battlefield sun on the right, faces lit from the left | Sun moved left so the key light matches; every character gets a rim light matched to its set (warm sun, firelight, cool moon, dawn) |
| Static backgrounds | Ambient life in every frame: birds, drifting dust, slow cloud drift, wind-swayed foreground grass, hearth smoke and embers, twinkling stars, fireflies |
| Four near-identical Luanda framings | A true low angle on his name; a Dutch angle on the fall; the two-shot pushes in as their heads turn toward each other |
| Opened on a blink with no action | A spear ricochets off him on frame 1 |
| Night run was a tiny figure | She starts large in the foreground; the caption moves into the sky for that shot |
| The ending did not pay off the shadow motif | His shadow fades in across the Sondu rock |
</details>

<details><summary>v2 (31.2 s)</summary>

| v1 problem | v2 fix |
|---|---|
| 34.8 s, over the 30 s target | Cut the redundant "Arrows snap against his chest" line and insert; voice at 1.15x |
| Flat graphic backgrounds | A painterly pass on every set layer: sky gradients, crisp sun and moon, aerial haze, light bloom, darkening toward camera, brush-stroke texture |
| Stiff hands | Dedicated drawings: pointing hand, a fist around the spear shaft, a knife grip |
| The blood beat was small and late | The cut moved to frame centre; slow seep, then a gush with drips on "bleeds" |
</details>

<details><summary>v1 (34.8 s) and the critique pass before it</summary>

Before v1 was rendered, a critique of the contact sheet added arms to every bust, a three-quarter head turn, collarbones, softer highlights, hair-strand ticks, background variety with stronger depth of field, a blanket over the sick scene and a head-and-shoulders extreme close-up.
</details>

## The script

226 words, spoken by an East African narrator and tightened to 66.3 s.

> Spears bounce off his body.
>
> This is Luanda Magere, the Luo warrior whose flesh is stone.
>
> On the plains by Lake Victoria, the Luo and the Nandi raid each other's cattle. And every raid ends the same way. Luanda walks into the Nandi spears alone, and walks out without a scratch. His people sing his name. His enemies whisper it.
>
> The Nandi lose battle after battle. So their elders change tactics. If they cannot beat him, they will send him a gift: a beautiful bride.
>
> The Luo elders warn him: never trust a gift from your enemy. He marries her anyway.
>
> She cooks for him. She sings for him. And she watches.
>
> Then one season, he falls sick. Fever burns through the stone. He calls her close and whispers his secret: "My body cannot be cut. Treat my shadow, not my body."
>
> She takes a knife to his shadow on the wall. And the shadow bleeds. Now she knows.
>
> That night, she runs home to the Nandi, and tells.
>
> At the next battle, the Nandi do not aim at Luanda. They aim at the ground beside him. A spear finds his shadow on the grass.
>
> The stone warrior falls, and becomes stone. They say he still lies by the river: a rock in the shape of a man.
>
> **Beaten not by spears, but by a secret.**

It opens on the most impossible image (spears bouncing off a man) in present tense, and the closing line answers it: what spears could not do, a secret did.

### Fact check

This is a **legend**, not documented history, and tellings differ.

**Correction.** Versions 1 to 4 say the stone lies "at Sondu". That was my error. Every source found that names a place puts it by the **Nyando River** in Kisumu County, around Awasi, Chemelil and Muhoroni; none mentions Sondu. v5 cuts the words.

| In the film | Support |
|---|---|
| His flesh was stone and weapons bounced off | In all the tellings found |
| The Nandi, unable to beat him, send a wife; Luo elders warn him | Found in tellings |
| He falls sick and tells her to treat his shadow, not his body | Found in tellings |
| The shadow bleeds; she slips away at night and tells | Found in tellings (the bleeding in Google Arts & Culture's) |
| A spear in his shadow kills him and he becomes stone | In all the tellings found |
| A later warrior sharpens his spear on the stone (shot 37) | Tellings say warriors sharpened blades on it |
| "Never trust a gift from your enemy"; she cooks and sings; the bride at the stone (shot 38) | **Dramatised** |
| "The Nandi do not aim at Luanda. They aim at the ground beside him" | **Dramatised.** Tellings have the Nandi fleeing again when one warrior remembers the secret. Shots 30 and 31 show that version |

- **Clan and date.** Sources place him in the Sidho clan of Kano. No date is confirmed. The film says only "the Luo warrior".
- **Dress.** Ostrich plumes, the fly-whisk and hide shields painted with white lines are recorded for the Luo. The Nandi mane headdress is a **design choice** I could not verify.
- **Respect for both peoples.** The bride is loyal to her own people, not a cartoon villain.

Sources: [Wikipedia](https://en.wikipedia.org/wiki/Luanda_Magere), [Google Arts & Culture](https://artsandculture.google.com/story/3wVxPc0dTAt5IQ), [Nation](https://nation.africa/kenya/counties/kisumu/fabled-luo-warrior-luanda-magere-still-revered-by-many-171452), [People Daily](https://peopledaily.digital/lifestyle/legend-who-lives-beyond-the-grave), [Paukwa](https://www.paukwa.or.ke/?p=11154), [Kenya Geographic](https://www.kenyageographic.com/luanda-magere-stone-legend/), [Pitt Rivers Museum, Luo Visual History](https://luo.prm.ox.ac.uk/). These were read as **search summaries**; the pages themselves could not be opened from this environment, so check them before publishing.

## Look

The channel's hand-inked cel style: variable-width dip-pen ink that tapers and swells, flat fills with hard-edged cel shadows that follow the form of the face, short ticks, stipple and dash rows for texture, and an old-cartoon finish.

### Locked palette

| Role | Colour | Hex |
|---|---|---|
| Cool blue (night, hills, cloth shadow) | Cobalt | `#2c4a9a` |
| Skin, shared by the whole cast | Burnt orange-red | `#a9532f` |
| Skin shadow | | `#5f2630` |
| Skin highlight | | `#dc8a5c` |
| Pale neutral (ivory, feathers, sky glow) | Cream | `#f1e4c8` |
| Accent (grass, sun, firelight) | Gold | `#e2a93b` |
| Accent (blood, hide, shield paint) | Crimson | `#b52a22` |
| Ink / fine ink | Sepia-black / crimson-brown | `#170b08` / `#4d140a` |

There is no green in the film: the acacias are cobalt silhouettes with a gold rim.

### Cast

| Character | Build | Recognised by |
|---|---|---|
| **Luanda Magere** (lead) | Huge V-torso, square stone jaw | Ostrich-plume crown, crimson cowrie headband, scar through his right brow, short boxed beard, cream fleece mantle, crimson sash; stone-crack stipple on his skin |
| **The bride** (Nandi) | Tall, long neck | Stacked bead collars, stretched lobes with crimson and cobalt hoops, gold bead band in close-cropped hair, long hide dress with a beaded hem |
| **Luo elder** | Short, heavy, stooped | Cowhide cap, white goatee, deep folds, cobalt blanket, fly-whisk, a pointing finger |
| **Nandi warrior** | Lean, wiry | Gold lion-mane ring, red cheek bars, crimson shuka knotted at the shoulder, long-bladed spear |

Full figures come from two rigs that share limbs, hands and feet. `src/side.py` draws them in profile and supplies the walk, run and pose-to-pose acting; `src/body.py` draws them facing us. In both, hands and feet can be placed as targets and two-bone inverse kinematics finds the elbows and knees.

![Movement sheet: run cycle, walks, and profile heads](docs/movement_sheet.png)

Each head is built from a face kit (`src/face.py`): almond eyes with lids, irises, catchlights and bags; brows with hair ticks; a broad nose with a shadow plane; cel-shaded full lips that open onto teeth; eye-socket and form shadows; a three-quarter turn that reshapes the jaw. Fifteen expressions are defined (fierce, roar, smug, warm, shock, pain, weak, whisper, sly, fear, resolve, sad, warn, neutral, blink).

![Design sheet: palette, cast, expressions and sets](docs/design_sheet.png)

### Sets

Each set is drawn larger than the frame in depth layers (sky, far, mid, foreground) so the camera can move with parallax and never show an edge. Each layer is first blocked in as shapes and then repainted in strokes, from broad to fine. Backgrounds carry no black ink lines, so the inked characters stand out.

| Set | Layers | Life |
|---|---|---|
| Kano plain, golden hour | cloud sky with sun, the Nandi escarpment and a strip of lake, acacias and termite mounds, foreground grass | birds, drifting dust, cloud drift, wind in the grass |
| Luo homestead | the same sky, round thatched huts, granary, euphorbia fence | birds, dust, villagers |
| The plain at night | moonlit clouds, escarpment, pale grass | twinkling stars, fireflies |
| Hut at night | mud wall in firelight, painted shield, spears, pots, moonlit doorway | hearth smoke and embers; animated fire |
| The Nyando at dawn | dawn sky, treeline, river with the half-sunk stone: a faint sleeping face and sharpening grooves | ripples, mist, swaying reeds, birds |
| Top-down grass | gold grass with strokes and tufts | (for the shadow and spear inserts) |

### Props

Leaf-bladed spears with crimson bindings, Luo and Nandi hide shields, a fly-whisk, a knife, sparks, dust, blood with drips and splatter, long cast shadows, shoulder-humped cattle (`src/cattle.py`), a cooking pot on hearth stones, a fire, and close-up fists (`src/props.py`).

## Shots

38 shots, 67.9 s, a cut about every 1.8 s. The table is generated from `src/shots.py`, so the timings match the code. The cuts are the same as v5; 22 shots are re-acted with the side-view figures.

| # | Time (s) | Framing | Words | On screen | Camera |
|---|---|---|---|---|---|
| 1 | 0.00-2.04 | MCU | Spears bounce off his body. | Luanda, chest up, at sundown: three spears glance off him; sparks | push-in, impact shakes |
| 2 | 2.04-3.97 | FULL, LOW | This is Luanda Magere, | Luanda head to foot with okumba shield and spear: chin lifts, weight planted | tilt up from his feet |
| 3 | 3.97-6.35 | INSERT | the Luo warrior whose flesh is stone. | his fist: fist clenches; stone cracks run down the arm | slow push |
| 4 | 6.35-8.10 | WIDE | On the plains by Lake Victoria, | zebu cattle grazing, a herder, the Nandi escarpment behind: cattle graze and amble | slow pan |
| 5 | 8.10-10.50 | WIDE, TRACKING | the Luo and the Nandi raid each other's cattle. | a stampede with Nandi raiders running behind it: cattle gallop, raiders sprint | pan with the herd, shake |
| 6 | 10.50-12.71 | FULL, TRACKING | And every raid ends the same way. | Nandi raiders fleeing; Luanda small and unmoved behind: sprint, looking back; a shield is dropped | track with them |
| 7 | 12.71-15.21 | FULL, TRACKING | Luanda walks into the Nandi spears alone, | Luanda walks into a line of spearmen: walks on as three thrown spears burst off his chest | low track |
| 8 | 15.21-16.97 | MCU | and walks out without a scratch. | Luanda brushes the dust off his shoulder: two flicks of the hand, then looks at us | push-in |
| 9 | 16.97-18.30 | FULL, GROUP | His people sing his name. | Luo elder with a fly-whisk, villagers dancing: jumping, clapping, singing | bounce with the beat |
| 10 | 18.30-19.69 | TWO-SHOT | His enemies whisper it. | one Nandi warrior whispers to another: hand cupped to an ear; eyes dart | slow push |
| 11 | 19.69-21.83 | TOP-DOWN INSERT | The Nandi lose battle after battle. | dropped Nandi shields and broken spears: shadows of running men cross the grass | drift and roll |
| 12 | 21.83-23.57 | FULL, GROUP | So their elders change tactics. | Nandi elders in council round a fire: one raises a finger: an idea | push-in |
| 13 | 23.57-25.87 | FULL, TRACKING | If they cannot beat him, they will send him a gift: | the bride walks into the Luo homestead with an escort: walks; villagers stare | track with her |
| 14 | 25.87-26.98 | CU | a beautiful bride. | the bride: turns to us and smiles | push-in |
| 15 | 26.98-28.49 | TWO-SHOT | The Luo elders warn him: | the short elder scolds the giant: wags a finger up at him; Luanda looks back at him, then turns away | slow push |
| 16 | 28.49-30.13 | CU | never trust a gift from your enemy. | the elder pleads: open hands close into fists | push-in |
| 17 | 30.13-31.36 | FULL TWO-SHOT | He marries her anyway. | Luanda and the bride, crowd behind: they raise their joined hands; petals fall | push-in |
| 18 | 31.36-33.32 | MS | She cooks for him. She sings for him. | the bride at the cooking pot: stirs the pot, then sings | slow push |
| 19 | 33.32-34.31 | ECU | And she watches. | her eyes: eyes slide sideways | punch-in |
| 20 | 34.31-36.48 | FULL | Then one season, he falls sick. | Luanda staggers: hand to his chest, knees buckle, he drops | sway, shake on impact |
| 21 | 36.48-38.18 | ECU | Fever burns through the stone. | Luanda in fever: glowing cracks pulse across his skin | tremor |
| 22 | 38.18-40.47 | MS TWO-SHOT | He calls her close and whispers his secret: | he lies under a blanket; she kneels and leans in: her hand on his chest, she bends to listen | push-in |
| 23 | 40.47-41.86 | ECU | "My body cannot be cut. | his face: lips move, eyes on her | creep-in |
| 24 | 41.86-43.67 | CU (reaction) | Treat my shadow, not my body." | the bride; his shadow on the wall: eyes flick to the shadow | drift |
| 25 | 43.67-47.12 | FULL > INSERT | She takes a knife to his shadow on the wall. And the shadow bleeds. | she cuts his shadow on the wall while he kneels: the blade crosses the shadow; it seeps, then pours | punch-in on 'bleeds' |
| 26 | 47.12-48.18 | CU | Now she knows. | the bride: looks straight at us | push-in |
| 27 | 48.18-50.18 | FULL, TRACKING | That night, she runs home to the Nandi, | the bride runs across the moonlit plain: looks back once, then runs on | track with her |
| 28 | 50.18-50.95 | TWO-SHOT | and tells. | she whispers to a Nandi warrior: his eyes widen, then he smiles | push-in |
| 29 | 50.95-51.88 | FULL, TRACKING | At the next battle, | the Nandi charge: three men sprint with raised spears | shake |
| 30 | 51.88-53.70 | FULL | the Nandi do not aim at Luanda. | they flee again; one man stops and turns: skids, looks at Luanda, then down at his shadow | slow push |
| 31 | 53.70-55.30 | MCU | They aim at the ground beside him. | the warrior winds up to throw: spear arm draws back, eyes on the ground | push-in |
| 32 | 55.30-57.55 | TOP-DOWN INSERT | A spear finds his shadow on the grass. | the spear strikes the shadow: crimson splash, dust | snap zoom, shake |
| 33 | 57.55-59.18 | FULL | The stone warrior falls, | Luanda is hit through his shadow: clutches his chest, drops to his knees | shake, tilt |
| 34 | 59.18-60.30 | CU | and becomes stone. | his face: skin greys and cracks | hold |
| 35 | 60.30-62.14 | WIDE | They say he still lies by the river: | the stone by the river at dawn: ripples, mist, reeds | crane down |
| 36 | 62.14-63.79 | DETAIL | a rock in the shape of a man. | the stone: a sleeping face half seen: light glints along it | push-in |
| 37 | 63.79-65.29 | MS | Beaten not by spears, | a later warrior sharpens his spear on the stone: strokes the blade; sparks | slow push |
| 38 | 65.29-67.92 | FULL | but by a secret. | the bride, her hand on the stone: bows her head | pull back, fade |

The full table, with expression, action and transition for every shot, is in [`docs/shot_list.md`](docs/shot_list.md).

## How it is made

- **Ink.** One function turns a point list into a filled, variable-width polygon: Catmull-Rom smoothing, pressure swell, tapered ends and seeded wobble. Every line is drawn with it; SVG stroke is only used for a few bead rings.
- **Seeded drawing.** Every part reseeds its random generator, so it redraws identically each frame and only what changes moves.
- **Characters.** Each character is drawn in full at the shot's size from its pose (expression, head turn, light side, stone amount) and cached per distinct pose, then placed with its own rotation, scale, breathing and spring overshoot.
- **Multiplane camera.** Each set layer moves and zooms by its depth; the camera is clamped so no edge of a set is ever shown. Backgrounds can be offset per shot (`bgx`, `bgy`) for variety and true low angles. Close-ups blur the set for depth of field.
- **Lighting.** Faces carry form-following cel shadows; a rim light matched to each set (sun, fire, moon, dawn) is added to every character's silhouette edge; the battlefield sun sits on the same side as the key light.
- **Time.** Every shot is anchored to the first word of its line, and actions inside it to their own words. Full figures are drawn on twos; the camera, effects and captions run at the full 30 fps.
- **Transitions.** 5-frame whip pans with motion blur at every change of location; a 6-frame dissolve into the river.
- **Finish pass.** Ink softened about 1 px, a pale-rim unsharp pass, slow mottling on fills, colour blurred more than brightness and shifted 1 px off-register, a warm tone with blacks lifted to sepia, a vignette and fine grain. Captions are burned on after the finish so text stays crisp.
- **Captions.** Fredoka Bold in yellow `#ffe21a` with a dark outline and drop shadow, 1 to 3 words, broken at punctuation, timed to each word, with a 3-frame pop-in. Placed in the lower middle, or lifted into the sky when the subject fills the lower frame.

## Audio

| Layer | Details |
|---|---|
| Voice | ElevenLabs `eleven_v4`, "Keith Muoki" (East African English, Kenyan lilt), with direction tags. The 80.9 s raw take has its pauses trimmed to 0.2 s and is sped up **1.12x** (pitch kept) to 66.3 s. v5 reuses the v4 take with two words cut. Word times come from ElevenLabs Scribe and are remapped through the edit (`src/tighten.py`, `src/align.py`). |
| Effects | 17 ElevenLabs sound effects: spear clangs, a stone crunch, whooshes, a knife slice, drips, a ground thud, a stone rumble, a heartbeat; beds of war drums, cattle lowing, a stampede, a village chant, a hut fire, a bubbling pot, running feet with crickets, and the river. One-shots are aligned so their attack lands on the action frame. |
| Mix | Each clip is normalised to the same loudness, so a cue's gain is its level against the voice. Beds duck about 5 dB and one-shots about 2 dB under speech. The mix measures **-15.8 LUFS** with a true peak of **-4.7 dBTP**; the voice sits a median 16.1 dB above everything else. Per-cue levels: [`docs/mix_report.md`](docs/mix_report.md). |

**Measured, not listened to.** Audio cannot be heard in this environment, so the mix is checked by numbers. An offline speech recogniser (pocketsphinx) followed the narration through the finished mix, and found nothing that looked like real words in the chant, hooves or cattle clips. That is weak evidence, not a listen. The project owner has since listened to v5 and approved the sound; v6 uses the same track, bit for bit.

**ElevenLabs credits used across all versions:** about 3,800 for voice (two takes for v1, two for v4) and about 290 for sound effects.

## Layout

```
src/        kit.py      ink polygons, fills, textures, hands, locked palette
            face.py     face kit: eyes, brows, nose, lips, ears, form shadows, arms, collarbones, hair ticks
            side.py     side-view figures: profile heads, walk and run cycles, pose-to-pose acting
            body.py     front-view figures, plus the limbs, hands and feet both rigs use
            cattle.py   cattle: walk, graze, gallop
            paint.py    brush-stroke repaint and cloud noise
            cast.py     Luanda, the bride, the Luo elder, the Nandi warrior (heads, busts, 15 expressions)
            props.py    spears, arrows, knife, sparks, dust, blood, shadows, pot, close-up hands
            sets.py     plain, homestead, night plain, hut, river, top-down grass; shields and fire
            shots.py    every shot function and the 38-shot list hung on word times
            engine.py   camera, compositor helpers, rim light, ambient life, finish pass, captions
            render.py   frame renderer, whips, dissolves, contact sheet
            tighten.py  trim pauses + speed the voice; align.py: remap word times through the edit
            mix.py      final audio mix and its per-cue report
            movement_sheet.py  the movement sheet in docs/
            design_sheet.py, closeup_test.py   review sheets
audio/      voiceover.wav, words.json, takeV4.mp3 (raw v4 take), sfx/, final_mix.wav;
            *_v3 and *_v4 files keep the earlier cuts' audio
docs/       script.txt (v5 script + flags), script_v3.txt, script_v4.txt, mix_report.md, shot_list.md, design_sheet.png, contact_sheet.jpg, stills/
fonts/      Fredoka Bold (SIL OFL), caption font
video/      v1-v8 share encodes
inked/      v8 (v7's look): posed bodies, ink lines, painted sets and all 38 shots (see its README)
build.sh    rebuild v6 from source
```

## Rebuild

Requires `python3` with numpy and Pillow, `rsvg-convert` (librsvg) and `ffmpeg`.

v8 (the inked look; also needs scipy, numba, scikit-image and opencv-python-headless):

```bash
cd inked
./render.sh /tmp/frames
python3 join.py /tmp/frames ../video/luanda-magere_v8_master.mp4 18
```

It uses the sound mix and word times in `audio/`, which `build.sh` makes.

v6:

```bash
./build.sh
```

It renders all frames on 4 processes, builds the mix and encodes `video/luanda-magere_master.mp4` (CRF 17) and the share copy. The v6 render took about 22 minutes on 4 cores. Set `CEL_CACHE=1` to reuse rasterised set layers from `src/cache/`.

To use another voice take: `python3 src/tighten.py <take.mp3> audio/voiceover.wav`, transcribe the raw take into `audio/words_raw.json`, run `python3 src/align.py`, then `./build.sh`. The shot list re-times itself from the new word times.

## Known limitations

- **Sources were read as search summaries**, not full pages.
- **The narration still follows the v4 wording.** A re-recorded second half could follow the recorded tellings more closely, but the ElevenLabs account is out of credits. v5 brings the pictures closer instead.
- **It is still a rig.** Every pose is computed, not drawn by an animator. Figures are either in profile or facing us: there is no three-quarter body and no back view, so a turn is a cut between two drawings.
- **The ground does not scroll in the running shots.** Grass tufts and dust rush past at running speed, but the painted plain behind them moves far less.
- **The sets are painted by an algorithm.** Close up, the strokes are more even than a painter's.
- The Nandi headdress, bead colours and some costume details are design choices, not a documented record.

## Credits

- Voice and sound effects: ElevenLabs (`eleven_v4`, "Keith Muoki"; `eleven_text_to_sound_v3`).
- Caption font: Fredoka by Milena Brandão, SIL Open Font License (see `fonts/`).
- Story: Luo oral tradition of western Kenya. See the fact check above and [`docs/script.txt`](docs/script.txt).
