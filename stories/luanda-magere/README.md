# He Couldn't Be Killed Until He Got Married (Luanda Magere, a Luo legend)

A 31-second vertical short: Luanda Magere, the Luo warrior whose flesh was stone, undone by the secret of his shadow.

- **v2 (current):** [`video/luanda-magere_v2_share.mp4`](video/luanda-magere_v2_share.mp4), 31.2 s (1080x1920, 30 fps, H.264 CRF 23 + AAC). The CRF 17 master is rebuilt by `./build.sh`.
- **v1:** [`video/luanda-magere_share.mp4`](video/luanda-magere_share.mp4), 34.8 s

## What changed in v2

| v1 problem | v2 fix |
|---|---|
| 34.8 s, over the 30 s target | Cut the redundant "Arrows snap against his chest" line + insert; voice at 1.15x. Narration 30.2 s |
| Flat graphic backgrounds | Painterly pass on every set layer: smooth sky gradients, crisp sun/moon, aerial haze, light bloom, darkening toward camera, horizontal brush-stroke texture (`src/sets.py: paint`) |
| Stiff hands | Dedicated drawings: pointing hand (elder), fist around the spear shaft (warrior), knife grip (bride), all with forearms |
| Blood beat too small and late | Cut moved to frame centre; slow seep after the cut, gush + pool + long drips on "bleeds", punch-in |
- **Script, design sheet, shot list, contact sheet:** [`docs/`](docs)
- **Voice:** ElevenLabs "Keith Muoki" (East African), eleven_v4; pauses tightened and tempo x1.10 (`src/tighten.py`). Word timings from ElevenLabs Scribe, remapped through the edit.
- **SFX:** 12 ElevenLabs sound effects (`audio/sfx/`), placed on action frames and ducked under the voice (`src/mix.py`), mix at -14 LUFS.

Everything on screen is drawn in code: Python writes SVG ink polygons, `rsvg-convert` rasterises them, Pillow/numpy composite the multiplane camera and the cel finish, ffmpeg encodes. No image or video generators.

The story is a legend: the date, the clan and how the secret is learned vary between tellings, and the Sondu rock's link to Luanda is tradition, not record (see `docs/script.txt`).

