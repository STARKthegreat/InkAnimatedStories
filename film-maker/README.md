# Inked Film Maker

A website for making short vertical films in the inked look. People pick what Mama Tausi does and where, add their own voice and captions, and save a 1080x1920 MP4.

Nothing runs on a server and no AI is used. The film kit in [`../inked-kit`](../inked-kit) drew every action ahead of time, line by line. The visitor's own browser puts the lines over the painted places, moves the camera, times the captions, opens her mouth to the loudness of the voice and writes the video. Recordings never leave the browser.

## Try it on your computer

```
python3 -m http.server 8000
```

Run that from the top of the repo, then open http://localhost:8000/film-maker/. It has to be opened through a server like this one, not as a file.

## What is in it

- **Character:** Mama Tausi. Her dress, headwrap and skin colours can be changed.
- **Actions:** talks, explains, points, waves, laughs, gets a shock, cries, tells off, thinks, walks, runs, dances.
- **Places:** village, shops, lakeside, open plain, night, inside a hut.
- **Shots:** whole body, knees up, waist up, face. Each can face either way, and the camera can move in, move out, slide or stay.

Every action was drawn from fixed camera positions, so nobody can walk around her, and she can only do what is on the list.

| File | What it does |
|---|---|
| `app.js` | the page: choosing, recording, playing, keeping the film between visits |
| `film.js` | voices, caption times, the sound mix, the MP4 |
| `stage.js` | one frame of film: place, shadow, character, caption |
| `ink.js` | reads the clips and draws them |
| `clips/`, `places/`, `thumbs/` | the drawings, made by the scripts in `make/` |
| `lib/` | [Mediabunny](https://mediabunny.dev), which writes the MP4 |

## Add an action or a place

Set up the kit first, as its [guide](../inked-kit) says. Then, in `make/`:

```
python3 still.py look.jpg wide wave 0.3,1.0     # look at an action before building it
python3 build.py wave                                 # draw one action, a few minutes each
python3 places.py village                             # paint one place
python3 fire.py                                       # the fire inside the hut
```

1. **An action:** write it in `actions.py`, build it, then add its name to `ACTIONS` in `stage.js`.
2. **A place:** write it in `places.py`, paint it, then add its name to `PLACES` in `stage.js`.
3. **Buttons:** `node thumbs.mjs http://localhost:8000/film-maker/ /path/to/chrome` draws the little pictures. It needs `playwright-core`.

`cast.py` holds Mama Tausi. A second character needs all the actions drawn again for them.

## Which browsers

It needs a browser that can encode video: Chrome or Edge 94, Safari 16.4, Firefox 130 on a computer, or newer. An older one still plays the film but can't save it. In a browser without H.264, the video comes out in a newer format that some phones can't open, and the page says so.

Licences for everything it uses are on [`licences.html`](licences.html).
