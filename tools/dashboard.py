"""The build-in-public panel under the office: metrics with history, posts, and news.

Data lives in data/ (team.json: who and which accounts; metrics.json: dated snapshots;
posts.json: published and planned posts; news.json: Hacker News, refreshed by a scheduled
GitHub Action). The page renders all of it at build time; the news list also refreshes
in the browser from data/news.json. Update the data with this CLI, then rebuild:

    python3 tools/dashboard.py metric sude_instagram 30500 [--approx] [--date 2026-12-14]
    python3 tools/dashboard.py post sude instagram "Başlık" "Title" --date 2026-12-14 --url https://… [--planned]
    python3 tools/dashboard.py news            # fetch Hacker News into data/news.json
    python3 tools/dashboard.py show
"""
import argparse
import functools
import subprocess
import datetime as dt
import html
import json
import pathlib
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
HN = "https://hn.algolia.com/api/v1/search"
PLATFORMS = ("instagram", "linkedin", "x", "telegram", "youtube", "tiktok", "blog", "other")

COPY = {
    "tr": dict(kick="PANEL · BUILD IN PUBLIC", title="Rakamlarla", week="7 günde", first="ilk ölçüm", since="{} – bugün",
               plan="Plan", plan_unit="görev bitti", roadmap="Yol haritası", roadmap_unit="hedef tamam",
               posts="Gönderiler", published="Yayında", planned="Planlanan", news="Gündem",
               news_src="Hacker News · son 7 gün", points="puan", comments="yorum", open="aç →",
               ship="Geliştirme", ship_src="GitHub · son değişiklikler", commits="commit · 7 günde",
               repo="GitHub · Magic", agents="Ajan ekibi", agents_kick="KİM NE YAPIYOR", now="Görev",
               visits="Site ziyaretçileri", visits_since="{} tarihinden beri", visits_today="Bugün", visits_unit="ziyaretçi",
               visits_note="Çerezsiz sayım. Aynı kişi aynı gün bir kez, başka bir gün yeniden sayılır."),
    "en": dict(kick="PANEL · BUILD IN PUBLIC", title="By the numbers", week="in 7 days", first="first snapshot", since="since {}",
               plan="Plan", plan_unit="tasks done", roadmap="Roadmap", roadmap_unit="goals done",
               posts="Posts", published="Published", planned="Planned", news="On the radar",
               news_src="Hacker News · last 7 days", points="points", comments="comments", open="open →",
               ship="Shipping", ship_src="GitHub · latest changes", commits="commits · 7 days",
               repo="GitHub · Magic", agents="Agent team", agents_kick="WHO DOES WHAT", now="Task",
               visits="Site visitors", visits_since="since {}", visits_today="Today", visits_unit="visitors",
               visits_note="Counted without cookies. The same person counts once a day, and again on another day."),
}


