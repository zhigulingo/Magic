"""Mirror the dashboard data into Notion: log, plan, roadmap, posts and metric snapshots.

The repository stays the source of truth (data/*.json); Notion gets a copy that the team
can browse, filter and comment on. Runs in GitHub Actions (.github/workflows/notion.yml)
with two repository secrets:

    NOTION_TOKEN   an internal integration token (notion.so/my-integrations)
    NOTION_PAGE    the page (URL or id) shared with that integration; the databases go under it

On the first run it creates five databases under the page; later runs find them by title
and update rows in place by their Key, so nothing is duplicated.

    NOTION_TOKEN=… NOTION_PAGE=… python3 tools/notion_sync.py
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
import dashboard  # noqa: E402
import office  # noqa: E402

API = "https://api.notion.com/v1"
VERSION = "2022-06-28"


def call(method, path, body=None):
    req = urllib.request.Request(f"{API}{path}", method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {os.environ['NOTION_TOKEN']}",
                                          "Notion-Version": VERSION, "Content-Type": "application/json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                time.sleep(0.35)                                   # stay under ~3 requests a second
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503) and attempt < 4:
                time.sleep(2 ** attempt)
                continue
            raise SystemExit(f"Notion {method} {path}: {e.code} {e.read().decode()[:300]}")


def page_id(value):
    """A page id from a Notion URL or a bare id (with or without dashes)."""
    m = re.search(r"([0-9a-f]{32})", value.replace("-", ""))
    if not m:
        raise SystemExit("NOTION_PAGE is not a Notion page URL or id")
    h = m.group(1)
    return f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}"


# --- properties -------------------------------------------------------------
text = lambda s: [{"type": "text", "text": {"content": str(s)[:2000]}}]
P = {
    "title": lambda v: {"title": text(v)},
    "text": lambda v: {"rich_text": text(v)},
    "select": lambda v: {"select": {"name": str(v)[:100]} if v else None},
    "date": lambda v: {"date": {"start": v} if v else None},
    "number": lambda v: {"number": v},
    "check": lambda v: {"checkbox": bool(v)},
    "url": lambda v: {"url": v or None},
}
SCHEMA = {"title": {"title": {}}, "text": {"rich_text": {}}, "select": {"select": {}}, "date": {"date": {}},
          "number": {"number": {"format": "number"}}, "check": {"checkbox": {}}, "url": {"url": {}}}

# database title -> {property: kind}; "Name" is the title, "Key" the stable id used for updates
DATABASES = {
    "Log": {"Name": "title", "Key": "text", "When": "date", "Who": "select", "Type": "select", "URL": "url"},
    "Plan": {"Name": "title", "Key": "text", "Status": "select", "Owner": "select"},
    "Roadmap": {"Name": "title", "Key": "text", "Date": "date", "Done": "check"},
    "Posts": {"Name": "title", "Key": "text", "Date": "date", "Who": "select", "Platform": "select",
              "Status": "select", "URL": "url"},
    "Metrics": {"Name": "title", "Key": "text", "Series": "select", "Date": "date", "Value": "number", "Rounded": "check"},
}


def rows():
    """Every row to mirror, per database: {Key: {property: value}}."""
    d = office.load()
    who = lambda w: office.NAMES.get(w, w) if isinstance(office.NAMES.get(w, w), str) else office.NAMES[w]["en"]
    out = {name: {} for name in DATABASES}
    for ev in d.get("events", []):
        name, line = office.event_line(d, ev, "en")
        out["Log"][ev["id"]] = {"Name": f"{name} {line}", "When": ev["at"], "Who": who(ev["who"]), "Type": ev["type"],
                                "URL": ev.get("url", "")}
    for t in d.get("tasks", []):
        out["Plan"][t["id"]] = {"Name": t["title"]["en"], "Status": t["status"], "Owner": who(t["owner"])}
    for m in d.get("milestones", []):
        out["Roadmap"][m["id"]] = {"Name": m["title"]["en"], "Date": m.get("date"), "Done": m.get("done")}
    for i, p in enumerate(dashboard.load("posts").get("posts", [])):
        key = f"{p['date']}:{p['who']}:{p['platform']}:{p['title'].get('tr', '')[:40]}"
        out["Posts"][key] = {"Name": p["title"].get("en") or p["title"].get("tr", ""), "Date": p["date"], "Who": p["who"],
                             "Platform": p["platform"], "Status": p.get("status", "published"), "URL": p.get("url", "")}
    for s in dashboard.load("metrics").get("series", []):
        for pt in s.get("points", []):
            out["Metrics"][f"{s['id']}:{pt['date']}"] = {"Name": f"{s['label']['en']} · {pt['date']}", "Series": s["id"],
                                                         "Date": pt["date"], "Value": pt["value"], "Rounded": pt.get("approx", False)}
    return out


# --- sync -------------------------------------------------------------------
def find_databases(parent):
    found, cursor = {}, None
    while True:
        body = {"filter": {"property": "object", "value": "database"}, "page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        res = call("POST", "/search", body)
        for db in res["results"]:
            title = "".join(t.get("plain_text", "") for t in db.get("title", []))
            if db.get("parent", {}).get("page_id", "").replace("-", "") == parent.replace("-", "") and title in DATABASES:
                found[title] = db["id"]
        if not res.get("has_more"):
            return found
        cursor = res["next_cursor"]


def create_database(parent, title):
    props = {name: SCHEMA[kind] for name, kind in DATABASES[title].items()}
    return call("POST", "/databases", {"parent": {"type": "page_id", "page_id": parent},
                                       "title": text(title), "properties": props})["id"]


def existing(db):
    """Key -> page id for the rows already in a database."""
    keys, cursor = {}, None
    while True:
        body = {"page_size": 100, **({"start_cursor": cursor} if cursor else {})}
        res = call("POST", f"/databases/{db}/query", body)
        for page in res["results"]:
            key = "".join(t.get("plain_text", "") for t in page["properties"].get("Key", {}).get("rich_text", []))
            if key:
                keys[key] = page["id"]
        if not res.get("has_more"):
            return keys
        cursor = res["next_cursor"]


def main():
    if not os.environ.get("NOTION_TOKEN") or not os.environ.get("NOTION_PAGE"):
        print("NOTION_TOKEN / NOTION_PAGE not set: nothing to mirror")
        return
    parent = page_id(os.environ["NOTION_PAGE"])
    dbs = find_databases(parent)
    for title in DATABASES:
        if title not in dbs:
            dbs[title] = create_database(parent, title)
            print(f"created database {title}")
    for title, items in rows().items():
        have = existing(dbs[title])
        schema = DATABASES[title]
        made = updated = 0
        for key, values in items.items():
            props = {"Key": P["text"](key)}
            props.update({name: P[schema[name]](v) for name, v in values.items()})
            if key in have:
                call("PATCH", f"/pages/{have[key]}", {"properties": props})
                updated += 1
            else:
                call("POST", "/pages", {"parent": {"database_id": dbs[title]}, "properties": props})
                made += 1
        print(f"{title}: {made} new, {updated} updated")


if __name__ == "__main__":
    main()
