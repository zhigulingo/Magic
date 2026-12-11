"""The project office: layouts, the live-text overlay, and the agent's update CLI.

The page draws the office on a <canvas> (assets/office.js) from two inputs:
  * LAYOUTS below: where every zone, seat and prop sits, in native pixels;
  * data/office.json: what the project holds right now (tasks, docs,
    milestones, events, who is doing what).

The agent (or a person) changes the office only through data/office.json,
using this CLI, then commits it. Open pages re-read the file every 30 s and
play the new events: Gleb, Sude or the agent's drone walks/flies to the zone
and the new sticky note, binder or flag appears.

    python3 tools/office.py task add "Başlık" "Title" --by sude [--status todo]
    python3 tools/office.py task move t3 done --by gleb
    python3 tools/office.py doc add "Başlık" "Title" --by agent [--kind brief]
    python3 tools/office.py milestone add "Başlık" "Title" --by gleb [--date 2026-12-20]
    python3 tools/office.py milestone done m2 --by sude
    python3 tools/office.py presence gleb "Ne yapıyor" "What he is doing"
    python3 tools/office.py note "Not" "Note" --by agent
    python3 tools/office.py show
"""
import argparse
import datetime as dt
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "office.json"

WHO = ("gleb", "sude", "agent")
STATUSES = ("todo", "doing", "done")
KINDS = ("brief", "research", "script", "design", "other")
MAX_EVENTS = 200

# Native-pixel layouts. d: >=700px wide (cross-section 256x128), m: phones (168x168).
LAYOUTS = {
    "d": dict(
        W=256, H=128, ceil=8, wall=92, feet=100,
        zones=dict(
            lounge=dict(x=3, y=62, w=30, h=30, stand=18),
            plan=dict(x=37, y=16, w=56, h=60, stand=64),
            window=dict(x=101, y=15, w=44, h=38, stand=122),
            roadmap=dict(x=152, y=20, w=58, h=30, stand=181),
            archive=dict(x=217, y=16, w=36, h=76, stand=228),
        ),
        neon=dict(x=116, y=61), poster=dict(x=165, y=57, w=14, h=20),
        plants=[dict(x=30, y=126), dict(x=220, y=126)],
        dock=dict(x=150, y=62),
        table=dict(x0=46, x1=210, top=96, surf=8, bottom=124,
                   clock=dict(x=93, y=76, w=70, h=24, card=15, gap=2, ch=14),
                   plate=dict(x=106, y=110, w=44, h=8)),
        seats=dict(gleb=84, sude=172),
        props=[["books", 48], ["laptop", 62], ["notebook", 96, "#c0392b"], ["papers", 109], ["magazines", 139],
               ["notebook", 151, "#2b6e8a"], ["laptop", 181], ["mug", 199, "#e30a17"], ["bottle", 205]],
        fs=dict(digits=11, unit=3.1, label=4.2, tag=4, bubble=4, plate=3.8),
    ),
    "m": dict(
        W=168, H=168, ceil=6, wall=128, feet=136,
        zones=dict(
            plan=dict(x=4, y=13, w=78, h=52, stand=43),
            archive=dict(x=88, y=13, w=76, h=52, stand=126),
            window=dict(x=4, y=72, w=50, h=38, stand=30),
            roadmap=dict(x=62, y=76, w=102, h=26, stand=113),
            lounge=dict(x=142, y=106, w=22, h=22, stand=150),
        ),
        neon=None, poster=None, plants=[],
        dock=dict(x=58, y=68),
        table=dict(x0=4, x1=164, top=132, surf=8, bottom=162,
                   clock=dict(x=45, y=108, w=78, h=28, card=17, gap=2, ch=17),
                   plate=dict(x=56, y=146, w=56, h=9)),
        seats=dict(gleb=34, sude=134),
        props=[["laptop", 11], ["bottle", 41], ["notebook", 50, "#c0392b"], ["magazines", 104],
               ["mug", 124, "#e30a17"], ["laptop", 144]],
        fs=dict(digits=13, unit=3.5, label=5.2, tag=5, bubble=5, plate=4.6),
    ),
}

UNITS = {"tr": ["GÜN", "SAAT", "DAKİKA", "SANİYE"], "en": ["DAYS", "HOURS", "MINUTES", "SECONDS"]}
ZONE_LABELS = {"tr": dict(plan="PLAN", archive="ARŞİV", roadmap="YOL HARİTASI"),
               "en": dict(plan="PLAN", archive="DOCS", roadmap="ROADMAP")}
TITLES = {"tr": "Yaratıcı Ekip ofisi: Gleb ve Sude ortak masada çalışıyor; plan, arşiv ve yol haritası projeyle birlikte doluyor.",
          "en": "The Creator Team office: Gleb and Sude at the shared desk; the plan, docs and roadmap fill up as the project grows."}
