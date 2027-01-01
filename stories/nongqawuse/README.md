# Nongqawuse

An 81-second short in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). It tells of the Xhosa cattle killing of 1856 and 1857, and of the girl who has been blamed for it. Title: **A Girl Told a Nation to Kill Its Cattle. Why Did They Listen?**

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| `inked/` | the 35 shots, the people, the places and the things in them. `herd.py` draws the crowds and the herds |
| `audio/` | the narration take, the word times, the music and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| `docs/` | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## This is real history

People alive today are descended from those who starved. **Please have a Xhosa reader check the script, the pictures and the name before it is posted.**

- Nobody is shown being killed, starving or dead, and no animal is shown being killed. The herds turn to outlines and are gone; the famine is an empty village, a pot on its side and a long road.
- The film doesn't blame her. It says the cattle were already dying, that the governor gave food to those who would leave and work, and who got the land.

## What the story rests on

| In the film | What was found |
|---|---|
| "about fifteen" | 15 or 16 in most sources. A newer translation of the Xhosa account has "young maidens" |
| "a cattle sickness has come in on a ship from Europe" | lungsickness, landed at Mossel Bay in 1853 with bulls on a Dutch ship |
| "two thousand five hundred cattle. A hundred were left." | one chief's losses to the sickness, from the histories read |
| "two strangers spoke to her, by the river" | her own account, at the mouth of the Gxarha. The younger girl with her was Nombanda |
| "the sun to rise red" | the day set was February 18, 1857 |
| "About forty thousand people starved" | most sources. One page says 30,000 |
| "offered food to those who would leave and work for the colony" | Governor George Grey held back other relief |
| a plot by the governor | some believe it. J. B. Peires, who wrote the main history, found no plot on either side, so the film doesn't claim one |

The question and the closing lines are written for this film.

Read for this: J. B. Peires (Journal of African History, 1987), Bradford and Qotole on Gqoba's Xhosa account, South African History Online (Nongqawuse, the cattle killing, Sir George Grey), Wikipedia, an essay from Notre Dame, and two opposing pieces in the Daily Maverick.

## What is drawn from sources, and what is our design

- **From sources:** dome houses thatched to the ground, sometimes in pairs; thorn-brush cattle folds; gardens on the slopes; blankets and hides rubbed with red ochre, long skirts with dark braid, blue and white beads; a leopard hide and an ivory arm ring for a chief; oval hide shields.
- **Our design:** every face; which person wears what; the strangers, kept in shadow because nobody else saw them; the governor, who isn't a likeness of George Grey; the ship; the farmhouses. The girl is the only one in true red.

## Sound

- **Voice:** Arkadius on ElevenLabs. One take, not sped up; only the pauses were set. Her name has a click in it, and we can't judge how he says it.
- **Music:** one instrumental made on ElevenLabs for this film, heard twice and a bit to fit the length.
- **Effects:** reused from the other stories here.
- **Mix:** effects dip slowly under the voice. Levels are in the [report](docs/mix_report.txt).
