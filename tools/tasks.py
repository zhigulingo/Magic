"""What everyone is busy with, from GitHub issues to the office: python3 tools/tasks.py

The site is public, so it shows a veiled version, never the real backlog. Only issues of this repository with the
label "office" count, written by someone with access to it, and the only thing taken from them is the title:

    title    "Türkçe | English": true, but general; no product details, names, dates or numbers
    labels   office + who does it (gleb, sude, team, romeo, codex, instinct, claude, graphic) + doing while in progress
    closed   done (closed as "not planned" takes it off the site)

Real work stays in the private repositories. The result goes to data/office.json (tasks, the log, what the founders
are doing) and data/agents.json (what each agent is on). Run by .github/workflows/tasks.yml on every change of an issue.
"""
import json
import os
import urllib.request

import dashboard
import office

INSIDERS = {"OWNER", "MEMBER", "COLLABORATOR"}
OWNERS = [w for w in office.WHO if w != "agent"]
MAX_NEWS = 5                                                                      # log lines per run, so a bulk edit does not flood it
IDLE = {"tr": "Sıradaki işi bekliyor", "en": "Waiting for the next job"}


def fetch():
    repo = dashboard.load("team")["repo"]
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/issues?labels=office&state=all&per_page=100",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "magic-dashboard"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def read(issues):
    """Issues as office tasks, oldest first."""
    out = []
    for i in sorted(issues, key=lambda i: i["number"]):
        labels = {x["name"] for x in i["labels"]}
        owner = next((w for w in OWNERS if w in labels), None)
        if "pull_request" in i or i["author_association"] not in INSIDERS or not owner or i.get("state_reason") == "not_planned":
            continue
        tr, _, en = (p.strip()[:90] for p in i["title"].partition("|"))
        status = "done" if i["state"] == "closed" else "doing" if "doing" in labels else "todo"
        out.append({"id": f"g{i['number']}", "title": office.text(tr, en), "status": status, "owner": owner})
    return out


def merge(d, agents, tasks):
    """Put the tasks into the office data; True if anything changed."""
    before = json.dumps([d, agents], sort_keys=True)
    old = {t["id"]: t for t in d["tasks"]}
    d["tasks"] = [t for t in d["tasks"] if not t["id"].startswith("g")] + tasks
    kept = {i["id"] for k in ("tasks", "docs", "milestones") for i in d[k]}
    d["events"] = [e for e in d["events"] if "ref" not in e or e["ref"] in kept]  # a task taken off the site leaves the log too
    news = [t for t in tasks if t["id"] not in old or old[t["id"]]["status"] != t["status"]]
    for t in news[-MAX_NEWS:]:
        was = old.get(t["id"], {}).get("status")
        if was is None and t["status"] != "done":
            office.event(d, "task_added", t["owner"], t["id"])
        else:
            office.event(d, "task_moved", t["owner"], t["id"], **{"from": was or "doing", "to": t["status"]})
    now = {t["owner"]: t["title"] for t in tasks if t["status"] == "doing"}       # the newest one wins
    seen = {t["owner"] for t in tasks}
    for who in ("gleb", "sude"):
        if who in now:
            d["presence"][who] = {"zone": "table", "doing": now[who]}
    for a in agents["agents"]:
        if a["id"] in seen:
            a["doing"] = now.get(a["id"], IDLE)
    return json.dumps([d, agents], sort_keys=True) != before


def main():
    d, agents = office.load(), dashboard.load("agents")
    tasks = read(fetch())
    if merge(d, agents, tasks):
        office.save(d)
        dashboard.save("agents", agents)
        print("office tasks updated:", len(tasks))
    else:
        print("office tasks: nothing new")


if __name__ == "__main__":
    main()
