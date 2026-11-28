# How One Song Brought Wanjiru Back From the Earth  (work in progress)

A 40-second legend short (Kikuyu oral tradition): during a drought the elders decide on a sacrifice, Wanjiru sinks into the earth,
the rain comes, and a young warrior who loves her chants her back out.

**Status:** finished. 40 s, 20 shots, Arkadius voice + music bed + effects. Share copy: `video/how-one-song-brought-wanjiru-back-from-the-earth.mp4`.

- Script: 129 words (see `docs/script.txt`)
- Design sheets: `docs/design_sheet_cast.png`, `docs/design_sheet_sets.png`
- Locked palette: periwinkle blue, orange-red skin, pale lilac, ochre, green (green only after the rain)
- Audio: `audio/vo.wav` (Arkadius take, fit to 40 s), `audio/music.mp3`, `audio/sfx/`, `audio/final_mix.wav`; `audio/takes/` keeps the other takes

Source is in `src/` (shared ink kit with the Troy short, plus a new cast, props and sets).
The legend's sources are secondary; see the fact-check notes in `docs/script.txt`.

## Rebuild
Needs python3 (numpy, Pillow), `rsvg-convert` and `ffmpeg`. From `src/`: `python3 render.py ../shots_out <shot indexes>` (4 processes in parallel is fine),
`python3 mix.py`, then join `shots_out/shot*.mp4` with the concat demuxer and mux `audio/final_mix.wav`. The 304 MB master is not committed (over GitHub's 100 MB limit).