# --- data -------------------------------------------------------------------
def load(name):
    path = DATA / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save(name, d):
    (DATA / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def today():
    return dt.date.today().isoformat()


def latest(account):
    """The newest snapshot of the series tied to a social account (with the series' unit), or None."""
    for s in load("metrics").get("series", []):
        if s.get("account") == account and s.get("points"):
            return {**s["points"][-1], "unit": s.get("unit", {})}
    return None


def fmt(value, lang, approx=False):
    """448 -> 448, 3454 -> 3,454 (3.454 in Turkish), 30600 -> 30.6K (30,6K); a '+' marks a rounded figure.
    Below 10,000 the number is shown in full, so a small account's growth stays visible."""
    if value < 10_000 and value >= 1_000:
        text = f"{value:,}"
        return (text.replace(",", ".") if lang == "tr" else text) + ("+" if approx else "")
    if value >= 1_000:
        text = f"{value / 1000:.1f}".rstrip("0").rstrip(".") + "K"
        if lang == "tr":
            text = text.replace(".", ",")
    else:
        text = str(value)
    return text + ("+" if approx else "")


def delta(points, days=7):
    """Change against the newest snapshot at least `days` old; None when there is none yet."""
    if len(points) < 2:
        return None
    last = dt.date.fromisoformat(points[-1]["date"])
    older = [p for p in points[:-1] if (last - dt.date.fromisoformat(p["date"])).days >= days]
    base = older[-1] if older else points[0]
    return points[-1]["value"] - base["value"]


def spark(points, w=96, h=24):
    """A tiny SVG trend of the last 30 snapshots: a line over a faint area, the newest point marked.
    Nothing until there are two snapshots: one point is no trend, and a flat line would claim one.
    The dates and values ride along (data-dates, data-values) for the hover tooltip (sparks.js)."""
    pts = points[-30:]
    if len(pts) < 2:
        return ""
    values = [p["value"] for p in pts]
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    step = w / (len(values) - 1)
    xy = [(i * step, h - 2 - (v - lo) / span * (h - 4)) for i, v in enumerate(values)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    area = f"0,{h} {line} {w},{h}"
    dates = ",".join(p["date"] for p in pts)
    vals = ",".join(str(v) for v in values)
    return (f'<svg class="dash-spark" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true" '
            f'data-dates="{dates}" data-values="{vals}">'
            f'<polygon class="dash-spark-area" points="{area}"/>'
            f'<polyline points="{line}" fill="none" stroke="currentColor" stroke-width="2" vector-effect="non-scaling-stroke"/>'
            f'<line class="dash-spark-now" x1="{xy[-1][0]:.1f}" y1="{xy[-1][1]:.1f}" x2="{xy[-1][0]:.1f}" y2="{xy[-1][1]:.1f}"/></svg>')


def total_points():
    """The founders' combined followers (team.json followers_total): for every snapshot date from
    the day all its series have one, the sum of each series' last known value. Rounded parts make
    the total rounded too."""
    cfg = load("team").get("followers_total") or {}
    ids = cfg.get("series") or []
    series = {s["id"]: sorted(s.get("points") or [], key=lambda p: p["date"])
              for s in load("metrics").get("series", [])}
    parts = [series.get(i) or [] for i in ids]
    if not ids or not all(parts):
        return []
    start = max(p[0]["date"] for p in parts)
    out = []
    for day in sorted({x["date"] for p in parts for x in p if x["date"] >= start}):
        known = [[x for x in p if x["date"] <= day][-1] for p in parts]
        point = {"date": day, "value": sum(x["value"] for x in known)}
        if any(x.get("approx") for x in known):
            point["approx"] = True
        out.append(point)
    return out


def growth(lang, points):
    """The growth line of a series tile: ▲ +12 (+6,6%) · 7 günde, against the newest snapshot at least
    7 days old, else since the first one; "first snapshot · 14.12" while there is only one."""
    t = COPY[lang]
    if not points:
        return ""
    if len(points) < 2:
        d = points[0]["date"]
        return f'<span class="dash-delta" data-dir="none">{esc(t["first"])} · {d[8:10]}.{d[5:7]}</span>'
    last = points[-1]
    day = dt.date.fromisoformat(last["date"])
    older = [p for p in points[:-1] if (day - dt.date.fromisoformat(p["date"])).days >= 7]
    base = older[-1] if older else points[0]
    diff = last["value"] - base["value"]
    pct = (diff / base["value"] * 100) if base["value"] else 0
    period = t["week"] if older else t["since"].format(f'{base["date"][8:10]}.{base["date"][5:7]}')
    sign, arrow, way = ("+", "▲", "up") if diff > 0 else ("−", "▼", "down") if diff < 0 else ("±", "■", "flat")
    num = f"{sign}{fmt(abs(diff), lang)}"
    share = f"{abs(pct):.1f}".replace(".", "," if lang == "tr" else ".")
    if diff and abs(pct) < 0.05:                 # a real but tiny change: not "+0,0%"
        share = "&lt;0,1" if lang == "tr" else "&lt;0.1"   # already HTML: the line is not escaped again
    return (f'<span class="dash-delta" data-dir="{way}"><i aria-hidden="true">{arrow}</i> {num} '
            f'({sign}{share}%) · {esc(period)}</span>')


@functools.lru_cache(maxsize=None)
def activity(days=30):
    """What the team shipped, from the repository's own history (no API, no token).

    Data refreshes and bot commits are left out. Returns daily commit counts for the last
    `days` days and the latest changes, newest first; None outside a git checkout."""
    fmt_ = "%H%x1f%an%x1f%ae%x1f%aI%x1f%s%x1f%(trailers:key=Co-Authored-By,valueonly,separator=;)%x1e"
    try:
        log = subprocess.run(["git", "log", f"--since={days + 1}.days", f"--format={fmt_}"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    commits = []
    for rec in filter(None, (r.strip("\n") for r in log.split("\x1e"))):
        sha, name, email, when, subject, coauthors = (rec.split("\x1f") + [""] * 6)[:6]
        if "github-actions" in email or subject.startswith("data:"):
            continue
        who = "Claude" if "anthropic" in email or "Claude" in coauthors else name
        commits.append({"sha": sha, "who": who, "date": when[:10], "subject": subject})
    end = dt.date.today()
    daily = [{"date": (end - dt.timedelta(days=i)).isoformat(), "value": 0} for i in range(days - 1, -1, -1)]
    index = {d["date"]: d for d in daily}
    for c in commits:
        if c["date"] in index:
            index[c["date"]]["value"] += 1
    return {"daily": daily, "commits": commits}


# --- markup -----------------------------------------------------------------
def esc(s):
    return html.escape(str(s), quote=True)


def tile(label, value, sub, extra=""):
    return (f'<li class="dash-tile"><span class="dash-label">{esc(label)}</span>'
            f'<b class="dash-value">{esc(value)}</b><span class="dash-sub">{esc(sub)}</span>{extra}</li>')


def metrics_html(lang, office):
    t = COPY[lang]
    out = []
    for s in load("metrics").get("series", []):
        pts = s.get("points") or []
        if not pts:
            continue
        d = delta(pts)
        change = t["first"] if d is None else f"{'+' if d >= 0 else '−'}{fmt(abs(d), lang)} {t['week']}"
        out.append(tile(s["label"][lang], fmt(pts[-1]["value"], lang, pts[-1].get("approx")),
                        f"{s['unit'][lang]} · {change}", spark(pts)))
    out += project_tiles(lang, office)
    return f'<ul class="dash-tiles">{"".join(out)}</ul>' if out else ""


def change_text(lang, pts):
    """The unit line of a series tile: the change over 7 days, or "first snapshot"."""
    t = COPY[lang]
    d = delta(pts)
    return t["first"] if d is None else f"{'+' if d >= 0 else '−'}{fmt(abs(d), lang)} {t['week']}"


def visits_tile(lang):
    """The site's visitors across the grid: the total since counting began, and today's number, which the page fills
    in from the counter (visits.js). Nothing until data/visits.json exists (tools/visits.py)."""
    d, t = load("visits"), COPY[lang]
    if not d:
        return ""
    days, since = d["days"], d["since"]
    total = sum(x["visitors"] for x in days)
    line = spark([{"date": x["date"], "value": x["visitors"]} for x in days[:-1]], w=200)   # the last day is partial
    return (f'<li class="dash-tile acct-total has-att acct-visits" title="{esc(t["visits_note"])}">'
            f'<div class="total-half"><span class="dash-label">{esc(t["visits"])}</span>'
            f'<b class="dash-value" data-visits="total" data-value="{total}">{esc(fmt(total, lang))}</b>'
            f'<span class="dash-sub">{esc(t["visits_since"].format(f"{since[8:10]}.{since[5:7]}.{since[:4]}"))}</span></div>'
            f'<div class="total-half total-att"><span class="dash-label">{esc(t["visits_today"])}</span>'
            f'<b class="dash-value is-empty" data-visits="today">—</b>'
            f'<span class="dash-sub">{esc(t["visits_unit"])}</span>{line}</div></li>')


def project_tiles(lang, office):
    """The project's own numbers: commits in 7 days (a link to the repository), plan, roadmap."""
    t = COPY[lang]
    out = []
    act = activity()
    if act and act["commits"]:
        week = sum(d["value"] for d in act["daily"][-7:])
        repo = load("team").get("repo", "")
        body = (f'<span class="dash-label">{esc(t["repo"])}</span><b class="dash-value">{week}</b>'
                f'<span class="dash-sub">{esc(t["commits"])}</span>{spark(act["daily"])}')
        out.append(f'<li class="dash-tile acct"><a class="acct-link" href="https://github.com/{esc(repo)}" '
                   f'target="_blank" rel="noopener noreferrer">{body}</a></li>' if repo else f'<li class="dash-tile">{body}</li>')
    tasks = office.get("tasks", [])
    if tasks:
        done = sum(1 for x in tasks if x.get("status") == "done")
        out.append(tile(t["plan"], f"{done}/{len(tasks)}", t["plan_unit"]))
    ms = office.get("milestones", [])
    if ms:
        out.append(tile(t["roadmap"], f"{sum(1 for m in ms if m.get('done'))}/{len(ms)}", t["roadmap_unit"]))
    return out


def posts_html(lang):
    t = COPY[lang]
    people = load("team").get("people", {})
    posts = sorted(load("posts").get("posts", []), key=lambda p: p["date"], reverse=True)
    if not posts:
        return ""
    rows = []
    for p in posts[:8]:
        who = people.get(p["who"], {}).get(lang, p["who"])
        title = p["title"].get(lang) or p["title"].get("tr", "")
        state = t["planned"] if p.get("status") == "planned" else t["published"]
        url = str(p.get("url", ""))
        # the title itself is the link to the post (and the whole row is its hit area, see CSS)
        text = (f'<a class="dash-post" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(title)}'
                f'<i aria-hidden="true"> ↗</i></a>' if url.startswith("https://") else esc(title))
        rows.append(f'<li data-status="{esc(p.get("status", "published"))}"><b>{esc(who)}</b> '
                    f'<span class="dash-tag">{esc(p["platform"])}</span> {text} '
                    f'<time datetime="{esc(p["date"])}">{esc(p["date"][8:10])}.{esc(p["date"][5:7])} · {state}</time></li>')
    return (f'<div class="dash-col"><h3 class="dash-h">{t["posts"]}</h3>'
            f'<ol class="dash-list">{"".join(rows)}</ol></div>')


def shipping_html(lang):
    t = COPY[lang]
    act = activity()
    repo = load("team").get("repo", "")
    if not act or not act["commits"]:
        return ""
    rows = []
    for c in act["commits"][:6]:
        link = f'https://github.com/{repo}/commit/{c["sha"]}' if repo else ""
        title = f'<a href="{esc(link)}" target="_blank" rel="noopener noreferrer">{esc(c["subject"])}</a>' if link else esc(c["subject"])
        rows.append(f'<li><b>{esc(c["who"])}</b> {title} <time datetime="{esc(c["date"])}">'
                    f'{esc(c["date"][8:10])}.{esc(c["date"][5:7])}</time></li>')
    return (f'<div class="dash-col"><h3 class="dash-h">{t["ship"]} <small>{t["ship_src"]}</small></h3>'
            f'<ol class="dash-list dash-ship">{"".join(rows)}</ol></div>')


def news_item(n, t):
    return (f'<li><a href="{esc(n["url"])}" target="_blank" rel="noopener noreferrer">{esc(n["title"])}</a> '
            f'<span class="dash-meta">{n["points"]} {t["points"]} · '
            f'<a href="https://news.ycombinator.com/item?id={esc(n["id"])}" target="_blank" rel="noopener noreferrer">'
            f'{n["comments"]} {t["comments"]}</a></span></li>')


def news_html(lang):
    t = COPY[lang]
    items = load("news").get("items", [])
    body = "".join(news_item(n, t) for n in items)
    return (f'<div class="dash-col" data-news data-points="{t["points"]}" data-comments="{t["comments"]}">'
            f'<h3 class="dash-h">{t["news"]} <small>{t["news_src"]}</small></h3>'
            f'<ol class="dash-list" data-news-list>{body}</ol></div>') if items else ""


def agents_html(lang, urls=None):
    """Hidden source for the agents' dialog (src/scripts/agents.js), which opens from the robots in the
    office: sprite (Graphic Magic's 4-frame sheet) or a letter badge, name, role, current task."""
    t = COPY[lang]
    urls = urls or {}
    cards = []
    for a in load("agents").get("agents", []):
        sheet = urls.get(f"agent-{a['id']}.png")
        pic = (f'<span class="agent-sprite" style="--sheet:url(/{esc(sheet)})" aria-hidden="true"></span>' if sheet
               else f'<span class="agent-badge" aria-hidden="true">{esc(a["name"][0])}</span>')
        cards.append(f'<li class="agent" data-agent-id="{esc(a["id"])}" style="--agent:{esc(a["color"])}">{pic}<div class="agent-text">'
                     f'<b class="agent-name">{esc(a["name"])}</b><span class="agent-where">{esc(a["where"][lang])}</span>'
                     f'<span class="agent-role">{esc(a["role"][lang])}</span>'
                     f'<span class="agent-now"><i aria-hidden="true"></i>{t["now"]}: {esc(a["doing"][lang])}</span></div></li>')
    if not cards:
        return ""
    return (f'<div class="agents" hidden><h3 class="dash-h">{t["agents"]} <small>{t["agents_kick"]}</small></h3>'
            f'<ul class="agents-list">{"".join(cards)}</ul></div>')


def numbers(lang, office):
    """Every metric in one compact block beside the office: followers, GitHub, plan, roadmap."""
    t = COPY[lang]
    tiles = metrics_html(lang, office)
    if not tiles:
        return ""
    return (f'<section class="hero-nums" aria-labelledby="dash-h">'
            f'<h2 id="dash-h" class="kick">{t["title"]} · {t["kick"].split("·")[-1].strip()}</h2>{tiles}</section>')


def section(lang, office, urls=None):
    """The rest of the panel, under the office stream: posts, shipping, news (and the agents' hidden data)."""
    t = COPY[lang]
    cols = posts_html(lang) + shipping_html(lang) + news_html(lang)
    body = (f'<div class="dash-cols">{cols}</div>' if cols else "") + agents_html(lang, urls)
    if not body:
        return ""
    return f'<section class="dash" aria-label="{t["kick"]}">{body}</section>'



# --- news -------------------------------------------------------------------
def fetch_news():
    cfg = load("team").get("news", {})
    since = int((dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=cfg.get("days", 7))).timestamp())
    found = {}
    for topic in cfg.get("topics", []):
        query = urllib.parse.urlencode({
            "query": topic, "tags": "story", "hitsPerPage": 20, "restrictSearchableAttributes": "title",
            "numericFilters": f"points>{cfg.get('min_points', 40)},created_at_i>{since}",
        })
        req = urllib.request.Request(f"{HN}?{query}", headers={"User-Agent": "build-in-public-dashboard"})
        with urllib.request.urlopen(req, timeout=20) as r:
            hits = json.load(r)["hits"]
        for h in hits:
            hid = h["objectID"]
            url = h.get("url") or f"https://news.ycombinator.com/item?id={hid}"
            if not h.get("title") or not url.startswith("https://"):
                continue
            found.setdefault(hid, {"id": hid, "title": h["title"], "url": url, "points": h.get("points", 0),
                                   "comments": h.get("num_comments", 0), "at": h.get("created_at"), "topic": topic})
    items = sorted(found.values(), key=lambda n: n["points"], reverse=True)[: cfg.get("limit", 6)]
    save("news", {"source": "Hacker News", "fetched": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "items": items})
    return items


# --- CLI --------------------------------------------------------------------
def cli():
    ap = argparse.ArgumentParser(description="Update the build-in-public panel data.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("metric")
    m.add_argument("id")
    m.add_argument("value", type=int)
    m.add_argument("--approx", action="store_true", help="a rounded figure, shown with a +")
    m.add_argument("--date", default=today())
    p = sub.add_parser("post")
    p.add_argument("who", choices=tuple(load("team").get("people", {})))
    p.add_argument("platform", choices=PLATFORMS)
    p.add_argument("tr")
    p.add_argument("en", nargs="?")
    p.add_argument("--date", default=today())
    p.add_argument("--url", default="")
    p.add_argument("--planned", action="store_true")
    w = sub.add_parser("win"); w.add_argument("who", choices=("gleb", "sude", "team")); w.add_argument("tr"); w.add_argument("en")
    w.add_argument("--date", default=today()); w.add_argument("--url", required=True, help="https link that proves it")
    sub.add_parser("news")
    sub.add_parser("show")
    args = ap.parse_args()

    if args.cmd == "metric":
        d = load("metrics")
        series = next((s for s in d["series"] if s["id"] == args.id), None)
        if series is None:
            raise SystemExit(f"no series {args.id!r}; add it to data/metrics.json first")
        point = {"date": args.date, "value": args.value, **({"approx": True} if args.approx else {})}
        series["points"] = [x for x in series["points"] if x["date"] != args.date] + [point]
        series["points"].sort(key=lambda x: x["date"])
        save("metrics", d)
    elif args.cmd == "post":
        if args.url and not args.url.startswith("https://"):
            raise SystemExit("--url must be an https link")
        d = load("posts")
        d["posts"].append({"who": args.who, "platform": args.platform, "date": args.date, "url": args.url,
                           "status": "planned" if args.planned else "published",
                           "title": {"tr": args.tr, "en": args.en or args.tr}})
        save("posts", d)
    elif args.cmd == "win":
        if not args.url.startswith("https://"):
            raise SystemExit("--url must be an https link")
        d = load("wins")
        d["wins"].append({"date": args.date, "who": args.who, "url": args.url, "title": {"tr": args.tr, "en": args.en}})
        save("wins", d)
    elif args.cmd == "news":
        for n in fetch_news():
            print(n["points"], n["title"])
        return
    print(json.dumps({k: load(k) for k in ("metrics", "posts")}, ensure_ascii=False, indent=1)[:2000])


if __name__ == "__main__":
    cli()
