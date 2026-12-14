# Yaratıcı Ekip · countdown page

The launch page for Yaratıcı Ekip: a countdown to 1 January 2027 (00:00 Istanbul) over a
pixel-art office scene. Live at **https://girisimciler.zgo.design/** (TR) and `/en/` (EN).

## Structure

```
src/                     sources (readable, formatted with Prettier)
  scripts/               ES modules: main.js → config, countdown, chat, office (live layer), sparkle, pan
    telegram/            /telegram/: landscape, preview, gate (entry quiz), boot (before first paint)
  styles/site.css        all styles of the main page (telegram.css: the /telegram/ page)
  telegram/              /telegram/ template (index.html with {{asset}} slots) and its media
  fonts/                 self-hosted WOFF2 (Pixelify Sans, Poppins, Inter)
  images/                office.webp + office.json (scene and positions of its live parts)
tools/
  build.py               page template and copy, production build
  office.py              scene overlay markup, event feed, CLI for data/office.json
  art/                   scene generator (office_v2.py), sprites, asset import from design-assets
data/office.json         project state shown on the page (tasks, docs, milestones, events)

index.html, en/, telegram/, 404.html, robots.txt, sitemap.xml, assets/   generated, do not edit by hand
```

`/telegram/` is an unlisted internal review page (noindex, not in the sitemap): the Creator Team
Telegram preview behind a joke "co-founder check" where every answer lets you in.

GitHub Pages serves the branch root; `_config.yml` keeps `src/`, `tools/` and the tooling
out of the published site.

## Build

```
npm install              # once: esbuild, html-minifier-terser, prettier (pinned)
python3 tools/build.py   # or: npm run build
```

The build bundles the ES modules into one minified script, minifies CSS and HTML, and gives every
file in `assets/` a content-hashed name, so caches never serve a stale version. It also writes the
favicon, the touch icon and the 1200×630 share card.

Scene changes: `python3 tools/art/office_v2.py --site` writes `src/images/office.*`, then rebuild.
Original graphics come only from `zhigulingo/design-assets` (`tools/art/import_assets.py`, with the
source commit and blob SHA of each file in `tools/art/sprites/sprites.json`).

## Security

- **Content-Security-Policy** (meta tag): scripts, styles, fonts, images and data from this origin only. No inline scripts, `eval`, plugins, form targets or `<base>` changes.
- **Configuration** is embedded as inert JSON (`<script type="application/json">`), not as executable code. No globals are exposed.
- **Rendering:** all live text is set with `textContent`. Data polled from `data/office.json` is validated before use and never parsed as HTML.
- **External links** open with `rel="noopener noreferrer"`; the referrer policy is `strict-origin-when-cross-origin`.
- **Publishing:** no secrets, keys or personal photos live in this repository. Working materials (brief, art direction, renders) are kept in the private `design-assets` archive.

## Live office data

The page starts from the office state inlined at build time, then re-reads `data/office.json` every
30 s and when the tab becomes visible. Every new event pops a card over its zone, and the feed under
the scene lists the latest four.

```
python3 tools/office.py task add "Instagram duyurusu" "Instagram announcement" --by agent
python3 tools/office.py task move t3 done --by gleb
python3 tools/office.py milestone done m2 --by sude
python3 tools/office.py presence gleb "Ofis sahnesini kuruyor" "Building the office scene"
python3 tools/build.py
```

With reduced motion, stars, pins and LEDs stay still and text appears without typing.

## Build-in-public panel

Under the office: metrics with history, posts, and news. Everything specific to the team is in
`data/` (the engine in `src/` and `tools/` does not know who the team is):

```
data/team.json      names, social accounts (the buttons), news topics
data/metrics.json   dated snapshots per series: latest value, 7-day change, sparkline
data/posts.json     posts by Gleb, Sude, Girişimciler and Magic, published and planned
data/news.json      Hacker News for the team's topics (written by the news workflow)
data/office.json    the live office: plan, docs, roadmap, events
```

```
python3 tools/dashboard.py metric sude_instagram 30500 [--approx]
python3 tools/dashboard.py post sude instagram "Başlık" "Title" --date 2026-12-14 --url https://… [--planned]
python3 tools/dashboard.py news
python3 tools/build.py
```

Nothing on the panel is typed in by hand. It fills itself from:

- **GitHub**: commits per day and the latest shipped changes, read from this repository's history at
  build time (data refreshes and bot commits are left out).
- **Instagram** (`tools/social.py`): followers and new posts of every account in `data/team.json` with
  an `auto.instagram_token` secret name (Instagram API with Instagram Login; a professional account).
- **Agents** (`tools/ingest.py`): anything with a GitHub token for this repository (Instinct, ChatGPT,
  n8n, Zapier, a Shortcut) sends a `repository_dispatch` event `dashboard` with a metric, post, log event
  or presence; see the docstring for the payload. Malformed payloads are rejected whole.

**Walking agents.** The robots in `data/agents.json` stroll about Gleb's side of the office
(`src/scripts/walkers.js`), each on the walkway its `walk` names (`walkways` in `src/images/office.json`,
in scene pixels: x from, x to, floor y). A robot appears once Graphic Magic delivers its walk cycle,
`tools/art/sprites/agents/<id>-walk.png`: 4 frames of 120x120 (480x120, the v4 sprite pitch; 24x24 scene units),
side view facing right, transparent. Until then nothing is drawn.

Scheduled jobs (`.github/workflows/`):

- `dashboard.yml`, daily and on every `dashboard` dispatch: ingest, collect, rebuild, commit, mirror to Notion.

- `news.yml`, every 3 hours: refreshes `data/news.json`; the page re-reads it in the browser.
- `notion.yml`, on every data change and daily: mirrors the log, plan, roadmap, posts and every
  metric snapshot into five Notion databases (`tools/notion_sync.py`). Setup, once: create an
  internal integration at notion.so/my-integrations, share a Notion page with it, and add the
  repository secrets `NOTION_TOKEN` (the integration token) and `NOTION_PAGE` (that page's URL).
  The first run creates the databases under the page; later runs update rows in place.
