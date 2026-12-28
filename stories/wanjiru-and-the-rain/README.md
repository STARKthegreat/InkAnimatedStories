# How One Song Brought Wanjiru Back From the Earth

A 41-second short of a Kikuyu legend: during a drought the elders decide the gods want a sacrifice, Wanjiru sinks into the earth,
the rain comes, and a young warrior who loves her chants her back out. He then turns on her people, tells them they treated her shamefully, and marries her, grudgingly paying her bride price.

- **v3 (current), inked look:** [`video/how-one-song-brought-wanjiru-back-from-the-earth_v3_inked.mp4`](video/how-one-song-brought-wanjiru-back-from-the-earth_v3_inked.mp4), 41.3 s, every shot redrawn from posed 3D bodies with ink outlines; same narration, sound, caption words and cuts as v2. Code, costume sources and notes in [`inked/`](inked)
- **v2:** [`video/how-one-song-brought-wanjiru-back-from-the-earth_v2.mp4`](video/how-one-song-brought-wanjiru-back-from-the-earth_v2.mp4), 41.3 s
- **v1:** [`video/how-one-song-brought-wanjiru-back-from-the-earth_v1.mp4`](video/how-one-song-brought-wanjiru-back-from-the-earth_v1.mp4), 40.0 s
- **Script, fact check, shot list, design sheets and the mix report:** [`docs/`](docs)

1080x1920, 30 fps, H.264, AAC audio. All are share encodes under GitHub's 100 MB file limit. The v2 CRF 17 master is ~311 MB, over GitHub's 100 MB file limit, so it is not committed; `./build.sh` rebuilds it from source in about 9.5 minutes on 4 cores.

Everything on screen is drawn in code (Python writes SVG, `rsvg-convert` rasterises it, Pillow and numpy composite the frames, ffmpeg encodes). No image or video generators, no stock art, no photos.

![v3 contact sheet: one finished, captioned still per shot](docs/contact_sheet_v3.jpg)

