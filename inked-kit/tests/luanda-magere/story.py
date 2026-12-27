"""Luanda Magere v8 through the kit. The shots are the film's own files, unchanged; only the cast is described the kit's way.
This is a check on the kit, not a second copy of the film: stories/luanda-magere/inked rebuilds the film by itself.
LUANDA=/path/to/stories/luanda-magere tests against another copy of the film."""
import os, sys
import inkedkit, inkedkit.room
from inkedkit import *
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.environ.get("LUANDA") or os.path.join(HERE, "..", "..", "..", "stories", "luanda-magere")
story(FILM, "Luanda Magere v8",
      cuts=[0., 2.044, 3.973, 6.35, 8.1, 10.495, 12.709, 15.209, 16.966, 18.298, 19.692, 21.833, 23.567, 25.87, 26.985, 28.494, 30.133, 31.355, 33.32, 34.314, 36.478, 38.178, 40.466, 41.864, 43.673, 47.118, 48.183, 50.183, 50.948, 51.876, 53.703, 55.302, 57.546, 59.18, 60.3, 62.136, 63.788, 65.294, 67.92],
      whip={9, 10, 13, 18, 27, 29}, dissolve={35}, words="audio/words.json", sound="audio/final_mix.wav", font="fonts/fredoka700.woff",
      captions=[1475, 1640, 1475, 1640, 1640, 1640, 1640, 1475, 1640, 1475, 1475, 1640, 1640, 1475, 1475, 1475, 1640, 1475, 1475, 1640, 1475, 1700, 1475, 1475, 1700, 1475, 1640, 1475, 1640, 1640, 1475, 1475, 1640, 1475, 1640, 1640, 1640, 1640])
import cast
inkedkit.T0 = inkedkit.STORY.cuts                                 # the film's name for the times of its cuts
inkedkit.HS = {k: p["size"] for k, p in inkedkit.PEOPLE.items()}    # and for how big a head is
sys.modules["film"], sys.modules["room"] = inkedkit, inkedkit.room; sys.path.append(os.path.join(FILM, "inked"))
import scenes1, scenes2, scenes3
