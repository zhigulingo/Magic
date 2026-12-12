# Yaratıcı Ekip — countdown page (redesigned hero)

Static page, no framework and no build step to serve it: TR at `/`, EN at `/en/`.

- `index.html`, `en/index.html` — generated, do not edit by hand.
- `tools/office.py` — the project office: native-pixel layouts (desktop 256×146, phone 168×196), the live SVG text over the canvas (countdown, zone labels, name tags, speech bubbles), the event feed, and the CLI the agent uses to update the office.
- `assets/office-v1.webp` + `assets/office-v1.json` — the office scene v1 rendered by `python3 tools/art/office_v1.py --site` (no text in the image) and the positions of its live parts.
- `assets/office-v1.js` — the live layer over the scene: zone counters and the feed from `data/office.json` (re-read every 30 s), a card over the zone for each new event, Gleb and Sude saying what they are doing (typewriter).
- `data/office.json` — the project state: `tasks` (plan board, todo/doing/done), `docs` (archive binders), `milestones` (roadmap flags up to 01.01.2027), `events` (what happened, by whom), `presence` (what Gleb and Sude are doing).
- `tools/build.py` — copy (verbatim from the public V2), links, chat dialog, and page template. Run `python3 tools/build.py` after any change.
- `assets/site.css`, `assets/site.js` — layout and the live countdown to 1 Jan 2027 00:00 Istanbul (`Date.UTC(2026, 11, 31, 21)`).
- `_headers` — Netlify caching: HTML always revalidated, CSS/JS content-hashed (`?v=`) and immutable.
- `docs/screenshots/` — QA renders (desktop, tablet, iPhone, dialog).

## The office

A cross-section of the team office at night. The shared open-space desk is in the middle (laptops, diaries, magazines, books, mugs, water bottles); the countdown is a flip clock standing on it between Gleb and Sude, and the desk front carries a brass team plate. Around it are the parts of the office that fill up with the project: the **plan** board (a sticky note per task, in todo / doing / done), the **archive** shelf (a binder per doc, coloured by kind), the **roadmap** (a flag per milestone up to the launch star), a tea corner, and a window onto the Bosphorus. Hovering a note, binder or flag shows its title. The feed under the scene lists the latest events.

Gleb and Sude sit at the desk, get up for tea, the plan or the shelf, and say what they are doing. When a new event arrives, its owner walks to the zone and the note/binder/flag appears when they get there. Events by the agent are played by a small drone. With reduced motion the characters move without walking animation.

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
