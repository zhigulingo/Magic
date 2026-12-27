"""The project office: layouts, the live-text overlay, and the agent's update CLI.

The page shows the office scene (src/images/office.webp, rendered by
tools/art/office_v2.py --site) with live text on top, and reads
data/office.json: what the project holds right now (tasks, docs, milestones,
events, who is doing what).

The agent (or a person) changes the office only through data/office.json,
using this CLI, then commits it. Open pages re-read the file every 30 s,
update the zone counters and the feed, and pop a card over the zone for every
new event.

    python3 tools/office.py task add "Başlık" "Title" --by sude [--status todo]
    python3 tools/office.py task move t3 done --by gleb
    python3 tools/office.py doc add "Başlık" "Title" --by agent [--kind brief]
    python3 tools/office.py milestone add "Başlık" "Title" --by gleb [--date 2026-12-20]
    python3 tools/office.py milestone done m2 --by sude
    python3 tools/office.py presence gleb "Ne yapıyor" "What he is doing"
    python3 tools/office.py note "Not" "Note" --by agent
    python3 tools/office.py status "Sınavı var" "Exam today" --by sude
    python3 tools/office.py funding "2.500 $ kredi" "$2,500 in credits" --by team
    python3 tools/office.py award "4. olduk" "4th place" --by team --url https://www.instagram.com/p/…
    python3 tools/office.py show
"""
import argparse
import datetime as dt
import html
import re
import json
import pathlib

import newyear

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "office.json"

WHO = ("gleb", "sude", "agent", "team", "romeo", "codex", "instinct", "claude", "graphic")
STATUSES = ("todo", "doing", "done")
KINDS = ("brief", "research", "script", "design", "other")
MAX_EVENTS = 200

UNITS = {"tr": ["GÜN", "SAAT", "DAKİKA", "SANİYE"], "en": ["DAYS", "HOURS", "MINUTES", "SECONDS"]}
ZONE_LABELS = {"tr": dict(plan="PLAN", archive="ARŞİV", roadmap="YOL HARİTASI"),
               "en": dict(plan="PLAN", archive="DOCS", roadmap="ROADMAP")}
TITLES = {"tr": "Karne ofisi: Gleb ve Sude ortak masada çalışıyor; plan, arşiv ve yol haritası projeyle birlikte doluyor.",
          "en": "The Karne office: Gleb and Sude at the shared desk; the plan, docs and roadmap fill up as the project grows."}
NAMES = {"gleb": "Gleb", "sude": "Sude", "agent": {"tr": "Ajan", "en": "Agent"}, "team": {"tr": "Ekip", "en": "Team"},
         "romeo": "Romeo", "codex": "Codex", "instinct": "Instinct", "claude": "Claude", "graphic": "Graphic Magic"}
STATUS_NAMES = {"tr": dict(todo="yapılacak", doing="sürüyor", done="bitti"),
                "en": dict(todo="to do", doing="in progress", done="done")}
EVENT_TEXT = {
    "tr": dict(task_added="plana görev ekledi: {t}", task_moved="görevi taşıdı ({s}): {t}",
               doc_added="arşive belge ekledi: {t}", milestone_added="yol haritasına ekledi: {t}",
               milestone_done="kilometre taşını tamamladı: {t}", funding="yatırım aldı: {t}", award="· {t}",
               status="· {t}", note="{t}"),
    "en": dict(task_added="added a task to the plan: {t}", task_moved="moved a task ({s}): {t}",
               doc_added="added a doc to the archive: {t}", milestone_added="added to the roadmap: {t}",
               milestone_done="completed a milestone: {t}", funding="raised funds: {t}", award="· {t}",
               status="· {t}", note="{t}"),
}
# feed colour per event: the same groups as the cards over the scene
KIND = dict(task_added="plan", task_moved="plan", doc_added="archive", milestone_added="roadmap",
            milestone_done="roadmap", funding="funding", award="funding", status="status")
