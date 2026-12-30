# Sound for the fake surgeon

- `takes/vo_take1_arkadius.mp3`: the narration, one ElevenLabs take (voice Arkadius, `eleven_v4`), 94.4 s. `takes/words_raw.json` holds its word times.
- `vo.wav`, `words.json`: the same take with pauses trimmed, then short beats added after the outrageous lines and after "died" (`BEATS` in `audio_prep.py`), 88.8 s. It is not sped up.
- `music/`: three ElevenLabs pieces (`eleven_music_v2_5`, 742 credits). `1_tense` runs until everyone lives, `2_joy` until "And that's the problem", `3_ending` to the last question. The first jazz track, which the user turned down, is kept as `takes/music_unused_jazz.mp3`.
- `sfx/`: `pages`, `horn` and `morse` were made for this story with ElevenLabs; `shocked` was supplied by the user, and its source and licence are not recorded here; the rest come from earlier stories in this repo.
- `final_mix.wav`: the 89.9 s soundtrack. Its levels are in `../docs/mix_report.txt`.

To rebuild it, from this story's folder:

```bash
python3 audio/audio_prep.py audio/takes/vo_take1_arkadius.mp3 audio/takes/words_raw.json 0 && python3 audio/mix.py
```