The rest of this page describes v2 unless it says otherwise. [v2's contact sheet](docs/contact_sheet.png) is still here.

## What changed in v3

| v2 | v3 |
|---|---|
| Flat cut-out figures with blue, orange and lilac flats; heads that couldn't turn | Posed bodies seen from any side, inked, with natural skin tones and real expressions, in the look of [Luanda Magere v8](../luanda-magere/inked) |
| Eight fixed heads per character | Faces that move: tears that roll, blinks, glances, mouths that follow the narrator's words |
| Wanjiru bobbed on two feet | A full walk, a last step that brings her feet together, then the ground opens under her |
| She was masked behind a drawn hole | She really sinks: cloth, arms and shoulders go below the surface, broken plates of earth tip in around her |
| Wanjiru in a loose wrap with a plain belt | A new design with her own face, hair puff, bead girdle and apron, so she can't be taken for the bride in Luanda Magere |
| Costume partly invented | Sources read in full this time. Her beaded brow band turned out to be documented; the mother's green headwrap was not, and is gone. The list is in [`inked/README.md`](inked/README.md) |

The script is untouched, "chants sacred words" included (see the fact check).

## What changed in v2

v2 answers a list of weaknesses I found in v1, plus some I found while researching the costumes.

| v1 problem | v2 fix |
|---|---|
| Hands and body looked separate | Both hands now use the arm's own skin tone (the left hand was drawn entirely in the shade tone, so it looked like a pasted mitten); the palm tapers to the wrist width; the wrist and shoulder outlines are open so each limb flows into the next; rounded shoulder blends sit on the body |
| Wanjiru glided in shot 8 | A walk cycle: separate feet that swing and lift, a bobbing body and a swaying hem |
| Rings of sound covered the Warrior's face | They are drawn behind his head and start outside it |
| Villagers and goats were small in wide shots | Redrawn at adult proportions, fewer of them, spaced so they do not clutter |
| The voice was sped up 1.016x | Not sped up at all. The take is 43.2 s raw, trimmed to 40.6 s, so the film is 41.3 s instead of 40.0 s; every shot is re-timed to the new words |
| Mix never checked | The mix script now measures itself: see "Audio" below. The music was raised about 4 dB; effects are limited so none over speech reaches within 8 dB of the narrator |
| Chant and crowd effects unchecked for words | Both transcribed: the crowd effect has no words; the chant had one stray "Oh." in its first half-second, which is trimmed off |
| Sinking into the earth never watched | Checked frame by frame across the three beats (knees, waist, shoulders); the dust puffs at the rim looked like loaves of bread and were restyled |
| Sources were secondary summaries | Better-documented versions of the legend were found and the script's fact check was rewritten; see "Fact check". The pages themselves still could not be fetched |
| Costume was invented | Researched where possible. **Found and fixed:** the printed-cloth dresses (now goat-hide wraps with beadwork), a Greek-key border (a Greek motif in a Kikuyu story, removed), and ochre braids on the Warrior (no Kikuyu source; now a feather headdress, which is documented). The Elder now carries a fly whisk, also documented |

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

**Update for v3:** two tellings could now be read in full. [Wikipedia's article](https://en.wikipedia.org/wiki/Wanjiru,_Sacrificed_by_Her_People) traces the story to W. S. and K. Routledge, *With a Prehistoric People* (1910): the warrior goes to the spot, sinks as she did, follows her trail under the earth and carries her home on his back; he says she was treated shamefully, and grudgingly pays the bride price. It has no chant. A 2024 retelling on the Irish Comboni Missionaries site has her sink in the same steps as the film (knees, waist, neck) and the same rescue. The notes below are v2's.

This is an oral tradition, not history, and versions differ. For v2 I could only read it through search-result summaries: the pages themselves could not be fetched from this environment. The full notes are in [`docs/script.txt`](docs/script.txt). In short:

- **The best-documented printed version** is [*Gikuyu Oral Literature*](http://www.bluegecko.org/kenya/tribes/kikuyu/stories-rugano.htm) (Kabira and Muthahi, 1988), "Rugano rwa Wanjiru", told by Nyokabi wa Maithori, also [reproduced here](https://subsaharanstories.com/stories/rugano-rwa-wanjiru-a-lake-sacrifice). It is a **lake** sacrifice during a famine, and Wanjiru wakes up back among her people with her livestock. There is no warrior.
- **Sinking into the ground** comes from Paul Radin's *African Folktales* (she is placed in a circle and gradually sinks).
- **A young warrior who loves her** appears in the [Wikipedia account](https://en.wikipedia.org/wiki/Wanjiru,_Sacrificed_by_Her_People) (citing Howard Sherman, 2014, for a tale told after 1906). In that account he **sinks into the earth after her and follows her trail into the underworld**; he tells her people they treated her shamefully and marries her, grudgingly paying the bride price.
- **"Chants sacred words"** appears only in a modern retelling on [Mythlok](https://mythlok.com/wanjiru/). The film keeps it because the script was approved that way. The better-documented version has him follow her down; the alternative wording is in `docs/script.txt`, and switching needs a new voice take and a re-render of shots 13 to 15.

**Left out because it could not be confirmed:** the warrior's name, a medicine man or named elder, any link to the mugumo fig tree, and the lake itself.

**My own framing:** the word "sang" in the last line, and the visual details (her walking out and climbing out, the rivers as dust, the vultures).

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

Four new characters with different silhouettes and builds. Each has eight heads: neutral, blink, anger, joy, smug, shock, fear and grief. Costume and beadwork are caricatured and inspired by what could be found about Kikuyu dress; they are not a documentary record. What is documented and what is only my design choice is listed in [`docs/script.txt`](docs/script.txt) (the beaded headband, the green headwrap and the bead colours are design choices).

| Character | Build | Recognised by |
|---|---|---|
| **Wanjiru** | slim | huge beaded ear discs, beaded headband, cropped black hair, bare shoulders over a goat-hide wrap with a bead collar |
| **The Warrior** | huge | enormous square jaw, a tall plume headdress, heavy brows, hide cape and spear |
| **The Elder** | short and hunched | giant pale barbed eyebrows, bald dome, a fly whisk |
| **Her mother** | wide and round | big knotted green headwrap, big bead collar, a goat-hide wrap, tears |

Six extra villagers share the same line with fewer marks, one distinct feature each: big ear discs, a knotted headwrap, giant brows, a feather band, a child, and a huge nose. They sing, clap, weep and stand.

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

20 shots, a new picture about every 2.0 seconds. The framing never repeats back to back (6 wide, 6 medium, 5 close-up, 3 insert), a second character is on screen in 16 of the 20, and every cut is a 5-frame zoom-whip or blur-whip. Something moves in 99.9% of frames, and always behind the action: vultures, rain, drifting dust, a clapping crowd, petals.

| # | Time (s) | Frame | On screen |
|---|---|---|---|
| 1 | 0.00-1.80 | WIDE | Wanjiru waist-deep in the earth, villagers around her |
| 2 | 1.80-3.55 | MED | Villagers singing; her mother among them, weeping |
| 3 | 3.55-6.25 | CU | Wanjiru |
| 4 | 6.25-7.49 | WIDE | The dry riverbed; vultures |
| 5 | 7.49-8.85 | INSERT | Cattle skeleton and a landing vulture |
| 6 | 8.85-11.39 | CU | The Elder |
| 7 | 11.39-13.29 | MED | Her mother and Wanjiru |
| 8 | 13.29-15.56 | WIDE | Wanjiru walks out; cracks spread and the earth opens |
| 9 | 15.56-18.38 | MED | Wanjiru sinks to her knees, her waist, her shoulders |
| 10 | 18.38-20.70 | INSERT | First raindrops hitting the dust |
| 11 | 20.70-22.39 | WIDE | The village in the storm: singing turns to weeping |
| 12 | 22.39-25.60 | CU | The Warrior, the hole and the villagers blurred behind him |
| 13 | 25.60-28.14 | WIDE | The Warrior at the pit, arms raised, chanting |
| 14 | 28.14-29.62 | INSERT | Hands, then Wanjiru's head, rising out of the pit |
| 15 | 29.62-31.37 | MED | Wanjiru climbs out; the Warrior and her mother react |
| 16 | 31.37-33.04 | CU | The Warrior turns; the Elder behind him recoils |
| 17 | 33.04-34.53 | MED | The Warrior jabs a finger at the Elder |
| 18 | 34.53-37.52 | WIDE | The Warrior pays the bride price to the Elder while Wanjiru looks on |
| 19 | 37.52-39.00 | MED | Memory: the village singing to give her away |
| 20 | 39.00-41.30 | CU | The Warrior and Wanjiru, together at last |

The full table, with expression, body action and camera move for every shot, is in [`docs/shot_list.md`](docs/shot_list.md).

## How it is made

- **Ink.** One function turns a point list into a filled, variable-width polygon: Catmull-Rom smoothing, pressure modulation, tapered ends and slight wobble. Every line is drawn with it. SVG stroke is never used. Polygon edges are jittered so shapes look hand-cut.
- **Seeded parts.** Every body part reseeds its random generator, so it redraws identically every time and only what changes moves.
- **Cut-out rig.** Each lead is a jointed rig: body, two arms, hands, and one head per expression, each on its own transparent 2x layer with its own pivot. Poses that change the silhouette get their own drawn part. Mouths drop the jaw, chin and beard together when they open.
- **Walking.** Wanjiru's feet are separate parts that swing and lift against a bobbing body with a swaying hem (the rig has no legs, only the dress and two feet).
- **Limbs that join.** Both hands share the arm's skin tone, the palm tapers to the wrist, and the wrist and shoulder ends of each limb are left open so the strokes run on into the next part.
- **Sinking into the earth.** Wanjiru is drawn into a temporary layer and everything below the hole's front lip is masked away, then a crumbled lip is drawn over her. That is what makes her sink, rise and climb out.
- **Camera.** Never still: push-ins, drifts and punch-ins, clamped so it never shows past the edge of a set. Layers move at different depths for parallax. Close-ups throw the set out of focus.
- **Finish pass.** Ink softened by about 1 px, then an unsharp pass for a faint pale rim, slow mottling on flat fills, colour channels blurred more than brightness and shifted 2 px off-register, gentle bloom, warm tone with blacks lifted to deep brown, a light vignette, fine grain in brightness only. Captions are burned on after the finish so the text stays crisp.
- **Captions.** Fredoka Bold in yellow `#ffe21a` with a dark outline, 1 to 3 words, timed to the spoken words and broken at phrases (never ending on "the" or "her"). Each chunk arrives dim for 3 frames, then goes full.
- **Encoding.** One mp4 per shot at libx264 CRF 17, the whips inside the shot files, joined with the concat demuxer and stream copy, audio added last.

## Audio

| Layer | Details |
|---|---|
| Voice | ElevenLabs v4, "Arkadius - Old Storyteller", with direction tags. The raw take is 43.2 s and is **not sped up**: pauses are trimmed to 0.16 s, giving 40.6 s. Word times come from ElevenLabs transcription. |
| Music | A 40-second sparse, folk-inspired underscore: a drone and slow hand drum, a plucked melody, shakers and a lift when the rain arrives, a tender resolve. Transcribed: no sung words. |
| Effects | 20 timed events plus two ambient beds, about 5 per 10 s, each peak on its impact frame: crowd singing, vulture, earth crack, earth sink, first raindrops, thunder on the lightning flash, chanting, mud, a stab on the jab, a goat, chimes, and a whoosh on each of the 6 location changes. A rain bed under the storm and birdsong under the ending. |
| Mix | The music bed ducks 55% while the narrator speaks and effects duck 30%. The final mix is normalised to -14 LUFS. |

**Measured, not listened to.** I cannot hear audio in this environment, so `src/mix.py` writes [`docs/mix_report.txt`](docs/mix_report.txt). For v2: while the narrator speaks, the voice is **17.1 dB** above everything else and **21.6 dB** above the music; no effect over speech needed limiting to stay 8 dB under the narrator; the final mix measures **-14.8 LUFS** with a true peak of **-1.5 dBFS** (no clipping). Whether it sounds right is still a human judgement. If the music feels off, change `MUSIC_DB` in `src/mix.py` and re-run it.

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
            mix.py      final audio mix + objective mix report
            contact.py / design_sheet.py / heads.py / lineup.py   review sheets
audio/      vo.wav (voice, trimmed), words.json (word times), music.mp3, sfx/, final_mix.wav,
            takes/ (the other voice takes), words_melissa.json (the timing reference the shot list was first built on)
docs/       script and fact check, shot list, design sheets, contact sheet, mix report
fonts/      Fredoka Bold (SIL OFL), caption font
video/      v1 and v2 share encodes
build.sh    rebuild from source
```

## Rebuild

Requires `python3` with numpy and Pillow, `rsvg-convert` (librsvg) and `ffmpeg`.

```bash
./build.sh
```

It renders the 20 shots on 4 processes, builds the mix, joins the shots and muxes the audio into `video/wanjiru_master.mp4`. A full run takes about 9.5 minutes on 4 cores (measured). Set `CEL_CACHE=1` to reuse drawn parts from `src/cache/` between runs.

To use a different voice take, run `python3 src/audio_prep.py <take.mp3> <words_raw.json> 0` (it trims the pauses and rewrites `audio/vo.wav` and `audio/words.json`; the last argument is a target length in seconds, or 0 for no speed-up), then `./build.sh`.

## Known limitations

- The audio mix is measured but not judged by ear.
- The chanting effect had one stray "Oh." (trimmed). The goat, vulture and mud effects were not checked for words.
- The legend's script keeps "chants sacred words", which is found only in one modern retelling; the better-documented version has the warrior follow her underground. See the fact check.
- Every source for the legend and the costumes was read through search summaries, not the pages themselves.
- The beaded headband, the knotted green headwrap and the bead colours are design choices with no source behind them.
- The walk is a simple feet-and-bob cycle, not a full-body one.
- Heads are three-quarter drawings that cannot turn; poses that change a silhouette have their own drawn parts.

## Credits

- Voice: ElevenLabs v4, "Arkadius - Old Storyteller"; music and sound effects: ElevenLabs. The generic whooshes and chimes are reused from the [Troy short](../how-one-priest-cancelled-the-roman-empire).
- Caption font: Fredoka by Milena Brandão, SIL Open Font License (see `fonts/`).
- Story: Kikuyu oral tradition. Sources are listed in the fact check above and in [`docs/script.txt`](docs/script.txt).
- Costume research (read through search summaries): [Horniman Museum](https://www.horniman.ac.uk/story/threads-of-becoming-a-kikuyu-girls-apron/) on the Kikuyu hide apron, [Africa Design Review](https://uonjournals.uonbi.ac.ke/ojs/index.php/adrj/article/download/1189/1084) on pre-colonial Agikuyu jewellery, [Pitt Rivers Museum](https://bodyarts.prm.ox.ac.uk/index.php/body-arts-and-lifecycles/puberty/88-reed-necklace-and-pair-of-ear-ornaments-kikuyu-people-kenya.html) on ear ornaments, a [ca. 1911 photograph caption](https://africacommons.net/artifacts/3022661/kikuyu-warrior-kikuyu-kenya-ca1911/3851859) on the warrior's feather headdress, and [National Museums of Kenya](https://artsandculture.google.com/asset/fly-whisks/ngF7xSGb4waf5A) on the fly whisk.
