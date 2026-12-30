# Sango

A 75-second short in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). It tells of Sango, king of Oyo, who had a charm that could call a storm and tried it on his own house. Title: **He Aimed the Lightning at His Own House**.

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| `inked/` | the 40 shots, the people, the places and the things in them. `MOVES` in `shots.py` is what the camera does in each shot |
| `audio/` | the narration take, the word times, the music, the effects and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| `docs/` | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## What the story rests on

| In the film | What was found |
|---|---|
| "he is the one who aimed it" | Samuel Johnson's telling: he chose his own house for the first test of the charm |
| "For seven years he fought", fire from his mouth | Johnson and the other tellings read |
| "his family was inside" | many of his wives and children in Johnson, all of them in another telling |
| he gives up the throne and walks out | Johnson. In other tellings two generals, or a rival chief, turned the people against him |
| "His friends turned back, one by one" | Johnson |
| "He never came home" | most tellings say how he died. The film leaves it out |
| "He is the thunder" | what his followers believe, told as their belief |
| "from Nigeria to Brazil" | he is honoured today in Nigeria, Benin, Brazil, Cuba and beyond |
| no number for his place among the kings | sources say third or fourth |

The closing lines are written for this film. Nobody is shown hurt.

Read for this: Samuel Johnson's account (University of Utah), Yoruba Legends (Sacred Texts), Encyclopedia of African Religion, Mythopedia, Wikipedia, The Guardian Nigeria.

## What is drawn from sources, and what is our design

- **From sources:** clay walls under deep thatch, carved veranda posts and granite hills with split boulders (nineteenth century visits to Old Oyo); red and white cloth, the brass crown, the double axe and the bata drums that go with Sango; wide strip-woven gowns and caps for his friends. Most of these descriptions are much later than the king they are used for.
- **Our design:** every face; the crown's exact shape; the charm, a small horn bound in red; the figure of storm cloud; the dancers' dress and the streets behind them.

## The words on the picture

"Cover your ears" is `NOTES` in `inked/story.py`: something for the viewer to do just before the strike.

## Sound

- **Voice:** Arkadius on ElevenLabs. One take, not sped up; only the pauses were set.
- **Music:** one instrumental made on ElevenLabs for this film. Part of it is heard twice, to fit the length.
- **Rain:** a rain and thunder recording Emmanuel supplied (`audio/sfx/rain_thunder.mp3`).
- **Thunder:** three sounds made on ElevenLabs for this film. Each is left to roll out whole.
- **Other effects:** reused from the other stories here.
- **Mix:** effects dip slowly under the voice, never syllable by syllable: that chopped the storm into scratches in an early version. Levels are in the [report](docs/mix_report.txt). The names Sango and Oyo are worth a check by a Yoruba speaker.
