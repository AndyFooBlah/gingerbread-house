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
Space. On an iPad or phone, the left thumb walks (push it far to run), dragging anywhere else
looks around and the Jump button jumps. The front door swings open as you approach, onto a
candlelit room with a fireplace and a Christmas tree, where a pig and a dragon sip cocoa at a
table that holds a miniature copy of the house.

## Deploy

The live copy is on Firebase Hosting, open to anyone with the link and with no sign-in:
https://gingerbread-house-526b35.web.app. Deploy from this folder only, since `firebase deploy`
uses the `firebase.json` in the current directory:

```bash
firebase deploy --only hosting --project gingerbread-house-526b35
```

## Layout

- `index.html` holds everything: the house (built in model units where the house is 1 unit wide,
  then scaled by 6 to about 6 m), the terrain, the trees, the lamps, falling snow, footprints and
  the controls.
- `textures/` holds eight photo textures: the front and back gables, the two roof slabs, the two
  side walls and the two tree cookies, each perspective-corrected from the family's photos and
  cropped to the house alone. They are stretched
  over the simplified walls and roof. The proportions (eave height 0.52, ridge 1.18, depth 1.1 and
  a pitch of about 53 degrees) were measured from the same photos.
- The two side walls come from straight-on photos too. Bricks hidden behind the leaning tree, the
  fox and fallen crumbs were filled with matching patches copied from elsewhere on the walls, and
  the bitten corner of the right roof was patched the same way, so the roof in the model is whole.
  The two tree cookies keep their bites.
- Every photo surface has relief: `textures/*_h.png` are height maps built from the photos by
  `tools/heightmaps.py`. White icing becomes a rounded bead and each candy a dome, and the page
  lifts a finely divided copy of each photo surface by that height, so garlands, gumdrops, the
  peppermint and the sour log stand up from the roof where they are in the pictures.
- The real candies on the roof (the sour logs, gumdrops, candy slices and the round peppermint)
  are solid 3D pieces placed where the roof photos show them, listed in `textures/roof_candy.json`
  by `tools/roofcandy.py`. Sprinkles are flat, chunky pieces that sit on top of the icing.
- Both tree cookies wear their own photos, stretched row by row to the cookie outline.
- The sugar figures are rigged and animated by small per-frame functions (`critters`): they sway,
  turn their heads toward the walker, and wave when the walker comes close and every so often
  anyway. The fox now and then spins after its tail.
- The miniature on the table is a clone of everything outside the house, scaled down. It shares
  geometry and materials with the big house, but its photo faces get coarser relief grids, it casts
  no shadows and it is drawn only while the front door is open.
- Walking up to the miniature shrinks you into it, as many times as you like, and walking off the
  edge of the table grows you back into the world above. Every world below the first is the same,
  so nothing is nested: when a shrink ends, the walker is moved by the map that takes the miniature
  onto the house and made full size again, and a copy of the house scaled up by that map (`giant`,
  its miniature removed, its outside decoration hidden) becomes the room around the table. Growing
  applies the inverse map. The giant room copies the house's animated parts every frame, and its
  lights are the lamp-post lights, moved and brightened, so the shaders never recompile.
- `icons/` and `manifest.webmanifest` let the page be added to an iPad home screen.
- The original photos are not in this repository, because they show the inside of a home. The
  perspective corrections and brick patching were done on those photos outside the repository, so
  only their results (`textures/*.jpg`) are here. Both scripts in `tools/` run on the textures
  alone.

Texture URLs carry a version tag (`TV` in `index.html`). Images are cached for a day and the page is not, so bump `TV` whenever a texture changes.

For testing, `window.__gb` exposes the player, camera and scene, a `view(x, z, yaw, pitch)` call
that moves the camera, and `advance(seconds)`, which steps the game without waiting for animation
frames (a hidden browser tab runs them at about one a second).

## License

The code is licensed under the [Apache License 2.0](LICENSE). The photo textures, height maps and
documentation are licensed under [CC BY 4.0](LICENSE-CC-BY-4.0).
