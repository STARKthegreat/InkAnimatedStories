# How we write a script

Every new story answers five questions before anything is recorded or drawn. They come from a creator who compared all 38 of their own shorts, flops beside hits.

| Step | Ask | How we do it here |
|---|---|---|
| **1. Only us** | Could only we have made this? | One angle, joke or drawn idea that is ours. If a stock-footage channel could read the same script, start again |
| **2. A feeling they know** | Would a friend say "that happened to me"? | Pick the feeling first, then tell the event through it. Not "a marathon in 1904" but "everyone cheered the person who cheated" |
| **3. Something to do** | Is there a job for the viewer? | The like, comment or follow is part of the story: a vote, a side to take, a light to keep on. Never a plain "please like" |
| **4. A clash in 5 seconds** | What cannot both be true? | Two facts that contradict each other, in the picture and the voice, by second 5. No date, place or name before it. The title asks the same question and does not explain |
| **5. Leave a question** | What will they argue about? | End the story but not the argument. No moral, no summary line |

## The order of work

1. **Find the feeling and the clash** in the event. If there is no clash, choose another event.
2. **Fill in the five answers** at the top of `docs/script.txt`. One line each.
3. **Write the first 5 seconds and the last line.** Offer three openings and choose one.
4. **Write the middle.** About 3 words a second, so 270 words at most for 90 seconds. The voice is never sped up. Mark `[CLASH]` where the contradiction lands and `[DO]` where the viewer gets their job.
5. **Check every claim.** One line for each under `FACTS`, with its source. This comes before the recording: the marathon was recorded first, and two of its lines turned out not to match the sources.
6. **Run the check**, then have a person read it aloud and approve it:

   ```
   python3 inked-kit/inked.py script stories/my-story/docs/script.txt
   ```

7. **Only then** pay for the voice, and draw. `--voice` prints the words without the marks.

The check counts what can be counted: empty steps, a late clash, length, claims without a source. It cannot tell whether a feeling is real or a clash is any good.

## True stories

The five steps never bend a fact.

- The clash has to have happened. Reorder the telling, not the event.
- The open question is one the sources leave open, or one of judgement ("who really won?"). Do not hide a known answer and call it a mystery.
- A job for the viewer must not claim something false, such as a like saving a real person. In an invented story it can.

## The last two scripts, measured against this

The first five seconds are timed from the recordings. The rest is our own judgement.

| Step | The Emu War | The 1904 marathon |
|---|---|---|
| 1. Only us | Partly. The drawing is ours, but the event is often told | Partly, for the same reason |
| 2. Feeling | Weak. It is about an army and a harvest | Weak. The best one, a cheat getting the cheers, comes halfway through |
| 3. Do | Missing | Missing |
| 4. Clash | Good. "Machine guns in a wheat field. The enemy is birds." ends at 5.4 s, just late | Half. The dragged runner lands at 3.9 s, but the clash, that he is the winner, is not said |
| 5. Left open | Missing. It asks "So who won?" and answers it | Missing. It ends on a summary line |

An opening for the marathon under these steps, as an example only: *"This man is being carried over the finish line. He is about to win."* Fourteen words, about 5 seconds, and both halves are true. The finished film keeps its narration.

## What this can and cannot promise

It is one channel, 38 shorts, and one of them has 42% of all the views. The creator used the same recipe the next day and got 1,200 views. Every short of theirs above 10,000 views had at least one of the five; that does not prove the five caused it. Better graphics alone did not help. Compare our own numbers once a few stories have been made this way, and change this page if they disagree.
