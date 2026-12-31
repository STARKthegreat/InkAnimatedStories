# You're the Only Surgeon on Board. You're Not a Doctor. (1951, through your eyes)

A 99-second short that puts the viewer inside the head of Ferdinand Demara, the man who served as a navy surgeon in the Korean War without ever having been a doctor. It is the second-person version of [The fake surgeon](../the-fake-surgeon): same true story, new script, and a new way of looking.

- **Film:** [`video/you-are-the-fake-surgeon_share.mp4`](video/you-are-the-fake-surgeon_share.mp4), 99.1 s, 55 shots, 65 MB, narration, music and effects
- **Script, shot list, contact sheet and mix report:** [`docs/`](docs)
- **YouTube package:** [`docs/youtube.md`](docs/youtube.md), with title, description, tags, pinned comment and cover

1080x1920, 30 fps, H.264, AAC audio. The CRF 18 master is not committed; `./build.sh` rebuilds it.

Everything on screen is drawn in code (Python and numpy, encoded with ffmpeg). No image or video generators, no stock art, no photos. Demara died in 1982 and is a caricature here, not a likeness. We could not confirm whether the real Dr Cyr is still alive, so his face is never shown: he is seen from behind, or hidden by a newspaper.

![Contact sheet: one finished still per shot](docs/contact_sheet.jpg)

## Check these before publishing

- **Open the sources.** The facts were checked against **web-search summaries** only; the pages were blocked from the environment this was made in.
- **The shocked sound** (0:05, 0:28, 1:18) is a file supplied by the user. Its licence is unknown.
- **"They say not one patient died"** is worded as hearsay on purpose. It is repeated in popular accounts, not confirmed.
- **Do not post it back to back with the first film.** They tell the same story and share 34 shots. Leave a few weeks between them.

### Fact check

| In the film | Found |
|---|---|
| He operated on wounded men on a ship at sea | Supported: HMCS Cayuga, off Korea, about 16 combat casualties |
| "You've never been a doctor", "You never went to medical school" | Supported. He had passed a basic US Navy medical course years before |
| Dr Joseph Cyr was a real doctor and a friend, back in Canada | Supported (New Brunswick) |
| Walked into a navy office and walked out an officer | Supported: Saint John, March 1951, surgeon-lieutenant |
| The only surgeon on board | Supported |
| Pulled the captain's bad teeth, guessed the dose, was thanked next morning | Supported |
| Read a surgery textbook in his cabin after the wounded arrived | Supported |
| Newspapers reported him, and the story reached Dr Cyr | Supported. Sources differ on who saw it first, Cyr or his mother |
| A message told the ship; the captain at first would not believe it | Supported |
| Thrown out by the navy and walked to the border | Supported. Sources differ on whether there was a court, so the film does not say |
| "This actually happened in 1951" (closing card) | Supported: the wounded, the newspapers and his unmasking all fall in 1951 |
| The panic, the swagger with the pliers, everyone staring, the captain's look, the bench in the snow, the torn message | Our staging, not claims |
| The newspaper's name, its layout and the wording of the message on paper | Invented |

