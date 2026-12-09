# Yaratıcı Ekip — countdown page (redesigned hero)

Static page, no framework and no build step to serve it: TR at `/`, EN at `/en/`.

- `index.html`, `en/index.html` — generated, do not edit by hand.
- `tools/pixelscene.py` — the whole studio as one pixel-art canvas (warm night palette, panoramic window onto the Bosphorus at night, board, desk with the countdown display, Gleb and Sude), rendered by the build to `assets/scene-desktop.png` (200×166 px, ×6) and `assets/scene-mobile.png` (120×158 px, ×7). Countdown digits, unit labels and name plates are live SVG text over the image in the same coordinates.
- `tools/build.py` — copy (verbatim from the public V2), links, chat dialog, and page template. Run `python3 tools/build.py` after any change.
- `assets/site.css`, `assets/site.js` — layout and the live countdown to 1 Jan 2027 00:00 Istanbul (`Date.UTC(2026, 11, 31, 21)`).
- `_headers` — Netlify caching: HTML always revalidated, CSS/JS content-hashed (`?v=`) and immutable.
- `docs/screenshots/` — QA renders (desktop, tablet, iPhone, dialog).

Characters are minimal 26×24 pixel busts in the same palette and 1px outline as the room (flat colours, one shade, 1px eyes), drawn from owner-supplied reference photos that are not stored here: Gleb — green hoodie with the hood up over a washed grey cap and a smile; Sude — long dark hair with a caramel ombre, black coat over a purple knit, soft smile.
Art direction kit: `docs/art-direction/`. An earlier generic landing brief is in `BRIEF.md`.
