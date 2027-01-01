# Kintu and Nambi

A 63-second short that loops, in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). It tells the Baganda story of the first man, the daughter of the sky who chose him, and how Death came to live among people.

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| `inked/` | the 34 shots, the people, the places and the things in them |
| `audio/` | the narration take, the word times, the music, the effects and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| `docs/` | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## What the story rests on

This is a living tradition with many versions. The film follows one path through them and says "they say".

| In the film | What was found |
|---|---|
| Kintu, alone with one cow; Nambi comes from the sky and chooses him | the usual opening |
| the food test, and the hole in the floor | the food test is in most versions. The hole is in some; in a 1922 telling, ants carry the food away |
| a pot filled with nothing but dew | in most versions. How the pot gets filled differs, so dripping leaves are our picture of it |
| "A bee landed on the right one" | a bee in most versions, a wasp in one |
| who goes back for the millet | **Differs:** most versions read for this film say Nambi, one says Kintu. The film follows the first |
| Walumbe follows, and hides under the hills | told of the Tanda pits in Uganda, where he is said to have gone into the ground |
| what the film leaves out | in the full story Walumbe causes the deaths of the couple's children, and another brother is sent to catch him. The short doesn't show either |

Read for this: Daily Monitor on the Tanda pits; Rosetta Baskerville, *The King of the Snakes* (1922); USC Digital Folklore Archives; the University of Warsaw's myth survey; Wikipedia; New Vision on barkcloth.

## What is drawn from sources, and what is our design

- **From sources:** barkcloth, worn long by women with a sash and knotted at the shoulder by men; the great domed thatch houses; plantain groves; long-horned cattle.
- **Our design:** every face, the kingdom on the clouds, the cream robes of the sky court, Nambi's hair and headband, and Walumbe, who is drawn as her brother in the colours of night and not as a skeleton.

## The opening and the words on the picture

The take was recorded as "They beat every test the king of the sky could set. Then Death followed them home, because of a chicken." The film plays those two sentences the other way round, without "Then", so Death and the chicken come inside three seconds (`FIRST` in `src/audio_prep.py`). The white words that nobody speaks are `NOTES` in `inked/story.py`: something for the viewer to do, and a last line to share.

## Sound

- **Voice:** Arkadius on ElevenLabs. One take, not sped up; only the pauses were set.
- **Music:** one instrumental made on ElevenLabs for this film. A stretch in the middle is heard twice, to fit the length.
- **Effects:** the bee and Death's arrival were made for this film; the rest are reused from the other stories here.
- **Not listened to:** the levels were measured ([report](docs/mix_report.txt)), but nobody judged the sound by ear while it was made. The names Kintu, Nambi, Ggulu, Walumbe and Buganda are worth a listen.
