# Ink Animated Stories

Vertical animated shorts in the style of an old hand-inked cartoon cel, drawn entirely in code:
Python writes SVG, `rsvg-convert` rasterises it, Pillow and numpy composite the frames, ffmpeg encodes.
No image or video generators, no stock art.

| Story | Folder | Length |
|---|---|---|
| He Sold the Eiffel Tower for Scrap | [`stories/he-sold-the-eiffel-tower-for-scrap`](stories/he-sold-the-eiffel-tower-for-scrap) | 79 s, 1080x1920, 30 fps |
| How One Priest Cancelled the Roman Empire | [`stories/how-one-priest-cancelled-the-roman-empire`](stories/how-one-priest-cancelled-the-roman-empire) | 62 s, 1080x1920, 30 fps |
| How One Song Brought Wanjiru Back From the Earth (Kikuyu legend) | [`stories/wanjiru-and-the-rain`](stories/wanjiru-and-the-rain) | 41 s, 1080x1920, 30 fps |
| The Emu War (1932) | [`stories/emu-war-1932`](stories/emu-war-1932) | 90 s, 1080x1920, 30 fps |
| He Drank Rat Poison for Gold (1904 Olympic marathon) | [`stories/marathon-1904`](stories/marathon-1904) | 99 s, 1080x1920, 30 fps |
| The Best Doctor on This Ship Isn't a Doctor (Ferdinand Demara, 1951) | [`stories/the-fake-surgeon`](stories/the-fake-surgeon) | 90 s, 1080x1920, 30 fps |
| You're the Only Surgeon on Board. You're Not a Doctor. (the same story, through your eyes) | [`stories/you-are-the-fake-surgeon`](stories/you-are-the-fake-surgeon) | 99 s, 1080x1920, 30 fps |
| He Couldn't Be Killed Until He Got Married (Luanda Magere, Luo legend) | [`stories/luanda-magere`](stories/luanda-magere) | 68 s, 1080x1920, 30 fps |
| Koitalel arap Samoei and the Fake Truce (Nandi, 1905) | [`stories/koitalel-arap-samoei`](stories/koitalel-arap-samoei) | 45 s, 1080x1920, 30 fps |
| Mekatilili wa Menza, the Walk Back (Giriama, 1913 to 1914) | [`stories/mekatilili-wa-menza`](stories/mekatilili-wa-menza) | 60 s, 1080x1920, 30 fps |
| Kintu and Nambi (Baganda legend) | [`stories/kintu-and-nambi`](stories/kintu-and-nambi) | 63 s, 1080x1920, 30 fps |
| Fumo Liyongo (Swahili legend) | [`stories/fumo-liyongo`](stories/fumo-liyongo) | 71 s, 1080x1920, 30 fps |
| Mwindo (Nyanga epic) | [`stories/mwindo`](stories/mwindo) | 67 s, 1080x1920, 30 fps |
| Sundiata Keita (Mande epic) | [`stories/sundiata-keita`](stories/sundiata-keita) | 72 s, 1080x1920, 30 fps |
| Her City Left Her Off the List of Kings (Queen Amina of Zazzau) | [`stories/queen-amina`](stories/queen-amina) | 67 s, 1080x1920, 30 fps |
| He Aimed the Lightning at His Own House (Sango of Oyo, Yoruba legend) | [`stories/sango`](stories/sango) | 75 s, 1080x1920, 30 fps |
| A Girl Told a Nation to Kill Its Cattle. Why Did They Listen? (Nongqawuse, Xhosa, 1856 to 1857) | [`stories/nongqawuse`](stories/nongqawuse) | 81 s, 1080x1920, 30 fps |

## Write the script first

[`SCRIPTING.md`](SCRIPTING.md) is how every new script is written: five steps to answer before a word is recorded.

## Start a new story in the inked look

[`inked-kit/`](inked-kit) holds the look of Luanda Magere as a kit: you bring the people, places and shots, and it draws them. It comes with a short guide and a small sample story to copy.

## Make a film in the browser

[`film-maker/`](film-maker) is a website for making short films in the inked look: pick what a ready-made character does and where, record your own voice, add captions, save the video. No server and no AI while it runs.
