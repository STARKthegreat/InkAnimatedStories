# The Emu War (1932)

A 90-second short about the 1932 Australian Emu War: a Depression wheat crop, a flock of emus, a major with two Lewis guns and ten thousand rounds, and the birds that were not stopped.

- **v3 (current), inked look:** [`video/the-emu-war-1932_v3_inked_share.mp4`](video/the-emu-war-1932_v3_inked_share.mp4), 90.0 s, every shot redrawn from posed 3D bodies with ink outlines; same narration, script and sound as v2. Code and notes in [`inked/`](inked)
- **v2:** [`video/the-emu-war-1932_v2_share.mp4`](video/the-emu-war-1932_v2_share.mp4), 90.0 s
- **v1:** [`video/the-emu-war-1932_share.mp4`](video/the-emu-war-1932_share.mp4), 90.0 s
- **Script, design sheet and mix report:** [`docs/`](docs)

1080x1920, 30 fps, H.264, AAC audio. The share copies are CRF 24 encodes (about 36 MB for v1 and v2, 67 MB for v3). The CRF 17 master is about 700 MB, over GitHub's 100 MB limit, so it is not committed; `./build.sh` rebuilds it from source.

Everything on screen is drawn in code (Python writes the frames, Pillow and numpy composite them, ffmpeg encodes). No image or video generators, no stock art, no photos. The soldiers and farmers are unnamed caricatures; no real person is drawn.

![v3 contact sheet: one finished, captioned still per shot](docs/contact_sheet_v3.jpg)

The sections below describe v2 unless they say otherwise. The script, fact check and audio are the same in v3.

## What changed in v3

| v2 | v3 |
|---|---|
| Flat cut-out figures; heads that could not turn | Posed bodies seen from any side, inked, with faces that move: blinks, glances, tears, a mouth that shouts |
| 22 shots | 37 shots, each cut on the first word of its line |
| Emus with one body shape and legs that swung from the hip | One smooth emu with a bending neck, two-joint legs whose feet stay planted, and up to 190 drawn feathers that form its outline |
| Soldiers and farmers told apart by hats and colour | Five separate builds: a square-jawed major, a thin gunner with big ears, a heavy sergeant, an old farmer and a lean neighbour |
| Flat wheat strips | Rows of inked wheat that stand in depth, sway, and lie trampled where people and birds have been |
| Simple Lewis gun and crate | A modelled gun with cooling fins, pan magazine and bipod, stencilled crates, loose .303 rounds and spent cases |

How to rebuild v3, what each file does and its known weak spots are in [`inked/README.md`](inked/README.md).

## What changed in v2

| v1 problem | v2 fix |
|---|---|
| Motion was 85.1% of frames (target 95%) | A gentle handheld camera drift on every shot. Motion is now **95.0%** |
| Shot 11, the dust insert, barely moved | The dust puffs now rise and drift, and swell as they go |
| Soldiers and emus stood like statues | Their legs are separate parts that swing from the hips (`src/walk.py`). The Major walks through the chase (shot 10) and away at the end (shot 18). The emus walk through the flock (5), the chase (9) and the feeding (12, 21) |
| Emus never ate the crop | Each emu's neck pivots at its base and pecks down into the wheat in shots 12, 21 and 22 |
| The farmer's anger and smugness were too small to read | Shot 4 is now a tighter close-up that moves from grief to anger, with a raised fist. Shot 13 moves from anger to a smug look |
| The Lewis gun and ammunition crate were small in the wide shots | Both are enlarged in shots 9 and 18 |

The timings are unchanged from v1, so the narration and music sit where they were. The mix was rebuilt with the same levels.

## The script

262 words, written to be spoken at a steady pace.