NAMES = {"gleb": "Gleb", "sude": "Sude", "agent": {"tr": "Ajan", "en": "Agent"}}
STATUS_NAMES = {"tr": dict(todo="yapılacak", doing="sürüyor", done="bitti"),
                "en": dict(todo="to do", doing="in progress", done="done")}
EVENT_TEXT = {
    "tr": dict(task_added="plana görev ekledi: {t}", task_moved="görevi taşıdı ({s}): {t}",
               doc_added="arşive belge ekledi: {t}", milestone_added="yol haritasına ekledi: {t}",
               milestone_done="kilometre taşını tamamladı: {t}", note="{t}"),
    "en": dict(task_added="added a task to the plan: {t}", task_moved="moved a task ({s}): {t}",
               doc_added="added a doc to the archive: {t}", milestone_added="added to the roadmap: {t}",
               milestone_done="completed a milestone: {t}", note="{t}"),
}
PLATE = {"tr": "YARATICI EKİP", "en": "CREATOR TEAM"}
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


# --- markup -----------------------------------------------------------------
def svg(sid, lang):
    L = LAYOUTS[sid]
    W, H, fs = L["W"], L["H"], L["fs"]
    c = L["table"]["clock"]
    out = [f'<svg class="office-ov" viewBox="0 0 {W} {H}" role="img" aria-labelledby="{sid}-t"><title id="{sid}-t">{html.escape(TITLES[lang])}</title>']
    # the countdown lives on the flip clock standing on the shared desk
    top = c["y"] + 2
    cy = top + c["ch"] * .5 + fs["digits"] * .36
    for i in range(4):
        x0 = c["x"] + 2 + i * (c["card"] + c["gap"])
        cx = x0 + c["card"] / 2
        out.append(f'<text class="cd-num" data-cd="{i}" x="{cx:.1f}" y="{cy:.1f}" font-size="{fs["digits"]}" text-anchor="middle">--</text>')
        out.append(f'<text class="cd-label" x="{cx:.1f}" y="{c["y"] + c["h"] - 2.2:.1f}" font-size="{fs["unit"]}" text-anchor="middle">{UNITS[lang][i]}</text>')
        if i < 3:
            sx = x0 + c["card"] + c["gap"] / 2
            for yy in (top + c["ch"] * .32, top + c["ch"] * .62):
                out.append(f'<rect class="cd-colon" x="{sx - .6:.1f}" y="{yy:.1f}" width="1.2" height="1.2" fill="#e30a17"/>')
    pl = L["table"]["plate"]
    out.append(f'<text class="plate-name" x="{pl["x"] + pl["w"] / 2:.1f}" y="{pl["y"] + pl["h"] / 2 + fs["plate"] * .36:.1f}" font-size="{fs["plate"]}" text-anchor="middle">{PLATE[lang]}</text>')
    for z, label in ZONE_LABELS[lang].items():
        zz = L["zones"][z]
        out.append(f'<text class="zone-label" x="{zz["x"] + 1}" y="{zz["y"] - 1.6}" font-size="{fs["label"]}">{label} <tspan data-count="{z}"></tspan></text>')
    out.append('<g class="hits"></g>')
    for who in ("gleb", "sude"):
        out.append(f'<g class="tag" data-tag="{who}"><text font-size="{fs["tag"]}" text-anchor="middle">{NAMES[who]}</text></g>')
    out.append(f'<g class="tag tag-bot" data-tag="agent"><text font-size="{fs["tag"] * .85:.2f}" text-anchor="middle">AI</text></g>')
    for who in WHO:
        out.append(f'<g class="bubble" data-bubble="{who}" visibility="hidden"><rect rx="1"/><path/><text font-size="{fs["bubble"]}"></text></g>')
    for who in ("gleb", "sude"):
        out.append(f'<rect class="ch ch-{who}" x="0" y="0" width="12" height="24" fill="none"/>')
    out.append("</svg>")
    return (f'<div class="office office-{sid}" data-layout="{sid}" style="aspect-ratio:{W}/{H}">'
            f'<canvas class="office-cv" width="{W}" height="{H}" aria-hidden="true"></canvas>' + "".join(out) + "</div>")


def feed(lang, d):
    head, empty = FEED_HEAD[lang]
    items = []
    for ev in reversed(d["events"][-4:]):
        who, line = event_line(d, ev, lang)
        stamp = ev["at"][8:10] + "." + ev["at"][5:7] + " " + ev["at"][11:16]
        items.append(f'<li><b>{html.escape(who)}</b> {html.escape(line)} <time datetime="{ev["at"]}">{stamp}</time></li>')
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
    n = sub.add_parser("note"); n.add_argument("tr"); n.add_argument("en", nargs="?"); n.add_argument("--by", choices=WHO, required=True)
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
    elif args.cmd == "note":
        event(d, "note", args.by, text=text(args.tr, args.en))
    save(d)
    print("office updated:", d["updated"])


if __name__ == "__main__":
    cli()
