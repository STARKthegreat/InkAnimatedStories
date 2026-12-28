"""Troy V4. Register the complete 3D shot list on the original timeline."""

from pathlib import Path
import inkedkit as k
from inkedkit import film

HERE = Path(__file__).resolve().parent
import timing

k.story(
    str(HERE),
    "How One Priest Cancelled the Roman Empire",
    cuts=timing.B,
    whip={3, 4, 8, 11, 13, 15, 16, 17, 20, 24, 25, 27, 28, 29, 30, 32, 33},
    captions=1530,
    words="../audio/words.json",
    sound="../audio/final_mix_v2.wav",
    font="../fonts/fredoka700.woff",
)
PERFORMANCES = {4, 7, 9, 10, 14, 22, 23, 26, 27, 29, 34}


def register(n):
    @k.shot(n)
    def scene(t, c):
        if n in PERFORMANCES:
            from players import act

            return act(n, t, c)
        from staging import scene3d

        return scene3d(n, t, c)


for number in film.shots():
    register(number)