> Australian soldiers set up machine guns in a wheat field. The enemy is birds.
>
> It's 1932. The Great Depression has crushed wheat prices, and farmers across Western Australia are struggling. Many of them are war veterans, settled on marginal land by the government. Now thousands of emus are destroying their crops.
>
> The farmers ask for help, so the government sends an army. Its orders are simple: help the farmers. Nobody has planned for birds. One major, a handful of men, two Lewis guns, and ten thousand rounds of ammunition.
>
> The guns open fire. The emus scatter. They are fast and hard to pin down. Then they wander away from the kill zone, and the soldiers chase them across the wheat.
>
> Week after week, the shooting goes on. Thousands of rounds disappear into the dust. And the emus keep moving from field to field, feeding as they go.
>
> With prices collapsed, a lost harvest can mean a lost farm. Every week the wheat falls, and every week the farmers lose more, while the soldiers are still not getting the birds to stop.
>
> Then the major files his report. Nine hundred and eighty-six birds dead, from nearly ten thousand rounds. Ten rounds for every bird.
>
> On the tenth of December, he is recalled. The campaign is over. The farms are still wrecked. The army goes home.
>
> Nobody can say exactly how many birds died in the early days. The official count is the major's own.
>
> So who won? The army has its tally. The farmers have their ruined fields. The emus have the wheat.

### Fact check

This is a true event, but the facts here came from search-result summaries. The main encyclopedia pages could not be fetched from this environment, so the figures (the date, the Depression prices, the veterans on marginal land, two Lewis guns, ten thousand rounds, 986 birds, the recall on 10 December) have **not been checked against primary records**. Verify them before publishing. Nothing in the film is presented as documentary footage.

## Look

The style is the channel's hand-inked cel: thin ink that swells and tapers, flat fills with hard two-tone shade, short ticks and dots for texture, and an old-cartoon finish pass. The palette is wheat gold, cobalt blue, barn red and cream, with the ink in near-black.

| Character | Look |
|---|---|
| **The Major** | cream pith helmet with a mustard band, cobalt tunic with a cream belt and gold buckle, handlebar moustache, small eyes. Recognised by the helmet and moustache |
| **The farmer** | a war veteran, sun-creased face, red shirt with patches, cobalt overall straps, cream hat with a red band. Grief tears in the sad expressions |
| **The emus** | gold feathered body, cobalt legs and neck, a gold eye with a sparkle, a plume of tail feathers |

Each head has eight expressions: neutral, blink, anger, joy, smug, shock, fear and grief.

**Sets.** The wheat field has a sun, clouds, cobalt hills and rows of gold wheat. The farm has a long red-roofed house, a sandbagged gun post, a Lewis gun tripod, a dead acacia and a water tank.

**Props.** The Lewis gun (bipod, butt stock, pan magazine with radial ribs) and the ammunition crate with its peeling "AMMUNITION" label.

![Design sheet: palette, cast, expressions, props and sets](docs/design_sheet.png)

## Shots

22 shots. The table is generated from the shot list in `src/shots.py`, so the timings match the code.

| # | Time (s) | Frame | On screen | Expression | Camera |
|---|---|---|---|---|---|
| 1 | 0.00-3.72 | WIDE | The Major sets up a Lewis gun in the wheat | neutral | slow push-in from the wide |
| 2 | 3.72-7.08 | INSERT | An emu rising out of the wheat | - | push-in on its head |
| 3 | 7.08-12.42 | MED | The veteran farmer looks over his crop | grief | slow drift right |
| 4 | 12.42-16.35 | CU | The farmer's weathered face | grief, then anger (fist raised) | push-in |
| 5 | 16.35-19.45 | WIDE | A flock of emus crosses the wheat | - | drift left with the flock |
| 6 | 19.45-22.65 | MED | The farmer asks the Major for help | neutral / grief | slow push-in on the pair |
| 7 | 22.65-27.16 | CU | The Major | smug | punch-in |
| 8 | 27.16-32.35 | INSERT | The Lewis gun and the ammunition crate | - | slide across the two props |
| 9 | 32.35-37.04 | WIDE | The guns open fire on the wheat | - | quick whip-pan on the flash |
| 10 | 37.04-41.08 | MED | The Major chases the emus through the wheat | anger | tracking shot following him |
| 11 | 41.08-46.34 | INSERT | Dust rising from the spent rounds | - | slow push-in on the dust |
| 12 | 46.34-50.32 | WIDE | The emus feed across the field | - | slow drift |
| 13 | 50.32-53.83 | CU | The farmer | anger, then smug | slow push-in |
| 14 | 53.83-60.72 | WIDE | The farmers watch their wheat fall | grief | drift across the ruined field |
| 15 | 60.72-62.74 | CU | The Major at a typewriter's ring | smug / dry | punch-in |
| 16 | 62.74-69.03 | MED | The Major reads out the figures | dry | push-in |
| 17 | 69.03-71.25 | MED | The Major is recalled; a bugle sounds | grief / flat | slow pull-back |
| 18 | 71.25-75.58 | WIDE | The Major walks away from the wrecked farm | neutral | pull back and reveal the gun post |
| 19 | 75.58-79.36 | CU | The Major, unsure | neutral / blink | slow push-in |
| 20 | 79.36-81.53 | MED | The Major taps his own chest | smug | push-in |
| 21 | 81.53-86.28 | WIDE | The emus win the wheat; the farmers are beaten | - | slow pull-back |
| 22 | 86.28-90.00 | CU | An emu with its beak in the wheat | - | final punch-in |

