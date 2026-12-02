# He Couldn't Be Killed Until He Got Married

A 68-second vertical short of the Luo legend of **Luanda Magere**: the warrior whose flesh was stone. Spears bounce off him and the Nandi lose battle after battle, until their elders send him a bride. He marries her against his own elders' warning, falls sick, and whispers his secret: treat my shadow, not my body. She cuts his shadow, it bleeds, and she runs home and tells. At the next battle a Nandi spear finds his shadow on the grass, and the stone warrior falls and becomes stone, a rock that still lies by the river at Sondu.

- **v4 (current):** [`video/luanda-magere_v4_share.mp4`](video/luanda-magere_v4_share.mp4), 67.8 s, expanded narrative, 34 shots
- **v3:** [`video/luanda-magere_v3_share.mp4`](video/luanda-magere_v3_share.mp4), 31.2 s
- **v2:** [`video/luanda-magere_v2_share.mp4`](video/luanda-magere_v2_share.mp4), 31.2 s
- **v1:** [`video/luanda-magere_share.mp4`](video/luanda-magere_share.mp4), 34.8 s
- **Script and fact check, shot list, design sheet, contact sheet:** [`docs/`](docs)

1080x1920, 30 fps, H.264, AAC audio. The share copies are CRF 23 encodes. The CRF 17 master is over GitHub's 100 MB file limit, so it is not committed; `./build.sh` rebuilds it from source.

Everything on screen is drawn in code: Python writes SVG ink polygons, `rsvg-convert` rasterises them, Pillow and numpy composite the multiplane camera and the cel finish, ffmpeg encodes. No image or video generators, no stock art, no photos. The characters are original designs; no real person is drawn.

![Contact sheet: one finished, captioned still per shot](docs/contact_sheet.jpg)

## What changed in v4

v4 was asked for as "critique v3 and improve it, and make the narrative longer". The critique of v3 and the fixes:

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

## Earlier versions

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

228 words, spoken by an East African narrator and tightened to 66.8 s.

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
> The stone warrior falls, and becomes stone. They say he still lies by the river at Sondu: a rock in the shape of a man.
>
> **Beaten not by spears, but by a secret.**

It opens on the most impossible image (spears bouncing off a man) in present tense, and the closing line answers it: what spears could not do, a secret did.

### Fact check

This is a **legend**, not documented history, and tellings differ. What the film commits to, and what it does not:

- **Luanda Magere** is a celebrated figure of Luo oral tradition in western Kenya, said to have been invulnerable because his body was like stone. Tellings usually place him in the 1600s-1700s; no date is confirmed.
- **His clan** varies by telling (Kano or Sakwa are both given). The film says only "the Luo warrior".
- **The Luo-Nandi rivalry** over cattle and grazing is the usual backdrop of the tale; "the plains by Lake Victoria" is a general setting, not a named battlefield.
- **The bride.** In most tellings the Nandi, unable to beat him, give him a Nandi woman as a wife, and she learns that his weakness is his shadow. How she learns it varies: in some he tells her, in some she discovers it; some say she cut his shadow and it bled. The film uses: he whispers it while sick, she tests it with a knife, it bleeds.
- **Dramatisations** (not quotations from a recorded telling): "never trust a gift from your enemy", "she cooks for him, she sings for him", "the Nandi do not aim at Luanda, they aim at the ground beside him".
- **The Sondu rock** is real: a rock near Sondu, by the Sondu-Miriu river, is known locally as Luanda Magere. Its link to the warrior is tradition, not record.
- **Respect for both peoples.** The rivalry is the heart of the story, so the Nandi characters are drawn with the same care as the Luo ones. The bride is loyal to her own people, not a cartoon villain.

The full flags are in [`docs/script.txt`](docs/script.txt). These points come from general knowledge of the legend; no source page was fetched and checked from this environment, so verify before publishing.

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
| **The bride** (Nandi) | Tall, long neck | Stacked bead collars, stretched lobes with crimson and cobalt hoops, gold bead band in close-cropped hair, beaded hide cape |
| **Luo elder** | Short, heavy, stooped | Cowhide cap, white goatee, deep folds, cobalt blanket, a pointing finger |
| **Nandi warrior** | Lean, wiry | Gold lion-mane ring, red cheek bars, crimson shuka knotted at the shoulder, long-bladed spear |

