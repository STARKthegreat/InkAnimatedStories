"""Checks a script against the five steps in SCRIPTING.md before any audio is paid for. It checks what can be counted; whether a step is any good is for people."""
import re
RATE = 3.0      # words a second: the Emu War was read at 2.97, the marathon at 3.15
OPENING, LONGEST = 5., 90.
STEPS = ["TITLE", "1 ONLY US", "2 FEELING", "3 DO", "4 CLASH", "5 LEFT OPEN"]

def read(text):
    """The parts of a script file, without its # notes."""
    part, out = None, {}
    for line in text.splitlines():
        if line.lstrip().startswith("#"): continue
        m = re.match(r"(%s|SCRIPT|FACTS):\s*(.*)" % "|".join(STEPS), line)
        if m: part = m[1]; out[part] = m[2]
        elif part: out[part] += "\n" + line
    return {k: v.strip() for k, v in out.items()}
def voice(script): """The words to record: no marks."""; return re.sub(r"[ \t]+", " ", re.sub(r"\s*\[(DO|CLASH)\]", "", script)).strip()
def seconds(words): return len(words.split()) / RATE

def check(text):
    """(problems, things to judge by eye)"""
    p = read(text); s = p.get("SCRIPT", ""); bad = [f"{k} is empty" for k in STEPS if not p.get(k)]
    if not s: return bad + ["SCRIPT is empty"], []
    if "[CLASH]" not in s: bad.append("no [CLASH] mark in the script")
    elif (t := seconds(voice(s.split("[CLASH]")[0]))) > OPENING: bad.append(f"the clash lands at about {t:.1f} s; it has to land by {OPENING:.0f} s")
    if "[DO]" not in s: bad.append("no [DO] mark in the script")
    v = voice(s); t = seconds(v)
    if t > LONGEST: bad.append(f"about {t:.0f} s long; cut about {round((t - LONGEST) * RATE)} words to fit {LONGEST:.0f} s")
    facts = [q.strip() for q in p.get("FACTS", "").splitlines() if q.strip()]
    if not facts: bad.append("FACTS is empty: list each claim with its source, or write '- invented | our own story'")
    bad += ["no source: " + q for q in facts if not q.partition("|")[2].strip()]
    return bad, [f"{len(v.split())} words, about {t:.0f} s", "first 5 seconds: " + " ".join(v.split()[:int(OPENING * RATE)]), "last line: " + re.split(r"(?<=[.!?])\s+", v)[-1]]
