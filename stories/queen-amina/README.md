# Queen Amina

A 67-second short in the inked look of [Luanda Magere v8](../luanda-magere/inked) and [Wanjiru v3](../wanjiru-and-the-rain/inked). It tells of Amina of Zazzau, who took cities for thirty-four years, walled every one of them, and is missing from the older lists of her own city's rulers. Title: **Her City Left Her Off the List of Kings**.

1080x1920, 30 fps. Everything on screen is drawn in code with the [inked film kit](../../inked-kit): no image or video generators, no stock art, no photos.

![One finished, captioned still per shot](docs/contact_sheet.jpg)

| Folder | What it holds |
|---|---|
| `inked/` | the 39 shots, the people, the places and the things in them. `horse.py` is a horse that stands, walks and gallops; `riding.py` is its harness, its padded cloth and the people in the saddle |
| `audio/` | the narration take, the word times, the music, the effects and the final mix |
| `src/` | `audio_prep.py` sets the pauses and word times, `mix.py` makes the final mix |
| `docs/` | the script, the picture sheet and the mix report |

`./build.sh WORK_FOLDER` rebuilds the film. The finished video isn't in the repo, to keep the repo from growing.

## What the story rests on

| In the film | What was found |
|---|---|
| "thirty-four years" | the length of her campaigns in the chronicles |
| "missing from her own city's list of kings" | the older lists of Zazzau's rulers leave her out; a later tradition puts her at 1576 to 1610 |
| "about five hundred years ago" | sources place her anywhere from the 1420s to 1610 |
| the dagger | from recent tellings of her childhood, in her grandmother's care |
| the suitors and the fifty bags of cloth | from recent tellings. None gives her reason, so the film gives none |
| "ten thousand kola nuts" from Nupe | the Kano Chronicle as quoted, and the Chronicle of Abuja |
| "every town she took, she gave a wall" | the Chronicle of Abuja. Not every wall that carries her name today was built in her time |
| "died far from home, still at war" | most say on campaign at Atagara; nobody is sure where that was |
| never called a queen in the narration | whether she ruled is disputed |

The closing lines are written for this film. The six walls in the counting scene are a picture, not a number from a source.

Read for this: A Chronicle of Abuja (1952), Wikipedia (Amina; Kingdom of Zazzau), Encyclopedia.com, Sahelian Times, African History Extra, The Guardian Nigeria, BlackPast and Daily Trust's list of rulers. The Kano Chronicle was read only in quotes.

## What is drawn from sources, and what is our design

- **From sources:** padded armor of quilted cotton for rider and horse, helmets of bound rags with feathers, and the horse's breast band (Smithsonian notes on the guards of Katsina, photographed in 1959); houses and walls of cone-shaped clay bricks, thick at the foot and thin at the top, roof pinnacles, small high windows, large wooden gates and raised patterns on the fronts (African History Extra on Hausa building); cotton woven in narrow strips, indigo and white. Most of what survives of these is from the 1800s and later, so the film shows a later Hausa look for an earlier time.
- **Our design:** every face; Amina's indigo robe, red sash and the white band she wears at every age so that she can be recognised; the kings' robes; the clerk's page. The marks on the page are wavy lines, not writing in any language.

## The words on the picture

"How many walls?" is `NOTES` in `inked/story.py`: something for the viewer to do in the pause after "Count them with me."

## Sound

- **Voice:** Arkadius on ElevenLabs. One take, not sped up; only the pauses were set.
- **Music:** one instrumental made on ElevenLabs for this film. A stretch in the middle is heard twice, to fit the length.
- **Effects:** reused from the other stories here.
- **Not listened to:** the levels were measured ([report](docs/mix_report.txt)), but nobody judged the sound by ear while it was made. The names Zazzau, Nupe and Ganuwar Amina are worth a listen.
