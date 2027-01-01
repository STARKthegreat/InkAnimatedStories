# Sundiata Keita

A 72-second short in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). It tells the Mande epic of the boy who could not stand, the iron rod that bent when he did, and the sorcerer king he drove out of Mali.

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| `inked/` | the 36 shots, the people, the places and the things in them |
| `audio/` | the narration take, the word times, the music, the effects and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| `docs/` | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## What the story rests on

The epic has been carried by the griots of West Africa for about eight centuries, and tellings differ. Sundiata himself is a historical king; the rod, the tree and the spur belong to the epic.

| In the film | What was found |
|---|---|
| "seven years old" | the age in the best known telling; others give other ages |
| the baobab leaves | his mother asks the king's first wife, Sassouma, who mocks her and praises her own son |
| the iron rod | sent for from the smiths; it bends like a bow as he pulls himself up |
| "his half-brother had the throne" | Dankaran Touman, Sassouma's son. The family goes into exile |
| the spur of a white rooster | his half-sister Nana Triban, Sassouma's daughter, brings the secret of Soumaoro's weakness |
| "one scratch" | the arrow grazes Soumaoro's shoulder at Krina and he flees. In the epic he vanishes into a cave at Koulikoro |
| "the people who mocked him are the people who sent for him" | messengers from Mali go out to find him in exile |

Read for this: UC Berkeley's summary of D. T. Niane's telling and the Bartel retelling there, Boston University, Central Oregon Community College, LitCharts, TheCollector and Wikipedia.

## What is drawn from sources, and what is our design

- **From sources:** hunters' dress (a long, wide shirt dyed reddish brown over narrow trousers, with bow and quiver; small leather charms are sewn on such shirts); a clay palace and thatched huts; Soumaoro's seven-storey tower; the king's gold cap, red tunic, stepped seat and umbrella with a golden bird, and the dust people put on their heads before him. That court was described by Ibn Battuta in the 1350s, about a century after Sundiata.
- **Cotton in undyed white and indigo:** the colours of the oldest cloth known from this region, 11th century and later (The Met's notes on Tellem textiles).
- **Our design:** every face, the women's clothes, Soumaoro's horned cap, the look of the palace (closer to later clay buildings of the region), and the red amulet that Sundiata wears at every age so that he can be recognised.

## The words on the picture

The white words "Hold your breath" are `NOTES` in `inked/story.py`: something for the viewer to do while the narrator says the same thing.

## Sound

- **Voice:** Arkadius on ElevenLabs. One take, not sped up; only the pauses were set.
- **Music:** one instrumental made on ElevenLabs for this film. A stretch in the middle is heard twice, to fit the length.
- **Effects:** the groaning iron and the rooster were made for this film; the rest are reused from the other stories here.
- **Not listened to:** the levels were measured ([report](docs/mix_report.txt)), but nobody judged the sound by ear while it was made. The names Sundiata and Soumaoro are worth a listen.
