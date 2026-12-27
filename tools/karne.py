"""The founders' shared week, a dialog behind the total card beside the office: the week in numbers and what they achieved.

The two run the project as co-founders, so the numbers are added up; the per-account cards stay above.
Everything is computed at build time from data/metrics.json, data/posts.json, data/wins.json and git."""
import datetime as dt

import dashboard
from dashboard import esc, fmt, load

T = {
    "tr": dict(open="Haftanın karnesini ve başarıları aç", close="Kapat", card="Haftanın paylaşım kartı →", week="Haftanın karnesi", wins="Başarılar", linkedin="LinkedIn takipçisi", instagram="Instagram takipçisi", posts="yeni gönderi",
               commits="site güncellemesi", total="toplam", followers="takipçi", engagement="Gönderilerde {} tepki ve yorum", both="Gleb + Sude"),
    "en": dict(open="Open this week's numbers and achievements", close="Close", card="This week's share card →", week="This week", wins="Achievements", linkedin="LinkedIn followers", instagram="Instagram followers", posts="new posts",
               commits="site updates", total="total", followers="followers", engagement="{} reactions and comments on our posts", both="Gleb + Sude"),
}
day = lambda d: f"{d[8:10]}.{d[5:7]}"


def series():
    return {s["id"]: sorted(s["points"], key=lambda p: p["date"]) for s in load("metrics").get("series", [])}


def week(ids, start, end):
    """(now, change, rounded) summed over accounts, each at its last known value on the two dates; None without history."""
    s, now, was, approx = series(), 0, 0, False
    for i in ids:
        a = [p for p in s.get(i, []) if p["date"] <= start]; b = [p for p in s.get(i, []) if p["date"] <= end]
        if not a or not b: return None
        was += a[-1]["value"]; now += b[-1]["value"]; approx |= bool(a[-1].get("approx") or b[-1].get("approx"))
    return now, now - was, approx


def signed(n, lang, approx=False):
    return ("≈" if approx else "") + ("+" if n > 0 else "−" if n < 0 else "") + fmt(abs(n), lang)


def week_html(lang):
    t = T[lang]; ids = load("team")["followers_total"]["series"]
    end = max((p[-1]["date"] for i, p in series().items() if i in ids and p), default=None)
    if not end: return ""
    start = (dt.date.fromisoformat(end) - dt.timedelta(days=7)).isoformat()
    cells = []
    for net in ("linkedin", "instagram"):
        got = week([i for i in ids if i.endswith("_" + net)], start, end)
        if got:
            now, diff, approx = got
            if approx: diff = round(diff, -2)                  # one account is only known to the nearest hundred
            cells.append((signed(diff, lang, approx), t[net], f"{t['both']} · {t['total']} {fmt(now, lang, approx)}", "up" if diff > 0 else "down" if diff < 0 else "flat"))
    n = sum(1 for p in load("posts").get("posts", []) if p.get("status") == "published" and start < p["date"] <= end)
    cells.append((str(n), t["posts"], "LinkedIn", "up" if n else "flat"))
    act = dashboard.activity()
    if act:
        n = sum(d["value"] for d in act["daily"][-7:])         # the same window as the GitHub card
        cells.append((str(n), t["commits"], "GitHub", "up" if n else "flat"))
    body = "".join(f'<li data-dir="{d}"><b>{esc(v)}</b><span>{esc(name)}</span><small>{esc(sub)}</small></li>' for v, name, sub, d in cells)
    return (f'<section class="karne-box" aria-labelledby="karne-week"><h2 class="dash-h" id="karne-week">{esc(t["week"])}'
            f'<small>{day(start)} – {day(end)}</small></h2><ul class="karne-week">{body}</ul></section>')


def step(v):
    return 100 if v < 1000 else 500 if v < 10_000 else 1000


def milestones(lang):
    """Round numbers passed for the first time, dated by the first snapshot that shows them. Rounded counts are left out."""
    t, out = T[lang], []
    accounts = {a["id"]: a for a in load("team")["accounts"]}
    for sid, pts in series().items():
        acc = accounts.get(sid)
        if sid != "post_engagement" and (not acc or acc["platform"] not in ("linkedin", "instagram")): continue
        best = pts[0]["value"] if pts else 0
        for p in pts[1:]:
            mark = p["value"] // step(p["value"]) * step(p["value"])
            if mark > best and not p.get("approx"):
                if acc:
                    who, net = acc["who"], {"linkedin": "LinkedIn", "instagram": "Instagram"}[acc["platform"]]
                    title, url = f"{net}: {fmt(mark, lang)} {t['followers']}", acc["url"]
                else:
                    who, title, url = "team", t["engagement"].format(fmt(mark, lang)), ""
                out.append(dict(date=p["date"], who=who, title=title, url=url))
            best = max(best, p["value"])
    return out


def wins(lang):
    items = [dict(w, title=w["title"][lang]) for w in load("wins").get("wins", [])] + milestones(lang)
    return sorted(items, key=lambda w: w["date"], reverse=True)


def wins_html(lang):
    t, people, items = T[lang], load("team")["people"], wins(lang)
    if not items: return ""
    row = lambda w: (f'<li><time datetime="{w["date"]}">{day(w["date"])}</time><span><b>{esc(people[w["who"]][lang])}</b> '
                     + (f'<a href="{esc(w["url"])}" target="_blank" rel="noopener noreferrer">{esc(w["title"])} <i aria-hidden="true">↗</i></a>' if w["url"] else esc(w["title"]))
                     + "</span></li>")
    return (f'<section class="karne-box" aria-labelledby="karne-wins"><h2 class="dash-h" id="karne-wins">{esc(t["wins"])}<small>{esc(t["both"])}</small></h2>'
            f'<ol class="karne-wins">{"".join(map(row, items[:8]))}</ol></section>')


def button(lang):
    """Covers the total card, so the whole card opens it."""
    return (f'<button type="button" class="karne-open" data-karne aria-haspopup="dialog" aria-label="{esc(T[lang]["open"])}">'
            '<span aria-hidden="true">+</span></button>')


def dialog(lang, card=""):
    """`card`: address of the weekly page with the share cards (tools/week.py), once there is one."""
    body = week_html(lang) + wins_html(lang)
    if body and card: body += f'<a class="signup-send signup-go" href="{esc(card)}">{esc(T[lang]["card"])}</a>'
    if not body: return ""
    return (f'<dialog class="signup karne-dialog" aria-labelledby="karne-week"><div class="signup-box">'
            f'<button type="button" class="signup-x" data-karne-close aria-label="{esc(T[lang]["close"])}">×</button>'
            f'<div class="karne">{body}</div></div></dialog>')
