"""The dashboard's inbox: agents and automations push data here instead of people.

Anything that holds a GitHub token with access to this repository (an agent such as
Instinct or ChatGPT, n8n, Zapier, an iOS Shortcut) sends a repository_dispatch event:

    curl -X POST https://api.github.com/repos/zhigulingo/Magic/dispatches \\
      -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \\
      -d '{"event_type": "dashboard", "client_payload": {"kind": "metric", "series": "sude_linkedin", "value": 455}}'

The dashboard workflow then runs this script on the payload, rebuilds the site, commits,
and mirrors into Notion. One payload, or {"items": [...]} for several. Kinds:

    metric    series, value (int), approx?, date?            -> data/metrics.json
    post      who, platform, title, url?, date?, planned?    -> data/posts.json
    event     type (note|status|award|funding), who, text, url?   -> the live log
    presence  who (gleb|sude), text                          -> what they are doing now
    agent     id (romeo|codex|instinct|claude|graphic), text -> the agent card's "now" line

title/text: a string or {"tr": "…", "en": "…"}. Anything malformed is rejected whole.

    GITHUB_EVENT_PATH=event.json python3 tools/ingest.py
"""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import dashboard  # noqa: E402
import office  # noqa: E402

MAX_TEXT = 280
EVENT_TYPES = ("note", "status", "award", "funding")


class Bad(ValueError):
    pass


def need(cond, msg):
    if not cond:
        raise Bad(msg)


def text(v, field):
    if isinstance(v, str):
        v = {"tr": v, "en": v}
    need(isinstance(v, dict) and isinstance(v.get("tr") or v.get("en"), str), f"{field}: a string or {{tr, en}}")
    out = {k: str(v.get(k) or v.get("en") or v.get("tr")).strip()[:MAX_TEXT] for k in ("tr", "en")}
    need(all(out.values()), f"{field}: empty")
    return out


def url(v):
    need(v in (None, "") or (isinstance(v, str) and v.startswith("https://") and len(v) < 500), "url: https only")
    return v or ""


def day(v):
    if v in (None, ""):
        return dashboard.today()
    try:
        return dt.date.fromisoformat(str(v)[:10]).isoformat()
    except ValueError:
        raise Bad("date: YYYY-MM-DD") from None


def apply(item, state):
    kind = item.get("kind")
    metrics, posts, d = state["metrics"], state["posts"], state["office"]
    if kind == "metric":
        series = next((s for s in metrics["series"] if s["id"] == item.get("series")), None)
        need(series is not None, f"metric: unknown series {item.get('series')!r}")
        value = item.get("value")
        need(isinstance(value, int) and not isinstance(value, bool) and 0 <= value < 10**10, "metric: value must be an integer")
        date = day(item.get("date"))
        point = {"date": date, "value": value, **({"approx": True} if item.get("approx") else {})}
        series["points"] = sorted([p for p in series["points"] if p["date"] != date] + [point], key=lambda p: p["date"])
    elif kind == "post":
        people = dashboard.load("team").get("people", {})
        need(item.get("who") in people, "post: unknown who")
        need(item.get("platform") in dashboard.PLATFORMS, "post: unknown platform")
        link = url(item.get("url"))
        need(not link or link not in {p.get("url") for p in posts["posts"]}, "post: already listed")
        posts["posts"].append({"who": item["who"], "platform": item["platform"], "date": day(item.get("date")),
                               "url": link, "status": "planned" if item.get("planned") else "published",
                               "title": text(item.get("title"), "title"), "source": "ingest"})
    elif kind == "event":
        need(item.get("type") in EVENT_TYPES, f"event: type must be one of {EVENT_TYPES}")
        need(item.get("who") in office.WHO, "event: unknown who")
        extra = {"url": url(item.get("url"))} if item.get("url") else {}
        office.event(d, item["type"], item["who"], text=text(item.get("text"), "text"), **extra)
    elif kind == "presence":
        need(item.get("who") in ("gleb", "sude"), "presence: who is gleb or sude")
        d["presence"][item["who"]] = {"zone": "table", "doing": text(item.get("text"), "text")}
    elif kind == "agent":
        agents = state["agents"]["agents"]
        card = next((a for a in agents if a["id"] == item.get("id")), None)
        need(card is not None, f"agent: unknown id {item.get('id')!r}")
        card["doing"] = text(item.get("text"), "text")
    else:
        raise Bad(f"unknown kind {kind!r}")


def main():
    path = os.environ.get("GITHUB_EVENT_PATH")
    payload = json.load(open(path, encoding="utf-8")).get("client_payload", {}) if path else {}
    items = payload.get("items", [payload]) if isinstance(payload, dict) else []
    state = {"metrics": dashboard.load("metrics"), "posts": dashboard.load("posts"), "office": office.load(),
             "agents": dashboard.load("agents")}
    try:
        need(items and len(items) <= 50, "payload: 1 to 50 items")
        for item in items:
            need(isinstance(item, dict), "payload: items are objects")
            apply(item, state)
    except Bad as e:
        raise SystemExit(f"rejected: {e}")
    dashboard.save("metrics", state["metrics"])
    dashboard.save("posts", state["posts"])
    dashboard.save("agents", state["agents"])
    office.save(state["office"])
    print(f"applied {len(items)} item(s)")


if __name__ == "__main__":
    main()
