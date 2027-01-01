# Koitalel arap Samoei and the fake truce

A 45-second short that loops, in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). Koitalel led the Nandi of Kenya against the British from about 1895. In October 1905 a British captain invited him to a truce meeting and killed him there.

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| [`inked/`](inked) | the 27 shots, the people, the places, and what their dress rests on |
| `audio/` | the narration takes, the word times, the music, the effects and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| [`docs/`](docs) | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## What the story rests on

| In the film | What was found |
|---|---|
| "They say his father foretold an iron snake" | Nandi tradition. Most tellings give the prophecy to his father, Kimnyole. One National Museums of Kenya story gives it to Koitalel |
| "for ten years" | he was leading by 1895 and was killed in 1905. Sources say ten, eleven or twelve |
| the railway raids, the wires and the iron | recorded. No burned railway lines were found, so none are shown |
| "a British captain" | Richard Meinertzhagen of the 3rd King's African Rifles, a captain since February 1905. The narration doesn't name him |
| "a fake truce" | a truce meeting on October 19, 1905, at Ketbarak. Five men a side had been agreed, and about 75 to 80 rifles were nearby |
| the handshake, and the captain firing first | Nandi accounts, widely repeated. **Disputed:** Meinertzhagen claimed self-defence and said Koitalel's party was armed. A third inquiry cleared him |
| "They took his life to break his people" | the railway had reached the lake in 1901, four years earlier, so the film doesn't say he was killed to finish it |

Read for this: National Museums of Kenya stories on Koitalel and Kimnyole; Al Jazeera (2024) on the search for his skull; Ukombozi Review and The Standard on Koitalel; History Reclaimed for the British account; Wikipedia. Not reached: Hollis's 1909 book on the Nandi, and Matson's history of the resistance.

He is a real man with living descendants, and his family is still asking Britain to return his head. The film shows no blood and doesn't show or mention that. The killing is drawn as black shapes on red.

## The last line

"When they can't beat you, they offer you peace." is written on the picture at the end and is our own wording, not a quote. It is `NOTES` in `inked/story.py`; take it out there for the film without it.

## Sound

- **Voice:** Keith Muoki on ElevenLabs, the Luanda Magere narrator. Take 1 of 2, not sped up; only the pauses were set.
- **Music:** one 45-second instrumental made on ElevenLabs for this film.
- **Effects:** train, shot, volley and wire made for this film; the rest reused from Luanda Magere, Wanjiru and the Roman Empire film.
- **Not listened to:** the levels were measured ([report](docs/mix_report.txt)), but nobody judged the sound by ear while it was made. Names like Koitalel and Samoei are worth a listen.
