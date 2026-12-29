# He Drank Rat Poison for Gold: the 1904 Olympic marathon

A 99-second short about the 1904 Olympic marathon in St. Louis: dust, dogs, stolen apples, a man who took a car, and a winner kept going on strychnine, egg white and brandy.

- **Film (inked look):** [`video/marathon-1904_inked_share.mp4`](video/marathon-1904_inked_share.mp4), 99.0 s, 62 shots, narration, ragtime and effects
- **Earlier silent draft (flat look):** [`video/marathon_draft_silent.mp4`](video/marathon_draft_silent.mp4)
- **Script, sheets and mix report:** [`docs/`](docs)

1080x1920, 30 fps, H.264, AAC audio. The CRF 18 master is over GitHub's 100 MB limit, so it is not committed; `./build.sh` rebuilds it.

Everything on screen is drawn in code (Python and numpy, encoded with ffmpeg). No image or video generators, no stock art, no photos. Hicks, Lorz, Carvajal and Len Tau were real people who died long ago; they are caricatures here, not likenesses.

![Contact sheet: one finished still per shot](docs/contact_sheet_inked.jpg)

## Check these before publishing

Two lines of the narration **do not match the sources**. They were recorded before the fact check.

| Line | What the sources say |
|---|---|
| "**Another runner** grabs scissors and chops Carvajal's trousers" | A fellow Olympian who was a discus thrower did it, before the race. The picture shows a field athlete holding a discus, so only the word "runner" is wrong |
| "**Far behind**, wild dogs spot South African runner Len Tau" | Len Tau (Len Taunyane) finished ninth of fourteen. The sources say dogs chased him about a mile off course, not that he was far behind |

### Fact check

The facts were compared with **web-search summaries**. The pages themselves could not be opened from this environment, so read them before publishing.

| In the film | Found |
|---|---|
| 32 starters, brutal heat, dust from officials' cars, almost no water | Supported. 14 finished |
| Trainers carried Hicks over the line with his feet still moving; doctors were needed | Supported |
| Hicks begged to lie down and was refused | Supported |
| Strychnine with egg white, later another dose with brandy | Supported |
| Hicks lost eight pounds | Supported |
| Carvajal: Cuban postman, street clothes, cut trousers, orchard, cramps, nap | Supported, but most accounts say the apples were rotten. One says green. He finished fourth |
| Lorz: cramps, rode for miles in a car, it broke down, he jogged in and was exposed | Supported. He was banned; the ban was later lifted |
| Hicks sees **ghosts**, turns **grey** at that point; judges hand over a **trophy** while doctors work | Not specifically confirmed. Hallucinations in general are reported |