POST = {"tr": "gönderi →", "en": "post →"}
PAN = {"tr": {"gleb": "Gleb'in tarafına kaydır", "sude": "Sude'nin tarafına kaydır"},
       "en": {"gleb": "Pan to Gleb's side", "sude": "Pan to Sude's side"}}
FEED_HEAD = {"tr": ("OFİSTE ŞİMDİ", "Ofis henüz boş."), "en": ("IN THE OFFICE NOW", "The office is still empty.")}


# --- data -------------------------------------------------------------------
def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def save(d):
    d["updated"] = now()
    d["events"] = d["events"][-MAX_EVENTS:]
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def next_id(items, prefix):
    n = [int(i["id"][len(prefix):]) for i in items if i["id"][len(prefix):].isdigit()]
    return f"{prefix}{max(n, default=0) + 1}"


def text(tr, en):
    return {"tr": tr, "en": en or tr}


def find(items, iid):
    for i in items:
        if i["id"] == iid:
            return i
    raise SystemExit(f"no item {iid}")


def event(d, kind, who, ref=None, **extra):
    ev = {"id": next_id(d["events"], "e"), "at": now(), "type": kind, "who": who}
    if ref:
        ev["ref"] = ref
    ev.update(extra)
    d["events"].append(ev)
    return ev


def item_title(d, ev, lang):
    ref = ev.get("ref")
    for coll in ("tasks", "docs", "milestones"):
        for i in d.get(coll, []):
            if i["id"] == ref:
                return i["title"][lang]
    return ev.get("text", {}).get(lang, "")


def event_line(d, ev, lang):
    who = NAMES[ev["who"]]
    who = who[lang] if isinstance(who, dict) else who
    tpl = EVENT_TEXT[lang].get(ev["type"], "{t}")
    return who, tpl.format(t=item_title(d, ev, lang), s=STATUS_NAMES[lang].get(ev.get("to", ""), ""))


SIGN = {"tr": "İçerik üreticisi misin? İlk haberler için e-postanı bırak",
        "en": "Are you a content creator? Leave your email for the first news"}


# --- markup -----------------------------------------------------------------
def walkers(lang, walkways, urls):
    """The agent robots strolling about Gleb's side (src/scripts/walkers.js): one per agent in
    data/agents.json whose walk cycle exists, on the walkway it names."""
    agents = json.loads((ROOT / "data" / "agents.json").read_text(encoding="utf-8")).get("agents", [])
    now = {"tr": "Görev", "en": "Task"}[lang]
    out = []
    # Give each robot its own part of the walkway, even without animation.
    lanes = {}
    for a in agents:
        if urls.get(f"agent-{a['id']}-walk.png"):
            lanes.setdefault(a.get("walk"), []).append(a["id"])
    for a in agents:
        sheet, way = urls.get(f"agent-{a['id']}-walk.png"), walkways.get(a.get("walk", ""))
        if not sheet or not way:
            continue
        left, right, y = way
        group = lanes[a["walk"]]
        idx = group.index(a["id"])
        span = (right - left) / len(group)
        x0, x1 = round(left + idx * span), round(left + (idx + 1) * span)
        label = html.escape(f"{a['name']} · {now}: {a['doing'][lang]}")
        name, agent_id = html.escape(a["name"]), html.escape(a["id"])
        out.append(f'<button type="button" class="walker" aria-label="{name}" data-walker="{agent_id}" data-x0="{x0}" data-x1="{x1}" title="{label}" '
                   f'style="--x:{x0};--y:{y};--sheet:url(/{html.escape(sheet)})"></button>')
    return out



SCENE_META = ROOT / "src" / "images" / "office.json"


def meta():
    return json.loads(SCENE_META.read_text(encoding="utf-8"))


COFOUNDERS = {   # the badge in the corner of the scene and its tooltip
    "tr": ("Bu bir co-founder dashboard'u", "Gleb ve Sude iki kurucu. Bu yüzden istatistikler ortak: iki kurucunun rakamları birlikte sayılır."),
    "en": ("This is a co-founder dashboard", "Gleb and Sude are two founders, so the stats are shared: both founders' numbers are counted together."),
}


