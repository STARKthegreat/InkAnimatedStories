from build import *
from concurrent.futures import ProcessPoolExecutor

out = root / "shots_out"
movie = root / "video/he-sold-the-eiffel-tower-for-scrap_v2_inked.mp4"


def shot(j):
    n = shots[j]
    dest = out / f"{n}.mp4"
    if dest.exists():
        return
    tmp = dest.with_suffix(".part.mp4")
    print(n, flush=True)
    p = sp.Popen(
        "ffmpeg -v error -y -f rawvideo -s 1080x1920 -r 30 -pix_fmt rgb24 -i - -threads 1 -pix_fmt yuv420p -preset veryfast -crf 20".split()
        + [tmp],
        stdin=sp.PIPE,
    )
    try:
        for f in range(round(times[n - 1] * 30), round(times[shots[j + 1] - 1] * 30)):
            p.stdin.write(frame(f).tobytes())
    finally:
        p.stdin.close()
        if p.wait():
            raise RuntimeError(n)
    tmp.replace(dest)


if __name__ == "__main__":
    out.mkdir(exist_ok=True)
    movie.parent.mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(shot, range(len(shots) - 1)))
    listing = out / "list.txt"
    listing.write_text("".join(f"file '{n}.mp4'\n" for n in shots[:-1]))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", listing, "-i", root / "audio/george.mp3"]
    filters = ["[1:a]apad,atrim=duration=79[vo]"]
    names = "[vo]"
    for i, (fx, delay, gain) in enumerate(
        [
            (2, 0, 0.42),
            (4, 14360, 0.33),
            (5, 22200, 0.52),
            (4, 24100, 0.28),
            (8, 48720, 2.3),
            (6, 52650, 0.36),
            (4, 56400, 0.24),
            (7, 64700, 0.29),
        ],
        2,
    ):
        cmd += ["-i", root / f"audio/fx{fx}.mp3"]
        filters.append(f"[{i}:a]volume={gain},adelay={delay}:all=1[a{i}]")
        names += f"[a{i}]"
    filters.append(
        names
        + f"amix=inputs={i}:duration=first:normalize=0,alimiter=limit=0.94:level=false:latency=true[mix]"
    )
    sp.run(
        cmd
        + [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "0:v",
            "-map",
            "[mix]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-t",
            "79",
            movie,
        ],
        check=True,
    )
