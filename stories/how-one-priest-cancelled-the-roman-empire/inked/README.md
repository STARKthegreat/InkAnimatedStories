# How One Priest Cancelled the Roman Empire · V3

Run the build from the repository root. Use Python 3.12 with FFmpeg (including libx264) and rsvg-convert on PATH. Debian and Ubuntu package the latter as librsvg2-bin.

```sh
python3 -m pip install -r inked-kit/requirements.txt
python3 stories/how-one-priest-cancelled-the-roman-empire/inked/build.py
```

The finished movie is `video/priest_v3_inked.mp4` inside the story. The build also writes an ungraded review copy named `video/priest_v3.mp4`. Both use the existing 62-second mix. The original story's build.sh still builds V2.

## Working on a shot

Run the same command with space-separated shot numbers to limit rendering. For example, append `9 10` for the priest's introduction and warning. Completed clips in `shots_out/v3` are reused. Move affected clips out of that folder before rebuilding edited shots. The build assembles the movie when all 34 clips exist. Changes confined to grade.py only require rerunning the build.

- story.py registers the original word-timed cuts with inked-kit. build.py handles captions, encoding and audio. Use this builder for the final movie, since V2 uses a different word schema from the kit starter.
- actors.py stages shots 4, 7, 9, 10, 14, 22, 23, 26, 27, 29 and 34 with posed bodies and animated faces. Most of these drawings hold for two frames at 30 fps. Captions and fast transitions update every frame.
- portraits.py renders matching expression cels for the principal characters in 13 action shots. The original articulated poses, background characters, sets, props and map come from src. opening.py adjusts the knock and recoil.
- plates.py composites the original depth layers and grade.py applies the final paper texture and lighting.

The standalone source archive contains the rendering subset of InkAnimatedStories at 64a9dd2c8949fa1bb7ae76f736bddc48d8ad1202 plus this revision. It includes the prepared V2 mix, timing files and font. Licensing notes for the body data and camera recordings are in inked-kit/inkedkit/data. The Fredoka license is in the story's fonts folder.
