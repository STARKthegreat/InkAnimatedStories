# Troy in 3D · V4

Run these commands from the repository root with Python 3.12 and FFmpeg (including libx264 and ffprobe).

```sh
python3 -m pip install -r inked-kit/requirements.txt
python3 stories/how-one-priest-cancelled-the-roman-empire/v4/build.py
python3 stories/how-one-priest-cancelled-the-roman-empire/v4/check.py
```

The build writes the review copy and the graded release to the story's video folder. The release is **priest_v4_inked.mp4**. The check decodes every frame, compares encoded audio packets with the committed V3 movie, and generates docs/contact_sheet_v4.jpg.

## Editing a shot

The builder reuses finished clips in shots_out/v4. Move an affected numbered MP4 out of that directory after editing its scene. Append shot numbers such as `13 17` to the build command to render a subset. Once all 34 clips are present, the builder joins and grades the movie. If only the grade changed, rerun the build without moving any clips.

## Scene files

- **story.py** registers the shots with inked-kit. **timing.py** reproduces the original word timing, cue mapping and phrase breaks from the two alignment files. Audio comes from audio/final_mix_v2.wav.
- **players.py** defines the principal cast, costumes, head ornaments and dialogue performances. **action.py** controls grips, throws, falls, the duck, the feast and the escape by sea.
- **world.py** builds the sets, articulated background guards, ship, horse, serpents and collapsing landmarks from 3D geometry. It projects triangles into a depth buffer, shades the faces, and draws contours. **staging.py** positions the cameras and combines sets, performers and foreground objects.
- **build.py** exposes most drawings on twos at 30 fps. The cut transitions and caption pops update on ones. **finish4.py** adds the final texture and color treatment.

The main character passes render at 1080 × 1920. The set pass renders at 720 × 1280 before compositing. Background figures use simpler geometry than the principal cast. The layered renderer orders the set, figures and foreground separately, so tool contact and overlaps are staged per shot. No earlier video frames or cutout sprites are used.
