# Mwindo

A 67-second short in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). It tells the Nyanga epic of the newborn who could walk and talk, the father who tried to bury him, and what the boy did when he came back.

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| `inked/` | the 37 shots, the people, the places and the things in them |
| `audio/` | the narration take, the word times, the music, the effects and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| `docs/` | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## What the story rests on

The epic comes from the Nyanga people of the forests in eastern Congo. The tellings read for this film don't agree on everything.

| In the film | What was found |
|---|---|
| "only daughters" | in every telling, but for different reasons: a prophecy, fear of any successor, or the bride wealth daughters bring. The film gives no reason |
| the birth | from a finger, a navel or his mother's side. The film leaves it out |
| the spears, the grave, the drum | told in the epic; the drum goes into a river in most tellings, a lake in one |
| "with lightning" | the lightning burns the village and its people die, and Mwindo brings them back to life later. The film shows only the lightning |
| "shared the throne" | in two of the sources; Wikipedia seats the father beside Mwindo as a prisoner |

Read for this: Columbia University on the Mwindo epic; Encyclopedia.com; Wikipedia; a transcript of Crash Course World Mythology. The full 1969 translation by Biebuyck and Mateene, which is behind most of them, could not be opened. For the pictures: Daniel Biebuyck's introduction on Nyanga life (University of California Press), his article on the *mumbira* rite, and 101 Last Tribes.

## What is drawn from sources, and what is our design

- **From sources:** mountain rainforest, hilltop villages, plantain groves, funnel-shaped drums, water jars; the fly whisk and the long rope that Mwindo carries in the epic.
- **Our design:** the clothes, because no good source for everyday Nyanga dress was found; also every face, the house walls, the colours, the big closed drum and the land of the dead.
- **Kept out of view:** no child is shown in the ground. The grave is a mound, and then small footprints leading away from it.

## The words on the picture

The white words "Double tap" are `NOTES` in `inked/story.py`: something for the viewer to do while the narrator says the same thing.

## Sound

- **Voice:** Arkadius on ElevenLabs. One take, not sped up; only the pauses were set.
- **Music:** one instrumental made on ElevenLabs for this film. A stretch in the middle is heard twice, to fit the length.
- **Effects:** the drum knocks and the splash were made for this film; the rest are reused from the other stories here.
- **Not listened to:** the levels were measured ([report](docs/mix_report.txt)), but nobody judged the sound by ear while it was made. The names Mwindo and Nyanga are worth a listen.
