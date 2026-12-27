# Luanda Magere, inked look (v7 candidate)

All 38 shots of the film redrawn in a new way. v6 and everything outside this folder are untouched. The narration, sound mix, captions, cuts and shot lengths are v6's own.

v6 draws each figure as a flat puppet, side-on or front-on. Here each character is a posed 3D body that is never shown. The code traces its outline from the camera, draws it as uneven pen strokes, fills it with flat colour and adds hand-placed marks (faces, muscle lines, ticks, nails, stitches). So a figure can be seen from any angle, limbs can come towards us, and the ground really recedes.

Faces are not only redrawn, the head itself changes shape: the jaw drops, corners of the mouth pull, eyes pop to different sizes, the skull stretches and squashes, and old faces fold.

| File | What it does |
|---|---|
| `mh.py` | loads the body, shapes it, poses it (hands and feet go where they are told, elbows and knees follow) |
| `ink3d.py` | finds outlines, folds and colour edges, and draws them as pen strokes |
| `chars.py` | the cast: Luanda, Nandi warriors, the bride, elders, villagers; body shapes, palette, costumes |
| `draw.py` | faces, plumes, manes, fleece, wraps, neck rings, shields, spears, cracks, one flat drop shadow |
| `cow.py` | zebu cattle with their own skeleton: walk, graze, gallop, six coats |
| `bg.py`, `room.py` | painted sets: plains, night, village, river, hut lit by its fire, grass from above; cast shadows |
| `acting.py` | poses in the figure's own terms, walk, run, dance, kneel, mouths that follow the narrator's words |
| `bits.py` | camera shake, bouncing and breaking spears, impact stars, dust, blood |
| `scenes1.py`, `scenes2.py`, `scenes3.py` | shots 1 to 12, 13 to 26, 27 to 38 |
| `film.py` | the runner: shot times, whip pans, the dissolve, depth order |
| `render.sh OUT` | renders every frame that is not in OUT yet, on 4 cores |
| `check.py FRAMES OUT` | contact sheets of every frame, and a list of frames that blink |
| `join.py FRAMES OUT.mp4` | adds the captions at v6's heights and the sound mix |

Needs Python 3 with numpy, scipy, numba, scikit-image, pillow and opencv-python-headless, plus ffmpeg.

One frame: `python3 film.py shot 13 /tmp/look 1 1 30` draws frame 30 of shot 13 at draft quality.

## What comes from the 12 repos

- **MakeHuman (MPFB2):** the base body, its shape targets, skeleton and weights. Data only, CC0, copied to `data/makehuman/`. None of its GPL code is used.
- **Camera Shakify:** two recordings of a real handheld camera, `data/shake.json`. Data only, CC0.
- **Not used:** MCP for Blender, OpenUSD, Infinigen, BlenderGIS, Gaffer and SAM 3D Objects build or light realistic 3D scenes. MoGe and MMAudio have non-commercial weights. FreeMoCap needs someone filmed doing the moves. HyperFrames edits finished clips.
