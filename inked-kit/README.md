# Inked film kit

Everything behind the look of [Luanda Magere](../stories/luanda-magere/inked), with its newer v8 faces, ready for another story. You describe the people, the places and the shots. The kit does the bodies, the ink, the faces, the captions and the checks. No image or video generators, nothing paid.

`starter/` is a small finished story, *Baraka and the moon*. Copy it, then change it.

## Set up once

Python 3 and ffmpeg, then:

```
python3 -m pip install -r inked-kit/requirements.txt
```

Run every command from the top of the repo.

## Make a film

**1. Start a story.** This copies the starter to `stories/my-story/inked`, and a blank script to `stories/my-story/docs/script.txt`. Write the script first: [`SCRIPTING.md`](../SCRIPTING.md) has the five steps, and `inked.py script stories/my-story/docs/script.txt` checks them.

```
python3 inked-kit/inked.py new my-story
```

| File | What you change |
|---|---|
| `story.py` | title, length of each shot, whip pans, dissolves, caption heights, words on the picture that nobody speaks (`notes`), sound, font |
| `cast.py` | bodies, faces, clothes |
| `sets.py` | places and things |
| `shots.py` | what happens in each shot |
| `audio/words.json` | each narrated word with its start and end, in seconds. Captions and mouths follow it |

**2. Make a character.** `person()` is the body and face, `look()` is what they wear. Look at them from four sides, with six expressions:

```
python3 inked-kit/inked.py stories/my-story/inked person baraka sheet.png
python3 inked-kit/inked.py shapes nose          # list the body and head shapes you can use
```

- **Body:** mix shapes, such as `"macrodetails/african-male-young": 1`. There are young, old and child bodies, women and men, for three ancestries.
- **Skin, hair, lips:** `colours=dict(skin="#8a4c2b")` changes them for that person only. For a woman, the lips are `lipf`.
- **Face:** `face=dict(...)` places the eyes, nostrils and brows. The mouth is part of the body, so shape it with `mouth/...` shapes. `size=1.15` makes the whole head bigger.
- **Marks:** `face=dict(paint=...)` paints the skin, and `art=` draws a scar or a moustache. The starter has a moustache.
- **Clothes:** `shirt()`, `trousers()`, `cap()`, `shoes()` and wrapped skirts are ready. `grown()` makes any other garment that follows the body.
- **From Luanda Magere:** plumes, mane, neck rings, hoops, fleece and beads are there too. `tests/luanda-magere/cast.py` shows seven more people.
- **From Wanjiru:** `plumes=` can be a list of feathers (angle, length, colour), `hoops=` a list of ear rings, `beads=` a dict with its own rows and colours, `coat=` gives a hide its patches, `apron=` paints a panel on the skirt, a belt can be a list of colours (a girdle of strings), and a `grown()` cloth named `"fleece"` gets a curly edge in its own colour, for hair or wool. `stories/wanjiru-and-the-rain/inked/cast.py` shows ten people, with bead collars made by `grown()`.
- **From Troy:** `grown()` takes `pull=`, a push that turns with the head, for long hair and beards, and `tl=`, the length of its pen ticks. `stories/how-one-priest-cancelled-the-roman-empire/v6/cast.py` uses both, and its `things.py` has lofted shapes (a wooden horse, sea serpents, a ship, an axe) and drawn effects (dust, splashes, chips of wood).

**3. Stage a shot.** A shot is a function of `t`, the seconds since its cut. It returns the camera, the place and who is in it:

```python
@shot(1)
def s1(t, c):
    a = Act(actor("baraka"), x=0, z=0, yaw=20)            # 0 faces us
    a.torso(head=(5, 10 * ease(t, .2, .6), 0))            # tilts in degrees
    a.hand("L", (.4, -.8, .2)).fist("R", (.3, .2, .8))    # out, up, forward from the shoulder, in arm lengths
    a.stand().done()
    face = dict(open=say(start(1) + t), brow=.05, look=(.3, 0))
    cam = Cam((0, 4, 34), (0, 2, 0), 45)                  # where from, looking where, how wide
    return dict(cam=cam, bg=lambda cam: shore().render(cam, t=t), light=(-.4, .6, -1), items=[Fig("baraka", a, face)])
```

An expression is a handful of settings. The ones that move the face furthest have limits built in. Most run from 0 to 1:

