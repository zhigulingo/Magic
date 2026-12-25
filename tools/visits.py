#!/usr/bin/env python3
"""Archive of the site's visitors: data/visits.json, one line per day, kept in git.

    python3 tools/visits.py                 copy the days from the counter (tools/visits/server.py on the VPS)
    python3 tools/visits.py --file x.json   the same from a saved answer, for tests

The first good answer creates the file, and with it the visitor card and the counting switch on at the next build.
The archive never loses a day or lowers a count, even if the server's database is lost. An unreachable counter
is not an error: the next run fills the gap, because the counter always answers with its whole history.
"""
import json
import re
import sys
import urllib.request

import dashboard

URL = "https://comments.zgo.design/visits/stats"


def merge(old, days):
    known = {d["date"]: dict(d) for d in old}
    for d in days:
        date, visitors, views = d["date"], d["visitors"], d["views"]
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", date) or type(visitors) is not int or type(views) is not int or not 0 <= visitors <= views:
            raise ValueError(f"bad day {d!r}")
        was = known.get(date, {"visitors": 0, "views": 0})
        known[date] = {"date": date, "visitors": max(visitors, was["visitors"]), "views": max(views, was["views"])}
    return [known[k] for k in sorted(known)]


def main():
    try:
        if sys.argv[1:2] == ["--file"]:
            raw = open(sys.argv[2], encoding="utf-8").read()
        else:
            raw = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "magic-dashboard"}), timeout=20).read()
        got = json.loads(raw)
        old = dashboard.load("visits")
        days = merge(old.get("days", []), got["days"])
        since = min(filter(None, [old.get("since"), got["since"]]))
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("visits: no data this time:", e)
        return
    dashboard.save("visits", {"about": "Visitors of girisimciler.zgo.design per day (Istanbul time), archived daily by tools/visits.py. "
                                       "A visitor is one browser on one network in one day; today's line is partial.",
                              "since": since, "days": days})
    print("visits:", len(days), "days,", sum(d["visitors"] for d in days), "visitors")


if __name__ == "__main__":
    main()