def cofounders(lang):
    """The co-founders badge: hover or focus shows the tooltip, a tap pins it (src/scripts/cofounders.js)."""
    head, text = map(html.escape, COFOUNDERS[lang])
    return (f'<div class="cof"><button type="button" class="cof-badge" aria-describedby="cof-tip">'
            f'<i class="cof-g" aria-hidden="true"></i><i class="cof-s" aria-hidden="true"></i>CO-FOUNDERS</button>'
            f'<p class="cof-tip" id="cof-tip" role="tooltip"><b>{head}</b> {text}</p></div>')


def scene(lang, img_url, urls=None, launch="", launched=""):
    """The office scene on the page: the lit image, live text and motion on top.

    The frame spans the whole 320x200 art. Phones show a 208-px-wide window onto it that pans
    sideways inside the scene (snap points: Gleb, the clock, Sude), with buttons at the edges.
    Every overlay is positioned in art pixels (--x, --y) inside the frame.
    """
    m = json.loads(SCENE_META.read_text(encoding="utf-8"))
    W, H = m["size"]
    o = [newyear.under(urls or {}),
         f'<svg class="scene-ov" viewBox="0 0 {W} {H}" role="img" aria-labelledby="scene-title"><title id="scene-title">{html.escape(TITLES[lang])}</title>']
    for i, (x0, y0, x1, y1) in enumerate(m["cards"]):
        cx = (x0 + x1 + 1) / 2
        o.append(f'<text class="cd-num" data-cd="{i}" x="{cx}" y="{y0 + 14.6}" font-size="10" text-anchor="middle">--</text>')
        o.append(f'<text class="cd-label" x="{cx}" y="{m["clock"][3] - 1.6}" font-size="3.2" text-anchor="middle">{UNITS[lang][i]}</text>')
        if i < 3:
            for yy in (y0 + 6, y0 + 14):
                o.append(f'<rect class="cd-colon" x="{x1 + .3}" y="{yy}" width="1.1" height="1.1"/>')
    for k, (x, y) in enumerate(m["stars"]):
        o.append(f'<rect class="twinkle twinkle-star" style="--d:{(k * 0.37) % 3:.2f}s" x="{x}" y="{y}" width="1" height="1"/>')
    for k, (x, y) in enumerate(m.get("glitter", [])):           # sparks on Gleb's silver notebook
        o.append(f'<path class="twinkle glint" style="--d:{(k * 0.71) % 2.8:.2f}s" d="M{x - 1} {y}h3M{x + .5} {y - 1.5}v3"/>')
    for k, (x, y) in enumerate(m["pins"]):
        o.append(f'<rect class="twinkle twinkle-pin" style="--d:{(k * 0.53) % 2.4:.2f}s" x="{x}" y="{y - 1}" width="1" height="2"/>')
    for (x0, y0, x1, y1) in m["leds"]:
        o.append(f'<rect class="led" x="{x0}" y="{y0 - .5}" width="{x1 - x0}" height="1.6"/>')
    for e in m["eggs"]:
        x0, y0, x1, y1 = e["r"]
        o.append(f'<g class="egg" tabindex="0" role="img" aria-label="{html.escape(e[lang])}"><title>{html.escape(e[lang])}</title>'
                 f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="1"/></g>')
    for who, (x, y) in m["chips"].items():                      # invisible boxes used by tests
        o.append(f'<rect class="scene-figure scene-figure-{who}" x="{x - 22}" y="{y}" width="44" height="48" fill="none"/>')
    o.append("</svg>")
    o += walkers(lang, m.get("walkways", {}), urls or {})
    if m.get("signup"):                                         # the sandwich board in Sude's corner (signup form)
        x0, y0, x1, y1 = m["signup"]
        o.append(f'<button type="button" class="sign-hit" data-signup aria-haspopup="dialog" aria-label="{html.escape(SIGN[lang])}" '
                 f'title="{html.escape(SIGN[lang])}" style="--x:{x0};--y:{y0};--w:{x1 - x0};--h:{y1 - y0}"></button>')
    o.append(newyear.tree(lang, urls or {}))
    for who, (x, y) in m["chips"].items():
        o.append(f'<span class="scene-chip scene-{who}" style="--x:{x};--y:{y}" aria-hidden="true">{who.upper()}</span>')
        o.append(f'<p class="scene-bubble" data-bubble="{who}" style="--x:{x};--y:{y}" hidden><b>{who.upper()}</b><span></span></p>')
    x0, y0, x1, y1 = m["clock"]; w, h, side, up, down = x1 - x0, y1 - y0, 12, 26, 8   # stars rising around the clock (stardust.js)
    o.append(f'<canvas class="stardust" data-clock="{side},{up},{w},{h}" width="{(w + side * 2) * 2}" height="{(h + up + down) * 2}" aria-hidden="true" '
             f'style="--x:{x0 - side};--y:{y0 - up};--w:{w + side * 2};--h:{h + up + down}"></canvas>')
    if launch:                                                  # "LAUNCH · 01.01.2027" above the clock; countdown.js swaps it for data-live at zero
        x0, y0, x1, _ = m["clock"]
        o.append(f'<span class="scene-cap scene-launch" data-live="{html.escape(launched)}" style="--x:{(x0 + x1) / 2};--y:{y0 - 1}">{html.escape(launch)}</span>')
    for who, (x, y, tz, city) in m.get("captions", {}).items():   # comic caption boxes with live local time
        o.append(f'<span class="scene-cap scene-cap-{who}" style="--x:{x};--y:{y}" data-tz="{tz}"><b>{html.escape(city)}</b> <time>--:--</time></span>')
    for z, (x, y) in m["tags"].items():
        o.append(f'<span class="scene-tag" style="--x:{x};--y:{y}"><b>{ZONE_LABELS[lang][z]}</b> <i data-count="{z}"></i></span>')
    o.append('<div class="scene-card" hidden aria-hidden="true"><b data-card-head></b><span><i data-card-body></i> <em>CANLI</em></span></div>'
             if lang == "tr" else
             '<div class="scene-card" hidden aria-hidden="true"><b data-card-head></b><span><i data-card-body></i> <em>LIVE</em></span></div>')
    snaps = "".join(f'<span class="scene-snap" style="--sx:{x}" aria-hidden="true"></span>' for x in (0, 56, 112))
    pan = "".join(f'<button type="button" class="scene-pan scene-pan-{who}" data-pan="{d}" aria-label="{html.escape(PAN[lang][who])}">{label}</button>'
                  for who, d, label in (("gleb", -1, "‹ GLEB"), ("sude", 1, "SUDE ›")))
    return (f'<div class="scene-wrap"><div class="scene" data-scene-pan><div class="scene-frame">{snaps}<img class="scene-img" src="{img_url}" alt="" width="1600" height="1000" decoding="async" fetchpriority="high">'
            + "".join(o) + f"</div></div>{pan}{cofounders(lang)}</div>")


def feed_list(lang, d):
    """The latest log lines as a plain list: what the page shows before (or without) JavaScript."""
    return re.search(r'<ol.*</ol>', feed(lang, d), re.S).group(0)


def feed(lang, d):
    head, empty = FEED_HEAD[lang]
    items = []
    for ev in reversed(d["events"][-4:]):
        who, line = event_line(d, ev, lang)
        stamp = ev["at"][8:10] + "." + ev["at"][5:7] + " " + ev["at"][11:16]
        link = ev.get("url", "")
        more = (f' <a href="{html.escape(link)}" target="_blank" rel="noopener noreferrer">{POST[lang]}</a>'
                if link.startswith("https://") else "")
        items.append(f'<li data-kind="{KIND.get(ev["type"], "note")}"><b>{html.escape(who)}</b> {html.escape(line)}{more} '
                     f'<time datetime="{ev["at"]}">{stamp}</time></li>')
    body = "".join(items) or f"<li>{empty}</li>"
    return (f'<section class="feed" aria-labelledby="feed-h"><h2 id="feed-h" class="feed-head"><span class="feed-dot" aria-hidden="true"></span>{head}</h2>'
            f'<ol class="feed-list" aria-live="polite" data-feed>{body}</ol></section>')


# --- CLI --------------------------------------------------------------------
def cli():
    ap = argparse.ArgumentParser(description="Update the project office (data/office.json).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("task").add_subparsers(dest="op", required=True)
    a = t.add_parser("add"); a.add_argument("tr"); a.add_argument("en", nargs="?"); a.add_argument("--by", choices=WHO, required=True); a.add_argument("--status", choices=STATUSES, default="todo")
    m = t.add_parser("move"); m.add_argument("id"); m.add_argument("status", choices=STATUSES); m.add_argument("--by", choices=WHO, required=True)
    dc = sub.add_parser("doc").add_subparsers(dest="op", required=True)
    a = dc.add_parser("add"); a.add_argument("tr"); a.add_argument("en", nargs="?"); a.add_argument("--by", choices=WHO, required=True); a.add_argument("--kind", choices=KINDS, default="other")
    ms = sub.add_parser("milestone").add_subparsers(dest="op", required=True)
    a = ms.add_parser("add"); a.add_argument("tr"); a.add_argument("en", nargs="?"); a.add_argument("--by", choices=WHO, required=True); a.add_argument("--date")
    m = ms.add_parser("done"); m.add_argument("id"); m.add_argument("--by", choices=WHO, required=True)
    p = sub.add_parser("presence"); p.add_argument("who", choices=("gleb", "sude")); p.add_argument("tr"); p.add_argument("en", nargs="?"); p.add_argument("--zone", default="table")
    for kind in ("note", "status", "funding", "award"):
        n = sub.add_parser(kind); n.add_argument("tr"); n.add_argument("en", nargs="?"); n.add_argument("--by", choices=WHO, required=True)
        n.add_argument("--url", help="https link to the post about it")
    sub.add_parser("show")
    args = ap.parse_args()

    d = load()
    if args.cmd == "show":
        for ev in d["events"][-10:]:
            print(ev["at"], *event_line(d, ev, "en"))
        return
    if args.cmd == "task" and args.op == "add":
        tid = next_id(d["tasks"], "t")
        d["tasks"].append({"id": tid, "title": text(args.tr, args.en), "status": args.status, "owner": args.by})
        event(d, "task_added", args.by, tid)
    elif args.cmd == "task":
        task = find(d["tasks"], args.id)
        event(d, "task_moved", args.by, task["id"], **{"from": task["status"], "to": args.status})
        task["status"] = args.status
    elif args.cmd == "doc":
        did = next_id(d["docs"], "d")
        d["docs"].append({"id": did, "title": text(args.tr, args.en), "kind": args.kind, "owner": args.by})
        event(d, "doc_added", args.by, did)
    elif args.cmd == "milestone" and args.op == "add":
        mid = next_id(d["milestones"], "m")
        d["milestones"].append({"id": mid, "title": text(args.tr, args.en), "date": args.date, "done": False})
        event(d, "milestone_added", args.by, mid)
    elif args.cmd == "milestone":
        ms_ = find(d["milestones"], args.id)
        ms_["done"] = True
        event(d, "milestone_done", args.by, ms_["id"])
    elif args.cmd == "presence":
        d["presence"][args.who] = {"zone": args.zone, "doing": text(args.tr, args.en)}
    elif args.cmd in ("note", "status", "funding", "award"):
        extra = {"url": args.url} if args.url else {}
        event(d, args.cmd, args.by, text=text(args.tr, args.en), **extra)
    save(d)
    print("office updated:", d["updated"])


if __name__ == "__main__":
    cli()
