"""Verify the release and sample all shots at their midpoint."""

from render import *
import json

info = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", movie]))
video, audio = info["streams"]
assert (video["width"], video["height"], video["avg_frame_rate"], video["nb_frames"]) == (
    1080,
    1920,
    "30/1",
    "2370",
)
assert abs(float(audio["duration"]) - 79) < 0.04
assert len(caps) == 79 and all(a < b for a, b in zip(times, times[1:]))
assert all(a[1].split()[-1] == b[1].split()[0] for a, b in zip(caps, caps[1:]))
pick = {round(15 * (times[a - 1] + times[b - 1])): j for j, (a, b) in enumerate(zip(shots, shots[1:]))}
sheet = Image.new("RGB", (1440, 8 * 452 + 110), "#231c27")
draw = ImageDraw.Draw(sheet)
label(draw, (720, 56), "He Sold the Eiffel Tower for Scrap", 52, "#ffdf97")
cap = cv2.VideoCapture(str(movie))
for f in range(2370):
    ok, im = cap.read()
    assert ok and im[::24, ::24].std() > 7, f
    if f in pick:
        j = pick[f]
        x = 6 + j % 6 * 240
        y = 110 + j // 6 * 452
        sheet.paste(
            Image.fromarray(cv2.resize(im, (228, 405), interpolation=cv2.INTER_AREA)[:, :, ::-1]), (x, y)
        )
        draw.text((x, y + 410), f"{j+1:02}     {f/30:.2f} s", font=font(20, True), fill="#ffdf97")
assert not cap.read()[0]
(root / "docs").mkdir(exist_ok=True)
sheet.save(root / "docs/contact_sheet_v2.jpg", quality=94)
print(len(pick), "shots, 2370 frames, 79 captions, 79 seconds")