Each head is built from a face kit (`src/face.py`): almond eyes with lids, irises, catchlights and bags; brows with hair ticks; a broad nose with a shadow plane; cel-shaded full lips that open onto teeth; eye-socket and form shadows; a three-quarter turn that reshapes the jaw. Fifteen expressions are defined (fierce, roar, smug, warm, shock, pain, weak, whisper, sly, fear, resolve, sad, warn, neutral, blink).

![Design sheet: palette, cast, expressions and sets](docs/design_sheet.png)

### Sets

Each set is drawn larger than the frame in depth layers (sky, far, mid, foreground) so the camera can move with parallax and never show an edge. A paint pass (`paint()` in `src/sets.py`) gives each layer sky gradients, haze, light bloom and brush-stroke texture.

| Set | Layers | Life |
|---|---|---|
| Savannah battlefield, golden hour | sky with sun, far hills and acacias, mid plain with distant warriors, foreground grass | birds, drifting dust, cloud drift, wind in the grass |
| The same plain at night | moonlit sky, far ridge, moonlit path, foreground grass | twinkling stars, fireflies |
| Luo hut at night | mud wall with firelight pools, shield, spears, pots, thatch; floor with hearth stones | hearth smoke and embers; animated fire |
| Sondu river at dawn | dawn sky, treeline, river with the fallen-man rock, foreground reeds | ripples, mist, swaying reeds, birds |
| Top-down grass | gold grass with ticks | (for the shadow and spear inserts) |

### Props

Leaf-bladed spears with crimson bindings, arrows, a knife, sparks, dust, blood with drips and splatter, Luanda's cast shadow (head-and-shoulders and full figure), a running figure, a backlit walking Luanda with shield and spear, long-horned cattle, a cooking pot on hearth stones, a fist, a fist around a shaft, and a pointing hand (`src/props.py`).

## Shots

34 shots, 67.8 s, a cut about every 2 s. The table is generated from `src/shots.py`, so the timings match the code. 18 shots reuse earlier animation, re-timed to the new words; 16 are new in v4.

