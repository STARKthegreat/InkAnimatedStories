"""Shot list for 'He Drank Rat Poison for Gold'. Times come from the script's word count at 3.5 words per second
(about 88 s total; 60 shots); each line's time is split evenly across its shots. Writes docs/shot_list.md."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, "..", "docs")
lines = [l.strip() for l in open(os.path.join(DOCS, "script.txt")) if l.strip()]
start = next(i for i, l in enumerate(lines) if l.startswith("Two trainers"))
end = next(i for i, l in enumerate(lines) if l.startswith("UNCONFIRMED"))
SCRIPT = lines[start:end]
TOTAL = 88.0
WORDS = sum(len(l.split()) for l in SCRIPT)

# shots per script line: (framing, on screen, expression, action, camera)
SHOTS = [
 [("WIDE", "two trainers drag a runner over the finish line", "-", "the runner's legs trail in the dust", "slow push-in"),
  ("CU", "the runner's boots dragging a furrow", "-", "the boots scrape the dirt", "drift")],
 [("MED", "Thomas Hicks, gaunt, hair tufts", "neutral", "he looks up at the crowd", "slow push-in"),
  ("CU", "Hicks's face, drawn and pale", "grief", "he squints into the sun", "drift"),
  ("CU", "Hicks's eyes, bloodshot", "anger", "his eyes lock on the track", "punch-in")],
 [("CU", "Hicks", "anger", "he clenches his fists, eyes on the prize", "punch-in")],
 [("WIDE", "thirty-two runners at the start line, heat shimmer", "-", "runners stretch and bob", "drift across the line"),
  ("MED", "a crowd of runners in the haze", "-", "they shuffle into position", "slow push-in")],
 [("MED", "the starter with his pistol", "shock", "he raises the pistol", "tilt up to the pistol"),
  ("INSERT", "the pistol's flash and smoke", "-", "the shot fires", "quick zoom")],
 [("WIDE", "officials' cars ahead of the pack, dust billowing", "-", "the cars roll; dust fills the frame", "tracking shot"),
  ("MED", "the dust cloud rolling over the runners", "-", "the runners vanish in the haze", "pull-back"),
  ("CU", "a dust-blinded runner", "grief", "he coughs and wipes his eyes", "punch-in")],
 [("MED", "organizers at a water barrel, empty", "smug", "they shrug and turn away", "slow pull-back"),
  ("INSERT", "the empty barrel, a dry tap", "-", "a drop falls and vanishes", "static")],
 [("WIDE", "runners drop into the weeds, coughing", "-", "a runner falls into the weeds", "drift"),
  ("CU", "a runner face down in the weeds", "fear", "he pushes up on one arm", "slow push-in")],
 [("MED", "wild dogs closing on Len Tau", "anger", "the dogs snap and bark", "tracking"),
  ("CU", "Len Tau, startled", "fear", "he runs, arms flailing", "punch-in"),
  ("INSERT", "a dog's teeth", "-", "the jaws snap at his heels", "quick zoom")],
 [("MED", "Felix Carvajal in street clothes, beret tilted", "smug", "he strolls up in his coat", "push-in"),
  ("CU", "Carvajal's face, unbothered", "smug", "he tips his beret", "slow push-in")],
 [("CU", "a runner with scissors", "anger", "the scissors close on the trousers", "snap-zoom"),
  ("INSERT", "the chopped trousers", "-", "fabric falls away at the knee", "static")],
 [("WIDE", "Carvajal sprints; an orchard in the distance", "joy", "he runs, then stops at the apple tree", "tracking"),
  ("MED", "Carvajal with a stomachache, apples in hand", "grief", "he clutches his belly", "push-in"),
  ("WIDE", "Carvajal asleep on the grass", "neutral", "he snores under the tree", "slow pull-back")],
 [("MED", "Fred Lorz, broad, cramping up", "fear", "he doubles over and quits", "push-in"),
  ("CU", "Lorz's face, pained", "fear", "he grips his leg", "punch-in")],
 [("MED", "Lorz in the back of a roadster, waving", "joy", "he waves to the crowd for miles", "tracking"),
  ("CU", "Lorz's grin", "smug", "he grins at the road behind", "slow push-in"),
  ("WIDE", "the roadster rolling down a dirt road", "-", "dust trails the car", "pull-back")],
 [("WIDE", "the car breaks down; Lorz hops out", "shock", "the bonnet smokes; Lorz runs", "tracking"),
  ("WIDE", "Lorz jogs into the stadium to cheers", "smug", "he grins and waves", "pull-back"),
  ("MED", "the crowd on its feet", "joy", "they cheer and throw hats", "tilt across")],
 [("MED", "officials pointing at Lorz", "anger", "they point and shout", "push-in"),
  ("CU", "an official's stern face", "anger", "he booms and waves him off", "punch-in")],
 [("CU", "Thomas Hicks, legs giving out", "fear", "his knees buckle", "snap-zoom"),
  ("MED", "Hicks swaying on the track", "fear", "he wobbles and stumbles", "tracking")],
 [("MED", "Hicks begging to lie down in the dirt", "grief", "he drops to his knees", "push-in"),
  ("CU", "Hicks's pleading face", "grief", "he begs with his hands", "slow push-in")],
 [("MED", "the trainers, arms folded", "smug", "they refuse with a shake of the head", "slow push-in")],
 [("CU", "a strychnine vial with a skull, a raw egg", "-", "the trainer tips the vial", "snap-zoom"),
  ("MED", "Hicks swallowing the poison and egg whites", "grief", "he gags and swallows", "punch-in"),
  ("CU", "the egg white dripping from Hicks's chin", "grief", "the egg slides down", "static")],
 [("WIDE", "Hicks staggers forward down the road", "shock", "eyes bulging at ghosts on the road", "tracking"),
  ("CU", "Hicks's bulging eyes", "shock", "he stares at nothing", "push-in")],
 [("MED", "Hicks turning grey; a trainer with brandy", "fear", "the trainer doses him again", "push-in"),
  ("CU", "the brandy bottle tipping", "-", "the brandy glugs into his mouth", "snap-zoom"),
  ("CU", "Hicks's grey face", "fear", "his colour drains", "slow push-in"),
  ("INSERT", "the empty rat-poison vial", "-", "it rolls in the dust", "static")],
 [("CU", "Hicks seeing the finish line that is not there", "shock", "he hallucinates the tape", "push-in"),
  ("MED", "the trainers grab him under both arms", "anger", "they lift him off the ground", "tracking")],
 [("WIDE", "Hicks's shoes pedal thin air over the tape", "-", "his legs swing across the finish", "slow pull-back"),
  ("INSERT", "the tape snapping across his chest", "-", "the tape breaks", "quick zoom")],
 [("WIDE", "doctors rush in; a judge holds a trophy", "neutral", "doctors crowd round; the judge smiles", "pull-back"),
  ("CU", "a doctor's worried face", "fear", "he checks Hicks's pulse", "punch-in")],
 [("CU", "Hicks, eyes half open, hair wild", "smug", "he looks dazed, then grins", "push-in"),
  ("MED", "the judge handing him the gold trophy", "joy", "the trophy changes hands", "slow push-in"),
  ("WIDE", "the crowd cheers the gold medallist", "joy", "the crowd erupts", "tilt up to the stadium")],
]
TARGET = [2, 3, 1, 2, 2, 3, 2, 2, 3, 2, 2, 3, 2, 3, 3, 2, 2, 2, 1, 3, 2, 4, 2, 2, 2, 3]
assert [len(x) for x in SHOTS] == TARGET, [len(x) for x in SHOTS]

def fmt(t): return "%02d:%04.1f" % (int(t // 60), t % 60)
rows = []; t = 0.0; n = 0
for line, shots in zip(SCRIPT, SHOTS):
    dur = len(line.split()) / WORDS * TOTAL
    per = dur / len(shots)
    for framing, who, expr, action, cam in shots:
        n += 1
        rows.append("| %d | %s-%s | %s | %s | %s | %s | %s |" % (n, fmt(t), fmt(t + per), framing, who, expr, action, cam))
        t += per
    rows[-len(shots)] = rows[-len(shots)]  # keep order
md = ["# Shot list: He Drank Rat Poison for Gold", "",
      "Status: 60 shots. Split from the 38-shot list the user approved, at the user's request, to bring the average shot to about 1.5 s (88 s / 60). Each new shot needs approval with the list.", "",
      "Times are estimates from the script's word count at 3.5 words per second, scaled to %.0f s. Each line's time is split evenly across its shots." % TOTAL,
      "", "| # | Time | Frame | On screen | Expression | Action | Camera |", "|---|---|---|---|---|---|---|"] + rows
md += ["", "Shots: %d (target about 60 at 1.5 s each; this draft has %d)." % (n, n)]
open(os.path.join(DOCS, "shot_list.md"), "w").write("\n".join(md) + "\n")
print("shots", n, "total time", fmt(t))
