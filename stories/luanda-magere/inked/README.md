# Luanda Magere, inked look (v7 and v8)

All 38 shots of the film redrawn in a new way (v7), then every face redrawn (v8). v6 is untouched. The narration, sound mix, captions, cuts and shot lengths are v6's own.

v6 draws each figure as a flat puppet, side-on or front-on. Here each character is a posed 3D body that is never shown. The code traces its outline from the camera, draws it as uneven pen strokes, fills it with flat colour and adds hand-placed marks (faces, muscle lines, ticks, nails, stitches). So a figure can be seen from any angle, limbs can come towards us, and the ground really recedes.

Faces are part of the head, not drawings laid over it. MakeHuman's own expression shapes part the lips, pull the corners and drop the jaw; teeth and tongue are small pieces inside the mouth; eyes, brows and war paint are painted on the skin, so the far eye narrows and a side view joins up by itself. `expr` in `face.py` sets how far each feature can go, so strong acting never breaks a face.

| File | What it does |
|---|---|
| `mh.py` | loads the body, shapes it, poses it (hands and feet go where they are told, elbows and knees follow) |
| `ink3d.py` | finds outlines, folds and colour edges, and draws them as pen strokes |
| `chars.py` | the cast: Luanda, three different Nandi warriors, the bride, elders, villagers; body shapes, palette, costumes |
| `face.py` | faces: expressions and their limits, lips, teeth, eyes, brows, pen lines, sweat and tears |
| `draw.py` | plumes, manes, fleece, wraps, neck rings, shields, spears, cracks, one flat drop shadow |
| `cow.py` | zebu cattle with their own skeleton: walk, graze, gallop, six coats |
| `bg.py`, `room.py` | painted sets: plains, night, village, river, hut lit by its fire, grass from above; cast shadows |
| `acting.py` | poses in the figure's own terms, walk, run, dance, kneel, mouths that follow the narrator's words |
| `bits.py` | camera shake, bouncing and breaking spears, impact stars, dust, blood |
| `scenes1.py`, `scenes2.py`, `scenes3.py` | shots 1 to 12, 13 to 26, 27 to 38 |
| `film.py` | the runner: shot times, whip pans, the dissolve, depth order |
| `render.sh OUT` | renders every frame that is not in OUT yet, on 4 cores |
| `check.py FRAMES OUT` | contact sheets of every frame, and a list of frames that blink |
| `check_hands.py` | measures every arm in every frame and lists wrists that bend too far, arms folded shut, and hands or elbows that snap |
| `join.py FRAMES OUT.mp4` | adds the captions at v6's heights and the sound mix |

Needs Python 3 with numpy, scipy, numba, scikit-image, pillow and opencv-python-headless, plus ffmpeg.

One frame: `python3 film.py shot 13 /tmp/look 1 1 30` draws frame 30 of shot 13 at draft quality.

## What comes from the 12 repos

- **MakeHuman (MPFB2):** the base body, its shape targets, skeleton and weights. Data only, CC0, copied to `data/makehuman/`. None of its GPL code is used.
- **Camera Shakify:** two recordings of a real handheld camera, `data/shake.json`. Data only, CC0.
- **Not used:** MCP for Blender, OpenUSD, Infinigen, BlenderGIS, Gaffer and SAM 3D Objects build or light realistic 3D scenes. MoGe and MMAudio have non-commercial weights. FreeMoCap needs someone filmed doing the moves. HyperFrames edits finished clips.

## Checks done on the full film

- Every frame of every shot looked at on contact sheets (`check.py`).
- Every arm measured in every frame (`check_hands.py`). Wrists are held to a natural bend inside `mh.py`, and a hand on a shaft turns round it to stay comfortable.
- Same 2,037 frames, cuts, caption heights and sound mix as v6. The two soundtracks were compared by sample and match.

## Still short of the reference frames

- Hands are a little stiff, and fingers rarely act on their own.
- Cloth swings and wraps but doesn't crumple.
- Pen lines are drawn by rule, so they lack the small decisions of a hand-inked frame.
