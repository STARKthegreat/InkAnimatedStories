# Fumo Liyongo

A 71-second short in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). It tells the Swahili legend of the giant poet of the coast, the song that broke him out of prison, and the one person who could learn his secret.

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| `inked/` | the 39 shots, the people, the places and the things in them |
| `audio/` | the narration take, the word times, the music, the effects and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| `docs/` | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## What the story rests on

The legend comes from Swahili epic poems and tellings that don't all agree. The film follows one path through them.

| In the film | What was found |
|---|---|
| "His cousin, the Sultan of Pate" | **Differs:** a cousin in the Estonian folklore journal, a brother in Werner, Warsaw and Columbia, both in Wikipedia |
| the song to his mother, the file in the bread, the escape during the dancing | told in the epic and the retellings |
| "His own son" | in every telling read, though Werner says some name a nephew |
| a copper needle in the navel | a needle, nail or spike in most; a copper dagger in one |
| kneeling by the well with his bow ready | the well comes up in three of the tellings; the kneeling pose is in the epic |
| "dead for three days" | three days in Werner, Warsaw and the folklore journal; two in the epic excerpt read for the pictures |
| "promised a princess" | two tellings say he was promised a marriage and royal treatment |
| what the film leaves out | the son is later rejected and dies of remorse, or is killed. When Liyongo lived is given as anywhere from about 800 to the 1600s, so the film names no date |

Read for this: Alice Werner, *Myths and Legends of the Bantu*; the journal *Folklore* (vol. 16) on the Liyongo epic; the University of Warsaw's myth survey; Columbia University on the epic; National Museums of Kenya; Wikipedia. For the pictures: an excerpt of the epic from Oxford University Press; a Northwestern University dissertation on Swahili coast dress; Ibn Battuta on Mogadishu; Wikipedia on Swahili architecture.

## What is drawn from sources, and what is our design

- **From sources:** two seamless cloths for townsmen, one at the waist and one over the shoulder; a single cloth for working men; the ruler's silk turban with gold and his canopy; coral stone houses with carved doors and wall niches; mangrove ceiling poles; the barred prison window.
- **Our design:** every face, the women's wraps, the colours, the guards, the princess's hair and the ribbon that shows his song.
- **Kept out of view:** the needle strike. There is no blood.

## The words on the picture

The white words that nobody speaks are `NOTES` in `inked/story.py`: something for the viewer to do while the narrator says the same thing.

## Sound

- **Voice:** Arkadius on ElevenLabs. One take, not sped up; only the pauses were set.
- **Music:** one instrumental made on ElevenLabs for this film. A stretch in the middle is heard twice, to fit the length.
- **Effects:** the filing of the chain and the bow were made for this film; the rest are reused from the other stories here.
- **Not listened to:** the levels were measured ([report](docs/mix_report.txt)), but nobody judged the sound by ear while it was made. The names Fumo Liyongo and Pate are worth a listen.
