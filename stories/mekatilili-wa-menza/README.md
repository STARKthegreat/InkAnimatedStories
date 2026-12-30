# Mekatilili wa Menza, the walk back

A 60-second short that loops, in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). Mekatilili led the Giriama of the Kenyan coast against British rule in 1913 and 1914. She was locked up far inland, came home, was caught again and sent north.

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| `inked/` | the 33 shots, the people, the places and the things in them |
| `audio/` | the narration takes, the word times, the music, the effects and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| `docs/` | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## What the story rests on

| In the film | What was found |
|---|---|
| "They locked her up, hundreds of kilometers from home" | arrested October 17, 1913 and sent to the far west of Kenya with Wanje wa Mwadorikola. Most sources say Kisii; one newspaper says Mumias |
| "Within months, she was gone" | she was back home in 1914. **Disputed:** sources say she escaped, was released, or disappeared. The film shows an open door and an empty cell, and doesn't say how she left |
| "She walked all the way back" | the usual telling, more than 700 km. The forest, river and dry plain are our picture of the way |
| the hen and her chicks | a story told by the National Museums of Kenya; the University of Sheffield page dates the meeting to August 13, 1913. The narration says "they say" |
| the kifudu, from village to village, and the oath | recorded. The film doesn't show or describe what the oath involved, only people with raised hands |
| "sent her north, to Kismayu" | arrested again in August 1914 and sent to Kismayu, now in Somalia. It is nearer to Giriama land than Kisii, so the film doesn't say "even farther" |
| "The stories say she came back from there, too" | she was home by 1919. How she got there isn't settled |

Read for this: National Museums of Kenya stories on Google Arts & Culture; University of Sheffield, History Matters; The Open University's Ferguson Centre; Daily Nation; Eastleigh Voice on the hando; Wikipedia.

## What is drawn from sources, and what is our design

- **From sources:** the full, tiered hando skirt, aluminium bracelets, the string of cowries with red, white and blue beads, the reed rattle, the tall trees of the kaya.
- **Our design:** every face. A photo said to show her in prison was reported by a Kenyan newspaper, but it couldn't be opened, so her face here is not a likeness. Also the wrapped tops, the colours that tell the women apart, the shape of the houses, the officer (no real man is meant) the beads left in the cell, and the crowd round the empty place at the end.

She is a real woman with living descendants. The film shows no blood.

## The last line

"Never lock up a woman who knows her way home." is written on the picture at the end and is our own wording, not a quote. It is `NOTES` in `inked/story.py`; take it out there for the film without it.

## Sound

- **Voice:** Keith Muoki on ElevenLabs. Take 2, not sped up; only the pauses were set. One sentence, about Kismayu, was recorded again and set in.
- **Music:** one instrumental made on ElevenLabs for this film.
- **Effects:** hen, door and stamping feet made for this film; the rest reused from Luanda Magere, Wanjiru and the Roman Empire film.
- **Not listened to:** the levels were measured ([report](docs/mix_report.txt)), but nobody judged the sound by ear while it was made. Names like Mekatilili, Giriama, kifudu and Kismayu are worth a listen.
