# Yaratıcı Ekip — countdown page (redesigned hero)

Static page, no framework and no build step to serve it: TR at `/`, EN at `/en/`.

- `index.html`, `en/index.html` — generated, do not edit by hand.
- `tools/office.py` — the markup of the office scene (countdown on the flip clock, twinkling stars and map pins, easter-egg tooltips, chips, zone tags), the event feed, and the CLI the agent uses to update the office.
- `assets/office-v2.webp` + `assets/office-v2.json` — the office scene v2 (comic split-screen call: Gleb in Dahab, Sude in Istanbul, one shared desk) rendered by `python3 tools/art/office_v2.py --site` (no text in the image), and the positions of its live parts.
- `assets/office-v1.js` — the live layer over the scene: zone counters and the feed from `data/office.json` (re-read every 30 s), a card over the zone for each new event, Gleb and Sude saying what they are doing (typewriter).
- `data/office.json` — the project state: `tasks` (plan board, todo/doing/done), `docs` (archive binders), `milestones` (roadmap flags up to 01.01.2027), `events` (what happened, by whom), `presence` (what Gleb and Sude are doing).
- `tools/build.py` — copy (verbatim from the public V2), links, chat dialog, and page template. Run `python3 tools/build.py` after any change.
- `assets/site.css`, `assets/site.js` — layout and the live countdown to 1 Jan 2027 00:00 Istanbul (`Date.UTC(2026, 11, 31, 21)`).
- `_headers` — Netlify caching: HTML always revalidated, CSS/JS content-hashed (`?v=`) and immutable.
- `docs/screenshots/` — QA renders (desktop, tablet, iPhone, dialog).

## The office

Office scene v2 (see `docs/design/v2/`): a comic split-screen call. Gleb is in Dahab, Sude in a night glass studio over Istanbul, and the shared desk with the countdown flip clock runs across the panel cut. Caption boxes show the live local time in both cities. YOL HARİTASI is the screen with the night map. Zone counters come from `data/office.json`; every new event pops a card over its zone, Gleb and Sude say what they are doing, and hovering an easter egg shows what it is. The feed under the scene lists the latest events. On phones the scene is cropped to its centre.

With reduced motion the stars, pins and LEDs stay still and text appears without typing.

### Sync with the agent

The agent (or a person) changes the office only through `data/office.json`, with the CLI, then commits and deploys:

```
python3 tools/office.py task add "Instagram duyurusu" "Instagram announcement" --by agent
python3 tools/office.py task move t3 done --by gleb
python3 tools/office.py doc add "Lansman içerik planı" "Launch content plan" --by sude --kind brief
python3 tools/office.py milestone add "Sayfa yayında" "Page live" --by gleb --date 2026-12-20
python3 tools/office.py milestone done m2 --by agent
python3 tools/office.py presence gleb "Ofis sahnesini kuruyor" "Building the office scene"
python3 tools/office.py note "Bugün çekim var" "Shooting today" --by sude
python3 tools/build.py   # refreshes the copy inlined in the HTML for the first paint
```

Open pages fetch `data/office.json` (no-cache, no new API) every 30 s and when the tab becomes visible, then play every new event. The page also inlines the data at build time, so the office is drawn before the fetch returns. Delay from a commit to the screen is deploy time plus up to 30 s.

The current `data/office.json` is a starter set describing the work done so far (countdown page, characters, office scene, agent sync); replace it with the real task list.

## Characters

Minimal 12×24 full-body pixel sprites in the same palette as the room (flat colours, one shade, 1px eyes, 2-frame walk, reach and blink), drawn from owner-supplied reference photos that are not stored here: Gleb — green hoodie with the hood up over a washed grey cap and a smile; Sude — long dark hair with a caramel ombre, black coat over a purple knit, soft smile.
Art direction kit: `docs/art-direction/`. An earlier generic landing brief is in `BRIEF.md`.
