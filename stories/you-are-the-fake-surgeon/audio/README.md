# Sound for "you are the fake surgeon"

- `takes/vo_take1_arkadius.mp3`: the narration, one ElevenLabs take (voice Arkadius, `eleven_v4`), 99.5 s. `takes/words_raw.json` holds its word times.
- `vo.wav`, `words.json`: the same take with pauses trimmed, then beats added after the outrageous lines, after "What do you do?" and after "died" (`BEATS` in `audio_prep.py`), 95.0 s. It is not sped up.
- `music/` and `sfx/`: reused from [`the-fake-surgeon`](../../the-fake-surgeon/audio). The music stops after "What do you do?", leaves a heartbeat, and comes back as the cabin door shuts. `shocked` was supplied by the user, and its source and licence are not recorded.
- `final_mix.wav`: the 99.1 s soundtrack, with three seconds after the last word for the closing card (a stamp, a heartbeat and the sea). Its levels are in `../docs/mix_report.txt`.

To rebuild it, from this story's folder:

```bash
python3 audio/audio_prep.py audio/takes/vo_take1_arkadius.mp3 audio/takes/words_raw.json 0 && python3 audio/mix.py
```
