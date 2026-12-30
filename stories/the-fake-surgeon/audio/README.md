# Sound for the fake surgeon

- `takes/vo_take1_arkadius.mp3`: the narration, one ElevenLabs take (voice Arkadius, `eleven_v4`), 94.4 s. `takes/words_raw.json` holds its word times.
- `vo.wav`, `words.json`: the same take with pauses trimmed, then short beats added after the outrageous lines and after "died" (`BEATS` in `audio_prep.py`), 88.8 s. It is not sped up.
- `music.mp3`: 95 s of 1950s caper jazz. The user did not like it; it will be replaced by three pieces that follow the story.
- `sfx/`: `pages`, `horn` and `morse` were made for this story with ElevenLabs; `shocked` was supplied by the user, and its source and licence are not recorded here; the rest come from earlier stories in this repo.
- `final_mix.wav`: the working 89.9 s mix, still with the old jazz. Its levels are in `../docs/mix_report.txt`.

To rebuild it, from this story's folder:

```bash
python3 audio/audio_prep.py audio/takes/vo_take1_arkadius.mp3 audio/takes/words_raw.json 0 && python3 audio/mix.py
```
