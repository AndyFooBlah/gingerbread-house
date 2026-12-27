# Gingerbread house in the snow

A first-person 3D walk around a gingerbread house, modeled on one the family built and scaled up to
life size, in a snowy wood at dusk. The page is one HTML file that uses three.js from a CDN, with no
build step.

## Run it

Serve the folder and open it in a browser:

```bash
python3 -m http.server 5281 --bind 127.0.0.1
```

Walk with W, A, S and D (or the arrow keys), look with the mouse, run with Shift and jump with
Space. On a phone, the left thumb walks and dragging on the right side looks around.

## Layout

- `index.html` holds everything: the house (built in model units where the house is 1 unit wide,
  then scaled by 6 to about 6 m), the terrain, the trees, the lamps, falling snow, footprints and
  the controls.
- The reference photos are not in this repository.
