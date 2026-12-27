# Wanjiru, inked look (v3)

All 20 shots of the film redrawn with the [inked film kit](../../../inked-kit), the look of Luanda Magere v8. v1 and v2 are untouched. The narration, sound mix, cuts and shot lengths are v2's own, and the captions carry the same words at the same times.

v2 drew each figure as a flat cut-out whose head could not turn. Here each person is a posed 3D body that is never shown: the code traces its outline from the camera, inks it, fills it with flat colour and adds the marks by hand-written rule. So Wanjiru can walk towards us, look over her shoulder, sink into the ground and be pulled out of it, and the ground really recedes behind her.

| File | What it holds |
|---|---|
| `story.py` | shot lengths, whip pans, the two dissolves, captions, sound |
| `cast.py` | the ten people: bodies, faces, hides, beads, feathers |
| `creatures.py` | goats, vultures, cattle bones |
| `sets.py` | the village (dry, storm, green, evening), Mount Kenya, the riverbed, the cracks, the earth that opens, rain and lightning, the calabash, fly whisk and bead ring |
| `shots.py` | the 20 shots |
| `audio/words.json` | v2's word times, in the kit's format |

## Rebuild

From the top of the repo, after the kit's one-time set-up:

```
python3 inked-kit/inked.py stories/wanjiru-and-the-rain/inked render frames
python3 inked-kit/inked.py stories/wanjiru-and-the-rain/inked check frames sheets
python3 inked-kit/inked.py stories/wanjiru-and-the-rain/inked hands
python3 inked-kit/inked.py stories/wanjiru-and-the-rain/inked join frames wanjiru.mp4
```

1,239 frames, about an hour and a half on 4 cores.

## The people, and what their dress rests on

These are drawn people, not a record of anyone. This time the pages themselves could be read, not only search summaries.

| On screen | Rests on |
|---|---|
| Wanjiru's beaded band across the forehead, blue and white with shell discs | [Africa Design Review](https://uonjournals.uonbi.ac.ke/ojs/index.php/adrj/article/download/1189/1084) on pre-colonial Agikuyu jewellery, which describes it for girls. v2 listed the band as invented; it has a source |
| White, blue and red bead collars; coiled bracelets | the same paper |
| Married women's rows of pink bead ear rings, held by a band over the head | the same paper (*hang'i*, pink preferred) |
| Goatskin wraps, beads and shells on the hem | the same paper on leather skirts and aprons |
| The Warrior's shoulder belt sewn with cowries, and iron wire on his arms | the same paper |
| His feather headdress, forehead band, cloth over one shoulder, necklace, arm and leg bands, spear | a photograph in the Museum of Archaeology and Anthropology, Cambridge (no. 350538) |
| The Elder's fly whisk, made from a cow's tail | [National Museums of Kenya](https://artsandculture.google.com/asset/fly-whisks/ngF7xSGb4waf5A) |
| Goats as the bride price | National Museums of Kenya name sheep, goats and cattle |
| **Design choices, no source read:** shaved heads on the married women (commonly described, but not on the pages read), the exact colours and patterns, the ear ring left on the ground, the tug-of-war over the goats, the Elder's staff | |

v2's green headwrap on the mother had no source and is gone.

## Staging that changed from v2

- **Shot 4:** a small girl tips out a calabash and only dust comes out.
- **Shot 7:** three people, not two. Her father stands behind her and her mother.
- **Shot 10:** the first drops fall round Wanjiru's bead ear ring, left on the closed earth. In shot 12 the Warrior is holding it.
- **Shot 14:** he kneels at the edge and catches her hand as it breaks the surface.
- **Shot 18:** the goats go to her father, with the Elder counting. The Warrior won't quite let go of the rope: that is the "grudgingly".

## Checks

- Every frame of every shot looked at on contact sheets.
- Every arm measured in every frame (`inked.py hands`).
- Same 1,239 frames, cuts and sound as v2.
- The kit gained a few options for this film. Luanda Magere's test frames were rendered before and after and compared.
- The sound was not judged by ear.
