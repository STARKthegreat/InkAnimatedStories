# The Best Doctor on This Ship Isn't a Doctor: Ferdinand Demara, 1951

A 90-second short about the man who served as a navy surgeon in the Korean War without ever having been a doctor. He operated on the wounded, a newspaper made him famous, and that is how he was caught.

- **Film:** [`video/the-fake-surgeon_share.mp4`](video/the-fake-surgeon_share.mp4), 89.9 s, 46 shots, narration, music and effects
- **Script, shot list, sheets and mix report:** [`docs/`](docs)
- **YouTube package:** [`docs/youtube.md`](docs/youtube.md), with title, description, tags, pinned comment and cover

1080x1920, 30 fps, H.264, AAC audio. The CRF 18 master is not committed; `./build.sh` rebuilds it.

Everything on screen is drawn in code (Python and numpy, encoded with ffmpeg). No image or video generators, no stock art, no photos. Demara died in 1982 and is a caricature here, not a likeness. We could not confirm whether the real Dr Cyr is still alive, so his face is never shown: he is seen from behind, or hidden by a newspaper.

![Contact sheet: one finished still per shot](docs/contact_sheet.jpg)

## Check these before publishing

- **Open the sources.** The facts were checked against **web-search summaries** only; the pages were blocked from the environment this was made in.
- **The shocked sound** (0:06, 0:25, 0:50, 1:12) is a file supplied by the user. Its licence is unknown.
- **"They say not one patient died"** is worded as hearsay on purpose. It is repeated in popular accounts, not confirmed.

### Fact check

| In the film | Found |
|---|---|
| He operated on wounded men aboard ship | Supported: HMCS Cayuga, about 16 combat casualties |
| "He never went to medical school" | Supported. He had passed a basic US Navy medical course years before |
| He used the papers of a friend, Dr Joseph Cyr, who was treating patients in Canada | Supported (New Brunswick) |
| Walked into a navy office and walked out an officer | Supported: Saint John, March 1951, surgeon-lieutenant |
| The only surgeon on board | Supported |
| Pulled the captain's bad teeth, guessed the dose, was thanked next morning | Supported |
| Read a surgery textbook in his cabin after the wounded arrived | Supported |
| Newspapers reported him, and the story reached the real Dr Cyr | Supported. Sources differ on who saw it first, Cyr or his mother |
| A message told the ship; the captain at first would not believe it | Supported |
| Thrown out by the navy and walked to the border | Supported. Sources differ on whether there was a court, so the film does not say |
| The panicked face, everyone turning at once, the upside-down X-ray, the torn message | Our staging, not claims |
| The newspaper's name, its layout and the wording of the message on paper | Invented |