| # | Time (s) | Framing | Words | On screen | Camera |
|---|---|---|---|---|---|
| 1 | 0.00-2.04 | MCU | Spears bounce off his body. | Luanda, chest-up, golden hour | push-in, impact shakes |
| 2 | 2.04-3.97 | LOW-ANGLE MCU | This is Luanda Magere, | Luanda against the sky, plume crown | tilt up, horizon pushed low |
| 3 | 3.97-6.35 | INSERT | the Luo warrior whose flesh is stone. | his forearm and fist | slow push + roll |
| 4 | 6.35-8.10 | WIDE | On the plains by Lake Victoria, | the plains: long-horned cattle grazing | slow pan + push |
| 5 | 8.10-10.50 | WIDE | the Luo and the Nandi raid each other's cattle. | a raid: cattle stampede, raiders chasing | fast pan with the herd |
| 6 | 10.50-12.71 | CU (reaction) | And every raid ends the same way. | Nandi warrior with a broken spear | lateral drift |
| 7 | 12.71-15.21 | WIDE, BACKLIT | Luanda walks into the Nandi spears alone, | Luanda walking alone into the Nandi line, full figure | low tracking shot |
| 8 | 15.21-16.97 | CU | and walks out without a scratch. | Luanda unscathed, broken shafts falling | push-in |
| 9 | 16.97-18.30 | CU (reaction) | His people sing his name. | Luo elder singing his name | push-in |
| 10 | 18.30-19.69 | CU (reaction) | His enemies whisper it. | Nandi warrior at dusk | drift |
| 11 | 19.69-21.83 | TOP-DOWN INSERT | The Nandi lose battle after battle. | broken spears and dropped Nandi shields on the grass | drift + roll |
| 12 | 21.83-23.57 | WIDE | So their elders change tactics. | Nandi elders in council around a night fire | push-in |
| 13 | 23.57-26.98 | MS | If they cannot beat him, they will send him a gift: a beautiful bride. | the bride walks into frame | slow push-in |
| 14 | 26.98-28.49 | CU (reaction) | The Luo elders warn him: | Luo elder warns | push-in |
| 15 | 28.49-30.13 | CU | never trust a gift from your enemy. | Luanda waves the warning off | hold |
| 16 | 30.13-31.36 | TWO-SHOT | He marries her anyway. | Luanda and the bride | push-in |
| 17 | 31.36-33.32 | MS | She cooks for him. She sings for him. | the bride by the cooking pot, singing | slow push |
| 18 | 33.32-34.31 | ECU | And she watches. | the bride's eyes | punch-in |
| 19 | 34.31-36.48 | MS (high) | Then one season, he falls sick. | Luanda lying sick under a blanket | push down/in |
| 20 | 36.48-38.18 | ECU | Fever burns through the stone. | Luanda in fever | creep-in, tremor |
| 21 | 38.18-40.47 | ECU | He calls her close and whispers his secret: | Luanda's face in firelight | creep-in |
| 22 | 40.47-43.67 | CU (reaction) | "My body cannot be cut. Treat my shadow, not my body." | the bride listening; his shadow on the wall | drift |
| 23 | 43.67-47.12 | INSERT | She takes a knife to his shadow on the wall. And the shadow bleeds. | his shadow on the wall; her knife | punch-in on 'bleeds' |
| 24 | 47.12-48.18 | CU | Now she knows. | the bride | push-in |
| 25 | 48.18-50.95 | WIDE | That night, she runs home to the Nandi, and tells. | the bride runs to the Nandi fire | pan + rise |
| 26 | 50.95-51.88 | CU | At the next battle, | Nandi warrior, spear raised | punch-in |
| 27 | 51.88-53.70 | MCU | the Nandi do not aim at Luanda. | Luanda; spears fly past behind him | hold |
| 28 | 53.70-55.30 | TOP-DOWN INSERT | They aim at the ground beside him. | four spears close in on his shadow | slow push |
| 29 | 55.30-57.55 | TOP-DOWN INSERT | A spear finds his shadow on the grass. | a spear strikes the shadow | snap zoom + shake |
| 30 | 57.55-60.30 | CU (Dutch) | The stone warrior falls, and becomes stone. | Luanda falls and turns to stone | follow down, Dutch angle |
| 31 | 60.30-62.65 | WIDE | They say he still lies by the river at Sondu: | the Sondu river rock at dawn; his shadow fades in on it | slow push |
| 32 | 62.65-64.30 | TRACKING | a rock in the shape of a man. | along the rock from feet to plume crown | lateral track |
| 33 | 64.30-65.80 | CU (reaction) | Beaten not by spears, | the bride at dawn | slow push |
| 34 | 65.80-67.83 | DETAIL | but by a secret. | his cowrie band and a broken spear on the rock | slow push, fade |

The full table, with expression, action and transition for every shot, is in [`docs/shot_list.md`](docs/shot_list.md).

## How it is made

- **Ink.** One function turns a point list into a filled, variable-width polygon: Catmull-Rom smoothing, pressure swell, tapered ends and seeded wobble. Every line is drawn with it; SVG stroke is only used for a few bead rings.
- **Seeded drawing.** Every part reseeds its random generator, so it redraws identically each frame and only what changes moves.
- **Characters.** Each character is drawn in full at the shot's size from its pose (expression, head turn, light side, stone amount) and cached per distinct pose, then placed with its own rotation, scale, breathing and spring overshoot.
- **Multiplane camera.** Each set layer moves and zooms by its depth; the camera is clamped so no edge of a set is ever shown. Backgrounds can be offset per shot (`bgx`, `bgy`) for variety and true low angles. Close-ups blur the set for depth of field.
- **Lighting.** Faces carry form-following cel shadows; a rim light matched to each set (sun, fire, moon, dawn) is added to every character's silhouette edge; the battlefield sun sits on the same side as the key light.
- **Time.** Every shot is anchored to the first word of its line. Shots reused from earlier cuts keep their animation and are time-scaled to their new length, so impacts still land on their words.
- **Transitions.** 5-frame whip pans with motion blur at every change of location; a 6-frame dissolve into the river.
- **Finish pass.** Ink softened about 1 px, a pale-rim unsharp pass, slow mottling on fills, colour blurred more than brightness and shifted 1 px off-register, a warm tone with blacks lifted to sepia, a vignette and fine grain. Captions are burned on after the finish so text stays crisp.
- **Captions.** Fredoka Bold in yellow `#ffe21a` with a dark outline and drop shadow, 1 to 3 words, broken at punctuation, timed to each word, with a 3-frame pop-in. Placed in the lower middle, or lifted into the sky when the subject fills the lower frame.

