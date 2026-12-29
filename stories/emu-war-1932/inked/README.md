# The Emu War, v3: the inked film

The whole film staged again with the [inked film kit](../../../inked-kit). The narration, script, music and effects are v2's, untouched; only the pictures and the cuts are new.

1080x1920, 30 fps, 90.0 s, 37 shots. Everything is drawn in Python: no image or video generators, photos or stock art. The people are invented; none is a likeness of a real person.

![One finished, captioned still per shot](../docs/contact_sheet_v3.jpg)

## Rebuild

```bash
pip install -r inked-kit/requirements.txt
```

```bash
stories/emu-war-1932/inked/build.sh
```

It draws every missing frame on 4 processes, then joins them with captions and sound. Expect well over an hour on 4 cores. It can be stopped and started again: finished frames are kept in `shots_out/`. To redo one shot, delete its frames and run it again.

To look at a few frames of one shot (here shot 8, frames 4, 14 and 38), run this from the top of the repo:

```bash
python3 inked-kit/inked.py stories/emu-war-1932/inked shot 8 look --at 4,14,38
```

## Files

| File | What it holds |
|---|---|
| `story.py` | Cut times, taken from the first word of each line, plus captions, transitions and the sound file |
| `cast.py` | The major, gunner, sergeant and two farmers: bodies, faces, uniforms, hats and boots |
| `emu.py` | The emu: body, skeleton, feathers, eye and crest, and how it stands, feeds, walks and runs |
| `wheat.py` | The wheat, in rows that sway and can be trampled |
| `props.py` | Lewis gun, crates, .303 rounds, signs, papers, typewriter, windmill, fence |
| `sets.py` | Day, dawn, dusk, night, the farm and the map |
| `stagecraft.py` | Shared camera work, the gun nest, spent cases, and the four stock expressions |
| `shots1.py` to `shots3.py` | Shots 1 to 12, 13 to 25 and 26 to 37 |
| `audio/words.json` | When each word is spoken |

## Shots

| # | Narration | Picture |
|---|---|---|
| 1 | Australian soldiers set up machine guns in a wheat field. | The army's gun nest on ammunition crates; push in |
| 2 | The enemy is birds. | An emu's deadpan stare rises from the wheat |
| 3 | It's 1932. The Great Depression has crushed wheat prices, | The farmer's grain runs through his fingers |
| 4 | and farmers across Western Australia are struggling. | A map of Australia; farms spring up in the wheat belt |
| 5 | Many of them are war veterans, | The farmer salutes with his medals on |
| 6 | settled on marginal land by the government. | He hoes dry ground beside a broken fence |
| 7 | Now thousands of emus | A wall of emus walks at the camera at sunrise |
| 8 | are destroying their crops. | An emu tears up a beakful of wheat |
| 9 | The farmers ask for help, | The farmer shakes his fist; push in on his rage |
| 10 | so the government sends an army. | Soldiers march up behind the farmer; push in on his smug face |
| 11 | Its orders are simple: help the farmers. | The major lifts one finger: simple |
| 12 | Nobody has planned for birds. | The major and an emu, nose to beak |
| 13 | One major, a handful of men, | The whole army, in one frame |
| 14 | two Lewis guns, and ten thousand rounds of ammunition. | Two guns, then crates and rounds rain down |
| 15 | The guns open fire. | The gunner fires over the wheat |
| 16 | The emus scatter. | The flock breaks in every direction |
| 17 | They are fast and hard to pin down. | Tracking beside a sprinting emu |
| 18 | Then they wander away from the kill zone, | The birds stroll past the KILL ZONE sign |
| 19 | and the soldiers chase them across the wheat. | The soldiers run after them |
| 20 | Week after week, the shooting goes on. | The gun still firing at dusk |
| 21 | Thousands of rounds disappear into the dust. | Spent cases pile up |
| 22 | And the emus keep moving from field to field, feeding as they go. | The flock walks and feeds |
| 23 | With prices collapsed, a lost harvest can mean a lost farm. | The farmer hammers in a FOR SALE sign |
| 24 | Every week the wheat falls, and every week the farmers lose more, | Emus eat while the farmer shouts |
| 25 | while the soldiers are still not getting the birds to stop. | An emu takes the sleeping sergeant's hat |
| 26 | Then the major files his report. | The major types by lantern light |
| 27 | Nine hundred and eighty-six birds dead, from nearly ten thousand rounds. | He presents the report |
| 28 | Ten rounds for every bird. | Ten rounds in a row; an emu inspects them |
| 29 | On the tenth of December, he is recalled. | The telegram arrives |
| 30 | The campaign is over. The farms are still wrecked. | Emus wander the empty farm |
| 31 | The army goes home. | The army walks into the sunset between two emus |
| 32 | Nobody can say exactly how many birds died in the early days. | A shrug from all three |
| 33 | The official count is the major's own. | The major adds to his own tally |
| 34 | So who won? | The major and the farmer glare; an emu rises between them |
| 35 | The army has its tally. | He holds up 986 and grins |
| 36 | The farmers have their ruined fields. | The farmer kneels in the stubble with one stalk |
| 37 | The emus have the wheat. | An emu in the lost hat, chewing |

## Checks

| Check | Result |
|---|---|
| Length | 2,700 frames, 90.0 s, sound the same length |
| Motion | 99.8% of frames differ from the one before (mean change over 0.6 of 255 at 135x240); 5 near-still frames, in shots 3 and 4 |
| Flicker | 31 brief blinks flagged in the first full render, the largest 1.8% of the picture. The six strongest were viewed and were fast movement. After nine shots were redrawn, six smaller ones (0.6% or less) were flagged in those shots |
| Hands | No bent wrists. Some tightly folded arms and quick elbow moves remain in shots 6, 23 and 24 |
| Captions | One still per shot viewed; raised in shot 18 and lowered in shot 27 to clear the sign and the report |
| Loudness of the share copy | -15.3 LUFS, peak -1.0 dBFS |

## Known weak spots

- The mix was measured in v2 but never judged by ear, and v3 reuses it. Its effects were placed for v2's 22 shots, so some may land a little off the new cuts.
- The film was checked as stills and contact sheets, not watched as moving video.
- Emus deep in the wheat are partly hidden by it, so the feeding in shot 24 reads less clearly than in shots 8 and 22.
- The trees come from the kit's set drawing and look more like African acacias than Australian ones.