Sources to read: [The Great Impostor, friends-amis.org (PDF)](https://friends-amis.org/wp-content/uploads/2020/10/FS41_TheGreatImpostor.pdf), [Naval and Military Museum](https://navalandmilitarymuseum.org/?p=1812), [The Canadian Encyclopedia](https://thecanadianencyclopedia.ca/en/article/mpsb-leonard-scotty-wells), [TIME](https://content.time.com/time/subscriber/article/0,33009,889381,00.html), [Phys.org (PDF)](https://phys.org/news/2019-08-great-impostor.pdf), [We Are The Mighty](https://www.wearethemighty.com/articles/impostor-pretended-navy-surgeon-korean-war/), [Coffee or Die](https://www.coffeeordie.com/ferdinand-demara-greatest-impostor), [War History Online](https://www.warhistoryonline.com/war-articles/imposter.html), [Wikipedia](https://en.wikipedia.org/wiki/Ferdinand_Waldo_Demara).

## The idea

The first film watched Demara. This one makes you be him. Two kinds of picture take turns:

- **Your eyes** (15 shots): what you see, with your own two hands in view and the black rims of your round glasses round the picture. Everyone looks straight at you.
- **Your face:** what the crew see (calm), and what only you know (panic).

**Your hands tell the story.** They shake over the soldier (1), come up empty when nobody knows what to do (31), are steady when you operate (37), hold the choice (47-48), and shake again at the end (52-54).

**The held question.** After "What do you do?" the voice and the music stop for a second and a half. There is only a heartbeat, and the faces press closer.

## How it was written

The five steps in [`SCRIPTING.md`](../../SCRIPTING.md).

| Step | Here |
|---|---|
| Only us | You are the impostor. The crew see your calm face; only you know about the panic behind it |
| A feeling you know | Everyone at work thinks you know what you're doing |
| Something to do | You have a secret. A like keeps it; "confess" tells the captain |
| Clash | You are about to do surgery, and you have never been a doctor |
| Left open | There was no other surgeon on board. Would you do it again? |

## The script

The full text, with its sources and the three openings offered, is in [`docs/script.txt`](docs/script.txt).

> You're about to do surgery on a soldier at sea. You've never been a doctor a day in your life!
>
> So you keep your face calm because everyone is watching.
>
> Your name is Ferdinand Demara. Your badge says Doctor Joseph Cyr. He's a real doctor, he's your friend, and he's back in Canada with no idea you're using his name.
>
> You know that feeling, when everyone at work thinks you know what you're doing? Yours is worse. You never went to medical school. You took his papers, walked into a navy office, and walked out an officer.
>
> Now it's the Korean War, and you're the only surgeon on board.
>
> Your first patient is the captain. Bad teeth. How much painkiller? You don't know, so you guess. And pull. Next morning, he thanks you. Now you're confident you can pull this off!
>
> Then the wounded arrive. Every head turns to you. What do you do?
>
> You shut yourself in your cabin, open a surgery textbook, and read fast. Then you pick up the knife. Take a deep breath and begin operating.
>
> They say not one patient died.
>
> You're so good, you make the newspapers. And that's the problem. Because in Canada, the story reaches your friend, Doctor Cyr.
>
> A message comes to the ship. Your surgeon is a fake. The captain looks at you.
>
> Like this to keep your secret. Comment "confess" to tell him.
>
> He refuses to believe it. But the navy throws you out, and Canada walks you to the border.
>
> Now go back to that table. There's no other surgeon on board. Would you do it again?

On screen only, after the last word: **This actually happened in 1951.**

## The cast

The people are the ones designed for the first film; see its [cast sheet](../the-fake-surgeon/docs/cast_sheet.png).

| Who | Recognised by |
|---|---|
| **You (Ferdinand Demara)** | Round glasses, whose rims frame everything you see; big hands; a gown that never quite closes |
| **The soldier on the table** | Bandaged head, a smile that trusts you completely |
| **The captain** | Tall and thin, white cap with gold braid, long jaw; a gap in his teeth after shot 25 |
| **The sick-bay assistant** | Small, big ears, red hair, always the first to worry |
| **Sailors and wounded men** | Different builds, caps, masks and bandages. No open wounds |
| **Dr Cyr** | Seen from behind, or hidden by the paper |

## The shots

34 shots are reused from the first film and retimed to this voice, 7 are changed, and 14 are new. Numbers in brackets are the shot in the first film. Every cut lands just before the first word of its line. The snap-zooms into a shocked face land on the shocked sound, at the end of shots 4, 15 and 45.

| # | Time (s) | Words | From | On screen |
|---|---|---|---|---|
| 1 | 0.00-1.60 | You're about to do surgery | **New** | **Your eyes.** Two big hands, a scalpel shaking over a soldier, the black rims of your round glasses at the edges of the picture. Starts mid-swing under the lamp |
| 2 | 1.60-3.33 | on a soldier at sea. | Changed (2) | **Your eyes.** The bandaged soldier smiles up at you, full of trust, while the whole room tilts with the sea |
| 3 | 3.33-4.47 | You've never been a doctor | Reused (3) | Clash. Your mask comes down: pure panic |
| 4 | 4.47-6.77 | a day in your life! | Reused (4) | Mask up, calm. Then the **snap-zoom** into your terrified eyes on the shocked sound |
| 5 | 6.77-8.63 | So you keep your face calm | **New** | Your face in the polished steel tray: panic, squeezed into calm. One eyebrow won't obey |
| 6 | 8.63-10.60 | because everyone is watching. | **New** | **Your eyes.** The assistant and two masked sailors lean in and stare, and the soldier beams up at you from the table |
| 7 | 10.60-12.87 | Your name is Ferdinand Demara. | Reused (5) | You straighten your gown; it pops open |
| 8 | 12.87-15.47 | Your badge says Doctor Joseph Cyr. | **New** | **Your eyes.** You look down at your own chest and your two hands straighten the crooked badge: DR J. CYR |
| 9 | 15.47-16.77 | He's a real doctor, | Reused (8) | A snowy clinic; the real doctor from behind |
| 10 | 16.77-17.70 | he's your friend, | **New** | The two of you from behind on a snowy bench, his arm round your shoulders, your hand hiding his diploma behind your back. His face is not shown |
| 11 | 17.70-19.07 | and he's back in Canada | Reused (9) | He taps a boy's knee; the leg kicks |
| 12 | 19.07-21.37 | with no idea you're using his name. | Changed (10) | His shadow on the wall swells into yours: huge, round, tiny glasses |
| 13 | 21.37-23.63 | You know that feeling, when everyone at work | Changed (11) | **Your eyes.** Down the long table from your chair, head after head turns to you |
| 14 | 23.63-25.13 | thinks you know what you're doing? | Reused (12) | Close: a fixed smile, eyes sliding away |
| 15 | 25.13-29.43 | Yours is worse. You never went to medical school. | Reused (13) | You study an X-ray upside down. **Snap-zoom** in three jumps to the assistant's shocked face |
| 16 | 29.43-30.83 | You took his papers, | Reused (14) | You slide his diploma off the desk |
| 17 | 30.83-32.33 | walked into a navy office, | Reused (15) | In you stride, a civilian |
| 18 | 32.33-34.33 | and walked out an officer. | Reused (16) | Same door, full uniform, a salute |
| 19 | 34.33-36.20 | Now it's the Korean War, | Reused (17) | The destroyer ploughs through blue sea |
| 20 | 36.20-38.27 | and you're the only surgeon on board. | Reused (17) | You at the rail, waving calmly until your nerve slips |
| 21 | 38.27-40.20 | Your first patient is the captain. | Reused (18) | The captain ducks through the door, holding his sore jaw |
| 22 | 40.20-41.00 | Bad teeth. | Reused (19) | From inside his mouth: your enormous eye looks in |
| 23 | 41.00-42.07 | How much painkiller? | Changed (20) | **Your eyes.** A small syringe in one hand, a giant one in the other; you look from one to the other |
| 24 | 42.07-44.20 | You don't know, so you guess. | Reused (21) | You pick the giant one. The assistant gulps |
| 25 | 44.20-45.33 | And pull. | Reused (22) | Foot on the chair, both fists on the pliers: pop |
| 26 | 45.33-47.10 | Next morning, he thanks you. | Changed (23) | **Your eyes.** The captain beams with a gap in his teeth and pumps your hand up and down |
| 27 | 47.10-48.33 | Now you're confident | **New** | Swagger: you stroll down the passage, smug grin, twirling the pliers |
| 28 | 48.33-49.53 | you can pull this off! | **New** | You blow on the pliers like a gunslinger. A stretcher's shadow slides over your grin, and it drops |
| 29 | 49.53-51.40 | Then the wounded arrive. | Reused (24) | Stretchers come over the rail at a run |
| 30 | 51.40-53.03 | Every head turns to you. | Reused (25) | Six faces turn at once |
| 31 | 53.03-55.37 | What do you do? | **New** | **Your eyes. The held question.** Music stops. The faces press closer, wide-eyed; your two empty hands come up into view, trembling with the heartbeat. The camera keeps creeping in |
| 32 | 55.37-57.07 | You shut yourself in your cabin, | Reused (28) | Door slams; you lean on it; the panic face |
| 33 | 57.07-58.53 | open a surgery textbook, | Reused (29) | The fat red SURGERY book thumps open |
| 34 | 58.53-60.10 | and read fast. | Reused (30) | Pages fly, glasses flash |
| 35 | 60.10-61.67 | Then you pick up the knife. | Reused (32) | Your fist closes on the scalpel |
| 36 | 61.67-62.80 | Take a deep breath | Reused (31) | You breathe in, and the calm face comes down like a blind |
| 37 | 62.80-64.27 | and begin operating. | **New** | **Your eyes.** The soldier sleeps under a green sheet, and your two hands, now steady, draw a white thread above it. No wound is shown |
| 38 | 64.27-65.50 | They say not one | Reused (33) | Dawn; the assistant pulls back a curtain |
| 39 | 65.50-67.63 | patient died. | Reused (34) | Everyone cheers, thumbs up. Held for the joy |
| 40 | 67.63-70.00 | You're so good, you make the newspapers. | Reused (35) | Papers spin up: MIRACLE SURGEON |
| 41 | 70.00-71.67 | And that's the problem. | Reused (36) | You read it, smug, then go white |
| 42 | 71.67-72.67 | Because in Canada, | Reused (37) | The paper lands on a breakfast table |
| 43 | 72.67-75.43 | the story reaches your friend, Doctor Cyr. | Reused (38) | Two hands grip the newspaper that hides his face; the coffee tips over |
| 44 | 75.43-77.07 | A message comes to the ship. | Reused (39) | Radio room; the operator reads the strip and stares |
| 45 | 77.07-79.77 | Your surgeon is a fake. | Reused (40) | The captain reads the message. **Snap-zoom** to his shocked face |
| 46 | 79.77-81.10 | The captain looks at you. | **New** | **Your eyes.** Over the top of the paper his blue eyes slowly lift and lock on yours |
| 47 | 81.10-82.83 | Like this to keep your secret. | Changed (42) | **Do. Your eyes.** He waits. Your left hand holds up a big red heart, beating |
| 48 | 82.83-84.80 | Comment confess to tell him. | Changed (43) | **Your eyes.** Your right hand comes up in handcuffs. Heart or cuffs, and he is still waiting |
| 49 | 84.80-86.43 | He refuses to believe it. | Reused (41) | He tears up the message and slings an arm round you |
| 50 | 86.43-88.13 | But the navy throws you out, | Reused (44) | Your cap is lifted off your head |
| 51 | 88.13-90.17 | and Canada walks you to the border. | Reused (44) | Two guards, a painted line, a suitcase bulging with diplomas |
| 52 | 90.17-91.67 | Now go back to that table. | **New** | **Your eyes.** Shot 1 again: your hands, the knife, the smiling soldier |
| 53 | 91.67-93.70 | There's no other surgeon on board. | **New** | **Your eyes.** You look left, then right, for someone else. An empty doorway, swinging. Then back to him |
| 54 | 93.70-96.13 | Would you do it again? | **New** | **Your eyes.** The soldier looks up at you. The knife stops, still trembling, and he waits for your answer |
| 55 | 96.13-99.13 | (no words) | **New** | **The card.** HMCS Cayuga at sea in the evening. "This actually happened in" lands on a stamp, then "1951" |

Shots 1 and 52 share the same view, so after the card the short loops back to the same table.

## Audio

| Layer | Details |
|---|---|
| Voice | ElevenLabs, voice Arkadius (the same as the first film). Pauses trimmed, **not sped up**. Word times come from a transcript |
| Music | Reused from the first film, ducked under the narration (about 13 dB below it while speaking). It stops for the held question |
| Effects | Reused from the first film, plus the shocked sound the user supplied. Placed on their picture moments by [`audio/mix.py`](audio/mix.py) |
| Mix | **-14.7 LUFS**, true peak **-1.3 dBFS**. Full numbers in [`docs/mix_report.txt`](docs/mix_report.txt) |

**Measured, not listened to.** Whether it sounds right needs a human ear.

## Checks

| Check | Result |
|---|---|
| Frames drawn | 2,973 of 2,973, none failed |
| Moving frames | **100%** (target 95%). The camera moves in every shot |
| Wrists, arms and hands (the kit's check) | No bent wrists. In shot 25 two figures have an arm folded nearly shut for 18 frames. The other flags are quick gestures in reused shots 33, 35, 39 and 49 |
| Flicker (the kit's check) | 105 single-frame flags, nearly all under 1% of the picture. The ten largest were looked at frame by frame: the steel tray, hands and paper trembling on purpose, and blinks |
| Captions | Two stills per shot looked at. None covers a mouth. In shot 46 the caption touches the bottom edge of IS A FAKE, which shot 45 has already shown in full |
| Sound level of the share copy | -14.7 LUFS, true peak -1.3 dBFS |
| Watched in full motion with sound | **Not done.** Checked as still frames and by numbers |

## Layout

```
inked/      the film: story (cuts, captions), reuse (plays the first film's shots at this film's times),
            eyes (your arms, your glasses), shots, crew, ward and ending (the 21 shots drawn for this film)
audio/      the narration take, vo.wav, words.json (word times), music, sfx, audio_prep.py, mix.py, final_mix.wav
docs/       script with sources, shot list, contact sheet, mix report, YouTube package and cover
video/      the share copy
build.sh    rebuild the film
```

The people, sets and props live in [`../the-fake-surgeon/inked`](../the-fake-surgeon/inked), so that folder must be there to rebuild this film.

## Rebuild

Needs `python3` with [`inked-kit/requirements.txt`](../../inked-kit/requirements.txt) and `ffmpeg`.

```bash
./build.sh
```

About an hour and three quarters on 4 cores (estimated; the film was rendered and joined in steps, and the script has not been run from start to finish). To redo one shot, delete its frames and run it again: only missing frames are drawn.

## Known limitations

- The sources were read as search summaries, and the licence of the shocked sound is unknown (see the top of this page).
- The audio is measured but not judged by ear.
- 34 of the 55 shots were already seen in the first film.
- In shot 1 the knife tip passes in front of the soldier's chin and mouth. Shots 52 and 53 were redrawn to avoid that; shot 1 was left as approved.