## How it is made

- **Ink.** One function turns a point list into a filled, variable-width polygon with smoothing, tapered ends and slight wobble. Every line is drawn with it.
- **Cut-out rig.** Each character is built from parts (body, arms, hands, a head per expression) on transparent layers with their own pivots. The soldiers and farmers have separate leg parts, and each emu has separate legs, a body and a neck, so the legs can swing and the neck can peck.
- **Camera.** Push-ins, drifts, punch-ins and pull-backs, with a gentle handheld drift on every shot. Layers move at different depths for parallax.
- **Whips.** Each cut is a 5-frame zoom or blur whip.
- **Finish pass.** Ink softened, colour channels blurred and shifted off-register, bloom, warm tone, a vignette and fine grain. Captions are added after the finish: Fredoka Bold in yellow with a dark outline, timed to the spoken words.
- **Encoding.** One mp4 per shot at CRF 17, joined with stream copy, with the audio muxed last.

## Audio

| Layer | Details |
|---|---|
| Voice | ElevenLabs, voice Arkadius (`O4uxPTtvgxrA0QCLHI1J`), model `eleven_v4`. Pauses trimmed, **not sped up**. Word times come from an ElevenLabs transcript. |
| Music | ElevenLabs `eleven_music_v2_5`, sitting at -15 dB and ducked under the narration. A wheat-wind bed sits under it at -22 dB. |
| Effects | ElevenLabs sound effects: machine gun, emu boom, stampede, bugle, typewriter, a sting, and wheat wind. Effects are limited so none over speech comes within 8 dB of the narration. |
| Mix | Measured by `src/mix.py` into [`docs/mix_report.txt`](docs/mix_report.txt): the voice sits 18.1 dB above the music while speaking. The final mix measures **-15.2 LUFS** with a true peak of **-1.5 dBFS**. |

**Measured, not listened to.** I cannot hear audio in this environment, so the mix is checked by numbers only. Whether it sounds right is a human judgement.

## Layout

```
src/        ink, rig, cast, props, sets, comp, finish, shots, render, walk, mix, audio_prep,
            contact and design_sheet scripts
audio/      vo.wav (narration), words.json (word times), music.mp3, sfx/, final_mix.wav
docs/       script, design sheet, mix report
fonts/      caption font
video/     v1, v2 and v3 share encodes
inked/      v3: the whole film staged with the inked kit, and its own build.sh
build.sh    rebuild v2 from source
```

## Rebuild

Requires `python3` with numpy and Pillow, `rsvg-convert` (librsvg) and `ffmpeg`.

```bash
./build.sh
```

It renders the 22 shots on 4 processes, builds the mix, joins the shots and muxes the audio into `video/emu-war-1932_master.mp4`. The v2 re-render took about 22 minutes on 4 processes. Set `CEL_CACHE=1` to reuse drawn parts from `src/cache/` between runs.

For v3, run `inked/build.sh` instead.

## Known limitations

- The audio mix is measured but not judged by ear.
- The facts are from search summaries and are not checked against primary records.
- The walk cycles and the neck-pecking were checked as still frames, not watched in full motion. Watch the v2 share copy before treating those as done.
- The emus are simplified: one body shape with separate legs and a neck, not feather-level detail.
- Heads are three-quarter drawings that cannot turn.