Sources to read: [The Great Impostor, friends-amis.org (PDF)](https://friends-amis.org/wp-content/uploads/2020/10/FS41_TheGreatImpostor.pdf), [Naval and Military Museum](https://navalandmilitarymuseum.org/?p=1812), [The Canadian Encyclopedia](https://thecanadianencyclopedia.ca/en/article/mpsb-leonard-scotty-wells), [TIME](https://content.time.com/time/subscriber/article/0,33009,889381,00.html), [Phys.org (PDF)](https://phys.org/news/2019-08-great-impostor.pdf), [We Are The Mighty](https://www.wearethemighty.com/articles/impostor-pretended-navy-surgeon-korean-war/), [Coffee or Die](https://www.coffeeordie.com/ferdinand-demara-greatest-impostor), [War History Online](https://www.warhistoryonline.com/war-articles/imposter.html), [Wikipedia](https://en.wikipedia.org/wiki/Ferdinand_Waldo_Demara).

## How it was written

The first film made with the five steps in [`SCRIPTING.md`](../../SCRIPTING.md).

| Step | Here |
|---|---|
| Only us | Two faces on one man: calm for the crew, panic for us. Only we see the second one |
| A feeling you know | Everyone at work thinks you know what you're doing |
| Something to do | You are the captain. A like keeps him aboard; "arrest" locks him up |
| Clash | He is about to save a life as a surgeon, and he has never been a doctor |
| Left open | If a liar saved your life, would you turn him in? |

## The script

248 words. The full text, with its sources, is in [`docs/script.txt`](docs/script.txt).

> This surgeon is about to save a soldier's life. He has never been a doctor a day in his life.
>
> His name is Ferdinand Demara. The ship thinks he's Doctor Joseph Cyr. The real Doctor Cyr is back in Canada, treating patients, with no idea he's also at war.
>
> You know that feeling, when everyone at work thinks you know what you're doing? His is worse. He never went to medical school. He took a friend's papers, walked into a navy office, and walked out an officer.
>
> Now it's the Korean War, and he's the only surgeon on board.
>
> First patient: the captain. Bad teeth. Demara doesn't know how much painkiller to give, so he guesses. And pulls. Next morning, the captain thanks him.
>
> Then the wounded arrive. Everyone looks at the doctor. The doctor looks for a book.
>
> He shuts himself in his cabin, opens a surgery textbook, and reads fast. Then he picks up the knife.
>
> They say not one patient died.
>
> He's so good, he makes the newspapers. And that's the problem. Because in Canada, the story reaches the real Doctor Cyr.
>
> A message comes to the ship. Your surgeon is a fake. The captain refuses to believe it.
>
> So you're the captain. Like this to keep him aboard. Comment "arrest" to lock him up.
>
> The navy throws him out. Canada walks him to the border.
>
> But put yourself on that table. He lied to you, and he saved you. Do you turn him in?

## The cast

![Cast sheet](docs/cast_sheet.png)

| Who | Recognised by |
|---|---|
| **Ferdinand Demara** | Barrel-shaped, tiny round glasses, crew cut, a gown that never quite closes |
| **The captain** | Tall and thin, white cap with gold braid, long jaw; a gap in his teeth after shot 22 |
| **The sick-bay assistant** | Small, big ears, always looking up at Demara |
| **Sailors and wounded men** | Different builds, caps and bandages. No open wounds |
| **The real Dr Cyr** | Seen from behind, or hidden by the paper |

![Set sheet](docs/set_sheet.png)

## The shots

Every cut lands just before the first word of its line. The abrupt zooms into a shocked face land on the shock sounds, at the end of shots 4, 13, 27 and 40. The camera moves in every shot.

| # | Time (s) | Words | On screen |
|---|---|---|---|
| 1 | 0.00-1.93 | This surgeon is about to save | Low angle up from the table: Demara, masked, lamp behind him like a halo, scalpel raised |
| 2 | 1.93-3.27 | a soldier's life. | The bandaged soldier looks up at him, full of trust |
| 3 | 3.27-4.80 | He has never been a doctor | **Clash.** Demara turns to us and pulls the mask down: pure panic |
| 4 | 4.80-7.33 | a day in his life. | Mask snaps back up. Calm. One bead of sweat |
| 5 | 7.33-9.53 | His name is Ferdinand Demara. | He straightens his gown; it pops open |
| 6 | 9.53-10.73 | The ship thinks he's | Sailors on deck salute him |
| 7 | 10.73-12.03 | Doctor Joseph Cyr. | Close on the name badge, "DR J. CYR", stuck on crooked |
| 8 | 12.03-14.53 | The real Doctor Cyr is back in Canada, | A snowy clinic; a doctor from behind |
| 9 | 14.53-15.73 | treating patients, | From behind he taps a boy's knee; the leg kicks |
| 10 | 15.73-18.17 | with no idea he's also at war. | His own shadow on the wall wears a helmet |
| 11 | 18.17-20.40 | You know that feeling, when everyone at work | Demara at the head of a table, every face turned to him |
| 12 | 20.40-21.80 | thinks you know what you're doing? | Close: a fixed smile, eyes sliding to us |
| 13 | 21.80-26.13 | His is worse. He never went to medical school. | He holds an X-ray upside down |
| 14 | 26.13-27.57 | He took a friend's papers, | A hand slides a diploma out of a drawer |
| 15 | 27.57-29.27 | walked into a navy office, | He strides in as a civilian |
| 16 | 29.27-31.17 | and walked out an officer. | Same door, same stride, full uniform |
| 17 | 31.17-35.27 | Now it's the Korean War, and he's the only surgeon on board. | The destroyer ploughs through blue sea; then Demara alone at the rail, waving calmly until his nerve slips |
| 18 | 35.27-36.90 | First patient: the captain. | The captain ducks through the door, one side of his jaw swollen and sore |
| 19 | 36.90-37.77 | Bad teeth. | Inside view: Demara's eye fills the open mouth |
| 20 | 37.77-40.33 | Demara doesn't know how much painkiller to give, | He looks from a small syringe to a big one |
| 21 | 40.33-42.07 | so he guesses. | He picks the big one. The assistant gulps |
| 22 | 42.07-42.97 | And pulls. | Foot on the chair, both fists on the pliers: pop |
| 23 | 42.97-45.10 | Next morning, the captain thanks him. | The captain, beaming with a gap, pumps his hand |
| 24 | 45.10-46.67 | Then the wounded arrive. | Stretchers come over the rail, one after another |
| 25 | 46.67-48.27 | Everyone looks at the doctor. | Six faces turn at once |
| 26 | 48.27-49.20 | The doctor looks | Close on Demara, calm, nodding |
| 27 | 49.20-50.97 | for a book. | He tiptoes off sideways |
| 28 | 50.97-52.80 | He shuts himself in his cabin, | Door slams; he leans on it; the panic face |
| 29 | 52.80-54.47 | opens a surgery textbook, | A fat book thumps open |
| 30 | 54.47-55.77 | and reads fast. | Pages fly, glasses flash |
| 31 | 55.77-56.43 | Then he | He breathes in. The calm face comes down like a blind |
| 32 | 56.43-57.53 | picks up the knife. | His fist closes on the scalpel; the hand stops shaking |
| 33 | 57.53-58.87 | They say not one | Dawn through the porthole; the assistant pulls back a curtain |
| 34 | 58.87-60.93 | patient died. | A row of bandaged men, thumbs up |
| 35 | 60.93-63.47 | He's so good, he makes the newspapers. | Papers spin up: "MIRACLE SURGEON" |
| 36 | 63.47-64.87 | And that's the problem. | Demara reads it and goes white |
| 37 | 64.87-66.07 | Because in Canada, | The paper lands on a breakfast table |
| 38 | 66.07-68.50 | the story reaches the real Doctor Cyr. | Two hands grip the newspaper that hides the face; the coffee cup tips |
| 39 | 68.50-70.13 | A message comes to the ship. | Radio room; a strip of paper chatters out |
| 40 | 70.13-72.87 | Your surgeon is a fake. | The captain's eyes, reading |
| 41 | 72.87-75.03 | The captain refuses to believe it. | He tears it up and slings an arm round Demara, who smiles with only his mouth |
| 42 | 75.03-78.13 | So you're the captain. Like this to keep him aboard. | **Do.** We look out from under the captain's cap; Demara waits, hopeful, a heart beside him |
| 43 | 78.13-80.17 | Comment "arrest" to lock him up. | Same view; handcuffs swing in on the other side |
| 44 | 80.17-83.47 | The navy throws him out. Canada walks him to the border. | His cap comes off; he crosses a painted line between two guards, suitcase bulging with diplomas |
| 45 | 83.47-87.63 | But put yourself on that table. He lied to you, and he saved you. | The view from shot 1 again: we are on the table, and he leans in |
| 46 | 87.63-89.93 | Do you turn him in? | He lowers the mask. Neither face: just a man waiting for our answer. Hold, moving |

Shots 1 and 45 share the view from the operating table, so the end runs back into the beginning when the short loops.

## Audio

| Layer | Details |
|---|---|
| Voice | ElevenLabs, voice Arkadius (the same as The Emu War and the marathon). Pauses trimmed, **not sped up**. Word times come from a transcript |
| Music | ElevenLabs, ducked under the narration (about 15 dB below it while speaking). Warm swell when everyone lives |
| Effects | ElevenLabs, plus the shocked sound the user supplied. Placed on their picture moments by [`audio/mix.py`](audio/mix.py) |
| Mix | **-14.5 LUFS**, true peak **-1.5 dBFS**. Full numbers in [`docs/mix_report.txt`](docs/mix_report.txt) |

**Measured, not listened to.** Whether it sounds right needs a human ear.

## Checks

| Check | Result |
|---|---|
| Frames drawn | 2,697 of 2,697, none failed |
| Moving frames | **100%** (target 95%). The camera moves in every shot |
| Wrists, arms and hands (the kit's check) | No bent wrists. In shot 22 two figures have an arm folded nearly shut for 10 frames. The other flags are quick gestures and shots that cut inside themselves (27, 44) |
| Flicker (the kit's check) | About 40 single-frame flags, nearly all under 1% of the picture. The four largest were looked at frame by frame: paper trembling and hits landing |
| Captions | Two stills per shot looked at. None covers a face or a printed headline |
| Sound level of the share copy | -14.5 LUFS, true peak -1.1 dBFS |
| Watched in full motion with sound | **Not done.** Checked as still frames and by numbers |

## Layout

```
inked/      the film: story (cuts, captions), cast and garb (people and clothes), sets, props, stagecraft (cameras, faces, poses),
            shots1-3 (the 46 shots), castsheet, setsheet and propsheet (design sheets)
audio/      takes, vo.wav, words.json (word times), music, sfx, mix.py, final_mix.wav
docs/       script with sources, shot list, cast and set sheets, contact sheet, mix report
video/      the share copy
build.sh    rebuild the film
```

## Rebuild

Needs `python3` with [`inked-kit/requirements.txt`](../../inked-kit/requirements.txt) and `ffmpeg`.

```bash
./build.sh
```

About an hour and a half on 4 cores. To redo one shot, delete its frames and run it again: only missing frames are drawn.

## Known limitations

- The sources were read as search summaries, and the licence of the shocked sound is unknown (see the top of this page).
- The audio is measured but not judged by ear.
- The sailors repeat from shot to shot.