Sources to read: [Wikipedia, 1904 men's marathon](https://en.wikipedia.org/wiki/Athletics_at_the_1904_Summer_Olympics_%E2%80%93_Men%27s_marathon), [Smithsonian Magazine](https://www.smithsonianmag.com/history/the-1904-olympic-marathon-may-have-been-the-strangest-ever-14910747/), [Olympics.com](https://www.olympics.com/ioc/news/the-strange-case-of-the-st-louis-1904-marathon), [St. Louis County Library](https://slcl.libguides.com/c.php?g=1411956&p=10466527), [Olympedia](https://www.olympedia.org/results/56131), [American Heritage](https://www.americanheritage.com/first-american-olympics), [ChemistryViews](https://www.chemistryviews.org/?p=34968), [Thomas Hicks](https://en.wikipedia.org/wiki/Thomas_Hicks_(athlete)), [Frederick Lorz](https://en.wikipedia.org/wiki/Frederick_Lorz).

## The script

309 words. The full text is in [`docs/script.txt`](docs/script.txt).

> Two trainers drag a half-dead runner across the Olympic finish line. This is Thomas Hicks, and this is the nineteen-oh-four marathon in St. Louis. All Hicks wants is Olympic gold.
>
> Thirty-two runners line up in brutal summer heat. The starter fires his pistol, and chaos begins. Officials drive cars right ahead of the pack, kicking up blinding clouds of dust. Organizers barely offer water, turning the dirt road into a furnace. Runners cough mud and drop into the weeds.
>
> Far behind, wild dogs spot South African runner Len Tau and chase him off the road. Cuban postman Felix Carvajal shows up in heavy street clothes. Another runner grabs scissors and chops Carvajal's trousers off at the knee. Carvajal sprints anyway, stops at an orchard to steal green apples, gets a stomachache, and naps on the grass.
>
> Meanwhile, American Fred Lorz cramps up and quits. He climbs into his manager's car and waves from the back seat for miles. When the car breaks down, Lorz hops out, jogs into the stadium, and steals the crowd's cheers. Officials expose the fake victory and boo him off the track.
>
> Now only Thomas Hicks can win, except his legs give out. Hicks begs to lie down in the dirt. His trainers refuse. They open a vial of strychnine, rat poison, and wash it down with raw egg whites. Hicks staggers forward, eyes bulging at ghosts on the road. Miles later, he turns grey, so his trainers dose him with rat poison again, plus a slug of brandy.
>
> Hicks hallucinates the finish line, so his trainers grab him under both arms. They lift his dead weight as his shoes pedal thin air across the tape. Doctors rush in to save his life, while judges hand him the trophy. Hicks lost eight pounds in one afternoon, and won Olympic gold by surviving his own corner.

## Look

Bold flat colour, heavy ink outlines with fine ticks, a saturated blue sky, and faces that carry the joke. It is drawn with [`inked-kit/`](../../inked-kit). The road scenes shift from blue to a sick green once the poison goes in.

| Character | Recognised by |
|---|---|
| **Thomas Hicks** | spiked red hair, drooping moustache, white vest with a yellow V, blue shorts. Grey skin after the second half of shot 49 |
| **Charles Lucas**, trainer | tall and narrow, yellow bowler, blue jacket |
| **Second trainer** | short and heavy, black hat with a red band, teal jacket |
| **Fred Lorz** | brown quiff, huge jaw, blue and white stripes |
| **Felix Carvajal** | blue beret, check shirt, brown trousers that lose their lower legs |
| **Len Tau** | lean, white vest with red trim |
| **The dogs** | tan and grey, yellow eyes |
| **Everyone else** | six runners in different colours, starter, judge, organizer, clerk, driver, doctor, a field athlete, and a full stadium |

**Places:** the stadium with its flag bunting and crowd (calm, cheering or booing), the dirt road through Missouri farmland, an orchard. **Props:** a 1904 roadster with a lifting bonnet, a skull-labelled vial, brandy, eggs, shears, a starting pistol, a water barrel, a trophy, a medal and a tape that snaps.

## Shots

62 shots. Each cuts on the first word of its line; the table is generated from `inked/story.py`.

| # | Time (s) | Words | On screen |
|---|---|---|---|
| 1 | 0.00-2.17 | Two trainers drag a half-dead runner | Trainers haul Hicks towards the finish line |
| 2 | 2.17-4.00 | across the Olympic finish line. | His boots scrape two furrows across the line |
| 3 | 4.00-5.53 | This is Thomas Hicks, | Hicks lifts his head |
| 4 | 5.53-6.37 | and this is | He squints |
| 5 | 6.37-8.57 | the nineteen-oh-four marathon in St. Louis. | Bloodshot eyes, very close |
| 6 | 8.57-10.87 | All Hicks wants is Olympic gold. | Clenched fists; a gold medal swings into view |
| 7 | 10.87-12.20 | Thirty-two runners line up | The start line |
| 8 | 12.20-13.70 | in brutal summer heat. | Two runners wilt in the heat |
| 9 | 13.70-14.90 | The starter fires his | The starter raises his pistol |
| 10 | 14.90-16.80 | pistol, and chaos begins. | The shot; the pack takes off |
| 11 | 16.80-19.07 | Officials drive cars right ahead of the pack, | Officials' roadster, runners in its dust |
| 12 | 19.07-20.07 | kicking up blinding | Dust rolls over the runners |
| 13 | 20.07-21.07 | clouds of dust. | A blinded runner coughs |
| 14 | 21.07-23.00 | Organizers barely offer water, | Two organizers shrug over an empty barrel |
| 15 | 23.00-25.10 | turning the dirt road into a furnace. | The tap gives its last drop |
| 16 | 25.10-26.30 | Runners cough mud and | Runners cough up mud |
| 17 | 26.30-27.47 | drop into the weeds. | One lies face down in the weeds |
| 18 | 27.47-29.10 | Far behind, wild dogs | The dogs come on |
| 19 | 29.10-31.20 | spot South African runner Len Tau and | Len Tau looks back |
| 20 | 31.20-32.33 | chase him off the road. | Jaws snap at his heels |
| 21 | 32.33-34.37 | Cuban postman Felix Carvajal | Carvajal strolls up |
| 22 | 34.37-36.10 | shows up in heavy street clothes. | He tips his beret |
| 23 | 36.10-37.67 | Another runner grabs scissors and | A field athlete grins behind a pair of shears |
| 24 | 37.67-39.77 | chops Carvajal's trousers off at the knee. | Snip: one trouser leg, then the other |
| 25 | 39.77-41.27 | Carvajal sprints anyway, | Carvajal sprints in his new shorts |
| 26 | 41.27-43.40 | stops at an orchard to steal green apples, | An armful of apples, then one more |
| 27 | 43.40-44.33 | gets a stomachache, | The stomachache |
| 28 | 44.33-45.53 | and naps on the grass. | Asleep on the grass |
| 29 | 45.53-47.37 | Meanwhile, American Fred Lorz | Lorz runs, then grabs his leg |
| 30 | 47.37-48.70 | cramps up and quits. | Pain, then giving up |
| 31 | 48.70-50.23 | He climbs into his manager's car | He climbs in beside the driver |
| 32 | 50.23-51.53 | and waves from the back seat | He waves from the back seat |
| 33 | 51.53-52.43 | for miles. | The roadster rolls through the country |
| 34 | 52.43-54.67 | When the car breaks down, Lorz hops out, | The car dies in smoke; Lorz hops down |
| 35 | 54.67-55.80 | jogs into the stadium, | Lorz jogs into the stadium |
| 36 | 55.80-57.70 | and steals the crowd's cheers. | The crowd throws its hats |
| 37 | 57.70-59.60 | Officials expose the fake victory | Two officials point at him |
| 38 | 59.60-61.03 | and boo him off the track. | He is booed away under a rain of apples |
| 39 | 61.03-63.13 | Now only Thomas Hicks can win, | Hicks running, face getting harder |
| 40 | 63.13-64.93 | except his legs give out. | His legs go |
| 41 | 64.93-65.87 | Hicks begs to | He begs, trainers behind him |
| 42 | 65.87-66.93 | lie down in the dirt. | Pleading, very close |
| 43 | 66.93-68.30 | His trainers refuse. | The trainers, arms folded |
| 44 | 68.30-70.63 | They open a vial of strychnine, rat poison, | The skull label |
| 45 | 70.63-71.57 | and wash it down with | He drinks |
| 46 | 71.57-72.53 | raw egg whites. | Raw egg, straight from the shell |
| 47 | 72.53-73.90 | Hicks staggers forward, | The stagger |
| 48 | 73.90-76.07 | eyes bulging at ghosts on the road. | Ghosts rise on the road |
| 49 | 76.07-77.97 | Miles later, he turns grey, | Hicks turns grey |
| 50 | 77.97-79.20 | so his trainers dose him with | A second dose |
| 51 | 79.20-80.13 | rat poison again, | The empty vial rolls away |
| 52 | 80.13-81.43 | plus a slug of brandy. | Brandy |
| 53 | 81.43-83.23 | Hicks hallucinates the finish line, | A finish line that is not there |
| 54 | 83.23-85.43 | so his trainers grab him under both arms. | The trainers grab him |
| 55 | 85.43-88.30 | They lift his dead weight as his shoes pedal thin air | His shoes pedal in the air |
| 56 | 88.30-89.43 | across the tape. | The tape snaps |
| 57 | 89.43-90.20 | Doctors rush in to | Doctors rush in |
| 58 | 90.20-91.10 | save his life, | A pulse and a pocket watch |
| 59 | 91.10-92.70 | while judges hand him the trophy. | The judge hands over the cup |
| 60 | 92.70-95.07 | Hicks lost eight pounds in one afternoon, | Thin and swaying |
| 61 | 95.07-96.23 | and won Olympic gold | A dazed grin with the medal |
| 62 | 96.23-99.00 | by surviving his own corner. | Hicks between his two smug trainers |

## Audio

| Layer | Details |
|---|---|
| Voice | ElevenLabs, voice Arkadius (the same as The Emu War). Pauses trimmed, **not sped up**. Word times come from an ElevenLabs transcript |
| Music | ElevenLabs ragtime, ducked under the narration (16 dB below it while speaking) |
| Effects | ElevenLabs: crowd cheer, boo, pistol, car, backfire, dogs, scissors, vial. Placed on their picture moments by [`inked/mix.py`](inked/mix.py) and kept at least 8 dB under the voice |
| Mix | **-14.5 LUFS**, true peak **-1.5 dBFS**, 99.00 s (the share copy measures -14.6 LUFS and -1.3 dBFS). Full numbers in [`docs/mix_report.txt`](docs/mix_report.txt) |

**Measured, not listened to.** The mix was checked by numbers only. Whether it sounds right needs a human ear.

## Checks

| Check | Result |
|---|---|
| Frames drawn | 2,970 of 2,970, none failed |
| Moving frames | **99.9%** (target 95%) |
| Wrists, arms and hands (the kit's check) | No bent wrists. Four frames in shot 9 have an arm folded nearly shut |
| Flicker (the kit's check) | About 40 single-frame flags. The largest were looked at and are quick action: the medal's glint, ghosts popping up, flying hats, pedalling feet |
| Captions | One still per shot looked at. Shots 5 and 44 sit lower so they clear the mouth and the skull label |
| Watched in full motion with sound | **Not done.** Checked as still frames and by numbers |

## Layout

```
inked/      the film: story (cuts, captions), cast and garb (people and clothes), beast (dogs), sets, props,
            stagecraft (cameras, faces, dust), shots1-3 (the 62 shots), mix, audio_prep
audio/      vo.wav, words.json (word times), music.mp3, sfx/, final_mix.wav
docs/       script, contact sheet, mix report, and the design sheets of the flat draft
src/        the earlier flat-look draft
video/      the inked share copy and the silent draft
build.sh    rebuild the inked film
```

## Rebuild

Needs `python3` with [`inked-kit/requirements.txt`](../../inked-kit/requirements.txt) and `ffmpeg`.

```bash
./build.sh
```

The full render took about an hour and a half on 4 cores. To redo one shot, delete its frames and run it again: only missing frames are drawn.

## Known limitations

- It runs 99 s, about 9 s over the 90 s target, because the narration was not sped up.
- The two lines at the top of this page, and the facts marked as not confirmed.
- The audio is measured but not judged by ear.
- The dogs and the car are simplified shapes, and most crowd figures repeat.
