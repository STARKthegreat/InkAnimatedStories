"""Decode the release, verify the audio against V3 and make the 34-shot sheet."""

import json
from pathlib import Path
import subprocess as sp
import cv2
from PIL import Image, ImageDraw, ImageFont
from timing import B

root = Path(__file__).resolve().parents[1]
movie = root / "video/priest_v4_inked.mp4"
previous = root / "video/priest_v3_inked.mp4"


def probe(path):
    return json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)])
    )["streams"]


def audio(path):
    return sp.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-c:a", "copy", "-f", "hash", "-"]
    )


def review():
    v, a = probe(movie)
    assert (v["width"], v["height"], v["avg_frame_rate"], v["nb_frames"]) == (1080, 1920, "30/1", "1860")
    assert abs(float(a["duration"]) - 62) < 0.034 and abs(float(v["duration"]) - 62) < 0.034
    assert audio(movie) == audio(previous), "The final AAC stream differs from V3"
    print("Audio matches V3", audio(movie).decode().strip(), flush=True)
    pick = {
        1: 0.26,
        2: 0.74,
        3: 0.56,
        4: 0.86,
        7: 0.79,
        9: 0.64,
        10: 0.46,
        11: 0.43,
        13: 0.68,
        14: 0.23,
        17: 0.57,
        18: 0.71,
        19: 0.47,
        20: 0.71,
        22: 0.66,
        24: 0.61,
        26: 0.68,
        27: 0.45,
        28: 0.25,
        29: 0.3,
        30: 0.15,
        31: 0.27,
        32: 0.03,
        34: 0.77,
    }
    indices = {round(30 * (B[n - 1] + (B[n] - B[n - 1]) * pick.get(n, 0.52))): n for n in range(1, len(B))}
    sheet = Image.new("RGB", (6 * 258 + 26, 6 * 470 + 138), "#21191e")
    d = ImageDraw.Draw(sheet)

    def font(s):
        return ImageFont.truetype(str(root / "fonts/fredoka700.woff"), s)

    d.text((28, 19), "How One Priest Cancelled the Roman Empire", font=font(47), fill="#ffdb85")
    d.text((30, 78), "V4    /    34 shots    /    62 seconds", font=font(23), fill="#f3eadc")
    cap = cv2.VideoCapture(str(movie))
    for f in range(1860):
        ok, frame = cap.read()
        assert ok and frame[::24, ::24].std() > 8, f
        if f in indices:
            n = indices[f]
            im = Image.fromarray(
                cv2.cvtColor(cv2.resize(frame, (243, 432), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
            )
            x = 20 + (n - 1) % 6 * 258
            y = 130 + (n - 1) // 6 * 470
            sheet.paste(im, (x, y))
            d.text((x + 3, y + 435), f"{n:02}     {f/30:05.2f} s", font=font(17), fill="#f3eadc")
    assert not cap.read()[0]
    cap.release()
    (root / "docs").mkdir(exist_ok=True)
    sheet.save(root / "docs/contact_sheet_v4.jpg", quality=94)
    print("Decoded 1860 frames and sampled every shot.")


if __name__ == "__main__":
    review()