| Part | Settings |
|---|---|
| Eyes | `lid` (.05 wide, .25 at rest, 1.1 shut), `look=(across, up)`, `pop` for fright, `squint`, `low`, `tear` (with `trail=1`, tears roll down a wet track) |
| Brows | `brow` up or down (.1 is a lot), `knit` for anger, below 0 for worry, `arch=(his right, his left)` |
| Mouth | `open`, `teeth`, `smile` (below 0 turns it down), `smirk`, `wide`, `round` for "oh", `sneer`, `puff`, `lower=0` hides the lower teeth |
| Extra | `sweat`, `crease` for deeper folds, `stretch` for the whole head |

Strong brows with a quiet mouth read better than everything at once. Close the mouth on someone running, unless they are shouting.

One unit is 10 cm and the ground is `GROUND`. `walk()`, `run()` and `dance()` are ready made, and so are zebu cattle (`cow`), plains, water, huts, a firelit room, dust, camera shake and flying spears. Test frames take a few seconds each:

```
python3 inked-kit/inked.py stories/my-story/inked shot 1 look --at 0,20,40
```

**4. Render.** Uses every core, and only makes the frames that are missing. To redo a shot, delete its frames and run it again.

```
python3 inked-kit/inked.py stories/my-story/inked render frames
```

**5. Check.** Look at every contact sheet. The commands list frames that blink, wrists that bend too far and hands that snap.

```
python3 inked-kit/inked.py stories/my-story/inked check frames sheets
python3 inked-kit/inked.py stories/my-story/inked hands
```

**6. Join** the frames with the captions and the sound:

```
python3 inked-kit/inked.py stories/my-story/inked join frames my-story.mp4
```

## Still made by hand

- **Each shot.** Every pose, camera move and expression is staged in code. This is most of the work.
- **New costumes and places** beyond the ones listed above, and any animal that isn't a zebu.
- **The narration, sound mix and word times.** The kit joins a finished mix and doesn't make one.

## Weak spots

- Teeth with a smile above 0 read as a grin. For effort or anger, put `smile` at about -.6.
- A cap hides raised brows if its `line` is too low.
- Hands are a little stiff, and fingers rarely act on their own.
- Cloth swings and wraps but doesn't crumple. Clothes from `shirt()` and `trousers()` follow the body closely.
- An elbow can sink into the chest when an arm reaches across it. Turn the body, or move the hand away from the chest.
- A shirt goes over trousers. With a skirt, raise its `hem` to about .9 so the two don't overlap.
- The picture is always 1080 x 1920 at 30 frames a second.

## How it is put together

| File in `inkedkit/` | What it does |
|---|---|
| `film.py` | `story()`, shot times, cuts, and how one frame is put together |
| `people.py` | `person()`, `look()`, the palette and `colour()` |
| `faces.py` | everything about faces, and nothing else: expressions and their limits, lips, teeth, eyes, brows. Change how faces look here |
| `draw.py` | clothes, costume pieces, hands, props, colour and shading |
| `mh.py`, `ink3d.py` | posing the hidden 3D body; tracing it as pen lines |
| `acting.py`, `bits.py` | walking, running, talking; shake, dust, impacts |
| `bg.py`, `room.py`, `cow.py` | plains, water and huts; the inside of a hut and grass from above; cattle |
| `captions.py`, `sheet.py` | captions; the character sheet |

`tests/luanda-magere` runs the film's real shots through the kit, with the v8 cast. It uses the shots in `stories/luanda-magere`, or in another copy named by `LUANDA=/path/to/stories/luanda-magere`. After changing the kit, render the same frames before and after, then compare them:

```
python3 inked-kit/inked.py inked-kit/tests/luanda-magere render after --shots 7,24
python3 inked-kit/inked.py same before after
```

The film's own code gives the same frames, except for the small pen marks on cloth and fleece. The kit keeps those in place for a whole shot; the film moves some of them slightly where one batch of frames ends and the next begins.

Luanda Magere keeps its own copy of the code, like every story here, so the finished film always rebuilds the same.

## Where the data comes from

- **MakeHuman (MPFB2), CC0:** the base body, its shapes, skeleton and weights, in `inkedkit/data/makehuman`. None of its GPL code is used.
- **Camera Shakify, CC0:** two recordings of a real handheld camera.
- **Fredoka, SIL Open Font License:** the caption font in `starter/fonts`.
