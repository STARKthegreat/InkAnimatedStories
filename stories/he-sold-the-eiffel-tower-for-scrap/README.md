# He Sold the Eiffel Tower for Scrap

A 79-second short about a scrap dealer in 1925 Paris who thinks he's buying the Eiffel Tower.
He pays for the iron, pays a bribe and keeps quiet out of embarrassment. Then the seller comes back.

- **v3 (current), inked look like Luanda, Wanjiru and Troy:** [`video/he-sold-the-eiffel-tower-for-scrap_v3_inked.mp4`](video/he-sold-the-eiffel-tower-for-scrap_v3_inked.mp4), 79 s, 47 shots, all redrawn, with v2's sound, cuts and caption words. Code and sources in [`v3/`](v3)
- **v2:** [`video/he-sold-the-eiffel-tower-for-scrap_v2_inked.mp4`](video/he-sold-the-eiffel-tower-for-scrap_v2_inked.mp4), 79 s, 47 shots with the original George narration and six remixed sound effects. Code in [`inked/`](inked)
- **Script and timing:** [`audio/captions.srt`](audio/captions.srt)
- **Shot list and mix notes:** [`docs/`](docs)

1080x1920, 30 fps, H.264, AAC audio. The first cut was made outside this repository.
Everything on screen is drawn in code. No image or video generators, no stock art, no photos.

![v3 contact sheet: one finished, captioned still per shot](docs/contact_sheet_v3.jpg)

The same sheet for v2 is in [`docs/contact_sheet_v2.jpg`](docs/contact_sheet_v2.jpg).

## Rebuild

For v3, see [`v3/README.md`](v3/README.md). What follows rebuilds v2.

From the repository root, install the shared kit requirements with `python3 -m pip install -r inked-kit/requirements.txt`.
Install FFmpeg with libx264, ffprobe and DejaVu Serif Bold. Run `./build.sh` from this story folder.

The renderer imports the camera and rasteriser from [`inked-kit`](../../inked-kit) and the stage, atmosphere and final paper treatment from [Troy v5](../how-one-priest-cancelled-the-roman-empire/v5).
Keep both folders in place. The new models and sets are in `inked/stage.py` and the camera moves and acting are in `inked/build.py`.
The builder caches shots under `shots_out/` by first caption number. Move a changed shot out of that folder before rebuilding it. The mix and contact sheet are rebuilt on each run.
