# Inked look, test for shots 7 and 31

A test of a new drawing method for this film. v6 is untouched: nothing outside this folder changed.

v6 draws each figure as a flat puppet, side-on or front-on. Here each character is a posed 3D body that is never shown. The code traces its outline from the camera, draws it as uneven pen strokes, fills it with flat colour and adds hand-placed marks (faces, muscle lines, ticks, nails, stitches). So a figure can be seen from any angle, limbs can come towards us, and the ground really recedes.

| File | What it does |
|---|---|
| `mh.py` | loads the body, shapes it, poses it (hands and feet go where they are told, elbows and knees follow) |
| `ink3d.py` | finds outlines, folds and colour edges, and draws them as pen strokes |
| `chars.py` | body shapes, palette and tick marks for Luanda and the Nandi warrior |
| `draw.py` | faces, plumes, mane, fleece, skirt, belt, spear, one flat drop shadow |
| `bg.py` | the painted plain: sky, escarpment, ground in perspective, scrub, acacias, focus blur |
| `shots.py` | shots 7 and 31 |
| `render.sh` | `./render.sh 7 75 out/` renders on 4 cores |

Needs Python 3 with numpy, scipy, numba and opencv-python-headless.

## What comes from the 12 repos

- **MakeHuman (MPFB2):** the base body, its shape targets, skeleton and weights. Data only, CC0, copied to `data/makehuman/`. None of its GPL code is used.
- **Camera Shakify:** two recordings of a real handheld camera, `data/shake.json`. Data only, CC0.
- **Not used:** MCP for Blender, OpenUSD, Infinigen, BlenderGIS, Gaffer and SAM 3D Objects build or light realistic 3D scenes. MoGe and MMAudio have non-commercial weights. FreeMoCap needs someone filmed doing the moves. HyperFrames edits finished clips.

## Checks

- A planted foot moves less than half a centimetre a frame while it carries the weight.
- The skirt stays outside the legs through the whole walk.
- Every frame of both clips was looked at in contact sheets for snapping and broken joints. That turned up a stray line on the fleece and shadow spots that blinked on and off; both are fixed.
- The clips carry v6's sound mix, captions, caption heights and shot lengths.

## Still short of the reference frames

- Faces change expression but do not yet stretch and squash the way the reference faces do.
- Hands are well shaped but a little stiff.
- Cloth hangs and swings; it does not crumple.
- Only Luanda, one Nandi warrior and the plain exist. The bride, the elder, the villagers, the cattle, the hut, the homestead, the night plain and the river still need building.
