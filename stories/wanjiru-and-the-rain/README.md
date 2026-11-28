# How One Song Brought Wanjiru Back From the Earth

A 40-second short of a Kikuyu legend: during a drought the elders decide the gods want a sacrifice, Wanjiru sinks into the earth,
the rain comes, and a young warrior who loves her chants her back out. He then turns on her people, tells them they treated her shamefully, and marries her, grudgingly paying her bride price.

- **Video:** [`video/how-one-song-brought-wanjiru-back-from-the-earth.mp4`](video/how-one-song-brought-wanjiru-back-from-the-earth.mp4)
- **Script, shot list and design sheets:** [`docs/`](docs)

1080x1920, 30 fps, H.264, 40.0 s, 1,200 frames, AAC audio. The video above is a CRF 24 share encode (~32 MB). The CRF 17 master is ~304 MB, over GitHub's 100 MB file limit, so it is not committed; `./build.sh` rebuilds one from source.

Everything on screen is drawn in code (Python writes SVG, `rsvg-convert` rasterises it, Pillow and numpy composite the frames, ffmpeg encodes). No image or video generators, no stock art, no photos.

![Contact sheet: one finished, captioned still per shot](docs/contact_sheet.png)

## The script

129 words, written to be spoken at about 3.2 words per second.

> The ground is swallowing her, and the whole village is singing.
>
> In Kikuyu legend, her name is Wanjiru. The rivers are dust. The cattle are bones.
>
> The elders say the gods want a sacrifice. Her family reluctantly agrees.
>
> So she walks out, and the earth opens. Up to her knees. Her waist. Her shoulders.
>
> And the rain comes. Drops hit the dust, and the singing turns to weeping.
>
> But one man is not singing. A young warrior who loves her.
>
> He stands where she vanished and chants sacred words. The earth gives her back.
>
> Wanjiru climbs out, alive.
>
> Then he turns on her people. "You treated her shamefully."
>
> And he marries her, grudgingly paying her bride price.
>
> **They sang to give her away. He sang to bring her home.**

The script opens in the middle of the strangest moment, in present tense. The closing line answers the opening one: the village sings her away, one man sings her back.

### Fact check

