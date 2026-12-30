# Sound for the fake surgeon

- `takes/vo_take1_arkadius.mp3`: the narration, one ElevenLabs take (voice Arkadius, `eleven_v4`), 94.4 s. `takes/words_raw.json` holds its word times.
- `vo.wav`, `words.json`: the same take with pauses trimmed, 82.8 s. It is not sped up.
- `music.mp3`: 95 s of 1950s caper jazz, made with ElevenLabs.
- `sfx/`: `pages`, `horn` and `morse` were made for this story with ElevenLabs; the rest come from earlier stories in this repo.
- `final_mix.wav`: the finished 83.9 s track. Its levels are in `../docs/mix_report.txt`.

To rebuild it, from this story's folder:

```bash
python3 audio/audio_prep.py audio/takes/vo_take1_arkadius.mp3 audio/takes/words_raw.json 0 && python3 audio/mix.py
```
