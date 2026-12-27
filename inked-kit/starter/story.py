"""Baraka and the moon: a three-shot sample story. Copy it with `inked.py new NAME`, then change everything."""
import os
from inkedkit import *

story(os.path.dirname(os.path.abspath(__file__)), "Baraka and the moon",
      lengths=[2.6, 2.2, 3.0],                                   # seconds of each shot
      whip={2},                                                  # shots that come in with a whip pan
      captions=[1640, 1640, 1640],                               # caption height for each shot; keep it off faces and hands
      words="audio/words.json",                                  # when each word is said
      sound=None,                                                # your finished mix, e.g. "audio/final_mix.wav"
      font="fonts/fredoka700.woff")
import cast, shots                                               # the shots add themselves
