# How One Priest Cancelled the Roman Empire

A 62-second "what if" short: what if someone had checked inside the Trojan Horse?
Laocoön survives the serpents, axes the horse open, Troy never burns, Aeneas never sails to Italy, and Rome is never founded.

- **V6 (inked, current)** · [Watch the 30 fps animation](video/priest_v6_inked.mp4) · [34-shot contact sheet](docs/contact_sheet_v6.jpg) · [Rebuild V6](v6/README.md)
- **V5** · [Watch the 30 fps animation](video/priest_v5_inked.mp4) · [34-shot contact sheet](docs/contact_sheet_v5.jpg) · [Rebuild V5](v5/README.md)
- **v4 (3D):** [Watch the finished short](video/priest_v4_inked.mp4) · [34-shot contact sheet](docs/contact_sheet_v4.jpg) · [Rebuild V4](v4/README.md)
- **v3 (inked):** [Watch the finished short](video/priest_v3_inked.mp4) · [Build instructions and shot notes](inked/README.md)
- **v2:** [`video/how-one-priest-cancelled-the-roman-empire_v2.mp4`](video/how-one-priest-cancelled-the-roman-empire_v2.mp4)
- **v1:** [`video/how-one-priest-cancelled-the-roman-empire_v1.mp4`](video/how-one-priest-cancelled-the-roman-empire_v1.mp4)

V1 and V2 are 1080x1920, 30 fps, H.264 CRF 24 share encodes (~37 MB). The CRF 17 masters are ~424 MB, over GitHub's
100 MB file limit, so they are not committed; `./build.sh` rebuilds one from source.

## What changed in v6

All 34 shots are redrawn with the [inked film kit](../../inked-kit), to match Luanda Magere v8 and Wanjiru v3: posed bodies traced in ink, new faces, and painted places that recede. What the legend tells now happens at sunset and by fire, and the "what if" on a clear morning. The narration, sound mix, caption words, cuts and 62-second runtime are V5's.

## What changed in v4

All 34 shots use 3D scenes. The wooden horse rolls on spoked wheels and its belly opens on a hinge. Two sea serpents rise and collide above the ducking priest. Odysseus tumbles onto the sand, and a ship with moving oars and a billowing sail carries the Greeks home. The voyage to Italy crosses a modeled coastline. The original narration, sound mix, caption timing and 62-second runtime carry over.

Run `python3 v4/build.py` from this folder to rebuild the 1080 × 1920 movie. The V3 and V2 builders remain available.

## What changed in v3

Eleven shots use new 3D performances with the shared inked-kit. Thirteen more use matching head drawings on the action rigs so the spear, serpents, axe and crowd cues keep their timing. The opening moves closer to the knuckles and holds the priest in view for the answering knocks. The full cut uses the kit’s caption style and a warmer paper texture. The V2 voice, mix and 34 cuts are unchanged.

The finished MP4 is 1080 × 1920 at 30 fps. Most of the new acting is drawn on twos. Run `python3 inked/build.py` from this folder for V3. The original `build.sh` builds V2.

## What changed in v2
- New, naturally faster ElevenLabs voice take (1.05x instead of 1.17x tempo); every shot re-timed through a word-to-word time warp (`TW` in `src/shots.py`)
- Music bed, ducked under the voice; whooshes only on location changes (58 -> 39 effects)
- Extreme close-up hook on the knuckles, zoom-whip to wide
- Redrawn serpents (girth, wedge head, gums, fangs, fin, belly plates) with splash crowns
- Real axe chop: separate wind-up and strike drawings with overshoot
- Extras get the full eye/mouth kit and one distinct feature each; simplified wide-shot hands
- Night horse as a dark silhouette with a firelight rim; captions break on phrases

## Layout
```
src/        kit.py      ink polygons, fills with hard shade splits, textures, eyes, teeth, hands
            rig.py      cut-out parts (2x layers, pivots, anchors), limbs, wide-shot hands
            cast.py     Laocoön, Priam, Odysseus: 7 heads each, bodies, arms, chop poses
            props.py    horse, serpents, extras, Aeneas, Caesar, FX parts
            sets.py     beach, walls, night, hall, Italy map, Rome (depth layers)
            comp.py     rig assembly + affine compositor
            finish.py   camera, old-cartoon finish pass, captions
            shots.py    the 34-shot list, hung on word times
            render.py   frame renderer, whips, caption chunking, per-shot encode
            mix2.py     v2 audio mix (mix.py = v1, kept for reference)
            contact.py / design_sheet.py / heads.py / lineup.py   review sheets
audio/      vo.wav (v2 voice, trimmed), words.json (word times), music.mp3, sfx/, takes/ (raw + v1), final mixes
docs/       script, shot list, design sheets, contact sheet
fonts/      Fredoka Bold (SIL OFL), caption font
video/      v1 and v2 share encodes
```

## Rebuild
Requires `python3` with numpy + Pillow, `rsvg-convert` (librsvg), and `ffmpeg`.
```bash
./build.sh
```
About 20 minutes on 4 cores. Set `CEL_CACHE=1` to reuse drawn parts from `src/cache/` between runs.

## Credits
- Voice: ElevenLabs v4, "Arkadius - Old Storyteller"; music and sound effects: ElevenLabs
- Caption font: Fredoka by Milena Brandão, SIL Open Font License (see `fonts/`)
- Story notes: the horse, Laocoön and Aeneas are legend, not history (Virgil, *Aeneid* II). Laocoön's two sons are cut for time.
