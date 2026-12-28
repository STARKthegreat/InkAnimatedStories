"""Render independently resumable shots, then join to the approved mix."""

import os, sys, subprocess as sp
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2] / "inked-kit"))
os.environ.update(OPENBLAS_NUM_THREADS="1", NUMBA_NUM_THREADS="1")
import cv2
from story import film, timing
from PIL import Image
from inkedkit.captions import burn

cv2.setNumThreads(1)
out = here.parent / "shots_out" / "v4"
out.mkdir(parents=True, exist_ok=True)
chunks = [(q["s"], q["end"], q["text"]) for q in timing.CHUNKS]


def render(n):
    dest = out / f"{n:02}.mp4"
    if dest.exists():
        return
    print(n, flush=True)
    tmp = dest.with_suffix(".part.mp4")
    enc = sp.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1080x1920",
            "-r",
            "30",
            "-i",
            "-",
            "-pix_fmt",
            "yuv420p",
            "-threads",
            "2",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            str(tmp),
        ],
        stdin=sp.PIPE,
    )
    first, last = film.span(n)
    for f in range(first, last):
        # Expose the new drawings on twos. Whip frames and captions stay on ones.
        if (f - first) % 2 == 0 or f - first < 4 or last - f < 4:
            drawing = film.film_frame(f, 1)
        else:
            film.CTX[n]["last"] = f
        im = Image.fromarray(cv2.cvtColor(drawing, cv2.COLOR_BGR2RGB))
        enc.stdin.write(burn(im, f / 30, chunks, film.STORY.captions[n - 1]).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError(n)
    tmp.replace(dest)


if __name__ == "__main__":
    for n in film.shots():
        if sys.argv[1:] and str(n) not in sys.argv[1:]:
            continue
        render(n)
    if all((out / f"{n:02}.mp4").exists() for n in film.shots()):
        listing = out / "list.txt"
        listing.write_text("".join(f"file '{n:02}.mp4'\n" for n in film.shots()))
        video = here.parent / "video"
        video.mkdir(exist_ok=True)
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "concat",
                "-i",
                str(listing),
                "-i",
                film.STORY.sound,
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-t",
                "62",
                "-movflags",
                "+faststart",
                str(video / "priest_v4.mp4"),
            ],
            check=True,
        )
        from finish4 import master

        master(video / "priest_v4.mp4", video / "priest_v4_inked.mp4")
