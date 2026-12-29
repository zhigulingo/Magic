# Karne · Founders Dashboard

The page of Karne, which launches on 1 January 2027: a countdown to 1 January 2027 (00:00 Istanbul) over a
pixel-art office scene. Live at **https://girisimciler.zgo.design/** (TR) and `/en/` (EN).

## Structure

```
src/                     sources (readable, formatted with Prettier)
  scripts/               ES modules: main.js → config, countdown, chat, office, comments (GirCo), sparkle, pan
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

`/telegram/` is an unlisted internal review page (noindex, not in the sitemap): the Karne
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

## GirCo comments plugin

The public comments section on the Turkish and English launch pages is the site's GirCo plugin.
It calls `https://comments.zgo.design/comments?page=office` from the browser with the site's origin
and credentialed fetches. GitHub sign-in is a top-level navigation to the GirCo OAuth endpoint;
OAuth client credentials stay on the server and are never embedded in this repository. The widget
renders comment text as text (not HTML) and uses first-party CSS. It is one stream with the office
log, "In the office now", under the office: office.js hands its latest events to comments.js
(`office:events`), which draws them as system lines (an icon per kind, the pixel font, the kind's
colour) between the comments, oldest first, newest by the one-line composer. Without JavaScript
the latest log lines stay. The page order is: office, beside it the follow buttons and all metrics;
then the stream; then posts, shipping and news; then the agent team.

Signed out, the composer is a one-line email sign-in (`POST /auth/email` on the GirCo server sends a
15-minute link; an optional tick also subscribes to the news), with GitHub as a small second button.
People who signed in by email (`provider: "email"`) get their first letter as the avatar and are
never looked up on GitHub.

Each commenter gets their public GitHub avatar and an activity marker (public repos, followers, year
the account was made), read in the browser from `api.github.com/users/<login>` and cached for a day
in localStorage; until then, or if GitHub refuses, the red star mark stays. The main-page Content
Security Policy adds only `comments.zgo.design` and `api.github.com` to `connect-src` and
`avatars.githubusercontent.com` to `img-src`.

## Dodge Challenger drift

`drift/drift.js` and `drift/dodge.png` (Graphic Magic, design-assets `chatgpt/office-scene`,
`projects/office-scene/drift/`, commit 3c0801b) are served as they are from `/drift/`, outside the
bundle: one `<script type="module" data-girco-drift>` per page, added by `tools/build.py`. The car on
Sude's shelf drives out along the bottom of the window, drifts, shows the temporary COMING SOON
plate (remove with `data-no-teaser` on the tag) and parks back after 7 s. It starts once per tab, 30 s
after the atlas loads, unless motion is reduced, a dialog is open or the agents are paused; a click,
Enter or Space on the shelf car replays it. To update, copy both files again from that folder.

## Signup board ("Are you a content creator???")

A sandwich board in Sude's corner of the office (slot `sign` in `tools/art/sprites/slots.json`,
drawn by Graphic Magic) opens a small form: an e-mail, an explicit consent tick and a hidden
honeypot (`src/scripts/signup.js`). It posts `{email, consent, lang, source, company}` to
`SIGNUP["api"]` in `tools/build.py`, Romeo's endpoint on the comments server, which keeps the
list and sends a double opt-in e-mail; the site stores nothing. The board is in the scene and
clickable whenever `objects/sign.png` is; with `SIGNUP["live"]` true (on since Romeo's endpoint went live, Magic #6) it opens the
form; set it false to fall back to a short "the list opens soon" note.

The header button "Want your own Karne?" opens the same form with its own words and `source: "karne-header"`
(the board sends `office-sign`). Next to it are the site's visitors (`dashboard.visits_bar`, `src/scripts/visits.js`).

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

**Floating agents.** Use the approved geometric set 03. The paths in `src/images/office.json` and IDs in `data/agents.json` drive the scene. Keep both transparent sheets per ID under `tools/art/sprites/agents/`. The 480×120 `<id>-walk.png` is the hover loop at 24 scene units. The 256×64 `<id>.png` is the card loop. Each has four frames at 350 ms.

**Growth on the cards.** Every series card shows its latest value, the change against the newest
snapshot at least 7 days old (else since the first one) as ▲/▼, the number and the percentage,
and a trend line of the last 30 snapshots with a hover tooltip (`src/scripts/sparks.js`). A series
with one snapshot shows "first snapshot · date" and no line. The growth comes from the history in
`data/metrics.json`, so it fills in as snapshots arrive: daily from the collectors (GitHub now,
Instagram once its token is set) and from Instinct, who reads the four founders' public pages
in his browser once a day and posts the counts to the Notion card "Instinct → CEO Dashboard";
a daily scheduled pickup puts the new lines on the site. The first card is the founders' total
(`followers_total` in `data/team.json`): for each date, the sum of each account's last known
value, from the day all of them have a snapshot.

Scheduled jobs (`.github/workflows/`):

- `dashboard.yml`, daily and on every `dashboard` dispatch: ingest, collect, rebuild, commit.

**Karne.** The site is the founders' shared report card. `tools/karne.py` adds both founders' numbers up for the last seven
days and lists achievements: `data/wins.json` (`tools/dashboard.py win`, a proof link is required) plus round-number
milestones found in `data/metrics.json`. Both open from the total card beside
the office. Name lettering: `python3 tools/art/wordmark.py`; link cover: `node tools/art/cover.js`.

**Visitors.** `tools/visits/server.py` runs on the VPS behind `comments.zgo.design/visits/` (setup: `tools/visits/ROMEO.md`)
and counts visitors per day without cookies or stored IP addresses. `tools/visits.py` copies the days into
`data/visits.json` once a day: that file is the archive, and it also switches the visitors block in the header on. Sources,
devices and languages stay on the server: `server.py report`.

- `news.yml`, every 3 hours: refreshes `data/news.json`; the page re-reads it in the browser.
- `tasks.yml`, on every change of an issue labelled `office`: updates what everyone is busy with (`tools/tasks.py`).

**What everyone is busy with.** The site shows a veiled version of the work, never the real backlog. Each line is an issue
here with the label `office`, a title "Türkçe | English" that is true but general, and a label for who does it (`gleb`,
`sude`, `team`, `romeo`, `codex`, `instinct`, `claude`, `graphic`); `doing` marks work in progress, closing marks it done. The titles
are public: no product details, names, dates or numbers. The plan tile, the log, the cards in the scene and the agents'
dialog follow within a few minutes. The roadmap (`milestones` in `data/office.json`) holds only the names of the stages
from the team's Notion, and is changed with `tools/office.py milestone`. Nothing is written to Notion.

## Weekly page

`/hafta/` (TR) and `/en/week/` (EN), built by `tools/week.py`: one page per finished week (Monday to Sunday), added by the
first build after Sunday's counts are in. The story and post cards are drawn in the browser (`src/scripts/week/card.js`).

## Letters of the sign-up form

`python3 tools/mail_signup.py` writes `mail/signup/`: the confirmation letters (Karne, creators), the sign-in letters, their subjects,
and the pages the server redirects to after a click. The server on `comments.zgo.design` fills `{{link}}` and `{{unsubscribe}}` and sends them.