## Audio

| Layer | Details |
|---|---|
| Voice | ElevenLabs `eleven_v4`, "Keith Muoki" (East African English, Kenyan lilt), with direction tags. The 80.9 s raw take has its pauses trimmed to 0.2 s and is sped up **1.12x** (pitch kept) to 66.8 s. Word times come from ElevenLabs Scribe and are remapped through the edit (`src/tighten.py`, `src/align.py`). |
| Effects | 17 ElevenLabs sound effects: spear clangs, a stone crunch, whooshes, a knife slice, drips, a ground thud, a stone rumble, a heartbeat; beds of war drums, cattle lowing, a stampede, a village chant, a hut fire, a bubbling pot, running feet with crickets, and the river. One-shots are aligned so their attack lands on the action frame. |
| Mix | Beds duck about 55% and one-shots about 30% under the voice (a sidechain from the narration). The final mix measures **-15.3 LUFS** with a true peak of **-1.3 dBTP**. |

**Measured, not listened to.** Audio cannot be heard in this environment, so the mix is checked by numbers only. Whether it sounds right is a human judgement.

**ElevenLabs credits used across all versions:** about 3,800 for voice (two takes for v1, two for v4) and about 290 for sound effects.

## Layout

```
src/        kit.py      ink polygons, fills, textures, hands, locked palette
            face.py     face kit: eyes, brows, nose, lips, ears, form shadows, arms, collarbones, hair ticks
            cast.py     Luanda, the bride, the Luo elder, the Nandi warrior (heads, busts, 15 expressions)
            props.py    spears, arrows, knife, sparks, dust, blood, shadows, runner, walker, cattle, pot, hands
            sets.py     battlefield, night plain, hut, river, top-down grass; the paint pass
            shots.py    every shot function and the v4 34-shot list hung on word times
            engine.py   camera, compositor helpers, rim light, ambient life, finish pass, captions
            render.py   frame renderer, whips, dissolves, contact sheet
            tighten.py  trim pauses + speed the voice; align.py: remap word times through the edit
            mix.py      final audio mix
            design_sheet.py, closeup_test.py   review sheets
audio/      voiceover.wav, words.json, takeV4.mp3 (raw v4 take), sfx/, final_mix.wav;
            *_v3 files keep the 31 s cut's audio
docs/       script.txt (v4 script + flags), script_v3.txt, shot_list.md, design_sheet.png, contact_sheet.jpg, stills/
fonts/      Fredoka Bold (SIL OFL), caption font
video/      v1-v4 share encodes
build.sh    rebuild from source
```

## Rebuild

Requires `python3` with numpy and Pillow, `rsvg-convert` (librsvg) and `ffmpeg`.

```bash
./build.sh
```

It renders all frames on 4 processes, builds the mix and encodes `video/luanda-magere_master.mp4` (CRF 17) and the share copy. The v4 render took about 45 minutes on 4 cores. Set `CEL_CACHE=1` to reuse rasterised set layers from `src/cache/`.

To use another voice take: `python3 src/tighten.py <take.mp3> audio/voiceover.wav`, transcribe the raw take into `audio/words_raw.json`, run `python3 src/align.py`, then `./build.sh`. The shot list re-times itself from the new word times.

## Known limitations

- The audio mix is measured but not judged by ear. The new chant and stampede effects were not transcribed for stray words.
- The legend facts are from general knowledge, not checked against a fetched source.
- Full figures are silhouettes (the backlit walk, the raiders, the council); the cel-shaded characters are still bust-level, and their acting is faces, small springs, breathing and a few hand gestures.
- Backgrounds are flat shapes with a painterly pass, not truly hand-painted.
- The cattle are simple cel shapes with walking legs, not detailed animals.
- Shots reused from v3 are time-scaled, so a few move slightly slower than they were designed (the bride's entrance is the slowest, at 0.68x).
- Bead colours and costume details are design choices, not a documented record of Luo or Nandi dress.

## Credits

- Voice and sound effects: ElevenLabs (`eleven_v4`, "Keith Muoki"; `eleven_text_to_sound_v3`).
- Caption font: Fredoka by Milena Brandão, SIL Open Font License (see `fonts/`).
- Story: Luo oral tradition of western Kenya. See the fact check above and [`docs/script.txt`](docs/script.txt).
