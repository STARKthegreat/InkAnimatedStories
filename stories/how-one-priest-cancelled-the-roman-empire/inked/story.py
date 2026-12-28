"""Troy, third cut. Keep the original word-locked camera and prop animation."""
import sys
from pathlib import Path
import cv2, numpy as np
import inkedkit as k
from inkedkit import film
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'src'))
import render as old

k.story(str(HERE), 'How One Priest Cancelled the Roman Empire', cuts=old.B,
        whip={3,4,8,11,13,15,16,17,20,24,25,27,28,29,30,32,33},
        captions=1530, words='../audio/words.json', sound='../audio/final_mix_v2.wav',
        font='../fonts/fredoka700.woff')
NEW={4,7,9,10,14,22,23,26,27,29,34}

from plates import composite as plate
def register(n):
    @k.shot(n)
    def scene(t,c):
        if n in NEW:
            from actors import act
            return act(n,t,c)
        return dict(cam=k.Cam((0,0,30),(0,0,0)),bg=lambda cam:plate(n,t),items=[])

for number in film.shots():
    register(number)
