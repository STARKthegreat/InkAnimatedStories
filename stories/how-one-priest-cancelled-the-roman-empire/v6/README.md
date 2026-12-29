# How One Priest Cancelled the Roman Empire, inked look (v6)

All 34 shots redrawn with the [inked film kit](../../../inked-kit), the look of [Luanda Magere v8](../../luanda-magere) and [Wanjiru v3](../../wanjiru-and-the-rain/inked). V5 and every earlier version are untouched. The narration, sound mix, cuts and shot lengths are V5's own, and the captions carry the same words at the same times, in the kit's caption style.

Each person is a posed 3D body that is never shown: the code traces its outline from the camera, inks it, fills it with flat colour and adds the marks by hand-written rule. The horse, serpents, ships and axe are inked the same way, over soft painted places.

| File | What it holds |
|---|---|
| `story.py` | V5's cuts, whip pans, captions and sound |
| `cast.py` | twelve people: bodies, faces, hair, dress, armour |
| `sets.py` | the beach, Troy (morning, legend, burning), the open sea, Italy and its temples, Priam's hall |
| `things.py` | the horse, sea serpents, ships, axe, spears, shields, goblets, crests, cloaks, dust, splashes |
| `shots.py` | the 34 shots |

## Two worlds, two kinds of light

What the poem tells (shots 11 to 16, 27 and 28) happens at sunset and by fire. What the film imagines happens on a clear morning. The voice says "in the legend"; now the picture says it too.

## Rebuild

From the top of the repo, after the kit's one-time set-up:

```
S=stories/how-one-priest-cancelled-the-roman-empire/v6
python3 inked-kit/inked.py $S render frames
python3 inked-kit/inked.py $S check frames sheets
python3 inked-kit/inked.py $S hands
python3 inked-kit/inked.py $S join frames priest.mp4
```

1,860 frames, about an hour on 4 cores.

## What the pictures rest on

This is a legend set in a real place, so there is nobody to portray truly. Dress and buildings lean on the Late Bronze Age, about 1200 BC, except where a joke needs otherwise.

| On screen | Rests on |
|---|---|
| Laocoön's headband with its hanging ribbons; the spear that stands quivering in the curved belly, and the groan | [Virgil, *Aeneid* II](http://pages.pomona.edu/~cmc24747/sources/vergil/aen_2.htm): Neptune's priest, his sacred headbands, the spear and the echo |
| Two serpents from the sea that wind twice round him, with blood-red on their backs | the same book, where they come over the calm water and circle his waist twice. It gives them blood-red crests; here the red is in the diamonds down the back, so that they read as real snakes. Head, fangs, slit eyes and belly plates follow a viper. His two sons are left out, as in every version of this film |
| A horse of planks with wheels under its feet | the same book: ribs of fir, wheels put under the feet |
| Odysseus's helmet sewn with boar's tusks | *Iliad* 10 gives him one, and [Mycenaean graves](https://en.wikipedia.org/wiki/Military_of_Mycenaean_Greece) have held them |
| Waisted ox-hide shield, scale armour, spears, long oared ships | the same page on Mycenaean arms |
| Troy's sloping limestone wall in short straight stretches, mud-brick above, square towers, flat-roofed houses | [Troy](https://en.wikipedia.org/wiki/Troy), the sixth and seventh cities |
| Knee-length tunics for soldiers, long robes for the king and court, gold ear rings | general accounts of Hittite and western Anatolian dress, Troy's neighbours |
| **Invented or chosen by eye, no source read:** every face, all the colours, the battlements, the city's layout, Priam's gold band and hall, the double axe's shape, the painted shield, guards' crested helmets, the feast, the "VENI VIDI VICI" tablets | |

Caesar, the marble temples and the tablets are a joke about Rome a thousand years later, not a picture of it. The temples stand for the whole city.

## Twelve different people

Nobody here shares a face with anyone in the other two films, and the leads are told apart from far away: Laocoön is tall and gaunt in white with a crimson sash and a long white beard; Priam is broad, in crimson and gold with a square black beard; Odysseus is short and red-bearded in blue; Aeneas is young, in sea green with a saffron cloak. Aeneas runs with his mouth closed.

## Still weaker than the best shots

- Hands are the least convincing part, above all resting hands near the camera.
- Shots 8, 15 and 16 are busy, and in shot 8 the ropes read as stiff.
- Caesar's hair can read as a knitted cap in the half second he is on screen.
- The horse's boards show small dark smudges along some seams.

## Checks

- Every shot looked at in stills across its length, and every frame compared with its neighbours for flickers (`inked.py check`). 28 frames were flagged, ten of them in shot 12, whose groaning boards shake on purpose. Four were looked at closely, frame beside frame, and were fast moves or that shaking, not flickers.
- Every arm measured in every frame (`inked.py hands`): no wrist bent too far. What it lists are fast moves (the recoil in shot 2, the grab in 18, the landings in 20 and 21) and the folded arms of the soldiers in 21.
- 1,860 frames and the same first frame for every shot as V5. The decoded sound is identical to V5's, sample for sample.
- The kit gained two options for this film, a pull for long hair and beards and the length of pen ticks. Test frames of Luanda Magere, the starter film and Wanjiru were rendered before and after and compared.
- The sound was not judged by ear.
