# Yaratıcı Ekip — countdown page (redesigned hero)

Static page, no framework and no build step to serve it: TR at `/`, EN at `/en/`.

- `index.html`, `en/index.html` — generated, do not edit by hand.
- `tools/scene.py` — the authored vector studio scene (room, desk with the countdown display); `tools/pixel.py` — the pixel-art Gleb and Sude placed in it. Two directed compositions: desktop (1300×1080) and mobile (900×1180).
- `tools/build.py` — copy (verbatim from the public V2), links, chat dialog, and page template. Run `python3 tools/build.py` after any change.
- `assets/site.css`, `assets/site.js` — layout and the live countdown to 1 Jan 2027 00:00 Istanbul (`Date.UTC(2026, 11, 31, 21)`).
- `_headers` — Netlify caching: HTML always revalidated, CSS/JS content-hashed (`?v=`) and immutable.
- `docs/screenshots/` — QA renders (desktop, tablet, iPhone, dialog).

Characters are 64×72 pixel-art busts in the Girco avatar style (realistic proportions, 4–5 tone ramps, `tools/pixel.py`), drawn from owner-supplied reference photos that are not stored here: Gleb — green hoodie with the hood up over a washed grey cap and a smile; Sude — long dark hair with a caramel ombre, nose ring, black coat over a purple knit, soft smile.
Art direction kit: `docs/art-direction/`. An earlier generic landing brief is in `BRIEF.md`.
