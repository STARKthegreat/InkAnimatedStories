# He Sold the Eiffel Tower for Scrap, inked look (v3)

All 47 shots redrawn with the [inked film kit](../../../inked-kit), the look of [Luanda Magere v8](../../luanda-magere), [Wanjiru v3](../../wanjiru-and-the-rain/inked) and [Troy v6](../../how-one-priest-cancelled-the-roman-empire/v6). v2 is untouched. George's narration, the six sound effects, the cuts and the length are v2's own, and the captions carry the same words at the same times, in the kit's caption style.

Each person is a posed 3D body that is never shown: the code traces its outline from the camera, inks it, fills it with flat colour and adds the marks by hand-written rule. The tower, the train, the money and the papers are inked the same way, over soft painted places.

| File | What it holds |
|---|---|
| `story.py` | v2's cuts, whip pans, captions and sound |
| `cast.py` | ten people: bodies, faces, suits, hats |
| `sets.py` | Paris by evening, day and night, the Crillon, the hotel salon, the forger's room, a Vienna café, two offices, a prison ward, table tops |
| `things.py` | the tower, bar by bar; money, letters, newspapers, cards, the seal, pens, a telephone, a balance, handcuffs |
| `shots.py` | the 47 shots, with the train, the suitcase and the bed |
| `audio/mix.m4a` | the sound track of the v2 film, taken out unchanged |

## A seller with no face

v2 let calling cards and hands stand in for the seller. v3 keeps that idea. Lustig is a pearl-grey suit, a homburg, white gloves and a back. His brim, his card or the edge of the picture hides him, down to the hospital pillow. The buyer is the opposite: every thought shows on him.

The buyer keeps what v2 gave him: bowler, gold spectacles, black moustache, teal suit, red bow tie.

## Rebuild

From the top of the repo, after the kit's one-time set-up:

```
S=stories/he-sold-the-eiffel-tower-for-scrap/v3
python3 inked-kit/inked.py $S render frames
python3 inked-kit/inked.py $S check frames sheets
python3 inked-kit/inked.py $S hands
python3 inked-kit/inked.py $S join frames eiffel.mp4 --crf 20
```

2,370 frames, about an hour and a half on 4 cores. The lettering on the papers uses FreeSerif and DejaVu Serif, or Caladea where they are missing.

## What the pictures rest on

| On screen | Rests on |
|---|---|
| The tower is yellow-brown, not today's brown | [the tower's own page on its paint](https://www.toureiffel.paris/en/the-monument/painting-eiffel-tower): yellow-brown from 1907 to 1947 |
| Floors at 57, 115 and 276 metres, legs 25 metres wide at the foot | [the tower's key figures](https://www.toureiffel.paris/en/the-monument/key-figures) |
| An arcade with gilded fans round the first floor, gone today | [an essay on the tower's changes](https://nonsite.org/the-ornamented-eiffel-tower/) that dates its removal to 1937 |
| The Crillon, forty-seven names, "Robert V. Miller", counterfeit hundred-dollar notes, March 11, 1947, Springfield, "apprentice salesman" | [Smithsonian magazine](https://www.smithsonianmag.com/history/man-who-sold-eiffel-tower-twice-180958370/) |
| The dealer from outside the city's business circle, the bribe, the second sale reported to the police, pneumonia | [Victor Lustig on Wikipedia](https://en.wikipedia.org/wiki/Victor_Lustig) |
| A telephone with no dial | [a report on the Carnot exchange](https://www.histelfrance.fr/storage/2025/07/1928.09.22ReportageMiseEnServiceCarnotRotary7A1LMTsup.pdf): Paris had its first dial exchange in September 1928 |
| Blue and rose banknotes | [Banque de France](https://www.banque-france.fr/en/colour): its first note in several colours, 100 francs, came out in 1910 with a blue and gold frame. The note here is made up |
| **Invented or chosen by eye, no source read:** every face, all the suits and colours, the police uniform, the rooms, the Crillon's proportions, the train and its board, the letters, cards, deeds, newspapers and the certificate's layout | |

The papers are illustrated props, not copies of real ones. The certificate is in English here because he died in Missouri; v2's was in French.

## Ten different people

Nobody here shares a face with anyone in the other films. The five dealers are told apart by their hats alone, which is how shot 14 introduces them: a top hat, a flat cap, a bowler, a boater and a brown homburg. Lustig and both policemen run with their mouths closed.

## Still weaker than the best shots

- Hands are the least convincing part, above all resting hands near the camera.
- Shot 41 lasts under a second, so the chase is only a glimpse.