This is an oral tradition, not history, and versions vary. I could only check it against secondary sources, a [Wikipedia entry](https://en.wikipedia.org/wiki/Wanjiru,_Sacrificed_by_Her_People) and a [mythology site](https://mythlok.com/wanjiru), by reading search summaries rather than the full pages. I found no original collected text.

| Confirmed in those sources | |
|---|---|
| Drought; the elders decide a human sacrifice is needed to appease the gods | yes |
| Her family reluctantly agrees | yes |
| She sinks into the earth as the rain begins to fall | yes |
| A young warrior who loved her restores her by chanting sacred words | yes |
| He tells her people they treated her shamefully, then marries her, though he grudgingly pays her bride price | yes |

**Left out because I could not confirm it:** the warrior's name (the name "Kamau" appears in no Wanjiru source), a medicine man or any named elder, and any link between this story and the sacred mugumo fig tree.

**My own framing, not from the sources:** the word "sang" in the last line (the sources say "chants"); the visual details such as her walking out and climbing out; and the rivers as dust.

## Look

The style is fixed across the channel (thin dip-pen ink that swells and tapers, flat fills, caricature heads with small crowded features, short ticks and dots for texture, hard two-tone diagonal light, an old-cartoon finish pass). Only the palette, cast and sets change per story. Nothing is reused from the Troy short.

### Locked palette

Periwinkle blue, orange-red skin for the whole cast, pale lilac, and two accents, ochre and green. **Green is held back for the world after the rain**, so the ending is a colour change as well as a story change.

| Role | Colour | Hex | Used for |
|---|---|---|---|
| Blue | periwinkle | `#5f74e6` (shade `#2e3a9c`, tint `#a3b2f7`) | cloth, storm sky, mountain |
| Skin | orange-red | `#e8663a` (shade `#a83a2c`, light `#fa9360`) | the whole cast |
| Pale | lilac | `#e6dcf6` (shade `#a08cd2`) | beads, brows and beards, bones, eye whites `#ddd0ef` |
| Accent | ochre | `#e0a21a` (shade `#9a5f1c`, light `#f8d466`) | dry earth, thatch, braids, beadwork |
| Accent | green | `#3fa35b` (shade `#1f6b44`, light `#9bdc8e`) | the mother's wrap, and the whole village after the rain |
| Ink | sepia-black | `#170b08` (fine strokes `#4d140a`) | all line work |

The style calls for a flat warm skin tone (pink, salmon or orange-red) rather than a realistic one. I chose orange-red because it echoes the red earth.

### Cast

Four new characters with different silhouettes and builds. Each has eight heads: neutral, blink, anger, joy, smug, shock, fear and grief. Costume and beadwork are caricatured and inspired by Kikuyu dress; they are not a documentary record.

| Character | Build | Recognised by |
|---|---|---|
| **Wanjiru** | slim | huge beaded ear discs, beaded headband, cropped black hair |
| **The Warrior** | huge | enormous square jaw, long ochre-coated braids, heavy brows, hide cape and spear |
| **The Elder** | short and hunched | giant pale barbed eyebrows, bald dome, long carved staff |
| **Her mother** | wide and round | big knotted green headwrap, big bead collar, tears |

Six extra villagers share the same line with fewer marks, one distinct feature each: big ear discs, a knotted headwrap, giant brows, ochre braids, a child, and a huge nose. They sing, clap, weep and stand.

![Design sheet: palette, cast, expressions, extras, hands, props](docs/design_sheet_cast.png)

### Sets

Four sets, each built in depth layers (sky, back, mid, foreground) so the camera gets parallax. The three village versions share one drawing, so the same place can be seen before and after the rain.

| Set | Mood |
|---|---|
| Dry village | bleached sky, hot sun, huts, granary, dead acacia, Mount Kenya's twin peaks in the distance, cracked ochre earth |
| Dry riverbed | branching mud cracks, a dry channel, cattle bones, circling vultures |
| Storm | dark periwinkle sky, rain sheets, lightning flashes, wet ground and puddles, lit surfaces pale and shadows deep indigo |
| Green village | the same huts, now in green grass and flowers under a pale blue sky |

![Design sheet: the sets](docs/design_sheet_sets.png)

## Shots

20 shots, a new picture about every 2.0 seconds. The framing never repeats back to back (6 wide, 6 medium, 5 close-up, 3 insert), a second character is on screen in 16 of the 20, and every cut is a 5-frame zoom-whip or blur-whip. Something always moves behind the action: vultures, rain, drifting dust, a clapping crowd, petals.

| # | Time (s) | Frame | On screen |
|---|---|---|---|
| 1 | 0.00-1.77 | WIDE | Wanjiru waist-deep in the earth, villagers around her |
| 2 | 1.77-3.50 | MED | villagers singing; her mother among them, weeping |
| 3 | 3.50-6.16 | CU | Wanjiru |
| 4 | 6.16-7.37 | WIDE | the dry riverbed; vultures |
| 5 | 7.37-8.71 | INSERT | cattle skeleton and a landing vulture |
| 6 | 8.71-11.22 | CU | the Elder |
| 7 | 11.22-13.08 | MED | her mother and Wanjiru |
| 8 | 13.08-15.32 | WIDE | Wanjiru walks out; cracks spread and the earth opens |
| 9 | 15.32-18.09 | MED | Wanjiru sinks to her knees, her waist, her shoulders |
| 10 | 18.09-20.38 | INSERT | first raindrops hitting the dust |
| 11 | 20.38-22.05 | WIDE | the village in the storm: singing turns to weeping |
| 12 | 22.05-25.21 | CU | the Warrior, the villagers blurred behind him |
| 13 | 25.21-27.71 | WIDE | the Warrior at the pit, arms raised, chanting |
| 14 | 27.71-29.16 | INSERT | hands, then Wanjiru's head, rising out of the pit |
| 15 | 29.16-30.89 | MED | Wanjiru climbs out; the Warrior and her mother react |
| 16 | 30.89-32.53 | CU | the Warrior turns; the Elder behind him recoils |
| 17 | 32.53-34.00 | MED | the Warrior jabs a finger at the Elder |
| 18 | 34.00-36.94 | WIDE | the bride price is paid in the green village |
| 19 | 36.94-38.40 | MED | memory: the village singing to give her away |
| 20 | 38.40-40.00 | CU | the Warrior and Wanjiru, together at last |

The full table, with expression, body action and camera move for every shot, is in [`docs/shot_list.md`](docs/shot_list.md).

## How it is made

- **Ink.** One function turns a point list into a filled, variable-width polygon: Catmull-Rom smoothing, pressure modulation, tapered ends and slight wobble. Every line is drawn with it. SVG stroke is never used. Polygon edges are jittered so shapes look hand-cut.
- **Seeded parts.** Every body part reseeds its random generator, so it redraws identically every time and only what changes moves.
- **Cut-out rig.** Each lead is a jointed rig: body, two arms, hands, and one head per expression, each on its own transparent 2x layer with its own pivot. Poses that change the silhouette get their own drawn part. Mouths drop the jaw, chin and beard together when they open.
- **Sinking into the earth.** Wanjiru is drawn into a temporary layer and everything below the hole's front lip is masked away, then a crumbled lip is drawn over her. That is what makes her sink, rise and climb out.
- **Camera.** Never still: push-ins, drifts and punch-ins, clamped so it never shows past the edge of a set. Layers move at different depths for parallax. Close-ups throw the set out of focus.
- **Finish pass.** Ink softened by about 1 px, then an unsharp pass for a faint pale rim, slow mottling on flat fills, colour channels blurred more than brightness and shifted 2 px off-register, gentle bloom, warm tone with blacks lifted to deep brown, a light vignette, fine grain in brightness only. Captions are burned on after the finish so the text stays crisp.
- **Captions.** Fredoka Bold in yellow `#ffe21a` with a dark outline, 1 to 3 words, timed to the spoken words and broken at phrases (never ending on "the" or "her"). Each chunk arrives dim for 3 frames, then goes full.
- **Encoding.** One mp4 per shot at libx264 CRF 17, the whips inside the shot files, joined with the concat demuxer and stream copy, audio added last.

## Audio

| Layer | Details |
|---|---|
| Voice | ElevenLabs v4, "Arkadius - Old Storyteller", with direction tags. The raw take is 43.2 s; pauses are trimmed to 0.16 s and it is sped up 1.016x to fit 40.0 s. Word times come from ElevenLabs transcription. |
| Music | A 40-second sparse, folk-inspired underscore: a drone and slow hand drum, a plucked melody, shakers and a lift when the rain arrives, a tender resolve. I transcribed it and found no sung words. |
| Effects | 20 timed events plus two ambient beds, about 5 per 10 s, each peak on its impact frame: crowd singing, vulture, earth crack, earth sink, first raindrops, thunder on the lightning flash, chanting, mud, a stab on the jab, a goat, chimes, and a whoosh on each of the 6 location changes. A rain bed under the storm and birdsong under the ending. |
| Mix | The music sits about 19 dB under the voice and ducks a further 55% while the narrator speaks; effects duck 30%. The final mix is normalised to -14 LUFS. |

A word-to-word time warp (`TW` in `src/shots.py`) maps every shot boundary and cue onto whichever voice take is in use, so the voice can be swapped without re-timing by hand.

## Layout

```
src/        kit.py      ink polygons, fills with hard shade splits, textures, eyes, teeth, hands, palette
            rig.py      cut-out parts (2x layers, pivots, anchors), limbs, wide-shot hands
            cast.py     Wanjiru, the Warrior, the Elder, the mother: 8 heads each, bodies, arms
            props.py    spear, shield, staff, calabash, goat, villagers, cattle bones, vultures, the hole, rain, lightning, rings
            sets.py     dry village / storm / green village (one drawing), riverbed (depth layers)
            comp.py     rig assembly, affine compositor, the sink-into-earth mask
            finish.py   camera, old-cartoon finish pass, captions
            shots.py    the 20-shot list, hung on word times
            render.py   frame renderer, whips, rain and storm overlays, caption chunking, per-shot encode
            audio_prep.py  trim pauses, fit the voice to a length, remap word times
            mix.py      final audio mix
            contact.py / design_sheet.py / heads.py / lineup.py   review sheets
audio/      vo.wav (voice, trimmed), words.json (word times), music.mp3, sfx/, final_mix.wav,
            takes/ (other voice takes), words_melissa.json (the timing reference the shots were first built on)
docs/       script, shot list, design sheets, contact sheet
fonts/      Fredoka Bold (SIL OFL), caption font
video/      the share encode
build.sh    rebuild from source
```

## Rebuild

Requires `python3` with numpy and Pillow, `rsvg-convert` (librsvg) and `ffmpeg`.

```bash
./build.sh
```

It renders the 20 shots on 4 processes, builds the mix, joins the shots and muxes the audio into `video/wanjiru_master.mp4`. Set `CEL_CACHE=1` to reuse drawn parts from `src/cache/` between runs.

To use a different voice take, run `python3 src/audio_prep.py <take.mp3> <words_raw.json> 40.0` (it trims, fits and rewrites `audio/vo.wav` and `audio/words.json`), then `./build.sh`.

## Known limitations

- The audio mix has not been checked by ear. If the music feels too loud or quiet, change the one number in `src/mix.py` and re-run it.
- The chanting and crowd-singing effects were not checked for actual words. The music was.
- Wanjiru has no walk cycle in shot 8; she glides with a bob.
- In shot 13 the rings of sound overlap the Warrior's face.
- Villagers and goats are small in the wide shots.
- The voice is sped up by 1.016x.
- The legend's sources are secondary, versions vary, and costume and setting are caricatured and not documented.

## Credits

- Voice: ElevenLabs v4, "Arkadius - Old Storyteller"; music and sound effects: ElevenLabs. The generic whooshes and chimes are reused from the [Troy short](../how-one-priest-cancelled-the-roman-empire).
- Caption font: Fredoka by Milena Brandão, SIL Open Font License (see `fonts/`).
- Story: Kikuyu oral tradition. Sources are listed in the fact check above.
