"""Plays the first film's shots in time with this film's voice. Their drawings are not touched: only the four things
that tell a shot the time (shot, dur, start, said) are answered for the new film."""
import re
import stagecraft as K, story as S
from inkedkit import film

NEW = {}                                                        # shot of the first film -> its shot here
for m in S.ROWS:
    q = re.match(r"Reused \((\d+)\)", m[3])
    if q: NEW.setdefault(int(q[1]), int(m[1]))
AT = {24: 34, 40: 50, 85: 95, 129: 146, 168: 190, 182: 205, 198: 235}      # word of the first film -> the word that does its job here
# the moment something hits, as the first film wrote it -> film time here
HIT = {4: (6.26, S.spoken(19) + .02), 13: (25.11, S.spoken(82) + .02), 21: (41.6, S.spoken(125) + .06), 22: (42.5, S.said(127) + .18), 28: (51.3, S.said(155) + .10), 29: (53.9, S.said(163)), 34: (59.73, S.spoken(185) + .02), 40: (71.86, S.spoken(217) + .02)}
OLD = {}
def shot(n):
    def d(f): OLD[n] = f; return f
    return d
def dur(n): return film.dur(NEW[n]) if n in NEW else 2.
def start(n):
    if n not in HIT: return film.start(NEW[n]) if n in NEW else 0.
    was, now = HIT[n]; return was - (now - film.start(NEW[n]))
def said(i, n): return S.said(AT[i]) - film.start(NEW[n]) if i in AT and n in NEW else 1e3      # a cue that is not used here never comes
K.shot, K.dur, K.start, K.said = shot, dur, start, said
import shots1, shots2, shots3
K.shot, K.dur, K.start, K.said = film.shot, film.dur, film.start, lambda i, n: S.said(i) - film.start(n)

for old, n in NEW.items(): film.SHOT[n] = OLD[old]
film.SHOT[20] = lambda t, c: shots2._alone(t, film.dur(20))                                    # 17 was two pictures, and so was 44
film.SHOT[50] = lambda t, c: OLD[44](t * 1.19 / film.dur(50), c)
film.SHOT[51] = lambda t, c: OLD[44](t + 1.2, c)
